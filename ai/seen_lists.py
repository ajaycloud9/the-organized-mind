import json
import os

SEEN_DIR = os.path.join(os.path.dirname(__file__), "what-we-like")


def load_seen(topic: str) -> list:
    path = os.path.join(SEEN_DIR, f"{topic}.json")
    try:
        with open(path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def append_seen(topic: str, item: str):
    seen = load_seen(topic)
    if item and item not in seen:
        seen.append(item)
        path = os.path.join(SEEN_DIR, f"{topic}.json")
        with open(path, "w") as f:
            json.dump(seen, f, indent=2)


def format_seen_block(items: list, limit: int | None = None) -> str:
    """Format seen list as bullet points for prompt injection."""
    subset = items[-limit:] if limit else items
    if not subset:
        return "(none yet)"
    return "\n".join(f"- {item}" for item in subset)
