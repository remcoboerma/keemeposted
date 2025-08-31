from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.routers import auth, threads, content
from app.models.database import get_db, engine, Base
from app.services.auth_service import get_current_user
from app.models.user import User
from app.models.thread import Thread
from app.tasks.content_fetcher import content_fetcher
import asyncio
import os

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="News Aggregator", version="1.0.0")

# Static files and templates
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["authentication"])
app.include_router(threads.router, prefix="/threads", tags=["threads"])
app.include_router(content.router, prefix="/content", tags=["content"])

@app.on_event("startup")
async def startup_event():
    """Start background tasks"""
    asyncio.create_task(content_fetcher.start())

@app.on_event("shutdown")
async def shutdown_event():
    """Stop background tasks"""
    content_fetcher.stop()

@app.get("/")
async def root(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/dashboard")
async def dashboard(request: Request, db: Session = Depends(get_db)):
    try:
        current_user = get_current_user(request, db)
        threads = db.query(Thread).filter(Thread.user_id == current_user.id).all()
        return templates.TemplateResponse("dashboard.html", {
            "request": request, 
            "user": current_user,
            "threads": threads
        })
    except HTTPException:
        return templates.TemplateResponse("login.html", {"request": request})

@app.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/register")
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
