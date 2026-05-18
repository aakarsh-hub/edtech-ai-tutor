"""Progress router - student analytics and learning insights."""

from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import ProgressResponse
from app.models.database import get_db
import aiosqlite
import json

router = APIRouter()


@router.get("/{student_id}", response_model=ProgressResponse)
async def get_student_progress(student_id: str, db: aiosqlite.Connection = Depends(get_db)):
    """Get comprehensive progress analytics for a student."""
    async with db.execute("SELECT * FROM students WHERE id = ?", (student_id,)) as cursor:
        student = await cursor.fetchone()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    async with db.execute(
        "SELECT COUNT(*) as cnt FROM lessons WHERE student_id = ?", (student_id,)
    ) as cursor:
        lessons_row = await cursor.fetchone()

    async with db.execute(
        "SELECT COUNT(*) as cnt, AVG(score) as avg FROM quiz_attempts WHERE student_id = ?",
        (student_id,)
    ) as cursor:
        quiz_row = await cursor.fetchone()

    async with db.execute(
        "SELECT mastery_scores FROM learning_paths WHERE student_id = ?", (student_id,)
    ) as cursor:
        lp = await cursor.fetchone()

    mastery_scores = json.loads(lp["mastery_scores"]) if lp else {}
    total_lessons = lessons_row["cnt"] if lessons_row else 0
    total_quizzes = quiz_row["cnt"] if quiz_row else 0
    avg_score = round((quiz_row["avg"] or 0) * 100, 1)

    # Simulated weekly activity (replace with real query in production)
    weekly_activity = [
        {"week": f"Week {i+1}", "lessons": max(0, total_lessons - i * 2), "quizzes": max(0, total_quizzes - i)}
        for i in range(4)
    ]

    learning_velocity = round(len(mastery_scores) / max(total_lessons, 1) * 2, 2)

    return ProgressResponse(
        student_id=student_id,
        total_lessons=total_lessons,
        total_quizzes=total_quizzes,
        average_score=avg_score,
        learning_velocity=learning_velocity,
        streak_days=0,  # Implement with Redis session tracking
        time_spent_hours=round(total_lessons * 0.33, 1),
        topic_mastery=mastery_scores,
        weekly_activity=weekly_activity,
    )


@router.get("/{student_id}/insights")
async def get_ai_insights(student_id: str, db: aiosqlite.Connection = Depends(get_db)):
    """Get AI-generated learning insights and recommendations."""
    async with db.execute(
        """SELECT qa.score, t.name as topic FROM quiz_attempts qa
           JOIN topics t ON qa.topic_id = t.id
           WHERE qa.student_id = ? ORDER BY qa.attempted_at DESC LIMIT 10""",
        (student_id,)
    ) as cursor:
        recent_attempts = [dict(r) for r in await cursor.fetchall()]

    strengths = [a["topic"] for a in recent_attempts if a["score"] >= 0.8]
    needs_work = [a["topic"] for a in recent_attempts if a["score"] < 0.6]

    return {
        "student_id": student_id,
        "insights": {
            "top_strengths": list(set(strengths))[:3],
            "needs_improvement": list(set(needs_work))[:3],
            "recommendation": "Keep up the great work! Focus on consistent daily practice.",
            "predicted_level_up_days": max(7, 30 - len(recent_attempts) * 2),
        }
    }
