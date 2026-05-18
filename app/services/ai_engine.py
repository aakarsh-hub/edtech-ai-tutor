"""
AI Engine - Core tutoring intelligence using OpenAI GPT-4.
Handles lesson generation, quiz creation, and adaptive recommendations.
"""

import os
import json
import uuid
from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI
import logging

logger = logging.getLogger(__name__)

client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")


async def generate_adaptive_lesson(
    topic: str,
    subject: str,
    difficulty: int,
    learning_style: str,
    student_name: str,
    previous_performance: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Generate a personalized lesson adapted to the student's level and learning style.
    Difficulty auto-adjusts based on previous performance.
    """
    adjusted_difficulty = difficulty
    if previous_performance is not None:
        if previous_performance >= 0.85:
            adjusted_difficulty = min(10, difficulty + 1)
        elif previous_performance < 0.60:
            adjusted_difficulty = max(1, difficulty - 1)

    style_instruction = {
        "visual": "Use diagrams described in text, visual metaphors, and spatial reasoning examples.",
        "auditory": "Use conversational tone, rhythm patterns, and verbal explanations.",
        "kinesthetic": "Use hands-on examples, step-by-step processes, and real-world activities.",
        "reading_writing": "Use detailed text explanations, definitions, and note-taking structures.",
    }.get(learning_style, "Use clear, engaging explanations.")

    prompt = f"""You are an expert adaptive tutor. Generate a personalized lesson for {student_name}.

Topic: {topic}
Subject: {subject}
Difficulty Level: {adjusted_difficulty}/10
Learning Style: {learning_style}
Style Instruction: {style_instruction}

Return a JSON object with:
{{
  "content": "Full lesson explanation (3-4 paragraphs, markdown formatted)",
  "key_concepts": ["concept1", "concept2", ...],
  "examples": [
    {{"title": "Example 1", "problem": "...", "solution": "...", "explanation": "..."}}
  ],
  "practice_problems": ["problem1", "problem2", "problem3"],
  "estimated_duration_minutes": <integer>,
  "memory_hooks": ["mnemonic or tip to remember key concepts"]
}}

Make the content age-appropriate for grade {adjusted_difficulty} equivalent. Be engaging and encouraging."""

    response = await client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.7,
    )

    lesson_data = json.loads(response.choices[0].message.content)
    lesson_data["difficulty"] = adjusted_difficulty
    lesson_data["lesson_id"] = f"les_{uuid.uuid4().hex[:12]}"
    return lesson_data


async def generate_quiz(
    topic: str,
    subject: str,
    num_questions: int,
    difficulty: int,
    student_mastery: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Generate an adaptive quiz with mixed question types.
    Targets knowledge gaps based on mastery score.
    """
    prompt = f"""Generate a {num_questions}-question quiz on "{topic}" ({subject}).
Difficulty: {difficulty}/10. Student mastery: {student_mastery or 'unknown'}.

Return JSON:
{{
  "questions": [
    {{
      "question_id": "q1",
      "question": "...",
      "question_type": "mcq",
      "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
      "correct_answer": "A) ...",
      "explanation": "Why this is correct..."
    }}
  ],
  "time_limit_minutes": <integer>,
  "passing_score": 0.7
}}

Mix question types: 60% MCQ, 20% true/false, 20% short_answer.
Make questions test understanding, not just recall. Include at least one application question."""

    response = await client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.5,
    )

    quiz_data = json.loads(response.choices[0].message.content)
    quiz_data["quiz_id"] = f"qz_{uuid.uuid4().hex[:12]}"
    return quiz_data


async def evaluate_quiz_answers(
    topic: str,
    questions: List[Dict],
    student_answers: Dict[str, str],
) -> Dict[str, Any]:
    """Evaluate quiz answers and provide detailed AI feedback."""
    qa_pairs = []
    for q in questions:
        qa_pairs.append({
            "question_id": q["question_id"],
            "question": q["question"],
            "correct_answer": q.get("correct_answer", ""),
            "student_answer": student_answers.get(q["question_id"], ""),
        })

    prompt = f"""Evaluate these quiz answers for topic: {topic}

Q&A pairs: {json.dumps(qa_pairs, indent=2)}

Return JSON:
{{
  "score": <0.0-1.0 float>,
  "percentage": <0-100 int>,
  "feedback": "Encouraging 2-3 sentence overall feedback",
  "correct_answers": {{"q1": "correct answer", ...}},
  "explanations": {{"q1": "why explanation", ...}},
  "knowledge_gaps": ["gap1", "gap2"],
  "next_recommended_topic": "suggested next topic",
  "difficulty_adjustment": <-2 to 2 integer>
}}"""

    response = await client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.3,
    )
    return json.loads(response.choices[0].message.content)


async def generate_learning_path(
    student_id: str,
    subject: str,
    current_level: int,
    mastery_scores: Dict[str, float],
    completed_topics: List[str],
) -> Dict[str, Any]:
    """Generate a personalized learning path based on student history."""
    prompt = f"""Design a personalized learning path.

Subject: {subject}
Current Level: {current_level}/10
Mastered Topics: {completed_topics}
Mastery Scores: {json.dumps(mastery_scores)}

Return JSON:
{{
  "recommended_next": ["topic1", "topic2", "topic3"],
  "rationale": "Why these topics were chosen",
  "strengths": ["strength1", "strength2"],
  "improvement_areas": ["area1", "area2"],
  "estimated_weeks_to_next_level": <integer>,
  "daily_study_plan": {{
    "monday": "topic/activity",
    "tuesday": "topic/activity",
    "wednesday": "topic/activity",
    "thursday": "topic/activity",
    "friday": "topic/activity"
  }}
}}"""

    response = await client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.6,
    )
    return json.loads(response.choices[0].message.content)
