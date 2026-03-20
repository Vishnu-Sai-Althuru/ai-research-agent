

import json
import re
import requests
from config.settings import OLLAMA_BASE_URL, OLLAMA_MODEL, LLM_TIMEOUT_SEC


class OllamaClient:
    """Calls a locally running Ollama server."""
    def __init__(self, model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL):
        self.model = model
        self.base_url = base_url
        self.endpoint = f"{base_url}/api/generate"

    def generate(self, prompt):
        try:
            resp = requests.post(
                self.endpoint,
                json={"model": self.model, "prompt": prompt, "stream": False},
                timeout=LLM_TIMEOUT_SEC,
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get("response", "").strip()
        except requests.exceptions.ConnectionError:
            raise ConnectionError("Ollama not reachable at " + self.base_url)
        except (json.JSONDecodeError, KeyError):
            return resp.text


class MockLLMClient:
    """
    Rule-based mock LLM — covers all prompt patterns the agent sends:
      - domain classification, query rewriting, filtering, summarisation
    """
    def generate(self, prompt):
        p = prompt.strip()

        # 1. Domain classification
        if "domain" in p.lower() or "What is the domain" in p:
            # Extract only the query portion (after the colon)
            query_part = re.split(r"query:\s*", p, flags=re.IGNORECASE)[-1].lower()
            ai_kw = [r"\bai\b", r"\bml\b", r"\bllm\b", r"\brag\b", r"\bnlp\b",
                     "machine learning", "neural", "gpt", "deep learning",
                     "transformer", "agent", "embedding", "vector"]
            if any(re.search(k, query_part) for k in ai_kw):
                return "AI"
            if any(k in query_part for k in ["cloud", "devops", "kubernetes", "docker"]):
                return "DevOps/Cloud"
            return "General Knowledge"

        # 2. Query rewriting
        if "Rewrite the query" in p or "SHORT search query" in p:
            match = re.search(r"Query:\s*(.+?)(?:\n|Output:|$)", p, re.DOTALL)
            if match:
                original = match.group(1).strip()
                stop = {"what","is","are","the","a","an","how","does","do",
                        "why","when","where","tell","me","about","explain",
                        "define","give","can","you"}
                words = [w for w in re.split(r"\W+", original.lower()) if w and w not in stop]
                return " ".join(words[:5])
            return "AI research overview"

        # 3. Relevance filtering
        if "Extract only relevant information" in p or "relevant information" in p.lower():
            text_match = re.search(r"Text:\s*\n(.+)", p, re.DOTALL)
            if text_match:
                raw = text_match.group(1).strip()
                return raw[:600] if len(raw) > 600 else raw
            return p[-400:].strip()

        # 4. Summarisation
        if "Summarize" in p or "summary" in p.lower() or "Answer:" in p:
            text_match = re.search(r"Text:\s*\n(.+?)(?:\nAnswer:|\Z)", p, re.DOTALL)
            raw = text_match.group(1).strip() if text_match else p
            sentences = re.split(r"(?<=[.!?])\s+", raw)
            core = " ".join(sentences[:4]).strip()
            if not core:
                return "No sufficient content to summarize."
            return (
                f"Summary: {core[:500]}\n\n"
                "Key Takeaways:\n"
                "• Uses web search, RAG retrieval, and LLM summarisation.\n"
                "• Results are stored in long-term vector memory.\n"
                "• Task orchestration handles retries and failure recovery."
            )

        # 5. Intent classification
        if "Classify the user query" in p:
            if any(k in p.lower() for k in ["ai", "ml", "machine learning", "neural", "llm"]):
                return "AI/ML"
            if any(k in p.lower() for k in ["electric", "circuit", "voltage"]):
                return "Electrical"
            return "General Knowledge"

        return "[MockLLM] Processed: " + p[:80]


def get_llm():
    """Return OllamaClient if server is reachable, else MockLLMClient."""
    try:
        r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=2)
        if r.status_code == 200:
            print("✅ Ollama detected — using real LLM")
            return OllamaClient()
    except Exception:
        pass
    print("⚠️  Ollama not reachable — using MockLLMClient (offline mode)")
    return MockLLMClient()
