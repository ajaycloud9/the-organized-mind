from claude_client import call_claude
from prompt_loader import load_prompt, fill_prompt
from seen_lists import format_seen_block


def generate_quote(date: str, family_prefs: dict, seen: list) -> dict:
    system, template = load_prompt("quote.txt")
    quote_prefs = family_prefs.get("quote", {})
    prompt = fill_prompt(template, {
        "date": date,
        "quote_sources": quote_prefs.get("sources", []),
        "quote_tone": quote_prefs.get("tone", "grounding and thought-provoking"),
        "quote_exclude": quote_prefs.get("exclude", []),
        "seen_quotes": format_seen_block(seen, limit=90),
    })
    return call_claude(system, prompt, temperature=0.7, max_tokens=400)
