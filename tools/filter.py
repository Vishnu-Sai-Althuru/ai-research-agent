


def filter_relevant(llm, query: str, text) -> str:
    """Return the subset of `text` that is relevant to `query`."""
    # Guard: ensure text is a string (web_search used to return list[dict])
    if isinstance(text, list):
        text = " ".join(
            f"{r.get('title','')} {r.get('body','')}" for r in text
        )

    if not text or not str(text).strip():
        return ""

    prompt = f"""Extract only relevant information for this query:

Query: {query}

Text:
{str(text)[:3000]}
"""
    return llm.generate(prompt)
