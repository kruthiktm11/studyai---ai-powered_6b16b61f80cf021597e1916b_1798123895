import os
from pypdf import PdfReader
from docx import Document

def extract_text(path: str, extension: str) -> str:
    """Extract readable text from PDF, DOCX or TXT documents."""
    extension = extension.lower()
    if extension == "pdf":
        reader = PdfReader(path)
        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except Exception as exc:
                raise ValueError("This PDF is password-protected and cannot be processed.") from exc
        pages = [(page.extract_text() or "") for page in reader.pages]
        return "\n\n".join(pages)
    if extension == "docx":
        doc = Document(path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        table_text = []
        for table in doc.tables:
            for row in table.rows:
                table_text.append(" | ".join(cell.text.strip() for cell in row.cells))
        return "\n".join(paragraphs + table_text)
    if extension == "txt":
        with open(path, "r", encoding="utf-8-sig") as file:
            return file.read()
    raise ValueError("Unsupported file type. Allowed formats: PDF, DOCX and TXT.")
