from fastapi import APIRouter, HTTPException
from app.models.schemas import TopicRequest
from app.services.groq_service import groq_service

router = APIRouter(
    prefix="",
    tags=["Notes"]
)


@router.post("/generate", summary="Generate study notes for a topic")
def generate_notes(request: TopicRequest):
    """
    Generate structured, beginner-friendly notes for a given topic.

    Features:
    - Simple explanation
    - Real-life examples
    - Key points for revision
    """

    try:
        if not request.topic or not request.topic.strip():
            raise HTTPException(status_code=400, detail="Topic cannot be empty")

        prompt = f"""
You are a world-class AI educator who creates highly structured, visually clear, and easy-to-understand study notes.

Your goal is to make the learner understand the topic deeply in one read.

========================
📘 TOPIC
========================
{request.topic}

========================
🧠 INSTRUCTIONS
========================

Generate high-quality notes with the following structure:

------------------------
# 🧾 TITLE
------------------------
- Clear and meaningful topic title

------------------------
## 🧠 OVERVIEW
------------------------
- 2-3 lines explaining what the topic is
- Why it is important

------------------------
## 📘 CORE CONCEPTS
------------------------
- Break topic into key concepts
- Use bullet points
- Keep each point simple and clear

------------------------
## ⚙️ DETAILED EXPLANATION
------------------------
- Explain each concept properly
- Use simple language (beginner friendly)
- Avoid long paragraphs (use spacing)
- Use sub-points if needed

------------------------
## 🌍 REAL-LIFE EXAMPLES
------------------------
- Give 2-3 practical real-world examples
- Make concepts easy to visualize

------------------------
## ⚠️ COMMON MISTAKES
------------------------
- List typical mistakes students make
- Keep it short and helpful

------------------------
## 🎯 INTERVIEW / EXAM POINTS
------------------------
- Important facts or tricky points
- Frequently asked concepts

------------------------
## 📝 QUICK REVISION
------------------------
- 5-6 bullet points for fast revision

========================
🎯 OUTPUT RULES
========================
- Use proper headings (##, ###)
- Keep spacing clean
- Avoid clutter
- Make it visually easy to read
- Do NOT write in one big paragraph
- Make it feel like premium study notes

"""

        response = groq_service.generate(prompt)

        return {
            "success": True,
            "topic": request.topic,
            "notes": response
        }

    except HTTPException as http_err:
        raise http_err

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating notes: {str(e)}"
        )