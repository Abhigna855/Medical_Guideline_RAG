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


def test_pdf_loader_extracts_metadata_for_additional_nice_guidelines():
    expected_metadata = {
        "chronic-kidney-disease-assessment-and-management-pdf-66143713055173.pdf": (
            "NICE NG203",
            "Chronic kidney disease: assessment and management",
            "Last updated 24 November 2021",
        ),
        "hypertension-in-adults-diagnosis-and-management-pdf-66141722710213.pdf": (
            "NICE NG136",
            "Hypertension in adults: diagnosis and management",
            "Last updated 26 February 2026",
        ),
        "cardiovascular-disease-risk-assessment-and-reduction-including-lipid-modification-pdf-66143902851781.pdf": (
            "NICE NG238",
            "Cardiovascular disease: risk assessment and reduction, including lipid modification",
            "Published 14 December 2023",
        ),
        "diabetic-foot-problems-prevention-and-management-pdf-1837279828933.pdf": (
            "NICE NG19",
            "Diabetic foot problems: prevention and management",
            "Last updated 11 October 2019",
        ),
    }

    for filename, expected in expected_metadata.items():
        documents = load_pdf(RAW_DATA_DIR / filename)
        first_page_metadata = documents[0].metadata

        assert first_page_metadata["guideline_code"] == expected[0]
        assert first_page_metadata["guideline_title"] == expected[1]
        assert first_page_metadata["guideline_version"] == expected[2]