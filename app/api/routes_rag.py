from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
import os

from app.services.rag_service import rag_service

router = APIRouter(
    prefix="",
    tags=["RAG"]
)


# ✅ Request model for question
class QuestionRequest(BaseModel):
    question: str


# 📂 1. Upload File
@router.post("/upload", summary="Upload document for RAG processing")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload a document (PDF, DOCX, PPTX) and prepare it for querying.
    """

    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")

        allowed_extensions = (".pdf", ".docx", ".pptx")

        if not file.filename.lower().endswith(allowed_extensions):
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type. Only PDF, DOCX, PPTX allowed."
            )

        # Create temp directory if not exists
        os.makedirs("temp", exist_ok=True)

        file_path = os.path.join("temp", file.filename)

        # Save file
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        # Process file into vector DB
        rag_service.ingest(file_path)

        return {
            "success": True,
            "filename": file.filename,
            "message": "File uploaded and processed successfully"
        }

    except HTTPException as http_err:
        raise http_err

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing file: {str(e)}"
        )


# ❓ 2. Ask Question
@router.post("/ask", summary="Ask question from uploaded document")
def ask_question(request: QuestionRequest):
    """
    Ask a question based on uploaded document.
    Uses RAG (Retrieval Augmented Generation).
    """

    try:
        if not request.question or not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")

        # Check if vector DB exists
        if rag_service.db is None:
            raise HTTPException(
                status_code=400,
                detail="No document uploaded yet. Please upload a file first."
            )

        answer = rag_service.query(request.question)

        return {
            "success": True,
            "question": request.question,
            "answer": answer
        }

    except HTTPException as http_err:
        raise http_err

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating answer: {str(e)}"
        )


# 🩺 3. Health Check (Professional Touch)
@router.get("/status", summary="Check RAG system status")
def rag_status():
    """
    Check if a document is loaded and ready for querying.
    """

    return {
        "ready": rag_service.db is not None,
        "message": "RAG is ready" if rag_service.db else "No document loaded"
    }