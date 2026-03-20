


def rewrite_query(llm, query: str) -> str:
    """Rewrite `query` into ≤ 5 word search-engine-friendly form."""
    prompt = f"""Rewrite the query into a SHORT search query (max 5 words).
Do NOT explain. Do NOT add sentences.

Query: {query}

Output:
"""
    result = llm.generate(prompt).strip()
    # Safety: take only first line, cap at 50 chars
    return result.split("\n")[0][:50]
