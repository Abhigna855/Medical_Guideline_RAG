import re
from langchain_core.documents import Document


def clean_text(text):

    # Remove null characters
    text = text.replace("\x00", " ")

    # Join words split across lines by PDF formatting
    text = re.sub(
        r"(?<=\w)-\s*\n\s*(?=\w)",
        "",
        text
    )

    # Normalise line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove unnecessary spaces
    text = re.sub(r"[\t ]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def clean_documents(documents):

    cleaned_documents = []

    for document in documents:

        cleaned_content = clean_text(
            document.page_content
        )

        if cleaned_content:

            cleaned_document = Document(
                page_content=cleaned_content,
                metadata=dict(document.metadata)
            )

            cleaned_documents.append(cleaned_document)

    return cleaned_documents