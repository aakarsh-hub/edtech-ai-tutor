"""
EdTech AI Tutor - Adaptive Learning Engine
An intelligent tutoring system that personalizes learning paths using AI.
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn
import logging

from app.routers import tutor, lessons, progress, quiz
from app.models.database import init_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database and resources on startup."""
    logger.info("🚀 Starting EdTech AI Tutor...")
    await init_db()
    logger.info("✅ Database initialized")
    yield
    logger.info("🛑 Shutting down EdTech AI Tutor...")


app = FastAPI(
    title="EdTech AI Tutor",
    description="""
    ## Adaptive AI Tutoring Engine

    An intelligent tutoring system that personalizes learning paths based on student
    performance, learning style, and knowledge gaps. Powered by OpenAI GPT-4.

    ### Features
    - 🧠 **Adaptive Learning Paths** - Dynamically adjusts difficulty based on performance
    - 📚 **AI-Generated Lessons** - Custom content generated per student's level
    - 📊 **Progress Analytics** - Detailed insights into learning velocity and retention
    - ❓ **Smart Quizzes** - Formative assessments with instant AI feedback
    - 🎯 **Knowledge Gap Detection** - Identifies weak areas and targets them
    """,
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tutor.router, prefix="/api/v1/tutor", tags=["Tutor"])
app.include_router(lessons.router, prefix="/api/v1/lessons", tags=["Lessons"])
app.include_router(progress.router, prefix="/api/v1/progress", tags=["Progress"])
app.include_router(quiz.router, prefix="/api/v1/quiz", tags=["Quiz"])


@app.get("/", tags=["Health"])
async def root():
    return {
        "service": "EdTech AI Tutor",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "service": "edtech-ai-tutor"}


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
