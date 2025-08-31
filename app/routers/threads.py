from fastapi import APIRouter, Depends, HTTPException, Form, Request
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.thread import Thread, Source
from app.models.user import User
from app.services.auth_service import get_current_user_dependency
from fastapi.templating import Jinja2Templates
from typing import Optional

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/new")
async def new_thread_form(request: Request, current_user: User = Depends(get_current_user_dependency)):
    return templates.TemplateResponse("thread_form.html", {"request": request, "user": current_user})

@router.get("/{thread_id}/edit")
async def edit_thread_form(request: Request, thread_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    return templates.TemplateResponse("thread_form.html", {"request": request, "thread": thread, "user": current_user})

@router.post("/{thread_id}")
async def update_thread_form(
    thread_id: int, 
    name: str = Form(...), 
    instruction: str = Form(""),
    openai_url: Optional[str] = Form(None),
    openai_key: Optional[str] = Form(None),
    openai_model: Optional[str] = Form(None),
    keep_output_days: int = Form(14),
    include_previous_output: bool = Form(False),
    notify_on_output: bool = Form(False),
    notify_on_error: bool = Form(False),
    notification_webhook_url: Optional[str] = Form(None),
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user_dependency)
):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    thread.name = name
    thread.instruction = instruction
    thread.openai_url = openai_url if openai_url and openai_url.strip() else None
    thread.openai_key = openai_key if openai_key and openai_key.strip() else None
    thread.openai_model = openai_model if openai_model and openai_model.strip() else None
    thread.keep_output_days = keep_output_days
    thread.include_previous_output = include_previous_output
    thread.notify_on_output = notify_on_output
    thread.notify_on_error = notify_on_error
    thread.notification_webhook_url = notification_webhook_url if notification_webhook_url and notification_webhook_url.strip() else None
    
    db.commit()
    
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/dashboard", status_code=302)

@router.post("/{thread_id}/delete")
async def delete_thread_form(thread_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    db.delete(thread)
    db.commit()
    
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/dashboard", status_code=302)

@router.get("/")
async def get_threads(db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    threads = db.query(Thread).filter(Thread.user_id == current_user.id).all()
    return threads

@router.post("/")
async def create_thread(
    name: str = Form(...), 
    instruction: str = Form(""), 
    openai_url: Optional[str] = Form(None),
    openai_key: Optional[str] = Form(None),
    openai_model: Optional[str] = Form(None),
    keep_output_days: int = Form(14),
    include_previous_output: bool = Form(False),
    notify_on_output: bool = Form(False),
    notify_on_error: bool = Form(False),
    notification_webhook_url: Optional[str] = Form(None),
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user_dependency)
):
    thread = Thread(
        name=name, 
        instruction=instruction, 
        user_id=current_user.id,
        openai_url=openai_url if openai_url and openai_url.strip() else None,
        openai_key=openai_key if openai_key and openai_key.strip() else None,
        openai_model=openai_model if openai_model and openai_model.strip() else None,
        keep_output_days=keep_output_days,
        include_previous_output=include_previous_output,
        notify_on_output=notify_on_output,
        notify_on_error=notify_on_error,
        notification_webhook_url=notification_webhook_url if notification_webhook_url and notification_webhook_url.strip() else None
    )
    db.add(thread)
    db.commit()
    db.refresh(thread)
    
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/dashboard", status_code=302)

@router.get("/{thread_id}")
async def get_thread(thread_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    return thread

@router.put("/{thread_id}")
async def update_thread(thread_id: int, name: str = Form(None), instruction: str = Form(None), 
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
    
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=f"/threads/{thread_id}", status_code=302)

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
async def get_sources(thread_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    sources = db.query(Source).filter(Source.thread_id == thread_id).all()
    return sources

@router.post("/{thread_id}/sources")
async def create_source(
    thread_id: int, 
    name: str = Form(...), 
    source_type: str = Form(...), 
    url: Optional[str] = Form(None), 
    query: Optional[str] = Form(None),
    interval_minutes: int = Form(60), 
    is_active: bool = Form(True),
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user_dependency)
):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    source = Source(
        thread_id=thread_id,
        name=name,
        type=source_type,
        url=url if url else None,
        query=query if query else None,
        interval_minutes=interval_minutes,
        is_active=is_active
    )
    db.add(source)
    db.commit()
    db.refresh(source)
    
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=f"/threads/{thread_id}/edit", status_code=302)

@router.post("/{thread_id}/sources/{source_id}")
async def update_source_form(
    thread_id: int, 
    source_id: int, 
    name: str = Form(...), 
    source_type: str = Form(...), 
    url: Optional[str] = Form(None), 
    query: Optional[str] = Form(None),
    interval_minutes: int = Form(60), 
    is_active: bool = Form(True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_dependency)
):
    source = db.query(Source).join(Thread).filter(
        Source.id == source_id, 
        Source.thread_id == thread_id, 
        Thread.user_id == current_user.id
    ).first()
    
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    source.name = name
    source.type = source_type
    source.url = url if url else None
    source.query = query if query else None
    source.interval_minutes = interval_minutes
    source.is_active = is_active
        
    db.commit()
    db.refresh(source)
    
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=f"/threads/{thread_id}/edit", status_code=302)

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
    
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=f"/threads/{thread_id}", status_code=302)

@router.get("/{thread_id}/sources/new")
async def new_source_form(request: Request, thread_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    return templates.TemplateResponse("source_form.html", {"request": request, "thread": thread})

@router.get("/{thread_id}/sources/{source_id}/edit")
async def edit_source_form(request: Request, thread_id: int, source_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    thread = db.query(Thread).filter(Thread.id == thread_id, Thread.user_id == current_user.id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    source = db.query(Source).filter(Source.id == source_id, Source.thread_id == thread_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    return templates.TemplateResponse("source_form.html", {"request": request, "thread": thread, "source": source})

@router.post("/{thread_id}/sources/{source_id}/delete")
async def delete_source_form(thread_id: int, source_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_dependency)):
    source = db.query(Source).join(Thread).filter(
        Source.id == source_id, 
        Source.thread_id == thread_id, 
        Thread.user_id == current_user.id
    ).first()
    
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    db.delete(source)
    db.commit()
    
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=f"/threads/{thread_id}/edit", status_code=302)
