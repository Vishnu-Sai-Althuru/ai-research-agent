

import time
from observability.metrics import increment
from observability.logger import log
from config.settings import MAX_RETRIES, RETRY_DELAY_SEC


def _ensure_str(value) -> str:
    """
    Defensive conversion: if a tool accidentally returns list/dict,
    convert to string so downstream text tools never crash.
    """
    if isinstance(value, list):
        parts = []
        for item in value:
            if isinstance(item, dict):
                parts.append(f"{item.get('title','')} {item.get('body','')}".strip())
            else:
                parts.append(str(item))
        return "\n\n".join(parts)
    if isinstance(value, dict):
        return str(value)
    return str(value) if value is not None else ""


class Executor:
    def __init__(self, tools: dict, memory, llm):
        self.tools  = tools
        self.memory = memory
        self.llm    = llm

    # ─────────────────────────────────────────────────────────────────
    def execute(self, plan: list[dict]) -> str:
        """
        Walk through every step in `plan`.
        Each step is retried up to MAX_RETRIES times on failure.
        Returns the final data string (the agent's answer).
        """
        data = ""
        increment("requests")

        for step in plan:
            task = step.get("task", "unknown")

            for attempt in range(MAX_RETRIES):
                try:
                    data = self._run_step(task, step, data)
                    increment(f"{task}_calls")
                    log("executor.step.ok", {
                        "task": task,
                        "attempt": attempt + 1,
                        "output_preview": data[:120],
                    })
                    break  # success → next step

                except Exception as exc:
                    log("executor.step.error", {
                        "task": task,
                        "attempt": attempt + 1,
                        "error": str(exc),
                    })
                    print(f"  ⚠️  [{task}] attempt {attempt+1} failed: {exc}")
                    time.sleep(RETRY_DELAY_SEC)

                    if attempt == MAX_RETRIES - 1:
                        increment("failures")
                        print(f"  ❌ [{task}] gave up after {MAX_RETRIES} retries")

        return data

    # ─────────────────────────────────────────────────────────────────
    def _run_step(self, task: str, step: dict, data: str) -> str:
        """Dispatch a single task step and return the updated data string."""

        print(f"\n  ➡️  Task: {task}")

        # ── QUERY REWRITE ─────────────────────────────────────────────
        if task == "rewrite_query":
            original = step.get("input", data)
            rewritten = self.tools["rewrite"](self.llm, original)

            # Fallback: if rewrite is empty or too short, keep original
            if not rewritten or len(rewritten.strip()) < 3:
                print("     ⚠️  Rewrite failed → keeping original query")
                rewritten = original

            print(f"     Rewritten: '{rewritten}'")
            return rewritten.strip()

        # ── WEB SEARCH ───────────────────────────────────────────────
        elif task == "web_search":
            query = data or step.get("input", "")
            if not query:
                raise ValueError("web_search: empty query")

            print(f"     Searching: '{query}'")
            result = self.tools["web"](query)
            result = _ensure_str(result)         # defensive guard

            if not result:
                raise ValueError("web_search returned empty result")
            print(f"     Got {len(result)} chars of search results")
            return result

        # ── RAG RETRIEVE ─────────────────────────────────────────────
        elif task == "rag_retrieve":
            query = step.get("input", data)
            rag_context = self.memory.retrieve(query)
            if rag_context:
                # Prepend RAG context to current data so filter sees both
                print(f"     RAG retrieved {len(rag_context)} chars from long-term memory")
                return rag_context + "\n\n" + data
            print("     RAG: no relevant memory found (first run is normal)")
            return data

        # ── FILTER ───────────────────────────────────────────────────
        elif task == "filter":
            query = step.get("input", "")
            filtered = self.tools["filter"](self.llm, query, data)
            filtered = _ensure_str(filtered)
            print(f"     Filtered to {len(filtered)} chars")
            return filtered if filtered.strip() else data  # fallback

        # ── SUMMARIZE ────────────────────────────────────────────────
        elif task == "summarize":
            summary = self.tools["summarize"](self.llm, data)
            summary = _ensure_str(summary)
            print(f"     Summary: {summary[:100]}...")
            return summary

        # ── STORE MEMORY ─────────────────────────────────────────────
        elif task == "store_memory":
            # BUG FIX: store only the final summarized answer, not raw search dumps
            self.memory.store(data)
            print(f"     Stored {len(data)} chars to long-term memory")
            return data  # pass-through unchanged

        else:
            raise ValueError(f"Unknown task: '{task}'")
