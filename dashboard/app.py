

import sys
import os
import json

# Allow imports from project root
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
from observability.metrics import get_metrics, reset_metrics
from config.settings import LOG_FILE, METRICS_FILE

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Research Agent — Dashboard",
    page_icon="🤖",
    layout="wide",
)

st.title("🤖 AI Research Agent — Observability Dashboard")
st.caption("Live metrics & structured logs from your running agent.")

# ── Metrics section ──────────────────────────────────────────────────────────
st.header("📊 Metrics")

metrics = get_metrics()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Requests",    metrics.get("requests", 0))
col2.metric("Total Failures",    metrics.get("failures", 0))
col3.metric("Web Searches",      metrics.get("web_search_calls", 0))
col4.metric("Summarize Calls",   metrics.get("summarize_calls", 0))

col5, col6, col7, col8 = st.columns(4)
col5.metric("Query Rewrites",    metrics.get("rewrite_query_calls", 0))
col6.metric("Filter Calls",      metrics.get("filter_calls", 0))
col7.metric("Memory Stores",     metrics.get("store_memory_calls", 0))
col8.metric("RAG Retrieve",      metrics.get("rag_retrieve_calls", 0))

# Success rate
requests = metrics.get("requests", 0)
failures = metrics.get("failures", 0)
success  = requests - failures
rate     = round((success / requests * 100) if requests else 0, 1)
st.progress(rate / 100, text=f"Success Rate: {rate}%  ({success}/{requests})")

# Raw JSON
with st.expander("🗂 Raw metrics.json"):
    st.json(metrics)

if st.button("🔄 Reset Metrics"):
    reset_metrics()
    st.success("Metrics reset — refresh the page.")

# ── Structured Logs section ──────────────────────────────────────────────────
st.header("📋 Structured Logs")

if os.path.exists(LOG_FILE):
    with open(LOG_FILE, "r") as f:
        lines = f.readlines()

    if lines:
        # Parse + display last 50 entries
        entries = []
        for line in lines[-50:]:
            line = line.strip()
            if not line:
                continue
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                entries.append({"raw": line})

        entries.reverse()  # newest first

        for entry in entries:
            event = entry.get("event", "unknown")
            ts    = entry.get("time", "")
            data  = entry.get("data", {})

            # Colour-code by event type
            if "error" in event:
                icon = "🔴"
            elif "ok" in event or "complete" in event:
                icon = "🟢"
            elif "plan" in event or "intent" in event:
                icon = "🔵"
            else:
                icon = "⚪"

            with st.expander(f"{icon} `{event}` — {ts[:19]}"):
                st.json(data)
    else:
        st.info("Log file is empty. Run the agent first.")
else:
    st.info(f"No log file found at `{LOG_FILE}`.\nRun `python main.py --demo` first.")

# ── Task Pipeline Diagram ────────────────────────────────────────────────────
st.header("🔀 Agent Task Pipeline")

st.markdown("""
```
User Query
    │
    ▼
┌──────────────┐     ┌─────────────────┐
│ Short-Term   │     │    Planner       │
│ Memory (RAM) │◄───►│ (Intent → Plan)  │
└──────────────┘     └────────┬────────┘
                              │
               ┌──────────────▼──────────────┐
               │         Executor             │
               │  ┌─────────────────────────┐ │
               │  │ 1. rewrite_query        │ │
               │  │ 2. web_search           │ │
               │  │ 3. rag_retrieve  ◄──┐   │ │
               │  │ 4. filter            │   │ │
               │  │ 5. summarize         │   │ │
               │  │ 6. store_memory  ────┘   │ │
               │  └─────────────────────────┘ │
               │  (each step: 3 retries)       │
               └──────────────────────────────┘
                              │
               ┌──────────────▼──────────────┐
               │    Long-Term Memory (RAG)    │
               │    TF-IDF Vector Store       │
               └─────────────────────────────┘
                              │
                          Final Answer
```
""")

# ── Footer ───────────────────────────────────────────────────────────────────
st.divider()
st.caption("Vishnu — AI Research Agent v2.0 | Capgemini | Built with Python + Streamlit")
