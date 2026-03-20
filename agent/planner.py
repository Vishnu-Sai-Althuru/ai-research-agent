

from observability.logger import log


class Planner:
    def __init__(self, llm):
        self.llm = llm

    def create_plan(self, query: str) -> list[dict]:
        """
        Returns an ordered task list based on query domain.

        AI/ML queries:
            rewrite_query → web_search → rag_retrieve → filter → summarize → store_memory

        General queries:
            rewrite_query → web_search → filter → summarize → store_memory
        """
        try:
            intent_raw = self.llm.generate(
                f"What is the domain of this query: {query}?"
            )
            intent = intent_raw.strip().upper()
        except Exception as e:
            log("planner.intent.error", {"error": str(e)})
            intent = "GENERAL"

        log("planner.intent", {"query": query, "intent": intent})

        # ── AI / ML domain — include RAG retrieval step ──────────────
        if "AI" in intent or "ML" in intent or "MACHINE LEARNING" in intent:
            plan = [
                {"task": "rewrite_query",  "input": query},
                {"task": "web_search"},
                {"task": "rag_retrieve",   "input": query},   # NEW: long-term memory lookup
                {"task": "filter",         "input": query},
                {"task": "summarize"},
                {"task": "store_memory"},
            ]

        # ── DevOps / Cloud ───────────────────────────────────────────
        elif "DEVOPS" in intent or "CLOUD" in intent:
            plan = [
                {"task": "rewrite_query",  "input": query},
                {"task": "web_search"},
                {"task": "filter",         "input": query},
                {"task": "summarize"},
                {"task": "store_memory"},
            ]

        # ── General / fallback ───────────────────────────────────────
        else:
            plan = [
                {"task": "rewrite_query",  "input": query},
                {"task": "web_search"},
                {"task": "filter",         "input": query},
                {"task": "summarize"},
                {"task": "store_memory"},
            ]

        log("planner.plan", {"steps": [s["task"] for s in plan]})
        return plan
