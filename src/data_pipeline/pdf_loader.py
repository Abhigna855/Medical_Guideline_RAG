from pathlib import Path

from pypdf import PdfReader
from langchain_core.documents import Document

from config.settings import (
    GUIDELINE_CODE,
    GUIDELINE_TITLE,
    GUIDELINE_VERSION
)


def load_pdf(pdf_path):

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {pdf_path}"
        )

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("The input file must be a PDF.")

    reader = PdfReader(str(pdf_path))
    documents = [
        Document(
            page_content=page.extract_text() or "",
            metadata={"page": page_number}
        )
        for page_number, page in enumerate(reader.pages)
    ]

    for document in documents:

        # PyPDFLoader page numbers start from zero.
        page_index = document.metadata.get("page", 0)

        document.metadata.update({
            "source_file": pdf_path.name,
            "page_number": int(page_index) + 1,
            "guideline_code": GUIDELINE_CODE,
            "guideline_title": GUIDELINE_TITLE,
            "guideline_version": GUIDELINE_VERSION
        })

    return documents