from claude_client import call_claude
from prompt_loader import load_prompt, fill_prompt
from seen_lists import format_seen_block


def generate_movie(family_prefs: dict, seen: list) -> dict:
    system, template = load_prompt("movie.txt")
    ent = family_prefs.get("entertainment", {})
    movies = ent.get("movies", {})
    prompt = fill_prompt(template, {
        "date": "",
        "movie_liked_genres": movies.get("liked_genres", []),
        "movie_disliked_genres": movies.get("disliked_genres", []),
        "movie_preferred_languages": movies.get("preferred_languages", ["English"]),
        "movie_streaming": movies.get("streaming_services", []),
        "movie_notes": movies.get("notes", ""),
        "seen_movies": format_seen_block(seen),
    })
    return call_claude(system, prompt, temperature=0.5, max_tokens=800)
