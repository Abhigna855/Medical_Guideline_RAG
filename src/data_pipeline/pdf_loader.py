from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader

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

    loader = PyPDFLoader(str(pdf_path))

    documents = loader.load()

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