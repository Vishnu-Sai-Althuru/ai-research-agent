


def classify_intent(llm, query: str) -> str:
    """Return the domain label for `query`."""
    prompt = f"""Classify the user query into one of these categories:
1. AI/ML
2. General Knowledge
3. Electrical
4. DevOps/Cloud
5. Other

Query: {query}

Answer only the category name.
"""
    return llm.generate(prompt).strip()
