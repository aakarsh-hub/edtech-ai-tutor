"""Quiz router - adaptive quiz generation and evaluation."""

import uuid
import json
from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import QuizRequest, QuizResponse, QuizQuestion, QuizSubmission, QuizResult
from app.models.database import get_db
from app.services.ai_engine import generate_quiz, evaluate_quiz_answers
import aiosqlite

router = APIRouter()

# In-memory quiz cache (use Redis in production)
_quiz_cache: dict = {}


@router.post("/generate", response_model=QuizResponse)
async def create_quiz(request: QuizRequest, db: aiosqlite.Connection = Depends(get_db)):
    """Generate an adaptive quiz tailored to student's mastery level."""
    async with db.execute("SELECT * FROM students WHERE id = ?", (request.student_id,)) as cursor:
        student = await cursor.fetchone()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    async with db.execute(
        "SELECT mastery_scores FROM learning_paths WHERE student_id = ?", (request.student_id,)
    ) as cursor:
        lp = await cursor.fetchone()
    mastery_scores = json.loads(lp["mastery_scores"]) if lp else {}
    topic_mastery = mastery_scores.get(request.topic, None)

    quiz_data = await generate_quiz(
        topic=request.topic,
        subject=request.subject,
        num_questions=request.num_questions,
        difficulty=request.difficulty,
        student_mastery=topic_mastery,
    )

    _quiz_cache[quiz_data["quiz_id"]] = quiz_data

    questions = [
        QuizQuestion(
            question_id=q["question_id"],
            question=q["question"],
            options=q.get("options", []),
            question_type=q.get("question_type", "mcq"),
        )
        for q in quiz_data["questions"]
    ]

    return QuizResponse(
        quiz_id=quiz_data["quiz_id"],
        student_id=request.student_id,
        topic=request.topic,
        questions=questions,
        time_limit_minutes=quiz_data.get("time_limit_minutes", 15),
    )


@router.post("/submit", response_model=QuizResult)
async def submit_quiz(submission: QuizSubmission, db: aiosqlite.Connection = Depends(get_db)):
    """Submit quiz answers and get AI-powered evaluation and feedback."""
    quiz_data = _quiz_cache.get(submission.quiz_id)
    if not quiz_data:
        raise HTTPException(status_code=404, detail="Quiz not found or expired")

    result = await evaluate_quiz_answers(
        topic=quiz_data.get("topic", ""),
        questions=quiz_data["questions"],
        student_answers=submission.answers,
    )

    attempt_id = f"att_{uuid.uuid4().hex[:12]}"
    await db.execute(
        """INSERT INTO quiz_attempts (id, student_id, topic_id, questions, answers, score, feedback)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (attempt_id, submission.student_id, "top_unknown",
         json.dumps(quiz_data["questions"]),
         json.dumps(submission.answers),
         result["score"],
         result["feedback"]),
    )

    # Update mastery score
    async with db.execute(
        "SELECT mastery_scores FROM learning_paths WHERE student_id = ?",
        (submission.student_id,)
    ) as cursor:
        lp = await cursor.fetchone()
    if lp:
        mastery = json.loads(lp["mastery_scores"])
        topic = quiz_data.get("topic", "unknown")
        old_mastery = mastery.get(topic, result["score"])
        mastery[topic] = round((old_mastery * 0.4 + result["score"] * 0.6), 3)
        await db.execute(
            "UPDATE learning_paths SET mastery_scores = ? WHERE student_id = ?",
            (json.dumps(mastery), submission.student_id)
        )

    await db.commit()

    return QuizResult(
        quiz_id=submission.quiz_id,
        score=result["score"],
        percentage=result["percentage"],
        feedback=result["feedback"],
        correct_answers=result.get("correct_answers", {}),
        explanations=result.get("explanations", {}),
        next_recommended_topic=result.get("next_recommended_topic"),
        difficulty_adjustment=result.get("difficulty_adjustment", 0),
    )
