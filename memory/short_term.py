

from config.settings import SHORT_TERM_WINDOW


class ShortTermMemory:
    def __init__(self):
        self.history: list[str] = []

    def add(self, message: str) -> None:
        """Append a message and trim to the sliding window."""
        self.history.append(str(message))
        if len(self.history) > SHORT_TERM_WINDOW * 2:
            self.history = self.history[-(SHORT_TERM_WINDOW * 2):]

    def get_context(self) -> str:
        """Return the last N messages joined as a single string."""
        return "\n".join(self.history[-SHORT_TERM_WINDOW:])

    def clear(self) -> None:
        self.history.clear()
