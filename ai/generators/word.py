from claude_client import call_claude
from prompt_loader import load_prompt, fill_prompt
from seen_lists import format_seen_block


def generate_word(person: str, date: str, prefs: dict, seen: list) -> dict:
    system, template = load_prompt("word.txt")
    prompt = fill_prompt(template, {
        "name": prefs["name"],
        "date": date,
        "word_style": prefs["learning"]["word_style"],
        "interests": prefs["learning"]["interests"],
        "seen_list": format_seen_block(seen),
    })
    return call_claude(system, prompt, temperature=0.7, max_tokens=600)
