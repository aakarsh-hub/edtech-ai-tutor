"""Pydantic schemas for request/response validation."""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from enum import Enum


class LearningStyle(str, Enum):
    visual = "visual"
    auditory = "auditory"
    kinesthetic = "kinesthetic"
    reading_writing = "reading_writing"


class Subject(str, Enum):
    math = "math"
    science = "science"
    english = "english"
    history = "history"
    programming = "programming"
    data_science = "data_science"


# ── Student Schemas ──────────────────────────────────────────────────────────

class StudentCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    grade_level: int = Field(default=1, ge=1, le=12)
    learning_style: LearningStyle = LearningStyle.visual

    model_config = {"json_schema_extra": {
        "example": {
            "name": "Alice Johnson",
            "email": "alice@example.com",
            "grade_level": 9,
            "learning_style": "visual"
        }
    }}


class StudentResponse(BaseModel):
    id: str
    name: str
    email: str
    grade_level: int
    learning_style: str
    created_at: str


# ── Lesson Schemas ────────────────────────────────────────────────────────────

class LessonRequest(BaseModel):
    student_id: str
    topic: str
    subject: Subject
    current_difficulty: int = Field(default=5, ge=1, le=10)

    model_config = {"json_schema_extra": {
        "example": {
            "student_id": "stu_abc123",
            "topic": "Quadratic Equations",
            "subject": "math",
            "current_difficulty": 5
        }
    }}


class LessonResponse(BaseModel):
    lesson_id: str
    student_id: str
    topic: str
    difficulty: int
    content: str
    key_concepts: List[str]
    examples: List[Dict[str, Any]]
    practice_problems: List[str]
    estimated_duration_minutes: int


# ── Quiz Schemas ──────────────────────────────────────────────────────────────

class QuizRequest(BaseModel):
    student_id: str
    topic: str
    subject: Subject
    num_questions: int = Field(default=5, ge=2, le=20)
    difficulty: int = Field(default=5, ge=1, le=10)


class QuizQuestion(BaseModel):
    question_id: str
    question: str
    options: List[str]
    question_type: str  # "mcq", "true_false", "short_answer"


class QuizResponse(BaseModel):
    quiz_id: str
    student_id: str
    topic: str
    questions: List[QuizQuestion]
    time_limit_minutes: int


class QuizSubmission(BaseModel):
    quiz_id: str
    student_id: str
    answers: Dict[str, str]  # question_id -> answer


class QuizResult(BaseModel):
    quiz_id: str
    score: float
    percentage: float
    feedback: str
    correct_answers: Dict[str, str]
    explanations: Dict[str, str]
    next_recommended_topic: Optional[str]
    difficulty_adjustment: int  # -2 to +2


# ── Learning Path Schemas ─────────────────────────────────────────────────────

class LearningPathResponse(BaseModel):
    student_id: str
    current_topic: Optional[str]
    mastery_scores: Dict[str, float]
    completed_topics: List[str]
    recommended_next: List[str]
    overall_progress_percent: float
    strengths: List[str]
    improvement_areas: List[str]


# ── Progress Schemas ──────────────────────────────────────────────────────────

class ProgressResponse(BaseModel):
    student_id: str
    total_lessons: int
    total_quizzes: int
    average_score: float
    learning_velocity: float  # topics mastered per week
    streak_days: int
    time_spent_hours: float
    topic_mastery: Dict[str, float]
    weekly_activity: List[Dict[str, Any]]
