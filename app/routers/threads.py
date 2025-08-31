from fastapi import APIRouter, Depends, HTTPException, Form, Request
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.thread import Thread, Source
from app.models.user import User
from app.services.auth_service import get_current_user_dependency
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/list")
async def get_threads_list(request: Request, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    threads = db.query(Thread).filter(Thread.user_id == current_user.id).all()
    return templates.TemplateResponse("thread_list.html", {"request": request, "threads": threads})

@router.get("/form")
async def get_thread_form(request: Request):
    return templates.TemplateResponse("thread_form.html", {"request": request})

@router.get("/form/{thread_id}")
async def get_thread_edit_form(request: Request, thread_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    return templates.TemplateResponse("thread_form.html", {"request": request, "thread": thread})

@router.get("/")
async def get_threads(db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    threads = db.query(Thread).filter(Thread.user_id == current_user.id).all()
    return threads

@router.post("/")
async def create_thread(request: Request, name: str = Form(...), instruction: str = Form(None), db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    thread = Thread(name=name, instruction=instruction, user_id=current_user.id)
    db.add(thread)
    db.commit()
    db.refresh(thread)
    
    # Return updated thread list
    threads = db.query(Thread).filter(Thread.user_id == current_user.id).all()
    return templates.TemplateResponse("thread_list.html", {"request": request, "threads": threads})

@router.get("/{thread_id}")
async def get_thread(thread_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    return thread

@router.put("/{thread_id}")
async def update_thread(request: Request, thread_id: int, name: str = Form(None), instruction: str = Form(None), 
                       openai_url: str = Form(None), openai_key: str = Form(None), openai_model: str = Form(None),
                       db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    if name is not None:
        thread.name = name
    if instruction is not None:
        thread.instruction = instruction
    if openai_url is not None:
        thread.openai_url = openai_url
    if openai_key is not None:
        thread.openai_key = openai_key
    if openai_model is not None:
        thread.openai_model = openai_model
        
    db.commit()
    db.refresh(thread)
    
    # Return updated thread list
    threads = db.query(Thread).filter(Thread.user_id == current_user.id).all()
    return templates.TemplateResponse("thread_list.html", {"request": request, "threads": threads})

@router.delete("/{thread_id}")
async def delete_thread(thread_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    db.delete(thread)
    db.commit()
    return {"message": "Thread deleted successfully"}

# Source management
@router.get("/{thread_id}/sources")
async def get_sources(request: Request, thread_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    sources = db.query(Source).filter(Source.thread_id == thread_id).all()
    return sources

@router.post("/{thread_id}/sources")
async def create_source(thread_id: int, name: str = Form(...), source_type: str = Form(...), url: str = Form(None), query: str = Form(None),
                       interval_minutes: int = Form(60), db: Session = Depends(get_db), 
                       current_user: User = Depends(get_current_user_dependency)):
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
async def update_source(thread_id: int, source_id: int, name: str = Form(None), url: str = Form(None), query: str = Form(None),
                       interval_minutes: int = Form(None), db: Session = Depends(get_db),
                       current_user: User = Depends(get_current_user_dependency)):
    source = db.query(Source).join(Thread).filter(
        Source.id == source_id, 
        Source.thread_id == thread_id, 
        Thread.user_id == current_user.id
    ).first()
    
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    if name is not None:
        source.name = name
    if url is not None:
        source.url = url
    if query is not None:
        source.query = query
    if interval_minutes is not None:
        source.interval_minutes = interval_minutes
        
    db.commit()
    db.refresh(source)
    return source

@router.delete("/{thread_id}/sources/{source_id}")
async def delete_source(thread_id: int, source_id: int, db: Session = Depends(get_db),
                       current_user: User = Depends(get_current_user_dependency)):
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
