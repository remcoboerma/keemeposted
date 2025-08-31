import asyncio
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.database import SessionLocal
from app.models.thread import Source
from app.services.content_service import process_source_content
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
                Source.last_checked <= now - timedelta(minutes=Source.interval_minutes)
            ).all()
            
            logger.info(f"Found {len(due_sources)} sources due for checking")
            
            for source in due_sources:
                try:
                    # Process the source
                    new_content_count = process_source_content(source, db)
                    
                    # Update last checked time
                    source.last_checked = now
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

# Global instance
content_fetcher = ContentFetcher()
