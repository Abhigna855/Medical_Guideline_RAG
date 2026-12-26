import re
from pathlib import Path

from pypdf import PdfReader
from langchain_core.documents import Document

from config.settings import (
    GUIDELINE_CODE,
    GUIDELINE_TITLE,
    GUIDELINE_VERSION
)


def _guideline_metadata(first_page_text, pdf_path):
    code_match = re.search(
        r"/guidance/(ng\d+)\b",
        first_page_text,
        re.IGNORECASE
    )
    guideline_code = (
        f"NICE {code_match.group(1).upper()}"
        if code_match
        else GUIDELINE_CODE
    )

    title_text = first_page_text.split(
        "NICE guideline",
        maxsplit=1
    )[0]
    title_lines = [
        line.strip()
        for line in title_text.splitlines()
        if line.strip()
    ]
    guideline_title = (
        " ".join(title_lines)
        if title_lines
        else GUIDELINE_TITLE
    )

    updated_match = re.search(
        r"Last updated:\s*([^\r\n]+)",
        first_page_text,
        re.IGNORECASE
    )
    published_match = re.search(
        r"Published:\s*([^\r\n]+)",
        first_page_text,
        re.IGNORECASE
    )
    if updated_match:
        guideline_version = f"Last updated {updated_match.group(1).strip()}"
    elif published_match:
        guideline_version = f"Published {published_match.group(1).strip()}"
    else:
        guideline_version = GUIDELINE_VERSION

    return {
        "source_file": pdf_path.name,
        "guideline_code": guideline_code,
        "guideline_title": guideline_title,
        "guideline_version": guideline_version
    }


def load_pdf(pdf_path):

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {pdf_path}"
        )

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("The input file must be a PDF.")

    reader = PdfReader(str(pdf_path))
    first_page_text = (
        reader.pages[0].extract_text()
        if reader.pages
        else ""
    ) or ""
    guideline_metadata = _guideline_metadata(
        first_page_text,
        pdf_path
    )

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
            **guideline_metadata,
            "page_number": int(page_index) + 1,
        })

    return documents