from functools import lru_cache
from pathlib import Path

from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document

from . import llm

FAQ = Path(__file__).parent.parent / "data" / "faq.md"
UNKNOWN = "I don't have that information. A team member will call you back."


def tokens(text):
    return text.lower().replace("?", " ").replace(".", " ").split()


@lru_cache
def retriever():
    docs = [Document(page_content="## " + s.strip()) for s in FAQ.read_text(encoding="utf-8").split("## ") if s.strip()]
    return BM25Retriever.from_documents(docs, k=3, preprocess_func=tokens)


def ask(question: str) -> tuple[str, bool]:
    result = llm.answer(question, retriever().invoke(question))
    return (result.answer, True) if result.answerable else (UNKNOWN, False)
