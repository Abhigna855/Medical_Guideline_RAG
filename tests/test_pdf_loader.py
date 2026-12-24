from config.settings import RAW_DATA_DIR

from src.data_pipeline.pdf_loader import load_pdf


def test_pdf_loader_extracts_pages():

    pdf_path = RAW_DATA_DIR / "NICE_NG28.pdf"

    documents = load_pdf(pdf_path)

    assert len(documents) > 0

    assert documents[0].page_content.strip()

    assert documents[0].metadata["page_number"] == 1

    assert (
        documents[0].metadata["guideline_code"]
        == "NICE NG28"
    )