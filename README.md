# AI Research Agent

A fully self-contained AI research agent with:
- **Web Search** (DuckDuckGo — offline mock fallback)
- **RAG** (in-memory TF-IDF vector store — no ChromaDB needed)
- **LLM Summarization** (Ollama — MockLLMClient fallback)
- **Short-term conversation memory** + **Long-term vector memory**
- **Task orchestration** (subtasks, retries, failure recovery)
- **Observability** (structured JSON logs + metrics dashboard)

## Quick Start

```bash
# Install dependencies
pip install requests duckduckgo-search streamlit

# Run demo (no Ollama needed — uses offline mock)
python main.py --demo

# Run interactive mode
python main.py

# Single query
python main.py --query "What is RAG in AI?"

# Launch observability dashboard
streamlit run dashboard/app.py

# Reset metrics
python main.py --reset-metrics
```

## With Real LLM (Ollama)
```bash
# Install Ollama from https://ollama.com
ollama pull llama3
# Then run any command above — auto-detected
```

## Architecture
```
User Query
    │
    ▼
Planner (intent detection → task plan)
    │
    ▼
Executor (6-step pipeline with 3 retries each)
    │
    ├── rewrite_query   → compress query to ≤5 words
    ├── web_search      → DuckDuckGo / offline corpus
    ├── rag_retrieve    → long-term vector memory lookup
    ├── filter          → LLM relevance extraction
    ├── summarize       → LLM structured summary
    └── store_memory    → persist to RAG vector store
    │
    ▼
Short-term memory (5-message sliding window)
Long-term memory  (TF-IDF cosine vector store)
Observability     (JSON logs + metrics.json)
```

## Files
```
ai-research-agent/
├── main.py                    # Entry point
├── config/settings.py         # All config constants
├── llm/ollama_client.py       # OllamaClient + MockLLMClient + get_llm()
├── agent/
│   ├── agent.py               # ResearchAgent orchestrator
│   ├── planner.py             # Intent → task plan
│   └── executor.py            # Step runner with retries
├── memory/
│   ├── short_term.py          # Sliding window conversation memory
│   └── long_term.py           # RAG-backed persistent memory
├── tools/
│   ├── web_search.py          # DuckDuckGo + offline mock
│   ├── rag.py                 # TF-IDF vector store (no ChromaDB)
│   ├── summarizer.py          # LLM summarization
│   ├── filter.py              # LLM relevance filtering
│   ├── query_rewriter.py      # Query compression
│   └── intent.py              # Domain classification
├── observability/
│   ├── logger.py              # Structured JSON logger
│   └── metrics.py             # Counter metrics + persistence
└── dashboard/app.py           # Streamlit observability dashboard
```
