import json
import os

from helper import chat, add_user_message, add_assistant_message

MOVIES_FILE = "what-we-like/movies.json"


def load_seen_movies(filepath: str) -> list[str]:
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            content = f.read().strip()
            if content:
                return json.loads(content)
    return []


def save_movies(filepath: str, existing: list[str], new_movies: list[str]) -> None:
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    updated = existing + [m for m in new_movies if m not in existing]
    with open(filepath, "w") as f:
        json.dump(updated, f, indent=4)


def build_seen_section(seen_movies: list[str]) -> str:
    if not seen_movies:
        return ""
    seen_list = "\n".join(f"    - {m}" for m in seen_movies)
    return f"""    Already Suggested (do NOT recommend these again):
    <seen_movies>
{seen_list}
    </seen_movies>
"""


def build_prompt(seen_section: str = "") -> str:
    return f"""
    Original Task:
    <task>
    Please recommend 3 great movies to watch. Choose from a variety of genres and eras.
    </task>
    {seen_section}
    Requirements:
    - Each movie must be a real, well-regarded film
    - Vary the genres (e.g. drama, thriller, comedy, sci-fi)
    - Do not repeat any movies from the Already Suggested list
    - Keep descriptions concise (one sentence)

    Output Format:
    Respond ONLY with a valid JSON array. No extra text, no markdown, no explanation.
    Use this structure:
    [
        {{"name": "<Movie Title>", "description": "<One sentence description>"}},
        {{"name": "<Movie Title>", "description": "<One sentence description>"}},
        {{"name": "<Movie Title>", "description": "<One sentence description>"}}
    ]
    """


def get_movie_recommendations(seen_movies: list[str]) -> list[dict]:
    seen_section = build_seen_section(seen_movies)
    prompt = build_prompt(seen_section)

    messages = []
    add_user_message(messages, prompt)
    add_assistant_message(messages, "```json")

    response = chat(messages, stop_sequences=["```"])
    add_assistant_message(messages, response)

    raw = response.content[0].text
    return json.loads(raw.strip())


def main():
    seen_movies = load_seen_movies(MOVIES_FILE)
    recommendations = get_movie_recommendations(seen_movies)

    movie_names = [m["name"] for m in recommendations]
    save_movies(MOVIES_FILE, seen_movies, movie_names)

    print(json.dumps(recommendations, indent=4))


if __name__ == "__main__":
    main()



