# The Organized Mind — Implementation Guide

> **This is the build document.** The design plan (`organized-mind-dashboard-plan.md`) tells you WHAT to build and WHY. This document tells you HOW to build it, in what order, and how to validate each step before moving to the next.

---

## Table of Contents

1. [Architecture Principles for the Codebase](#1-architecture-principles)
2. [Final Project Structure](#2-final-project-structure)
3. [Phase 1 — Data Foundation](#3-phase-1--data-foundation)
4. [Phase 2 — Prompt Library](#4-phase-2--prompt-library)
5. [Phase 3 — AI Sync Engine](#5-phase-3--ai-sync-engine)
6. [Phase 4 — Dashboard Shell](#6-phase-4--dashboard-shell)
7. [Phase 5 — Tab Modules (one at a time)](#7-phase-5--tab-modules)
8. [Phase 6 — Integration & Auto-behaviour](#8-phase-6--integration--auto-behaviour)
9. [Phase 7 — Device Testing & Polish](#9-phase-7--device-testing--polish)
10. [Validation Checklist](#10-validation-checklist)

---

## 1. Architecture Principles

Before writing any code, these four rules must govern every file and folder decision.

### Rule 1: Each tab is an independent module
Every tab — Home, Words, Focus, Health, Together, Signal — has its own prompt file, its own renderer, and its own section of `ai-data.json`. Changing the Words tab should never risk breaking the Signal tab. This means:
- Each tab's HTML rendering is a separate function
- Each tab's prompt is a separate file
- Each tab's JSON output schema is documented inline in the prompt file
- The main `dashboard.html` imports and mounts tab modules, but contains no tab-specific logic

### Rule 2: Prompts are text files, not buried in Python
Every Claude prompt lives as a standalone `.txt` file in `ai/prompts/`. This means prompts can be edited, reviewed, and versioned without touching any Python code. The Python script reads them, injects variables, and sends them to Claude.

### Rule 3: Preferences are the single source of truth
All personalisation reads from `ai/preferences/*.json`. No hardcoded names, locations, skills, or interests anywhere in code. If Ajay changes jobs, updating one JSON file updates every tab.

### Rule 4: Every step has a validation checkpoint
No task in this guide ends with "do the thing." Every task ends with a concrete command you can run or a condition you can check to confirm the step worked before moving on.

---

## 2. Final Project Structure

```
the-organized-mind/
│
├── ai/
│   ├── ai-sync.py                  # Main orchestrator — runs at 6:03am
│   ├── claude_client.py             # Shared Claude SDK wrapper
│   ├── weather.py                   # Weather fetch utility
│   ├── seen_lists.py                # Deduplication read/write utility
│   │
│   ├── preferences/                 # ← All personalisation lives here
│   │   ├── ajay.json
│   │   ├── archana.json
│   │   └── family.json
│   │
│   ├── prompts/                     # ← All Claude prompts live here
│   │   ├── quote.txt
│   │   ├── word.txt
│   │   ├── focus.txt
│   │   ├── health.txt
│   │   ├── signal.txt
│   │   ├── movie.txt
│   │   ├── book.txt
│   │   └── restaurant.txt
│   │
│   ├── what-we-like/                # ← Seen lists (deduplication memory)
│   │   ├── words-ajay.json
│   │   ├── words-archana.json
│   │   ├── tasks-ajay.json
│   │   ├── tasks-archana.json
│   │   ├── quotes.json
│   │   ├── movies.json
│   │   ├── books.json
│   │   └── restaurants.json
│   │
│   ├── output/                      # ← Generated AI content
│   │   └── ai-data.json
│   │
│   ├── pyproject.toml
│   └── .env                         # ANTHROPIC_API_KEY
│
├── dashboard/
│   ├── server.js                    # Express server (existing)
│   ├── sync.js                      # Calendar + Fitbit sync (existing)
│   │
│   ├── public/
│   │   ├── index.html               # Dashboard shell — mounts tab modules
│   │   │
│   │   ├── tabs/                    # ← Each tab is a standalone JS module
│   │   │   ├── home.js              # Quote of the day renderer
│   │   │   ├── words.js             # Word of the day renderer
│   │   │   ├── focus.js             # Career path renderer
│   │   │   ├── health.js            # Health + exercise renderer
│   │   │   ├── together.js          # Movie / Book / Restaurant renderer
│   │   │   └── signal.js            # News signal renderer
│   │   │
│   │   ├── components/              # ← Shared UI pieces
│   │   │   ├── header.js            # Clock + weather + avatars
│   │   │   ├── nav.js               # Tab bar + auto-switch logic
│   │   │   └── person-switcher.js   # Ajay / Archana toggle (reused by 4 tabs)
│   │   │
│   │   ├── css/
│   │   │   ├── tokens.css           # Design tokens (colours, spacing, fonts)
│   │   │   ├── layout.css           # Shell grid, header, nav
│   │   │   └── cards.css            # Card styles shared across tabs
│   │   │
│   │   ├── ajay.png
│   │   └── archana.png
│   │
│   ├── package.json
│   └── .env
│
└── home-automation/                 # Existing Pi/kiosk docs (no change)
```

### Why this structure matters

**Prompts are files, not strings.** `ai/prompts/word.txt` can be opened, edited, and tested in isolation. You never grep through Python to find a prompt. You open the folder.

**Tabs are modules, not sections of one giant HTML file.** Each `tabs/*.js` file exports a `render(data)` function that receives its slice of `ai-data.json` and returns DOM elements. The shell (`index.html`) calls `render()` for whichever tab is active. To change the Words tab, you edit `tabs/words.js` and nothing else.

**Seen-lists are separate from preferences.** Preferences are what you like. Seen-lists are what Claude has already suggested. They grow over time. They are append-only. Never edit seen-lists by hand.

---

## 3. Phase 1 — Data Foundation

> **Goal:** All JSON files exist, are valid, and contain real data. No code yet.

### Task 1.1 — Create preferences/ajay.json

Fill in with real data. Every field that says TODO must be replaced.

```json
{
  "name": "Ajay",
  "initials": "AJ",
  "color": "green",
  "timezone": "America/Los_Angeles",
  "location": "Campbell, CA",

  "career": {
    "current_role": "TODO — exact title",
    "company": "TODO — company name or type",
    "level": "Senior",
    "next_level": "Staff Engineer",
    "future_level": "Principal / Architect",
    "domain": "TODO — e.g. Networking infrastructure",
    "skills_current": ["TODO", "TODO", "TODO"],
    "skills_to_learn": ["TODO", "TODO", "TODO", "TODO"],
    "resume": {
      "summary": "TODO — 2-3 sentence career summary",
      "experience": [
        {"role": "TODO", "company": "TODO", "years": "TODO", "highlights": ["TODO"]},
        {"role": "TODO", "company": "TODO", "years": "TODO", "highlights": ["TODO"]}
      ],
      "education": [
        {"degree": "TODO", "school": "TODO", "year": "TODO"}
      ],
      "certifications": ["TODO"]
    }
  },

  "learning": {
    "word_style": "TODO — e.g. mix of uncommon, practical, and philosophical",
    "interests": ["TODO", "TODO", "TODO"]
  },

  "news_signals": {
    "domains": ["TODO", "TODO", "TODO"],
    "exclude": ["politics", "crime", "celebrity news", "sports"],
    "tone": "opportunity and insight, not anxiety"
  },

  "health": {
    "steps_goal": 10000,
    "device": "fitbit",
    "available_nearby": [
      "TODO — list real gyms, parks, trails, home equipment in Campbell/San Jose",
      "e.g. Los Gatos Creek Trail (10 min walk)",
      "e.g. 24 Hour Fitness Campbell (0.5 miles)",
      "e.g. Home dumbbells + yoga mat (at home)"
    ],
    "exercise_preferences": ["TODO", "TODO"],
    "avoid": [],
    "typical_available_time": "morning before 9am"
  }
}
```

**Validation:** `python3 -c "import json; json.load(open('ai/preferences/ajay.json')); print('OK')"`

### Task 1.2 — Create preferences/archana.json

Same structure as above. Fill with Archana's real data.

**Validation:** `python3 -c "import json; json.load(open('ai/preferences/archana.json')); print('OK')"`

### Task 1.3 — Create preferences/family.json

```json
{
  "members": ["Ajay", "Archana"],
  "location": "Campbell, CA",
  "family_city_india": "Varanasi, India",

  "entertainment": {
    "movies": {
      "liked_genres": ["TODO"],
      "disliked_genres": ["TODO"],
      "preferred_languages": ["English", "Hindi"],
      "streaming_services": ["TODO"],
      "notes": "TODO — what kind of films you enjoy as a couple"
    },
    "books": {
      "liked_genres": ["TODO"],
      "notes": "TODO"
    },
    "restaurants": {
      "area": "Campbell / San Jose / South Bay, CA",
      "cuisines_liked": ["TODO"],
      "budget": "$$-$$$",
      "notes": "TODO"
    }
  },

  "quote": {
    "sources": ["Stoic philosophers", "scientists", "authors", "technologists", "poets", "ancient wisdom"],
    "tone": "grounding, motivating, thought-provoking",
    "exclude": ["religious proselytising", "political figures", "motivational poster clichés"]
  }
}
```

**Validation:** `python3 -c "import json; json.load(open('ai/preferences/family.json')); print('OK')"`

### Task 1.4 — Create all empty seen-list files

```bash
cd ai/what-we-like/
echo "[]" > words-ajay.json
echo "[]" > words-archana.json
echo "[]" > tasks-ajay.json
echo "[]" > tasks-archana.json
echo "[]" > quotes.json
echo "[]" > restaurants.json
# movies.json and books.json already exist — validate them
python3 -c "import json; json.load(open('movies.json')); json.load(open('books.json')); print('OK')"
```

**Validation:** Every file returns valid JSON when opened. `ls what-we-like/` shows 8 files.

### Task 1.5 — Create .env with API key

```bash
echo "ANTHROPIC_API_KEY=sk-ant-..." > ai/.env
```

**Validation:** `python3 -c "from dotenv import load_dotenv; load_dotenv('ai/.env'); import os; assert os.getenv('ANTHROPIC_API_KEY').startswith('sk-ant'); print('OK')"`

---

## 4. Phase 2 — Prompt Library

> **Goal:** Every prompt file exists as standalone .txt. Each can be read, reviewed, and tested independently. No Python needed for this phase.

### Prompt file convention

Each `.txt` file uses `{{variable}}` placeholders that `ai-sync.py` will replace at runtime.

```
ai/prompts/word.txt

---
SYSTEM: You are a vocabulary tutor for an adult professional.
---

Choose ONE English word for {{name}} today ({{date}}).

Their style preference: {{word_style}}
Their interests: {{interests}}

Already seen words (DO NOT repeat any of these):
{{seen_list}}

The word should be:
- Genuinely useful in conversation or writing
- Not obscure to the point of unusable
- Not already common knowledge for an educated adult

Return ONLY a valid JSON object. No markdown, no explanation.
{
  "word": "string",
  "part_of_speech": "string",
  "definition": "string (2-3 sentences, plain language)",
  "example_1": "string (real-life usage sentence)",
  "example_2": "string (different context)",
  "synonyms": ["string", "string", "string"],
  "antonyms": ["string", "string"]
}
```

### Task 2.1 — Create ai/prompts/quote.txt

| Variable | Source |
|---|---|
| `{{date}}` | Generated at runtime |
| `{{quote_sources}}` | `family.json → quote.sources` |
| `{{quote_exclude}}` | `family.json → quote.exclude` |
| `{{quote_tone}}` | `family.json → quote.tone` |
| `{{seen_quotes}}` | `what-we-like/quotes.json` (last 90 entries) |

Output schema:
```json
{"quote": "", "author": "", "author_context": "", "domain": "", "why_today": ""}
```

**Validation:** Read the file aloud. Does it make sense as instructions? Are all `{{variables}}` documented?

### Task 2.2 — Create ai/prompts/word.txt

| Variable | Source |
|---|---|
| `{{name}}` | `preferences/[person].json → name` |
| `{{date}}` | Runtime |
| `{{word_style}}` | `preferences/[person].json → learning.word_style` |
| `{{interests}}` | `preferences/[person].json → learning.interests` (joined) |
| `{{seen_list}}` | `what-we-like/words-[person].json` |

Output schema:
```json
{"word": "", "part_of_speech": "", "definition": "", "example_1": "", "example_2": "", "synonyms": [], "antonyms": []}
```

**Validation:** Same as above.

### Task 2.3 — Create ai/prompts/focus.txt

| Variable | Source |
|---|---|
| `{{name}}` | Preferences |
| `{{date}}` | Runtime |
| `{{current_role}}` | `career.current_role` |
| `{{next_level}}` | `career.next_level` |
| `{{future_level}}` | `career.future_level` |
| `{{domain}}` | `career.domain` |
| `{{skills_to_learn}}` | `career.skills_to_learn` (joined) |
| `{{resume_json}}` | `career.resume` (JSON stringified) |
| `{{seen_tasks}}` | `what-we-like/tasks-[person].json` (last 30) |

Output schema:
```json
{
  "current_skills": [],
  "next_skills": [],
  "today_task": "",
  "today_task_context": "",
  "possibility_headline": "",
  "possibility_sub": ""
}
```

### Task 2.4 — Create ai/prompts/health.txt

| Variable | Source |
|---|---|
| `{{name}}` | Preferences |
| `{{location}}` | Preferences |
| `{{weather_temp}}` | `weather.py` fetch result |
| `{{weather_desc}}` | `weather.py` fetch result |
| `{{steps_today}}` | `data.json` via `seen_lists.py` |
| `{{steps_goal}}` | `health.steps_goal` |
| `{{steps_7day}}` | `data.json` step history array |
| `{{available_nearby}}` | `health.available_nearby` (joined) |
| `{{exercise_prefs}}` | `health.exercise_preferences` (joined) |
| `{{avoid}}` | `health.avoid` (joined) |
| `{{available_time}}` | `health.typical_available_time` |

Output schema:
```json
{
  "observation": "",
  "observation_sub": "",
  "primary": {
    "name": "", "type_label": "", "type_category": "",
    "duration": "", "est_steps": "", "effort": "",
    "description": "", "why_today": ""
  },
  "alternative": {
    "name": "", "type_label": "", "type_category": "",
    "duration": "", "est_steps": "", "effort": "",
    "description": "", "why_today": ""
  }
}
```

### Task 2.5 — Create ai/prompts/signal.txt

**Important:** This prompt uses `web_search` tool. Include instruction for Claude to search before composing stories.

| Variable | Source |
|---|---|
| `{{name}}` | Preferences |
| `{{date}}` | Runtime |
| `{{signal_domains}}` | `news_signals.domains` (joined) |
| `{{signal_exclude}}` | `news_signals.exclude` (joined) |
| `{{signal_tone}}` | `news_signals.tone` |
| `{{role_context}}` | `career.current_role + career.domain` |

Output schema:
```json
[
  {"headline": "", "source": "", "summary": "", "why_it_matters": "", "category": "", "domain_tag": ""},
  {"headline": "", "source": "", "summary": "", "why_it_matters": "", "category": "", "domain_tag": ""},
  {"headline": "", "source": "", "summary": "", "why_it_matters": "", "category": "", "domain_tag": ""}
]
```

### Task 2.6 — Create ai/prompts/movie.txt, book.txt, restaurant.txt

One file per entertainment type. Each reads from `family.json` preferences and the corresponding seen-list.

| File | Seen list | Refresh |
|---|---|---|
| `movie.txt` | `movies.json` | Weekly (Monday) |
| `book.txt` | `books.json` | Weekly (Monday) |
| `restaurant.txt` | `restaurants.json` | Weekly (Monday) |

**Validation for all prompts:** `ls ai/prompts/` shows 8 `.txt` files. Each file has clearly marked `{{variables}}` and a documented JSON output schema at the bottom.

---

## 5. Phase 3 — AI Sync Engine

> **Goal:** `ai-sync.py` runs successfully, generates `ai-data.json`, and every field is valid.

### Task 3.1 — Create ai/claude_client.py

This is the shared wrapper. Every other module imports from here.

```python
# ai/claude_client.py

import anthropic
import json
import os
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()
MODEL = os.getenv("MODEL", "claude-sonnet-4-5")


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
```

**Validation:**
```bash
cd ai && uv run python -c "
from claude_client import call_claude
result = call_claude(
    system='You are a test assistant.',
    prompt='Return JSON: {\"status\": \"ok\"}',
    temperature=0.0, max_tokens=100
)
assert result['status'] == 'ok'
print('Claude client works:', result)
"
```

### Task 3.2 — Create ai/weather.py

```python
# ai/weather.py

import json
import urllib.request


def fetch_weather(city: str = "Campbell+CA") -> dict:
    """Fetch current weather. Returns safe defaults on failure."""
    try:
        url = f"https://wttr.in/{city}?format=j1"
        data = json.loads(urllib.request.urlopen(url, timeout=10).read())
        c = data["current_condition"][0]
        return {
            "temp_f": c["temp_F"],
            "temp_c": c["temp_C"],
            "desc": c["weatherDesc"][0]["value"],
        }
    except Exception as e:
        print(f"Weather fetch failed: {e}")
        return {"temp_f": "?", "temp_c": "?", "desc": "unknown"}
```

**Validation:**
```bash
uv run python -c "from weather import fetch_weather; print(fetch_weather())"
# Should print something like: {'temp_f': '62', 'temp_c': '17', 'desc': 'Partly cloudy'}
```

### Task 3.3 — Create ai/seen_lists.py

```python
# ai/seen_lists.py

import json
import os

SEEN_DIR = "what-we-like"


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
```

**Validation:**
```bash
uv run python -c "
from seen_lists import load_seen, append_seen, format_seen_block
print('movies:', len(load_seen('movies')))
print('words-ajay:', len(load_seen('words-ajay')))
print('format:', format_seen_block(['test1', 'test2']))
print('OK')
"
```

### Task 3.4 — Create ai/prompt_loader.py

This is the bridge between prompt .txt files and Python.

```python
# ai/prompt_loader.py

import json
import os

PROMPTS_DIR = "prompts"
PREFS_DIR = "preferences"


def load_prompt(filename: str) -> tuple[str, str]:
    """Load a prompt file. Returns (system_message, user_prompt).
    
    File format:
    ---
    SYSTEM: Your system message here
    ---
    The user prompt with {{variables}} here.
    """
    path = os.path.join(PROMPTS_DIR, filename)
    with open(path) as f:
        content = f.read()

    if content.startswith("---"):
        parts = content.split("---", 2)
        system_block = parts[1].strip()
        system = system_block.replace("SYSTEM:", "").strip()
        user_prompt = parts[2].strip()
    else:
        system = ""
        user_prompt = content.strip()

    return system, user_prompt


def fill_prompt(template: str, variables: dict) -> str:
    """Replace {{key}} placeholders with values from the variables dict."""
    result = template
    for key, value in variables.items():
        if isinstance(value, list):
            value = ", ".join(str(v) for v in value)
        elif isinstance(value, dict):
            value = json.dumps(value, indent=2)
        result = result.replace(f"{{{{{key}}}}}", str(value))
    return result


def load_preferences(person: str) -> dict:
    path = os.path.join(PREFS_DIR, f"{person}.json")
    with open(path) as f:
        return json.load(f)


def load_family_preferences() -> dict:
    path = os.path.join(PREFS_DIR, "family.json")
    with open(path) as f:
        return json.load(f)
```

**Validation:**
```bash
uv run python -c "
from prompt_loader import load_prompt, fill_prompt
system, prompt = load_prompt('word.txt')
filled = fill_prompt(prompt, {'name': 'Ajay', 'date': 'Wednesday', 'word_style': 'test', 'interests': 'tech', 'seen_list': 'none'})
assert '{{' not in filled, f'Unfilled variable found: {filled}'
print('Prompt loader works')
print('System:', system[:60], '...')
print('Prompt:', filled[:100], '...')
"
```

### Task 3.5 — Create ai/generators/ (one file per tab)

Each generator is a single function that builds the prompt, calls Claude, and returns the result.

```
ai/generators/
├── __init__.py
├── quote.py          # generate_quote(date, family_prefs, seen) -> dict
├── word.py           # generate_word(person, date, prefs, seen) -> dict
├── focus.py          # generate_focus(person, date, prefs, seen) -> dict
├── health.py         # generate_health(person, prefs, steps, weather) -> dict
├── signal.py         # generate_signal(person, date, prefs) -> dict
├── movie.py          # generate_movie(family_prefs, seen) -> dict
├── book.py           # generate_book(family_prefs, seen) -> dict
└── restaurant.py     # generate_restaurant(family_prefs, seen) -> dict
```

Example — `ai/generators/word.py`:
```python
# ai/generators/word.py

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
```

Each generator follows this exact pattern: load prompt → fill variables → call Claude → return dict.

**Validation (per generator):**
```bash
# Test word generator in isolation
uv run python -c "
from generators.word import generate_word
from prompt_loader import load_preferences
from seen_lists import load_seen

prefs = load_preferences('ajay')
seen = load_seen('words-ajay')
result = generate_word('ajay', 'Wednesday, April 30 2026', prefs, seen)
print(result)
assert 'word' in result
assert 'definition' in result
assert 'example_1' in result
print('Word generator OK')
"
```

> **Repeat this validation for every generator before proceeding to Task 3.6.** Each must produce valid JSON with the expected schema.

### Task 3.6 — Create ai/ai-sync.py (orchestrator)

This file imports generators and orchestrates the full morning run.

```python
# ai/ai-sync.py

import json
import os
from datetime import datetime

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

OUTPUT_PATH = "output/ai-data.json"


def load_previous() -> dict:
    try:
        with open(OUTPUT_PATH) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def load_step_data(person: str) -> dict:
    try:
        with open("../dashboard/public/data.json") as f:
            data = json.load(f)
        pd = data.get(person.lower(), {})
        return {
            "today": pd.get("steps", 0),
            "goal": pd.get("steps_goal", 10000),
            "history": pd.get("steps_history", []),
        }
    except (FileNotFoundError, json.JSONDecodeError):
        return {"today": 0, "goal": 10000, "history": []}


def safe_call(fn, fallback_key: str, previous: dict, *args, **kwargs) -> dict:
    try:
        return fn(*args, **kwargs)
    except Exception as e:
        print(f"  FAILED {fallback_key}: {e}")
        return previous.get(fallback_key, {})


def run():
    today = datetime.now().strftime("%A, %B %d %Y")
    previous = load_previous()
    weather = fetch_weather("Campbell+CA")
    ajay_prefs = load_preferences("ajay")
    archana_prefs = load_preferences("archana")
    family_prefs = load_family_preferences()

    print(f"Starting AI sync — {today}")
    print(f"Weather: {weather['temp_f']}°F, {weather['desc']}")

    output = {
        "generated_at": datetime.now().isoformat(),
        "date": today,
    }

    # ── Yesterday's words (for spaced repetition flash) ──
    output["yesterday_word_ajay"] = previous.get("word_ajay", {})
    output["yesterday_word_archana"] = previous.get("word_archana", {})

    # ── Quote (shared) ──
    print("  Generating quote...")
    output["quote"] = safe_call(
        generate_quote, "quote", previous,
        today, family_prefs, load_seen("quotes")
    )

    # ── Words (per person) ──
    for person, prefs in [("ajay", ajay_prefs), ("archana", archana_prefs)]:
        print(f"  Generating word for {person}...")
        output[f"word_{person}"] = safe_call(
            generate_word, f"word_{person}", previous,
            person, today, prefs, load_seen(f"words-{person}")
        )

    # ── Focus (per person) ──
    for person, prefs in [("ajay", ajay_prefs), ("archana", archana_prefs)]:
        print(f"  Generating focus for {person}...")
        output[f"focus_{person}"] = safe_call(
            generate_focus, f"focus_{person}", previous,
            person, today, prefs, load_seen(f"tasks-{person}")
        )

    # ── Health (per person) ──
    for person, prefs in [("ajay", ajay_prefs), ("archana", archana_prefs)]:
        print(f"  Generating health for {person}...")
        steps = load_step_data(person)
        output[f"health_{person}"] = safe_call(
            generate_health, f"health_{person}", previous,
            person, prefs, steps, weather
        )

    # ── Signal (per person) ──
    for person, prefs in [("ajay", ajay_prefs), ("archana", archana_prefs)]:
        print(f"  Generating signal for {person}...")
        output[f"signal_{person}"] = safe_call(
            generate_signal, f"signal_{person}", previous,
            person, today, prefs
        )

    # ── Entertainment (weekly, Monday only) ──
    if datetime.now().weekday() == 0:
        print("  Monday — generating entertainment...")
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
    else:
        print("  Not Monday — reusing entertainment from last week")
        output["movie"] = previous.get("movie", {})
        output["book"] = previous.get("book", {})
        output["restaurant"] = previous.get("restaurant", {})

    # ── Write output ──
    os.makedirs("output", exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        json.dump(output, f, indent=2)

    # ── Update seen lists (only for successful calls) ──
    if output.get("quote", {}).get("author"):
        q = output["quote"]
        append_seen("quotes", f"{q['author']}: {q['quote'][:50]}")
    for person in ["ajay", "archana"]:
        w = output.get(f"word_{person}", {})
        if w.get("word"):
            append_seen(f"words-{person}", w["word"])
        t = output.get(f"focus_{person}", {})
        if t.get("today_task"):
            append_seen(f"tasks-{person}", t["today_task"][:80])

    if datetime.now().weekday() == 0:
        m = output.get("movie", {})
        if m.get("title"):
            append_seen("movies", m["title"])
        b = output.get("book", {})
        if b.get("title"):
            append_seen("books", b["title"])
        r = output.get("restaurant", {})
        if r.get("name"):
            append_seen("restaurants", r["name"])

    print(f"  Done. {len(output)} fields written to {OUTPUT_PATH}")


if __name__ == "__main__":
    run()
```

**Validation:**
```bash
cd ai && uv run python ai-sync.py

# Confirm output:
python3 -c "
import json
data = json.load(open('output/ai-data.json'))
required = ['quote', 'word_ajay', 'word_archana', 'focus_ajay', 'focus_archana',
            'health_ajay', 'health_archana', 'signal_ajay', 'signal_archana',
            'movie', 'book', 'restaurant', 'yesterday_word_ajay', 'yesterday_word_archana']
for key in required:
    assert key in data, f'Missing key: {key}'
    print(f'  {key}: {\"OK\" if data[key] else \"EMPTY (fallback used)\"}'  )
print('ai-data.json is valid')
"
```

---

## 6. Phase 4 — Dashboard Shell

> **Goal:** `index.html` loads, shows the header and nav tabs, and can switch between empty tab panels.

### Task 4.1 — Create dashboard/public/css/tokens.css

All design tokens from the plan. One file, no duplicates.

```css
:root {
  --bg:       #faf9f5;
  --surface:  #f0eee6;
  --surface2: #e8e6dc;
  --text:     #141413;
  --text2:    #3d3d3a;
  --muted:    #5e5d59;
  --subtle:   #888780;
  --hairline: #d1cfc5;
  --accent:   #c6613f;
  --ajay:     #1D9E75;
  --archana:  #378ADD;
}
```

### Task 4.2 — Create dashboard/public/index.html (shell only)

Tab content areas are empty `<div>` elements. Each tab module will render into its own container.

```html
<div id="tab-home" class="tab-panel"></div>
<div id="tab-words" class="tab-panel"></div>
<div id="tab-focus" class="tab-panel"></div>
<div id="tab-health" class="tab-panel"></div>
<div id="tab-together" class="tab-panel"></div>
<div id="tab-signal" class="tab-panel"></div>
```

### Task 4.3 — Create dashboard/public/components/nav.js

Tab switching logic + auto-tab schedule. Exports `switchTab(tabId)`.

### Task 4.4 — Create dashboard/public/components/header.js

Clock + weather + avatars. Reads from existing `data.json` for weather. Clocks: Campbell (PST) + Varanasi (IST).

### Task 4.5 — Create dashboard/public/components/person-switcher.js

Reusable person toggle. Accepts callbacks. Used by Words, Focus, Health, Signal.

**Validation:** Open `http://localhost:3000/` in a browser. Header shows clocks + weather. Nav tabs switch between empty panels. Person switcher renders correctly.

---

## 7. Phase 5 — Tab Modules (one at a time)

> **Build and validate each tab independently before starting the next.**

### Task 5.1 — tabs/home.js (Quote of the Day)

**Reads from:** `ai-data.json → quote`
**Person switcher:** No (shared)
**Render:** Serif quote, author row, domain pill, "Why this today" strip

**Validation:** Quote text appears. Author and domain pill render. "Why this today" strip is visible. Refreshing shows same content (daily, not per-refresh).

### Task 5.2 — tabs/words.js (Word of the Day)

**Reads from:** `ai-data.json → word_ajay, word_archana, yesterday_word_ajay, yesterday_word_archana`
**Person switcher:** Yes (Ajay default)
**Render:** Spaced repetition flash (5s) → word card with definition, examples, synonyms, antonyms

**Validation:**
- [ ] Ajay loads by default with green accent
- [ ] Tap Archana → switches to blue accent, different word
- [ ] Yesterday's word flash appears for 5 seconds before today's word fades in
- [ ] Synonyms show as green tags, antonyms as coral tags
- [ ] Word is readable from 6 feet at 2000×1200

### Task 5.3 — tabs/focus.js (Career Path)

**Reads from:** `ai-data.json → focus_ajay, focus_archana` + `preferences/*.json` for static role data
**Person switcher:** Yes
**Render:** Role banner (static), 3-level journey (Now highlighted, Next normal, Future dimmed), "What you could become" dark banner

**Validation:**
- [ ] Current role banner matches preferences file exactly
- [ ] "Now" step is highlighted with person colour
- [ ] "Future" step is visually dimmed (opacity 0.6)
- [ ] Today's micro-task is a specific 20-minute action, not generic advice
- [ ] "What you could become" dark banner renders at bottom

### Task 5.4 — tabs/health.js (Health + Exercise)

**Reads from:** `ai-data.json → health_ajay, health_archana` + `data.json → steps, steps_history`
**Person switcher:** Yes
**Render:** 3 stat cards, 7-day bar chart, AI observation dark card, 2 exercise cards, available_nearby tags

**Validation:**
- [ ] Stat cards show real step numbers from data.json
- [ ] Bar chart renders 7 bars with correct colour logic (coral=today, person-colour=above goal, gray=below)
- [ ] AI observation mentions actual step numbers from the data
- [ ] Exercise recommendations reference real locations from available_nearby
- [ ] Primary and Alternative cards both render with "Why today" strip

### Task 5.5 — tabs/together.js (Entertainment)

**Reads from:** `ai-data.json → movie, book, restaurant`
**Person switcher:** No (shared, family badge)
**Category switcher:** Movie (default) | Book | Restaurant
**Render:** Dark movie card, spine book card, amber restaurant card

**Validation:**
- [ ] Movie card has dark (#141413) background
- [ ] Book card has coloured spine element
- [ ] Restaurant card has "Must order" tags and "Vibe" tags
- [ ] All three have "Why this week" strip
- [ ] Same content shows all week (until next Monday refresh)

### Task 5.6 — tabs/signal.js (Curated News)

**Reads from:** `ai-data.json → signal_ajay, signal_archana`
**Person switcher:** Yes
**Render:** 3 news cards per person with category pill, source, headline, summary, "Why it matters"

**Validation:**
- [ ] Exactly 3 stories per person (never more)
- [ ] Each story has a coloured category pill
- [ ] "Why it matters" strip is personal to that person's context
- [ ] Stories are from the last 48 hours (web_search was used)
- [ ] No anxiety-inducing content (manual review required)

---

## 8. Phase 6 — Integration & Auto-behaviour

> **Goal:** Everything works together. Auto-tab schedule is active. Cron jobs are running.

### Task 6.1 — Wire auto-tab schedule

Implement the schedule from the plan:
```javascript
const SCHEDULE = [
  { hour: 6,  minute: 0,  tab: 'home'     },
  { hour: 7,  minute: 0,  tab: 'words'    },
  { hour: 7,  minute: 30, tab: 'focus'    },
  { hour: 7,  minute: 50, tab: 'health'   },
  { hour: 8,  minute: 15, tab: 'together' },
  { hour: 8,  minute: 40, tab: 'signal'   },
  { hour: 9,  minute: 0,  tab: 'home'     },
];
```

Manual tap overrides. Auto resumes at the next scheduled switch.

**Validation:** Set system clock forward, observe tab auto-switching.

### Task 6.2 — Wire server.js to serve ai-data.json

Add route: `GET /ai-data` → returns `ai/output/ai-data.json`

**Validation:** `curl http://localhost:3000/ai-data | python3 -m json.tool | head -5`

### Task 6.3 — Set up cron jobs on Raspberry Pi

```bash
crontab -e

# Calendar + Fitbit sync (existing)
*/5 * * * * cd /home/pi/the-organized-mind && node dashboard/sync.js >> logs/sync.log 2>&1

# AI content generation (daily at 6:03am, after sync.js)
3 6 * * * cd /home/pi/the-organized-mind/ai && uv run ai-sync.py >> ../logs/ai-sync.log 2>&1
```

**Validation:** `cat logs/ai-sync.log` — confirm successful run. `cat ai/output/ai-data.json | python3 -c "import sys,json; print(json.load(sys.stdin)['generated_at'])"` — confirm today's date.

### Task 6.4 — End-to-end test

1. Delete `ai-data.json`
2. Run `node dashboard/sync.js` → confirm `data.json` created
3. Run `uv run ai/ai-sync.py` → confirm `ai-data.json` created
4. Open `http://localhost:3000/` → confirm all 6 tabs render with content
5. Check each tab individually against Phase 5 validation checklists

---

## 9. Phase 7 — Device Testing & Polish

### Task 7.1 — Test on Samsung Tab S6 Lite at 2000×1200

- [ ] Open in Fully Kiosk Browser, fullscreen, landscape
- [ ] Stand 6 feet away — can you read the quote? The word? The time?
- [ ] Tap each nav tab — touch targets responsive?
- [ ] Tap person switcher pills — responsive?
- [ ] Tap category pills on Together tab — responsive?

### Task 7.2 — Adjust font sizes based on physical test

Override any sizes that are too small or too large in `tokens.css`. The plan gives ranges (48–56px for time) — pick the exact value based on what looks right on the physical device.

### Task 7.3 — Test failure scenarios

- [ ] Kill Wi-Fi on the Pi → does the dashboard show yesterday's content?
- [ ] Delete `ai-data.json` → does the dashboard handle missing data gracefully?
- [ ] Set `ANTHROPIC_API_KEY` to invalid → does `ai-sync.py` fall back without crashing?

### Task 7.4 — Add progress counter to Words tab

"Word 47 of your journey" — read from `what-we-like/words-[person].json` length.

### Task 7.5 — Final visual polish

- [ ] Confirm all hairlines are 0.5px (not 1px)
- [ ] Confirm all card corners are 12–14px radius
- [ ] Confirm accent bars are 4px wide
- [ ] Confirm the only serif text is the quote on Home tab
- [ ] Confirm dark backgrounds only appear on: AI observation cards, "What you could become" banner, and Movie card

---

## 10. Validation Checklist

Run through this checklist after the final build. Every line must pass.

### Data layer
- [ ] `preferences/ajay.json` — valid JSON, no TODO fields remaining
- [ ] `preferences/archana.json` — valid JSON, no TODO fields remaining
- [ ] `preferences/family.json` — valid JSON, no TODO fields remaining
- [ ] All 8 seen-list files exist and are valid JSON arrays
- [ ] `ai-data.json` generates successfully with `uv run ai-sync.py`
- [ ] `ai-data.json` contains all 14 required keys

### Prompt layer
- [ ] All 8 prompt .txt files exist in `ai/prompts/`
- [ ] Every `{{variable}}` in every prompt has a documented source
- [ ] No prompt contains hardcoded names, locations, or preferences
- [ ] Signal prompt includes web_search tool instruction

### AI layer
- [ ] Each generator produces valid JSON matching its documented schema
- [ ] Temperature settings match the table (0.7 for creative, 0.0 for precision)
- [ ] max_tokens settings match the table (400–1500 per call type)
- [ ] Failure on any single call does not crash the entire sync
- [ ] Seen-lists grow after each successful run

### Dashboard layer
- [ ] All 6 tabs render independently
- [ ] Changing one tab's JS file does not affect any other tab
- [ ] Person switcher works on Words, Focus, Health, Signal
- [ ] Category switcher works on Together (Movie/Book/Restaurant)
- [ ] Auto-tab schedule switches correctly by time of day
- [ ] Header shows Campbell time + Varanasi time + weather for both
- [ ] Spaced repetition word flash shows yesterday's word for 5 seconds

### Device layer
- [ ] Dashboard fills 2000×1200 viewport in landscape
- [ ] All text readable from 6 feet
- [ ] All touch targets respond reliably while standing
- [ ] Dashboard auto-refreshes content every 60 seconds
- [ ] Dashboard survives 24 hours without manual intervention

---

*Implementation Guide v1.0 — companion to organized-mind-dashboard-plan.md v3.0.*
*This document governs HOW to build. The plan governs WHAT and WHY.*