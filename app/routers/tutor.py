"""Tutor router - student registration and learning path management."""

import uuid
import json
from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import StudentCreate, StudentResponse, LearningPathResponse
from app.models.database import get_db
from app.services.ai_engine import generate_learning_path
import aiosqlite

router = APIRouter()


@router.post("/students", response_model=StudentResponse, status_code=201)
async def register_student(student: StudentCreate, db: aiosqlite.Connection = Depends(get_db)):
    """Register a new student and initialize their learning profile."""
    student_id = f"stu_{uuid.uuid4().hex[:12]}"
    try:
        await db.execute(
            """INSERT INTO students (id, name, email, grade_level, learning_style)
               VALUES (?, ?, ?, ?, ?)""",
            (student_id, student.name, student.email, student.grade_level, student.learning_style),
        )
        await db.execute(
            """INSERT INTO learning_paths (id, student_id)
               VALUES (?, ?)""",
            (f"lp_{uuid.uuid4().hex[:12]}", student_id),
        )
        await db.commit()
    except aiosqlite.IntegrityError:
        raise HTTPException(status_code=409, detail="Email already registered")

    async with db.execute("SELECT * FROM students WHERE id = ?", (student_id,)) as cursor:
        row = await cursor.fetchone()

    return StudentResponse(
        id=row["id"],
        name=row["name"],
        email=row["email"],
        grade_level=row["grade_level"],
        learning_style=row["learning_style"],
        created_at=str(row["created_at"]),
    )


@router.get("/students/{student_id}", response_model=StudentResponse)
async def get_student(student_id: str, db: aiosqlite.Connection = Depends(get_db)):
    """Retrieve student profile."""
    async with db.execute("SELECT * FROM students WHERE id = ?", (student_id,)) as cursor:
        row = await cursor.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Student not found")
    return StudentResponse(
        id=row["id"], name=row["name"], email=row["email"],
        grade_level=row["grade_level"], learning_style=row["learning_style"],
        created_at=str(row["created_at"]),
    )


@router.get("/students/{student_id}/learning-path", response_model=LearningPathResponse)
async def get_learning_path(student_id: str, subject: str = "math", db: aiosqlite.Connection = Depends(get_db)):
    """Get AI-generated personalized learning path for a student."""
    async with db.execute("SELECT * FROM students WHERE id = ?", (student_id,)) as cursor:
        student = await cursor.fetchone()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    async with db.execute("SELECT * FROM learning_paths WHERE student_id = ?", (student_id,)) as cursor:
        lp = await cursor.fetchone()

    mastery_scores = json.loads(lp["mastery_scores"]) if lp else {}
    completed_topics = json.loads(lp["completed_topics"]) if lp else []

    path_data = await generate_learning_path(
        student_id=student_id,
        subject=subject,
        current_level=student["grade_level"],
        mastery_scores=mastery_scores,
        completed_topics=completed_topics,
    )

    overall_progress = (len(completed_topics) / max(len(completed_topics) + len(path_data["recommended_next"]), 1)) * 100

    return LearningPathResponse(
        student_id=student_id,
        current_topic=lp["current_topic_id"] if lp else None,
        mastery_scores=mastery_scores,
        completed_topics=completed_topics,
        recommended_next=path_data["recommended_next"],
        overall_progress_percent=round(overall_progress, 1),
        strengths=path_data.get("strengths", []),
        improvement_areas=path_data.get("improvement_areas", []),
    )


@router.get("/students", response_model=list[StudentResponse])
async def list_students(limit: int = 20, db: aiosqlite.Connection = Depends(get_db)):
    """List all registered students."""
    async with db.execute("SELECT * FROM students ORDER BY created_at DESC LIMIT ?", (limit,)) as cursor:
        rows = await cursor.fetchall()
    return [StudentResponse(
        id=r["id"], name=r["name"], email=r["email"],
        grade_level=r["grade_level"], learning_style=r["learning_style"],
        created_at=str(r["created_at"]),
    ) for r in rows]
