from pypdf import PdfReader
from docx import Document
from pptx import Presentation


class FileLoader:
    """
    Handles loading and extracting text from different file types.
    Supported formats:
    - PDF
    - DOCX
    - PPTX
    """

    @staticmethod
    def load(file_path: str) -> str:
        """
        Detect file type and extract text
        """
        if file_path.endswith(".pdf"):
            return FileLoader._load_pdf(file_path)

        elif file_path.endswith(".docx"):
            return FileLoader._load_docx(file_path)

        elif file_path.endswith(".pptx"):
            return FileLoader._load_pptx(file_path)

        else:
            raise ValueError("Unsupported file type")

    # -------------------------
    # 📄 PDF
    # -------------------------
    @staticmethod
    def _load_pdf(file_path: str) -> str:
        try:
            reader = PdfReader(file_path)
            text = []

            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text.append(extracted)

            return "\n".join(text)

        except Exception as e:
            raise Exception(f"PDF read error: {str(e)}")

    # -------------------------
    # 📄 DOCX
    # -------------------------
    @staticmethod
    def _load_docx(file_path: str) -> str:
        try:
            doc = Document(file_path)
            return "\n".join([para.text for para in doc.paragraphs if para.text])

        except Exception as e:
            raise Exception(f"DOCX read error: {str(e)}")

    # -------------------------
    # 📊 PPTX
    # -------------------------
    @staticmethod
    def _load_pptx(file_path: str) -> str:
        try:
            prs = Presentation(file_path)
            text = []

            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text:
                        text.append(shape.text)

            return "\n".join(text)

        except Exception as e:
            raise Exception(f"PPTX read error: {str(e)}")