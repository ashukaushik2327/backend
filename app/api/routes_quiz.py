from fastapi import APIRouter, HTTPException
from typing import List
from app.models.schemas import TopicRequest
from app.services.quiz_service import QuizService

router = APIRouter(
    prefix="",
    tags=["Quiz"]
)


@router.post("/generate", summary="Generate quiz for a topic")
def generate_quiz(request: TopicRequest):
    """
    Generate 10 MCQs for a given topic.

    Each question contains:
    - question
    - 4 options
    - correct answer
    """

    try:
        if not request.topic or not request.topic.strip():
            raise HTTPException(status_code=400, detail="Topic cannot be empty")

        quiz = QuizService.generate_quiz(request.topic)

        return {
            "success": True,
            "topic": request.topic,
            "total_questions": len(quiz),
            "quiz": quiz
        }

    except HTTPException as http_err:
        raise http_err

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating quiz: {str(e)}"
        )


@router.post("/evaluate", summary="Evaluate quiz answers")
def evaluate_quiz(payload: dict):
    """
    Evaluate user answers.

    Expected payload:
    {
        "quiz": [...],         # original quiz data
        "answers": ["A", "B", "C", ...]  # user selected answers
    }
    """

    try:
        quiz = payload.get("quiz")
        answers = payload.get("answers")

        if not quiz or not answers:
            raise HTTPException(
                status_code=400,
                detail="Quiz and answers are required"
            )

        if len(quiz) != len(answers):
            raise HTTPException(
                status_code=400,
                detail="Answers count must match number of questions"
            )

        score = 0
        results = []

        for i, q in enumerate(quiz):
            correct_answer = q.get("correct")
            user_answer = answers[i]

            is_correct = user_answer == correct_answer

            if is_correct:
                score += 1

            results.append({
                "question": q.get("question"),
                "correct": correct_answer,
                "selected": user_answer,
                "is_correct": is_correct
            })

        return {
            "success": True,
            "score": score,
            "total": len(quiz),
            "percentage": round((score / len(quiz)) * 100, 2),
            "results": results
        }

    except HTTPException as http_err:
        raise http_err

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error evaluating quiz: {str(e)}"
        )