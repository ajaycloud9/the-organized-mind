import anthropic
import json
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

client = anthropic.Anthropic()
MODEL = os.getenv("MODEL", "claude-sonnet-4-5")

WEB_SEARCH_TOOL = {
    "type": "web_search_20250305",
    "name": "web_search",
    "max_uses": 3,
}


def call_claude(
    system: str,
    prompt: str,
    temperature: float = 0.0,
    max_tokens: int = 1000,
    tools: list | None = None,
) -> dict:
    """Send a prompt to Claude, return parsed JSON."""
    params = {
        "model": MODEL,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "system": system,
        "messages": [{"role": "user", "content": prompt}],
    }
    if tools:
        params["tools"] = tools

    response = client.messages.create(**params)

    text_parts = [b.text for b in response.content if b.type == "text"]
    raw = "".join(text_parts).strip()

    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    return json.loads(raw)
