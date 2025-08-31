import feedparser
import requests
from sqlalchemy.orm import Session
from app.models.content import Content
from app.models.thread import Source
import hashlib
from datetime import datetime
import time

def generate_content_hash(source_id, title, url, published_at):
    """Generate a unique hash for content to prevent duplicates"""
    identifier = f"{source_id}_{title}_{url}_{published_at}"
    return hashlib.sha256(identifier.encode()).hexdigest()

def fetch_rss_content(source: Source, db: Session):
    """Fetch content from RSS feed"""
    try:
        feed = feedparser.parse(source.url)
        new_contents = []
        
        for entry in feed.entries:
            # Generate unique identifier
            published_at = datetime(*entry.published_parsed[:6]) if hasattr(entry, 'published_parsed') else datetime.now()
            content_hash = generate_content_hash(source.id, entry.title, entry.link, published_at)
            
            # Check if content already exists
            existing_content = db.query(Content).filter(Content.hash_identifier == content_hash).first()
            if existing_content:
                continue
                
            # Create new content
            content = Content(
                source_id=source.id,
                thread_id=source.thread_id,
                title=entry.title,
                url=entry.link,
                content=entry.summary if hasattr(entry, 'summary') else '',
                published_at=published_at,
                hash_identifier=content_hash
            )
            new_contents.append(content)
            
        # Bulk save new contents
        db.add_all(new_contents)
        db.commit()
        
        # Update last checked time
        source.last_checked = datetime.now()
        db.commit()
        
        return len(new_contents)
        
    except Exception as e:
        print(f"Error fetching RSS content: {e}")
        return 0

def fetch_search_content(source: Source, db: Session):
    """Fetch content from search query - placeholder implementation"""
    # This would implement search functionality based on the source.query
    # For now, we'll just return 0 new items
    source.last_checked = datetime.now()
    db.commit()
    return 0

def process_source_content(source: Source, db: Session):
    """Process content for a source based on its type"""
    if source.type == "rss":
        return fetch_rss_content(source, db)
    elif source.type == "search":
        return fetch_search_content(source, db)
    # Webhook content would be handled separately when data is pushed
    return 0
