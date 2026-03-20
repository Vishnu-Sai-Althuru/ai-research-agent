

import json
import os
import time
from config.settings import METRICS_FILE

_DEFAULTS = {
    "requests": 0,
    "failures": 0,
    "rewrite_query_calls": 0,
    "web_search_calls": 0,
    "filter_calls": 0,
    "summarize_calls": 0,
    "store_memory_calls": 0,
}


def load_metrics() -> dict:
    if not os.path.exists(METRICS_FILE):
        return dict(_DEFAULTS)
    try:
        with open(METRICS_FILE, "r") as f:
            data = json.load(f)
        # Ensure all default keys are present
        for k, v in _DEFAULTS.items():
            data.setdefault(k, v)
        return data
    except (json.JSONDecodeError, OSError):
        return dict(_DEFAULTS)


def save_metrics(data: dict) -> None:
    try:
        with open(METRICS_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except OSError:
        pass


def increment(metric: str) -> None:
    """Atomically increment a named counter."""
    data = load_metrics()
    data[metric] = data.get(metric, 0) + 1
    save_metrics(data)


def get_metrics() -> dict:
    """Return current metrics dict (used by dashboard)."""
    return load_metrics()


def reset_metrics() -> None:
    """Reset all counters to zero (useful for testing)."""
    save_metrics(dict(_DEFAULTS))
