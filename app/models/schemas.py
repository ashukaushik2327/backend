from pydantic import BaseModel, Field
from typing import List


# =========================
# 📘 NOTES
# =========================

class TopicRequest(BaseModel):
    topic: str = Field(..., example="Binary Search")


class NotesResponse(BaseModel):
    success: bool
    topic: str
    notes: str


# =========================
# 🧠 QUIZ
# =========================

class QuizQuestion(BaseModel):
    question: str
    options: List[str]   # Must be 4 options
    correct: str         # Must match one of options


class QuizGenerateResponse(BaseModel):
    success: bool
    topic: str
    total_questions: int
    quiz: List[QuizQuestion]


class QuizEvaluateRequest(BaseModel):
    quiz: List[QuizQuestion]
    answers: List[str]


class QuizResult(BaseModel):
    question: str
    correct: str
    selected: str
    is_correct: bool


class QuizEvaluateResponse(BaseModel):
    success: bool
    score: int
    total: int
    percentage: float
    results: List[QuizResult]


# =========================
# 📂 RAG
# =========================

class RAGQueryRequest(BaseModel):
    question: str = Field(..., example="Explain the main topic")


class RAGQueryResponse(BaseModel):
    success: bool
    question: str
    answer: str


class RAGUploadResponse(BaseModel):
    success: bool
    filename: str
    message: str


class RAGStatusResponse(BaseModel):
    ready: bool
    message: str