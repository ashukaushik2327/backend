import json
import re
from typing import List, Dict
from app.services.groq_service import groq_service


class QuizService:

    @staticmethod
    def generate_quiz(topic: str) -> List[Dict]:

        prompt = f"""
You are an expert educator.

Generate 10 multiple choice questions (MCQs) on the topic: "{topic}"

IMPORTANT RULES:
- Return ONLY JSON (no explanation, no markdown)
- Each question must have:
  - "question": string
  - "options": array of 4 FULL answers (NOT A/B/C/D)
  - "correct": FULL correct option text (NOT A/B/C/D)

Example:
[
  {{
    "question": "What is Python?",
    "options": ["Programming language", "Snake", "Game", "OS"],
    "correct": "Programming language"
  }}
]
"""

        raw_response = groq_service.generate(prompt)

        cleaned = QuizService._clean_response(raw_response)

        try:
            quiz = json.loads(cleaned)

            quiz = QuizService._fix_options_if_needed(quiz)

            validated_quiz = QuizService._validate_quiz(quiz)

            if not validated_quiz:
                raise Exception("Validation failed")

            return validated_quiz

        except Exception:
            return [
                {
                    "question": "⚠️ Error generating quiz",
                    "options": ["Retry", "Retry", "Retry", "Retry"],
                    "correct": "Retry",
                    "error": raw_response
                }
            ]

    # -------------------------
    # CLEAN RESPONSE
    # -------------------------
    @staticmethod
    def _clean_response(response: str) -> str:
        response = re.sub(r"```json", "", response)
        response = re.sub(r"```", "", response)

        # remove trailing garbage
        response = response.strip()

        # fix incomplete JSON (cut after last ])
        if "]" in response:
            response = response[: response.rfind("]") + 1]

        return response

    # -------------------------
    # FIX A/B/C/D PROBLEM
    # -------------------------
    @staticmethod
    def _fix_options_if_needed(quiz: List[Dict]) -> List[Dict]:

        for q in quiz:
            options = q.get("options", [])
            correct = q.get("correct")

            if not options or len(options) != 4:
                continue

            # If correct is A/B/C/D → convert
            if correct in ["A", "B", "C", "D"]:
                index_map = {"A": 0, "B": 1, "C": 2, "D": 3}
                idx = index_map.get(correct)

                if idx is not None and idx < len(options):
                    q["correct"] = options[idx]

        return quiz

    # -------------------------
    # VALIDATE STRUCTURE
    # -------------------------
    @staticmethod
    def _validate_quiz(quiz: List[Dict]) -> List[Dict]:

        validated = []

        for q in quiz:
            question = q.get("question")
            options = q.get("options")
            correct = q.get("correct")

            if (
                isinstance(question, str)
                and isinstance(options, list)
                and len(options) == 4
                and isinstance(correct, str)
                and correct in options
            ):
                validated.append({
                    "question": question,
                    "options": options,
                    "correct": correct
                })

        return validated