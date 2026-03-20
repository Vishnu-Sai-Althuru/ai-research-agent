

import json
import os
from datetime import datetime
from config.settings import LOG_FILE


def log(event: str, data) -> None:
    """Write a structured JSON log entry."""
    entry = {
        "time":  datetime.now().isoformat(),
        "event": event,
        "data":  data,
    }
    line = json.dumps(entry)
    print(line)

    # Persist to file
    try:
        os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True) if os.path.dirname(LOG_FILE) else None
        with open(LOG_FILE, "a") as f:
            f.write(line + "\n")
    except OSError:
        pass  # never crash the agent due to logging
