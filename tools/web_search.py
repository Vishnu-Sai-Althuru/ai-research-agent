from config.settings import MAX_SEARCH_RESULTS

# ── Offline mock corpus ───────────────────────────────────────────────────────
_MOCK_CORPUS = {
    "default": [
        {
            "title": "What is Retrieval-Augmented Generation (RAG)?",
            "body": (
                "RAG combines a retrieval system with a language model. "
                "When a query arrives, relevant documents are fetched from a "
                "vector store and injected into the LLM prompt as context. "
                "This grounds the model's answer in real data, reducing hallucinations."
            ),
        },
        {
            "title": "AI Research Agents — Overview",
            "body": (
                "An AI research agent autonomously plans and executes tasks: "
                "it rewrites queries for better precision, searches the web, "
                "filters irrelevant content, summarises findings, and stores "
                "results in long-term memory for future reference."
            ),
        },
        {
            "title": "Vector Databases and Semantic Search",
            "body": (
                "Vector databases store text as high-dimensional embeddings. "
                "Cosine similarity is used to rank documents by relevance to a "
                "query. Popular options include ChromaDB, Pinecone, and Weaviate."
            ),
        },
        {
            "title": "Large Language Models (LLMs) — How They Work",
            "body": (
                "LLMs are transformer-based neural networks trained on vast text corpora. "
                "They predict the next token given a context window. Models like "
                "LLaMA, GPT-4, and Claude are used for summarisation, code generation, "
                "reasoning, and multi-step planning."
            ),
        },
        {
            "title": "Task Orchestration in Agentic Systems",
            "body": (
                "Agentic systems decompose a goal into subtasks and execute them "
                "in sequence or parallel. Robust orchestrators implement retry logic, "
                "failure recovery, and observability hooks so each step is traceable "
                "and recoverable when errors occur."
            ),
        },
    ]
}


def _results_to_text(results: list[dict]) -> str:
    """
    Convert list[{title, body}] → plain string.

    BUG FIX: Original code returned the raw list, which caused
    downstream filter() and summarize() calls to fail because
    they expected a string, not a list.
    """
    parts = []
    for r in results:
        title = r.get("title", "")
        body  = r.get("body", "")
        if title or body:
            parts.append(f"{title}\n{body}".strip())
    return "\n\n".join(parts)


def _mock_search(query: str) -> list[dict]:
    """Return mock results relevant to the query from the offline corpus."""
    q_lower = query.lower()
    corpus  = _MOCK_CORPUS["default"]
    # Score each entry by keyword overlap
    scored  = []
    for entry in corpus:
        haystack = (entry["title"] + " " + entry["body"]).lower()
        hits = sum(1 for word in q_lower.split() if word in haystack)
        scored.append((hits, entry))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [e for _, e in scored[:MAX_SEARCH_RESULTS]]


def search_web(query: str) -> str:
    """
    Search the web for `query` and return results as a plain string.

    Falls back to offline mock if duckduckgo_search is not installed
    or the network is unavailable.
    """
    if not query or not query.strip():
        return ""

    # Try real DuckDuckGo search
    try:
        from ddgs import DDGS  # only imported if installed
        enhanced = f"{query} {MAX_SEARCH_RESULTS}"
        results  = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=MAX_SEARCH_RESULTS):
                # Filter obvious noise
                if "google" in r.get("body", "").lower():
                    continue
                results.append({"title": r.get("title", ""), "body": r.get("body", "")})
        if results:
            return _results_to_text(results)
    except Exception:
        pass  # network unavailable or package missing → use mock

    # Offline fallback
    results = _mock_search(query)
    return _results_to_text(results)
