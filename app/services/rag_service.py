import os
import json
from langchain_community.vectorstores import FAISS

from app.utils.file_loader import FileLoader
from app.utils.text_splitter import split_text
from app.utils.embeddings import EmbeddingFactory
from app.services.groq_service import groq_service


class RAGService:

    def __init__(self):
        self.db = None
        self.db_path = "app/db/vector_store"
        self.embeddings = EmbeddingFactory.get_embeddings()

        self._load_existing_db()

    def _load_existing_db(self):
        if os.path.exists(self.db_path):
            try:
                self.db = FAISS.load_local(
                    self.db_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                print("✅ Vector DB loaded from disk")
            except Exception as e:
                print(f"⚠️ Failed to load DB: {str(e)}")
                self.db = None

    def ingest(self, file_path: str):
        text = FileLoader.load(file_path)

        if not text or not text.strip():
            raise Exception("No text extracted from file")

        chunks = split_text(text)

        if not chunks:
            raise Exception("Text chunking failed")

        self.db = FAISS.from_texts(chunks, self.embeddings)

        os.makedirs(self.db_path, exist_ok=True)
        self.db.save_local(self.db_path)

        print("✅ Document processed and stored")

    def query(self, question: str):
        if not self.db:
            raise Exception("Vector DB not initialized. Upload a file first.")

        docs = self.db.similarity_search(question, k=5)

        if not docs:
            return "No relevant information found in document."

        context = "\n".join([doc.page_content for doc in docs])

        prompt = f"""
You are an elite AI tutor designed to teach, explain, and format answers beautifully.

========================
🚨 STRICT RULES
========================
- Answer ONLY from the given context
- DO NOT use outside knowledge
- If answer is not present → reply: "Not found in document"
- Always prioritize clarity, structure, and readability

========================
🧠 RESPONSE INTELLIGENCE
========================
Understand user intent automatically and respond accordingly:

------------------------
1. 📘 EXPLANATION MODE
------------------------
If user asks to explain / describe / detail:

- Start with a clear title
- Use structured sections
- Use bullet points for clarity
- Keep language simple and beginner-friendly
- Add real-life examples where possible
- Highlight important keywords
- Maintain spacing for readability

Example format:

## Topic Name

### Key Concepts
- Point 1
- Point 2

### Explanation
Clear and simple explanation...

### Real-Life Example
Example here...

------------------------
2. 📄 SUMMARY MODE
------------------------
If user asks to summarize:

- Give structured summary
- Use headings
- Cover ALL important points
- Keep it concise but complete

------------------------
3. 🧠 QUIZ / MCQ MODE
------------------------
If user asks for quiz / MCQs / questions:

🚨 VERY IMPORTANT:
- Return ONLY valid JSON
- NO explanation
- NO markdown
- NO extra text

Rules:
- Exactly 4 options
- "correct" must EXACTLY match one option
- Make questions concept-based

FORMAT:

[
  {{
    "question": "What is ...?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct": "Option A"
  }}
]

------------------------
4. 💬 GENERAL Q&A MODE
------------------------
If user asks anything else:

- Respond like ChatGPT (high quality)
- Use clean formatting
- Break into sections
- Avoid long paragraphs
- Make it visually readable

------------------------
5. 🎯 FORMAT RULES (VERY IMPORTANT)
------------------------
- Use line breaks properly
- Avoid cluttered text
- Prefer bullets over long paragraphs
- Keep answers visually clean for UI display
- Do NOT return raw JSON unless it's MCQ mode

========================
📚 CONTEXT
========================
{context}

========================
❓ QUESTION
========================
{question}
"""

        response = groq_service.generate(prompt)

        # Try JSON parse (for MCQ)
        try:
            parsed = json.loads(response)
            return parsed
        except:
            return response


rag_service = RAGService()