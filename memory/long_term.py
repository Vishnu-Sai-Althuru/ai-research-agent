

from tools.rag import add_to_rag, query_rag, get_store_size
from observability.logger import log


class LongTermMemory:
    def store(self, text: str) -> None:
        """Add text to the long-term vector store."""
        try:
            if text and text.strip():
                add_to_rag(text.strip())
                log("memory.store", {"chars": len(text), "store_size": get_store_size()})
        except Exception as e:
            log("memory.store.error", {"error": str(e)})

    def retrieve(self, query: str) -> str:
        """Retrieve relevant context for a query from the vector store."""
        try:
            result = query_rag(query)
            log("memory.retrieve", {"query": query, "found_chars": len(result)})
            return result
        except Exception as e:
            log("memory.retrieve.error", {"error": str(e)})
            return ""

    def size(self) -> int:
        return get_store_size()
