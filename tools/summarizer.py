

from config.settings import MIN_TEXT_LENGTH

MAX_INPUT_CHARS = 4000  # prevent LLM context overflow


def summarize(llm, text: str) -> str:
    """Summarise `text` using the provided LLM."""
    if not text or len(text.strip()) < MIN_TEXT_LENGTH:
        return "Not enough relevant information found to summarize."

    # Truncate to avoid LLM context limits
    truncated = text[:MAX_INPUT_CHARS]

    prompt = f"""You are an AI research expert.

Using the information below, provide a clear, accurate, and concise explanation.
Focus on the main topic. Ignore unrelated content.

Text:
{truncated}

Answer:
"""
    return llm.generate(prompt)
