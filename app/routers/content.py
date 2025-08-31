from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.content import Content
from app.models.thread import Thread
from app.models.user import User
from app.services.auth_service import get_current_user_dependency

router = APIRouter()

@router.get("/threads/{thread_id}")
async def get_thread_content(thread_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    contents = db.query(Content).filter(Content.thread_id == thread_id).all()
    return contents

@router.get("/{content_id}")
async def get_content(content_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    content = db.query(Content).join(Thread).filter(
        Content.id == content_id,
        Thread.user_id == current_user.id
    ).first()
    
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    return content

@router.put("/{content_id}/seen")
async def mark_content_seen(content_id: int, seen: bool = True, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    content = db.query(Content).join(Thread).filter(
        Content.id == content_id,
        Thread.user_id == current_user.id
    ).first()
    
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    content.is_seen = seen
    db.commit()
    db.refresh(content)
    return content
