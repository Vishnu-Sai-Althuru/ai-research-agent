

import time
from observability.logger import log


class ResearchAgent:
    def __init__(self, planner, executor, short_memory):
        self.planner      = planner
        self.executor     = executor
        self.short_memory = short_memory

    def run(self, query: str) -> str:
        """Plan → Execute → Remember → Return."""
        t0 = time.time()

        # 1. Store user query in short-term memory
        self.short_memory.add(f"USER: {query}")

        # 2. Build execution plan
        print("\n📋 Planning...")
        plan = self.planner.create_plan(query)
        print(f"   Plan: {' → '.join(s['task'] for s in plan)}")

        # 3. Execute all steps
        print("\n⚙️  Executing...")
        result = self.executor.execute(plan)

        # 4. Store agent answer in short-term memory
        self.short_memory.add(f"AGENT: {str(result)[:500]}")

        elapsed = round(time.time() - t0, 2)
        log("agent.run.complete", {
            "query": query,
            "elapsed_sec": elapsed,
            "result_chars": len(str(result)),
        })

        return result
