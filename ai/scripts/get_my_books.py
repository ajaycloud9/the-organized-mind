import json
import os

from helper import chat, add_user_message, add_assistant_message

BOOKS_FILE = "what-we-like/books.json"


def load_seen_books(filepath: str) -> list[str]:
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            content = f.read().strip()
            if content:
                return json.loads(content)
    return []


def save_books(filepath: str, existing: list[str], new_books: list[str]) -> None:
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    updated = existing + [b for b in new_books if b not in existing]
    with open(filepath, "w") as f:
        json.dump(updated, f, indent=4)


def build_seen_section(seen_books: list[str]) -> str:
    if not seen_books:
        return ""
    seen_list = "\n".join(f"    - {b}" for b in seen_books)
    return f"""    Already Suggested (do NOT recommend these again):
    <seen_books>
{seen_list}
    </seen_books>
"""


def build_prompt(seen_section: str = "") -> str:
    return f"""
    Original Task:
    <task>
    Please recommend 3 great books to read. Choose from a variety of genres and eras.
    </task>
    {seen_section}
    Requirements:
    - Each book must be a real, well-regarded title
    - Vary the genres (e.g. fiction, non-fiction, sci-fi, history, self-help)
    - Include the author's name
    - Do not repeat any books from the Already Suggested list
    - Keep descriptions concise (one sentence)

    Output Format:
    Respond ONLY with a valid JSON array. No extra text, no markdown, no explanation.
    Use this structure:
    [
        {{"name": "<Book Title>", "author": "<Author Name>", "description": "<One sentence description>"}},
        {{"name": "<Book Title>", "author": "<Author Name>", "description": "<One sentence description>"}},
        {{"name": "<Book Title>", "author": "<Author Name>", "description": "<One sentence description>"}}
    ]
    """


def get_book_recommendations(seen_books: list[str]) -> list[dict]:
    seen_section = build_seen_section(seen_books)
    prompt = build_prompt(seen_section)

    messages = []
    add_user_message(messages, prompt)
    add_assistant_message(messages, "```json")

    response = chat(messages, stop_sequences=["```"])
    add_assistant_message(messages, response)

    raw = response.content[0].text
    return json.loads(raw.strip())


def main():
    seen_books = load_seen_books(BOOKS_FILE)
    recommendations = get_book_recommendations(seen_books)

    book_names = [b["name"] for b in recommendations]
    save_books(BOOKS_FILE, seen_books, book_names)

    print(json.dumps(recommendations, indent=4))


if __name__ == "__main__":
    main()
