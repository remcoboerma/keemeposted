import asyncio
import os
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.database import SessionLocal
from app.models.thread import Source, Thread, Output
from app.models.user import User
from app.services.content_service import process_source_content
from app.services.llm_service import llm_service
from app.services.notification_service import send_email_notification, send_webhook_notification
import logging

logger = logging.getLogger(__name__)

class ContentFetcher:
    def __init__(self):
        self.running = False
    
    async def start(self):
        """Start the content fetching loop"""
        self.running = True
        logger.info("Content fetcher started")
        
        while self.running:
            try:
                await self.fetch_due_sources()
                await self.process_threads_with_new_content()
                await asyncio.sleep(60)  # Check every minute
            except Exception as e:
                logger.error(f"Error in content fetcher: {e}")
                await asyncio.sleep(60)
    
    def stop(self):
        """Stop the content fetching loop"""
        self.running = False
        logger.info("Content fetcher stopped")
    
    async def fetch_due_sources(self):
        """Fetch content from sources that are due for checking"""
        db = SessionLocal()
        try:
            now = datetime.utcnow()
            
            # Find sources that need checking
            due_sources = db.query(Source).filter(
                Source.is_active == True,
                Source.next_check <= now
            ).all()
            
            logger.info(f"Found {len(due_sources)} sources due for checking")
            
            for source in due_sources:
                try:
                    # Process the source
                    new_content_count = process_source_content(source, db)
                    
                    # Update next check time
                    source.next_check = now + timedelta(minutes=source.interval_minutes)
                    source.consecutive_failures = 0
                    source.last_error = None
                    
                    logger.info(f"Processed source {source.name}: {new_content_count} new items")
                    
                except Exception as e:
                    # Handle source-specific errors
                    source.consecutive_failures += 1
                    source.last_error = str(e)
                    
                    # Exponential backoff for failed sources
                    backoff_minutes = min(source.interval_minutes * (2 ** source.consecutive_failures), 1440)  # Max 24 hours
                    source.next_check = now + timedelta(minutes=backoff_minutes)
                    
                    logger.error(f"Error processing source {source.name}: {e}")
                
                db.commit()
                
        finally:
            db.close()
    
    async def process_threads_with_new_content(self):
        """Process threads that have new unprocessed content"""
        db = SessionLocal()
        try:
            # Find threads with unprocessed content
            threads_with_content = db.query(Thread).join(Thread.contents).filter(
                Thread.contents.any(is_processed=False)
            ).distinct().all()
            
            logger.info(f"Found {len(threads_with_content)} threads with new content")
            
            for thread in threads_with_content:
                try:
                    user = db.query(User).filter(User.id == thread.user_id).first()
                    if not user:
                        continue
                    
                    # Process content through LLM
                    output = llm_service.process_content(thread, user, db)
                    
                    if output and thread.notify_on_output:
                        # Send notifications
                        await self.send_output_notifications(thread, user, output, db)
                    
                    logger.info(f"Processed thread {thread.name}: generated output {output.id if output else 'None'}")
                    
                except Exception as e:
                    logger.error(f"Error processing thread {thread.name}: {e}")
                    
                    if thread.notify_on_error:
                        await self.send_error_notifications(thread, user, str(e), db)
        
        finally:
            db.close()
    
    async def send_output_notifications(self, thread: Thread, user: User, output, db: Session):
        """Send notifications for new output"""
        try:
            app_domain = os.getenv("APP_DOMAIN", "localhost:8000")
            app_protocol = os.getenv("APP_PROTOCOL", "http")
            output_url = f"{app_protocol}://{app_domain}/output/{output.share_token}"
            
            subject = f"New update for thread: {thread.name}"
            body = f"Hello {user.name},\n\nYour thread '{thread.name}' has new content.\n\nView it here: {output_url}\n\nContent summary:\n{output.content_text[:200]}..."
            
            # Email notification
            if user.notification_email:
                send_email_notification(user.email, subject, body)
            
            # Webhook notification
            if thread.notification_webhook_url:
                webhook_data = {
                    "thread_id": thread.id,
                    "thread_name": thread.name,
                    "output_id": output.id,
                    "output_url": output_url,
                    "content_count": output.content_count,
                    "timestamp": output.created_at.isoformat()
                }
                send_webhook_notification(thread.notification_webhook_url, webhook_data)
                
        except Exception as e:
            logger.error(f"Error sending output notifications: {e}")
    
    async def send_error_notifications(self, thread: Thread, user: User, error_message: str, db: Session):
        """Send notifications for processing errors"""
        try:
            subject = f"Error processing thread: {thread.name}"
            body = f"Hello {user.name},\n\nThere was an error processing your thread '{thread.name}':\n\n{error_message}"
            
            if user.notification_email:
                send_email_notification(user.email, subject, body)
                
        except Exception as e:
            logger.error(f"Error sending error notifications: {e}")

# Global instance
content_fetcher = ContentFetcher()
