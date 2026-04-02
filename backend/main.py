# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.database import Base, engine
from models import user  # registers model with SQLAlchemy Base
from routers import auth, cv

# Create DB tables on startup if they don't exist
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CV RAG API",
    description="AI-powered CV to Job Description matcher",
    version="1.0.0"
)

# CORS — allows React (localhost:5173) to call FastAPI (localhost:8000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router)
app.include_router(cv.router)


@app.get("/health")
def health():
    """Quick check that the server is running."""
    return {"status": "ok"}

# uvicorn main:app --reload --port 8000