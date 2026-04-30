import json

from claude_client import call_claude
from prompt_loader import load_prompt, fill_prompt
from seen_lists import format_seen_block


def generate_focus(person: str, date: str, prefs: dict, seen: list) -> dict:
    system, template = load_prompt("focus.txt")
    career = prefs["career"]
    prompt = fill_prompt(template, {
        "name": prefs["name"],
        "date": date,
        "current_role": career["current_role"],
        "domain": career.get("domain", "software engineering"),
        "level": career.get("level", "Senior"),
        "next_level": career["next_level"],
        "future_level": career["future_level"],
        "skills_to_learn": career.get("skills_to_learn", []),
        "resume_json": json.dumps(career.get("resume", {}), indent=2),
        "seen_tasks": format_seen_block(seen, limit=30),
    })
    return call_claude(system, prompt, temperature=0.0, max_tokens=1200)
