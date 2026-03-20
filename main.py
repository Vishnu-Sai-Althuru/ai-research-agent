"""
AI Research Agent — Entry point

Run:  python main.py
      python main.py --query "What is RAG in AI?"
      python main.py --demo          (runs 3 preset queries non-interactively)
"""

import sys
import os
import argparse

# ── Make sure all packages resolve from project root ─────────────────────────
sys.path.insert(0, os.path.dirname(__file__))

from llm.ollama_client      import get_llm
from memory.short_term      import ShortTermMemory
from memory.long_term       import LongTermMemory
from tools.web_search       import search_web
from tools.summarizer       import summarize
from tools.filter           import filter_relevant
from tools.query_rewriter   import rewrite_query
from agent.planner          import Planner
from agent.executor         import Executor
from agent.agent            import ResearchAgent
from observability.metrics  import get_metrics, reset_metrics


def build_agent():
    llm    = get_llm()
    memory = LongTermMemory()

    tools = {
        "web":      search_web,
        "summarize": summarize,
        "filter":   filter_relevant,
        "rewrite":  rewrite_query,
    }

    executor     = Executor(tools, memory, llm)
    planner      = Planner(llm)
    short_memory = ShortTermMemory()

    return ResearchAgent(planner, executor, short_memory)


def print_metrics():
    m = get_metrics()
    print("\n" + "═" * 50)
    print("📊  METRICS SNAPSHOT")
    print("═" * 50)
    for k, v in sorted(m.items()):
        bar = "█" * min(v, 20)
        print(f"  {k:<28} {v:>4}  {bar}")
    print("═" * 50)


def main():
    parser = argparse.ArgumentParser(description="AI Research Agent")
    parser.add_argument("--query", type=str, help="Run a single query")
    parser.add_argument("--demo",  action="store_true", help="Run 3 demo queries")
    parser.add_argument("--reset-metrics", action="store_true", help="Reset metrics.json")
    args = parser.parse_args()

    if args.reset_metrics:
        reset_metrics()
        print("✅ Metrics reset.")
        return

    agent = build_agent()

    if args.demo:
        demo_queries = [
            "What is Retrieval-Augmented Generation (RAG)?",
            "How do AI research agents work?",
            "What are vector databases used for?",
        ]
        for q in demo_queries:
            print(f"\n{'═'*60}")
            print(f"🔍 QUERY: {q}")
            print("═" * 60)
            result = agent.run(q)
            print(f"\n✅ ANSWER:\n{result}")
        print_metrics()
        return

    if args.query:
        result = agent.run(args.query)
        print(f"\n✅ ANSWER:\n{result}")
        print_metrics()
        return

    # Interactive mode
    print("\n🤖  AI Research Agent  (type 'exit' to quit, 'metrics' to show stats)\n")
    while True:
        try:
            query = input("Ask: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if not query:
            continue
        if query.lower() == "exit":
            break
        if query.lower() == "metrics":
            print_metrics()
            continue

        result = agent.run(query)
        print(f"\n✅ ANSWER:\n{result}\n")

    print_metrics()


if __name__ == "__main__":
    main()
