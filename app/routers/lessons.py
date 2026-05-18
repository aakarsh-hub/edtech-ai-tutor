"""Lessons router - AI-powered lesson generation."""

import uuid
import json
from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import LessonRequest, LessonResponse
from app.models.database import get_db
from app.services.ai_engine import generate_adaptive_lesson
import aiosqlite

router = APIRouter()


@router.post("/generate", response_model=LessonResponse)
async def generate_lesson(request: LessonRequest, db: aiosqlite.Connection = Depends(get_db)):
    """
    Generate a personalized AI lesson adapted to the student's level and learning style.
    Automatically adjusts difficulty based on recent quiz performance.
    """
    async with db.execute("SELECT * FROM students WHERE id = ?", (request.student_id,)) as cursor:
        student = await cursor.fetchone()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    # Get recent performance to adapt difficulty
    async with db.execute(
        """SELECT AVG(score) as avg_score FROM quiz_attempts
           WHERE student_id = ? ORDER BY attempted_at DESC LIMIT 3""",
        (request.student_id,)
    ) as cursor:
        perf = await cursor.fetchone()
    previous_performance = perf["avg_score"] if perf and perf["avg_score"] else None

    lesson_data = await generate_adaptive_lesson(
        topic=request.topic,
        subject=request.subject,
        difficulty=request.current_difficulty,
        learning_style=student["learning_style"],
        student_name=student["name"],
        previous_performance=previous_performance,
    )

    lesson_id = lesson_data["lesson_id"]
    topic_id = f"top_{uuid.uuid4().hex[:8]}"

    # Ensure topic exists
    await db.execute(
        """INSERT OR IGNORE INTO topics (id, name, subject, difficulty) VALUES (?, ?, ?, ?)""",
        (topic_id, request.topic, request.subject, lesson_data["difficulty"]),
    )
    await db.execute(
        """INSERT INTO lessons (id, student_id, topic_id, content, difficulty)
           VALUES (?, ?, ?, ?, ?)""",
        (lesson_id, request.student_id, topic_id,
         json.dumps(lesson_data), lesson_data["difficulty"]),
    )
    await db.commit()

    return LessonResponse(
        lesson_id=lesson_id,
        student_id=request.student_id,
        topic=request.topic,
        difficulty=lesson_data["difficulty"],
        content=lesson_data["content"],
        key_concepts=lesson_data.get("key_concepts", []),
        examples=lesson_data.get("examples", []),
        practice_problems=lesson_data.get("practice_problems", []),
        estimated_duration_minutes=lesson_data.get("estimated_duration_minutes", 20),
    )


@router.get("/{student_id}/history")
async def get_lesson_history(student_id: str, limit: int = 10, db: aiosqlite.Connection = Depends(get_db)):
    """Get a student's lesson history."""
    async with db.execute(
        """SELECT l.id, t.name as topic, t.subject, l.difficulty, l.generated_at
           FROM lessons l JOIN topics t ON l.topic_id = t.id
           WHERE l.student_id = ? ORDER BY l.generated_at DESC LIMIT ?""",
        (student_id, limit)
    ) as cursor:
        rows = await cursor.fetchall()
    return [dict(r) for r in rows]
