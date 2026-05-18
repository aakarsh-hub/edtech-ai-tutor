# 🧠 EdTech AI Tutor

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green.svg)](https://fastapi.tiangolo.com)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-orange.svg)](https://openai.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)]()

> **An adaptive AI tutoring engine that personalizes learning paths in real-time using GPT-4o.**

Educators waste hours creating one-size-fits-all content. EdTech AI Tutor eliminates that — it generates **personalized lessons, adaptive quizzes, and individualized learning paths** for every student based on their performance, learning style, and knowledge gaps.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🎯 **Adaptive Difficulty** | Auto-adjusts lesson complexity based on quiz scores |
| 📚 **AI Lesson Generation** | GPT-4o creates tailored content per student |
| ❓ **Smart Quiz Engine** | Mixed-type quizzes targeting knowledge gaps |
| 📊 **Progress Analytics** | Learning velocity, mastery scores, streak tracking |
| 🗺️ **Learning Path AI** | Personalized topic sequences based on performance |
| 🎨 **Learning Style Support** | Visual, auditory, kinesthetic, reading/writing modes |

---

## 🏗️ Architecture

```
edtech-ai-tutor/
├── app/
│   ├── main.py                 # FastAPI app + lifespan
│   ├── routers/
│   │   ├── tutor.py            # Student registration + learning paths
│   │   ├── lessons.py          # AI lesson generation
│   │   ├── quiz.py             # Quiz creation + evaluation
│   │   └── progress.py         # Analytics + insights
│   ├── models/
│   │   ├── database.py         # SQLite schema + async connection
│   │   └── schemas.py          # Pydantic request/response models
│   └── services/
│       └── ai_engine.py        # OpenAI GPT-4o integration
└── tests/
    └── test_tutor.py           # Async API tests
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- OpenAI API key

### Installation

```bash
git clone https://github.com/YOUR_USERNAME/edtech-ai-tutor.git
cd edtech-ai-tutor

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

python -m app.main
```

### API is live at `http://localhost:8000`
- 📖 **Swagger UI**: http://localhost:8000/docs
- 📋 **ReDoc**: http://localhost:8000/redoc

---

## 📡 API Reference

### Register a Student
```bash
curl -X POST http://localhost:8000/api/v1/tutor/students \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Alice Johnson",
    "email": "alice@example.com",
    "grade_level": 9,
    "learning_style": "visual"
  }'
```

### Generate a Personalized Lesson
```bash
curl -X POST http://localhost:8000/api/v1/lessons/generate \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "stu_abc123",
    "topic": "Quadratic Equations",
    "subject": "math",
    "current_difficulty": 5
  }'
```

### Generate & Submit a Quiz
```bash
# Generate
curl -X POST http://localhost:8000/api/v1/quiz/generate \
  -d '{"student_id": "stu_abc123", "topic": "Quadratic Equations", "subject": "math", "num_questions": 5}'

# Submit answers
curl -X POST http://localhost:8000/api/v1/quiz/submit \
  -d '{"quiz_id": "qz_xyz", "student_id": "stu_abc123", "answers": {"q1": "A) x=2", "q2": "B) True"}}'
```

### Get Learning Path
```bash
curl http://localhost:8000/api/v1/tutor/students/stu_abc123/learning-path?subject=math
```

---

## 🧪 Running Tests

```bash
pytest tests/ -v --asyncio-mode=auto
```

---

## 🔧 How Adaptive Learning Works

```
Student takes quiz → Score evaluated → Difficulty adjusted
        ↓                                      ↓
  Score ≥ 85%  →  Difficulty +1 (more challenging)
  Score 60-85% →  Same difficulty (reinforce)
  Score < 60%  →  Difficulty -1 (scaffold support)
        ↓
  New lesson generated at adjusted difficulty
        ↓
  Mastery score updated (weighted: 40% history, 60% recent)
        ↓
  Learning path re-evaluated → Next topic recommended
```

---

## 🗺️ Roadmap

- [ ] WebSocket support for real-time tutoring sessions
- [ ] Speech-to-text for voice-based learning
- [ ] Spaced repetition scheduling (SM-2 algorithm)
- [ ] Multi-language support
- [ ] Parent/teacher dashboard
- [ ] LMS integrations (Canvas, Moodle)

---

## 📄 License

MIT License — see [LICENSE](LICENSE)
