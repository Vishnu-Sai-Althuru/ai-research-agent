

import math
import re
from collections import Counter
from config.settings import RAG_TOP_K


# ── In-memory document store ──────────────────────────────────────────────────
_store: list[str] = []


def _tokenize(text: str) -> list[str]:
    return re.findall(r"\b\w+\b", text.lower())


def _tfidf_vector(tokens: list[str], vocab: set[str]) -> dict[str, float]:
    tf = Counter(tokens)
    total = max(len(tokens), 1)
    return {word: tf[word] / total for word in vocab if word in tf}


def _cosine(a: dict, b: dict) -> float:
    common = set(a) & set(b)
    if not common:
        return 0.0
    dot = sum(a[k] * b[k] for k in common)
    mag_a = math.sqrt(sum(v * v for v in a.values()))
    mag_b = math.sqrt(sum(v * v for v in b.values()))
    return dot / (mag_a * mag_b + 1e-9)


def add_to_rag(text: str) -> None:
    """Add a document to the in-memory vector store."""
    if text and text.strip():
        _store.append(text.strip())


def query_rag(query: str, top_k: int = RAG_TOP_K) -> str:
    """Return the top-k most relevant stored documents as a joined string."""
    if not _store:
        return ""

    q_tokens = _tokenize(query)
    all_tokens = _tokenize(" ".join(_store) + " " + query)
    vocab = set(all_tokens)

    q_vec = _tfidf_vector(q_tokens, vocab)

    scored = []
    for doc in _store:
        d_vec = _tfidf_vector(_tokenize(doc), vocab)
        score = _cosine(q_vec, d_vec)
        scored.append((score, doc))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = [doc for _, doc in scored[:top_k]]
    return " ".join(top)


def get_store_size() -> int:
    return len(_store)
