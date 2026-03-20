

import os

# ── LLM ───────────────────────────────────────────────────────────────
OLLAMA_BASE_URL   = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL      = os.getenv("OLLAMA_MODEL", "llama3")
LLM_TIMEOUT_SEC   = 30

# ── Web Search ─────────────────────────────────────────────────────────
MAX_SEARCH_RESULTS = 5
SEARCH_BOOST_SUFFIX = "explanation definition"

# ── RAG / Vector Store ─────────────────────────────────────────────────
RAG_COLLECTION     = "knowledge"
RAG_TOP_K          = 3

# ── Memory ─────────────────────────────────────────────────────────────
SHORT_TERM_WINDOW  = 5

# ── Executor ───────────────────────────────────────────────────────────
MAX_RETRIES        = 3
RETRY_DELAY_SEC    = 1

# ── Observability ──────────────────────────────────────────────────────
BASE_DIR      = os.path.dirname(os.path.dirname(__file__))
METRICS_FILE  = os.path.join(BASE_DIR, "metrics.json")
LOG_FILE      = os.path.join(BASE_DIR, "agent.log")

# ── Summarizer ─────────────────────────────────────────────────────────
MIN_TEXT_LENGTH = 20
