import requests
import json
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.content import Content
from app.models.thread import Thread, Output
from app.models.user import User
from datetime import datetime, timedelta
import os
import secrets

class LLMService:
    def __init__(self):
        self.default_url = os.getenv("DEFAULT_OPENAI_URL", "https://openrouter.ai/api/v1")
        self.default_key = os.getenv("DEFAULT_OPENAI_KEY")
        self.default_model = os.getenv("DEFAULT_OPENAI_MODEL", "anthropic/claude-3-haiku")
    
    def get_thread_config(self, thread: Thread, user: User):
        """Get LLM configuration for a thread, falling back to user defaults"""
        return {
            "url": thread.openai_url or user.openai_url or self.default_url,
            "key": thread.openai_key or user.openai_key or self.default_key,
            "model": thread.openai_model or user.openai_model or self.default_model
        }
    
    def build_prompt(self, thread: Thread, new_content: List[Content], previous_output: Optional[str] = None, user_feedback: Optional[str] = None):
        """Build the prompt for LLM processing"""
        
        # Base instruction
        instruction = thread.instruction or "Summarize the following new content items in a clear, informative way. Focus on what's genuinely NEW and important."
        
        # Add content
        content_text = "\n\n".join([
            f"Title: {content.title}\nURL: {content.url}\nContent: {content.content}\nPublished: {content.published_at}"
            for content in new_content
        ])
        
        prompt = f"""
{instruction}

NEW CONTENT TO PROCESS:
{content_text}
"""
        
        # Add previous output if requested
        if thread.include_previous_output and previous_output:
            prompt += f"\n\nPREVIOUS OUTPUT (for context):\n{previous_output}"
        
        # Add user feedback if available
        if user_feedback:
            prompt += f"\n\nUSER FEEDBACK:\n{user_feedback}"
        
        return prompt
    
    def process_content(self, thread: Thread, user: User, db: Session) -> Optional[Output]:
        """Process new content for a thread through LLM"""
        
        # Get unprocessed content for this thread
        new_content = db.query(Content).filter(
            Content.thread_id == thread.id,
            Content.is_processed == False
        ).all()
        
        if not new_content:
            return None
        
        # Get previous output if needed
        previous_output = None
        if thread.include_previous_output:
            last_output = db.query(Output).filter(
                Output.thread_id == thread.id
            ).order_by(Output.created_at.desc()).first()
            
            if last_output:
                previous_output = last_output.content_text
        
        # Get user feedback from last output
        user_feedback = None
        if last_output and last_output.user_feedback:
            user_feedback = last_output.user_feedback
        
        # Build prompt
        prompt = self.build_prompt(thread, new_content, previous_output, user_feedback)
        
        # Get LLM config
        config = self.get_thread_config(thread, user)
        
        try:
            # Call LLM API
            response = self.call_llm_api(prompt, config)
            
            if response:
                # Create output record
                output = Output(
                    thread_id=thread.id,
                    title=f"News Update - {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                    content_text=response,
                    content_markdown=response,  # Assume LLM returns markdown
                    content_count=len(new_content),
                    share_token=self.generate_share_token()
                )
                
                db.add(output)
                
                # Mark content as processed
                for content in new_content:
                    content.is_processed = True
                
                db.commit()
                db.refresh(output)
                
                return output
                
        except Exception as e:
            print(f"Error processing content through LLM: {e}")
            return None
    
    def call_llm_api(self, prompt: str, config: dict) -> Optional[str]:
        """Call the LLM API"""
        try:
            headers = {
                "Authorization": f"Bearer {config['key']}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": config['model'],
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 2000,
                "temperature": 0.7
            }
            
            response = requests.post(
                f"{config['url']}/chat/completions",
                headers=headers,
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                return data['choices'][0]['message']['content']
            else:
                print(f"LLM API error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"Error calling LLM API: {e}")
            return None
    
    def generate_share_token(self) -> str:
        """Generate a unique share token for outputs"""
        return secrets.token_urlsafe(32)

# Global instance
llm_service = LLMService()
