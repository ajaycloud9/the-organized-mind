from claude_client import call_claude
from prompt_loader import load_prompt, fill_prompt
from seen_lists import format_seen_block


def generate_book(family_prefs: dict, seen: list) -> dict:
    system, template = load_prompt("book.txt")
    ent = family_prefs.get("entertainment", {})
    books = ent.get("books", {})
    prompt = fill_prompt(template, {
        "date": "",
        "book_liked_genres": books.get("liked_genres", []),
        "book_notes": books.get("notes", ""),
        "seen_books": format_seen_block(seen),
    })
    return call_claude(system, prompt, temperature=0.5, max_tokens=800)
