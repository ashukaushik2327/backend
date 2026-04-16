from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# 🔥 Load environment variables (.env)
load_dotenv()

# Import routers
from app.api import routes_notes, routes_quiz, routes_rag


# -----------------------------
# 🚀 APP INITIALIZATION
# -----------------------------
app = FastAPI(
    title="AI Learning Platform",
    description="AI-powered platform for Notes, Quiz, and RAG-based document Q&A",
    version="1.0.0"
)


# -----------------------------
# 🌐 CORS (Frontend ke liye)
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://ai-learning-ashu.netlify.app"],  # ⚠️ production me specific URL dena
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------
# 🔗 ROUTES
# -----------------------------
app.include_router(routes_notes.router, prefix="/notes", tags=["Notes"])
app.include_router(routes_quiz.router, prefix="/quiz", tags=["Quiz"])
app.include_router(routes_rag.router, prefix="/rag", tags=["RAG"])


# -----------------------------
# 🩺 ROOT ENDPOINT
# -----------------------------
@app.get("/", tags=["Health"])
def root():
    return {
        "status": "running",
        "message": "AI Learning Platform Backend is up 🚀"
    }


# -----------------------------
# 🩺 HEALTH CHECK
# -----------------------------
@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "services": {
            "notes": "active",
            "quiz": "active",
            "rag": "active"
        }
    }