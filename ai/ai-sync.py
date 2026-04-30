#!/usr/bin/env python3
"""
ai-sync.py — Morning AI content generator
Runs at 6:03am via cron (3 minutes after sync.js fires at 6:00am).
Reads data.json (calendar/Fitbit) and preferences/*.json,
calls Claude for all personalised content, writes ai-data.json.
"""

import json
import os
import sys
from datetime import datetime

# Add the ai/ directory to path so all modules resolve correctly
sys.path.insert(0, os.path.dirname(__file__))

from prompt_loader import load_preferences, load_family_preferences
from seen_lists import load_seen, append_seen
from weather import fetch_weather
from generators.quote import generate_quote
from generators.word import generate_word
from generators.focus import generate_focus
from generators.health import generate_health
from generators.signal import generate_signal
from generators.movie import generate_movie
from generators.book import generate_book
from generators.restaurant import generate_restaurant
from generators.paper import generate_papers

OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "output", "ai-data.json")
DATA_JSON_PATH = os.path.join(os.path.dirname(__file__), "..", "dashboard", "data.json")


def load_previous() -> dict:
    try:
        with open(OUTPUT_PATH) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def load_step_data(person: str) -> dict:
    """Read step data written by sync.js 3 minutes earlier."""
    try:
        with open(DATA_JSON_PATH) as f:
            data = json.load(f)
        pd = data.get(person.lower(), {})
        return {
            "today": pd.get("steps", 0),
            "goal": pd.get("steps_goal", 10000),
            "history": pd.get("steps_history", []),
        }
    except (FileNotFoundError, json.JSONDecodeError):
        return {"today": 0, "goal": 10000, "history": []}


def safe_call(fn, fallback_key: str, previous: dict, *args, **kwargs):
    """Call a generator. On failure, return yesterday's content for that key."""
    try:
        result = fn(*args, **kwargs)
        print(f"    OK — {fallback_key}")
        return result
    except Exception as e:
        print(f"    FAILED {fallback_key}: {e}")
        return previous.get(fallback_key, {})


def run():
    today = datetime.now().strftime("%A, %B %d %Y")
    is_monday = datetime.now().weekday() == 0

    print(f"\n{'='*50}")
    print(f"AI sync starting — {today}")
    print(f"{'='*50}")

    previous = load_previous()

    print("Fetching weather...")
    weather = fetch_weather("Campbell+CA")
    print(f"  {weather['temp_f']}°F ({weather['temp_c']}°C), {weather['desc']}")

    print("Loading preferences...")
    ajay_prefs = load_preferences("ajay")
    archana_prefs = load_preferences("archana")
    family_prefs = load_family_preferences()

    output = {
        "generated_at": datetime.now().isoformat(),
        "date": today,
    }

    # ── Role metadata (for Focus tab UI) ──────────────────────────────────────
    for person, prefs in [("ajay", ajay_prefs), ("archana", archana_prefs)]:
        output[f"roles_{person}"] = {
            "current": prefs["career"]["current_role"],
            "next": prefs["career"]["next_level"],
            "future": prefs["career"]["future_level"],
        }

    # ── Word history (rolling last 4 days for sidebar) ─────────────────────────
    for person in ("ajay", "archana"):
        history_key = f"word_history_{person}"
        prev_word = previous.get(f"word_{person}", {})
        old_history = previous.get(history_key, [])
        # Prepend yesterday's word to history, keep max 4
        if prev_word and prev_word.get("word"):
            entry = {
                "word": prev_word["word"],
                "part_of_speech": prev_word.get("part_of_speech", ""),
                "definition": prev_word.get("definition", ""),
            }
            old_history = [entry] + [h for h in old_history if h.get("word") != entry["word"]]
        output[history_key] = old_history[:4]

    # ── Quote (shared household, 1 call) ─────────────────────────────────────
    print("\nGenerating quote...")
    output["quote"] = safe_call(
        generate_quote, "quote", previous,
        today, family_prefs, load_seen("quotes")
    )

    # ── Words (2 calls) ───────────────────────────────────────────────────────
    print("\nGenerating words...")
    for person, prefs in [("ajay", ajay_prefs), ("archana", archana_prefs)]:
        output[f"word_{person}"] = safe_call(
            generate_word, f"word_{person}", previous,
            person, today, prefs, load_seen(f"words-{person}")
        )

    # ── Focus (2 calls) ───────────────────────────────────────────────────────
    print("\nGenerating focus...")
    for person, prefs in [("ajay", ajay_prefs), ("archana", archana_prefs)]:
        output[f"focus_{person}"] = safe_call(
            generate_focus, f"focus_{person}", previous,
            person, today, prefs, load_seen(f"tasks-{person}")
        )

    # ── Health (2 calls) ──────────────────────────────────────────────────────
    print("\nGenerating health...")
    for person, prefs in [("ajay", ajay_prefs), ("archana", archana_prefs)]:
        steps = load_step_data(person)
        output[f"health_{person}"] = safe_call(
            generate_health, f"health_{person}", previous,
            person, prefs, steps, weather
        )

    # ── Signal / news (2 calls, web_search enabled) ───────────────────────────
    print("\nGenerating signal (with web search)...")
    for person, prefs in [("ajay", ajay_prefs), ("archana", archana_prefs)]:
        output[f"signal_{person}"] = safe_call(
            generate_signal, f"signal_{person}", previous,
            person, today, prefs
        )

    # ── Entertainment (3 calls, Monday only) ──────────────────────────────────
    if is_monday:
        print("\nMonday — generating entertainment...")
        output["movie"] = safe_call(
            generate_movie, "movie", previous,
            family_prefs, load_seen("movies")
        )
        output["book"] = safe_call(
            generate_book, "book", previous,
            family_prefs, load_seen("books")
        )
        output["restaurant"] = safe_call(
            generate_restaurant, "restaurant", previous,
            family_prefs, load_seen("restaurants")
        )
        output["papers"] = safe_call(
            generate_papers, "papers", previous,
            family_prefs, load_seen("papers")
        )
    else:
        print("\nNot Monday — reusing last week's entertainment")
        output["movie"] = previous.get("movie", {})
        output["book"] = previous.get("book", {})
        output["restaurant"] = previous.get("restaurant", {})
        output["papers"] = previous.get("papers", [])

    # ── Write output ──────────────────────────────────────────────────────────
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nWritten: {OUTPUT_PATH}")

    # ── Update seen lists (only on success) ───────────────────────────────────
    q = output.get("quote", {})
    if q.get("author") and q.get("quote"):
        append_seen("quotes", f"{q['author']}: {q['quote'][:60]}")

    for person in ["ajay", "archana"]:
        w = output.get(f"word_{person}", {})
        if w.get("word"):
            append_seen(f"words-{person}", w["word"])
        t = output.get(f"focus_{person}", {})
        if t.get("today_task"):
            append_seen(f"tasks-{person}", t["today_task"][:80])

    if is_monday:
        m = output.get("movie", {})
        if m.get("title"):
            append_seen("movies", m["title"])
        b = output.get("book", {})
        if b.get("title"):
            append_seen("books", b["title"])
        r = output.get("restaurant", {})
        if r.get("name"):
            append_seen("restaurants", r["name"])
        for paper in output.get("papers", []):
            if paper.get("arxiv_id"):
                append_seen("papers", paper["arxiv_id"])

    total_keys = len([k for k in output if k not in ("generated_at", "date")])
    print(f"\nDone — {total_keys} content fields written")
    print(f"{'='*50}\n")


if __name__ == "__main__":
    run()
