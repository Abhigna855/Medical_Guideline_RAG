"""Student 2: Streamlit app and agentic workflow for the NICE NG28 RAG prototype."""
import tempfile
from pathlib import Path

import streamlit as st

from src.data_pipeline.chunker import split_documents
from src.data_pipeline.ingestion import ingest_all_pdfs, stable_chunk_id
from src.data_pipeline.pdf_loader import load_pdf
from src.data_pipeline.text_cleaner import clean_documents
from src.retrieval.retriever import retrieve_guideline_sections
from src.retrieval.vector_store import get_vector_store
from src.agents.answer_generator import generate_answer
from src.agents.query_classifier import classify_query
from src.agents.response_formatter import format_response, source_details, source_label
from src.agents.safety_checker import EMERGENCY_MESSAGE, check_answer

DISCLAIMER = "Educational use only. Not a substitute for professional medical advice."


def format_backend_error(error):
    """Turn local Ollama connection failures into a useful setup hint."""
    detail = str(error)
    lowered = detail.lower()
    if any(marker in lowered for marker in ("connection refused", "actively refused", "failed to establish")):
        return (
            "Could not reach Ollama while creating embeddings. Start the Ollama app/server, "
            "confirm it is listening at the configured OLLAMA_BASE_URL "
            "(default: http://127.0.0.1:11434), and ensure the embedding model "
            "'nomic-embed-text' is available. Details: " + detail
        )
    return detail

QUESTIONS = [
    "How often should HbA1c be measured when treatment is stable?",
    "What are the symptoms?",
    "How is HbA1c measured?",
    "What is the HbA1c target?",
    "When is metformin considered?",
    "What lifestyle advice is provided?",
    "What is blood glucose monitoring?",
    "When is flash glucose monitoring offered?",
    "What are the dietary recommendations?",
    "What follow-up monitoring is recommended?",
]


# ---------- Agentic workflow ----------
def run_agent(question, k):
    query_type = classify_query(question)
    if query_type == "emergency":
        return format_response(question, query_type, EMERGENCY_MESSAGE)
    sources = retrieve_guideline_sections(question, k=k)  # step 2
    answer = generate_answer(question, sources)
    warnings = check_answer(answer, sources, query_type) if sources else []
    return format_response(question, query_type, answer, sources, warnings)


# ---------- Document handling ----------
def index_upload(uploaded_file):
    name = Path(uploaded_file.name).name
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / name
        path.write_bytes(uploaded_file.getvalue())
        pages = load_pdf(path)
    for page in pages:  # load_pdf labels every file as NG28, so relabel uploads
        page.metadata.update(guideline_code=name, guideline_title=name, guideline_version="unknown")
    chunks = split_documents(clean_documents(pages))
    if not chunks:
        raise ValueError("No text found. Scanned PDFs need OCR first.")
    unique = {}
    for chunk in chunks:
        chunk.metadata["chunk_id"] = stable_chunk_id(chunk)
        unique[chunk.metadata["chunk_id"]] = chunk
    get_vector_store().add_documents(list(unique.values()), ids=list(unique))
    return len(unique)


# ---------- Interface ----------
st.set_page_config(page_title="Medical Guideline RAG Assistant", layout="wide")

title, badge = st.columns([5, 1])
title.subheader("Medical Guideline RAG Assistant")
title.caption("Educational guideline question-answering prototype")
badge.markdown(":green-background[Local Ollama]")
st.divider()

left, right = st.columns([1, 2], gap="medium")
selected = None

with left:
    st.markdown("#### Question Library")
    st.caption("Select a predefined question")
    for number, text in enumerate(QUESTIONS, 1):
        if st.button(f"{number}. {text}", use_container_width=True):
            selected = text
    st.divider()
    st.markdown("#### Upload guideline")
    upload = st.file_uploader("Choose PDF document", type="pdf")
    if upload and st.button("Add to database"):
        try:
            with st.spinner("Indexing..."):
                st.success(f"Indexed {index_upload(upload)} chunks.")
        except Exception as error:
            st.error(f"Upload failed: {format_backend_error(error)}")
    k = st.slider("Sources to retrieve", 3, 8, 5)
    if st.button("Clear database"):
        get_vector_store().reset_collection()
        st.session_state.pop("result", None)
        st.success("Database cleared.")
    st.markdown(":blue-background[ChromaDB storage]")

with right, st.container(border=True):
    st.markdown("#### Ask a question")
    with st.form("ask", clear_on_submit=True):
        typed = st.text_input("Question", placeholder="Enter your question...", label_visibility="collapsed")
        if st.form_submit_button("Ask Assistant", type="primary") and typed.strip():
            selected = typed.strip()

    if selected:
        st.session_state.pop("result", None)
        try:
            with st.spinner("Retrieving evidence and generating an answer..."):
                if classify_query(selected) != "emergency" and not get_vector_store().get(limit=1)["ids"]:
                    ingest_all_pdfs()  # first run, or after clearing
                st.session_state["result"] = run_agent(selected, k)
        except Exception as error:
            st.error(f"Could not answer: {format_backend_error(error)}")

    result = st.session_state.get("result")
    if result:
        with st.container(border=True):
            st.caption("User question")
            st.write(result["question"])
        with st.container(border=True):
            st.markdown("**Assistant response**")
            st.write(result["answer"])
            for warning in result["warnings"]:
                st.warning(warning)
            st.divider()
            st.markdown("**Retrieved sources**")
            for i, s in enumerate(result["sources"], 1):
                with st.expander(source_label(i, s)):
                    st.caption(source_details(s))
                    st.text(s["text"])
    st.caption(DISCLAIMER)
