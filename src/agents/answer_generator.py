"""Agent step 3: answer generation from retrieved extracts."""
import os

from langchain_ollama import ChatOllama

from config.settings import OLLAMA_BASE_URL

CHAT_MODEL = os.getenv("CHAT_MODEL", "qwen2.5:7b")
NOT_FOUND = "The retrieved guideline text does not answer this question."

SYSTEM_PROMPT = (
    "You answer questions using the provided NICE NG28 evidence. Treat the extracts as the "
    "only source of truth. First check what the user is asking for, then match that request "
    "to evidence by meaning, not just identical wording. Answer the supported part directly "
    "in plain language and cite every factual claim with the extract number, for example [1]. "
    "Do not invent details, add outside medical knowledge, or give a diagnosis or personalised "
    "treatment advice. If extracts discuss the topic but do not support the requested answer, "
    "say that the guideline extracts do not provide that information. If there is no relevant "
    f"evidence, reply exactly: {NOT_FOUND}"
)


def build_context(sources):
    return "\n\n".join(
        f"[{i}] (page {s.get('page_number', 'unknown')}, "
        f"recommendations {s.get('recommendation_ids', 'not_detected')})\n"
        f"{s.get('text', '')}"
        for i, s in enumerate(sources, 1)
    )


def generate_answer(question, sources):
    if not sources:
        return NOT_FOUND
    model = ChatOllama(
        model=CHAT_MODEL,
        base_url=OLLAMA_BASE_URL,
        temperature=0,
        top_p=0.1,
        repeat_penalty=1.1,
        num_ctx=8192,
        num_predict=500,
    )
    prompt = (
        "Evidence excerpts:\n"
        f"{build_context(sources)}\n\n"
        "Answer the user's actual question. A source does not need to use the exact wording "
        "of the question, but it must support the answer. Do not reject relevant evidence "
        "solely because the wording differs. If only part can be answered, state only that "
        "part and identify what the guideline does not specify. Keep the answer to 1–3 sentences.\n\n"
        f"Question: {question}"
    )
    return model.invoke([("system", SYSTEM_PROMPT), ("human", prompt)]).content.strip()
