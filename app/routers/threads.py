from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.thread import Thread, Source
from app.models.user import User
from app.services.auth_service import get_current_user

router = APIRouter()

@router.get("/")
async def get_threads(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    threads = db.query(Thread).filter(Thread.user_id == current_user.id).all()
    return threads

@router.post("/")
async def create_thread(name: str = Form(...), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    thread = Thread(name=name, user_id=current_user.id)
    db.add(thread)
    db.commit()
    db.refresh(thread)
    return thread

@router.get("/{thread_id}")
async def get_thread(thread_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    return thread

@router.put("/{thread_id}")
async def update_thread(thread_id: int, name: str = None, instruction: str = None, 
                       openai_url: str = None, openai_key: str = None, openai_model: str = None,
                       db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    if name:
        thread.name = name
    if instruction:
        thread.instruction = instruction
    if openai_url:
        thread.openai_url = openai_url
    if openai_key:
        thread.openai_key = openai_key
    if openai_model:
        thread.openai_model = openai_model
        
    db.commit()
    db.refresh(thread)
    return thread

@router.delete("/{thread_id}")
async def delete_thread(thread_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    db.delete(thread)
    db.commit()
    return {"message": "Thread deleted successfully"}

# Source management
@router.get("/{thread_id}/sources")
async def get_sources(thread_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    sources = db.query(Source).filter(Source.thread_id == thread_id).all()
    return sources

@router.post("/{thread_id}/sources")
async def create_source(thread_id: int, name: str, source_type: str, url: str = None, query: str = None,
                       interval_minutes: int = 60, db: Session = Depends(get_db), 
                       current_user: User = Depends(get_current_user)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    source = Source(
        thread_id=thread_id,
        name=name,
        type=source_type,
        url=url,
        query=query,
        interval_minutes=interval_minutes
    )
    db.add(source)
    db.commit()
    db.refresh(source)
    return source

@router.put("/{thread_id}/sources/{source_id}")
async def update_source(thread_id: int, source_id: int, name: str = None, url: str = None, query: str = None,
                       interval_minutes: int = None, db: Session = Depends(get_db),
                       current_user: User = Depends(get_current_user)):
    source = db.query(Source).join(Thread).filter(
        Source.id == source_id, 
        Source.thread_id == thread_id, 
        Thread.user_id == current_user.id
    ).first()
    
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    if name:
        source.name = name
    if url:
        source.url = url
    if query:
        source.query = query
    if interval_minutes:
        source.interval_minutes = interval_minutes
        
    db.commit()
    db.refresh(source)
    return source

@router.delete("/{thread_id}/sources/{source_id}")
async def delete_source(thread_id: int, source_id: int, db: Session = Depends(get_db),
                       current_user: User = Depends(get_current_user)):
    source = db.query(Source).join(Thread).filter(
        Source.id == source_id, 
        Source.thread_id == thread_id, 
        Thread.user_id == current_user.id
    ).first()
    
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    db.delete(source)
    db.commit()
    return {"message": "Source deleted successfully"}
