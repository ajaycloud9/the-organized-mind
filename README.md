# The Organised Mind — v2

An ambient always-on home dashboard for a household of two. Runs on a Raspberry Pi, displayed on a wall-mounted Samsung tablet. Every morning at 6am, a two-stage pipeline fires: a Node.js sync layer pulls live sensor data (Fitbit, calendar, weather), then a Python AI layer calls Claude to generate fully personalised content for the day — vocabulary, career coaching, health guidance, cultural picks, and signal intelligence — all keyed to each person's real preferences and data.

> No SaaS subscriptions. No push notifications. Just a quiet wall screen that knows your day before you do.

📸 **[View the screenshot gallery →](docs/GALLERY.md)**

---

## Design Principles

**1. Private by default.**
Everything runs on a local server. Preferences, health data, and API keys never leave the home network. The tablet talks only to `localhost:3000`.

**2. Contextually personalised, not just personalised.**
Content is generated fresh each morning using *that day's* live data — actual step count, real calendar gaps, current weather — not generic profiles. The AI reads what sync.js wrote three minutes earlier.

**3. Two people, one screen.**
Both household members have their own preferences file (`ajay.json`, `archana.json`) and their own view in every tab. A person-switcher in each tab makes it feel like two dashboards sharing a single pane of glass.

**4. Graceful degradation.**
Every AI generator has a `safe_call` wrapper: if Claude fails, yesterday's content is surfaced instead. The dashboard never shows a blank card.

**5. Seen-list deduplication.**
Every recommendation category (quotes, words, movies, books, restaurants) maintains a rolling seen list. Claude is explicitly told what has already been suggested so it never repeats itself.

**6. Scheduled intent.**
The dashboard auto-rotates tabs on a morning schedule. You see the Home summary at 6am, vocabulary at 7am, career focus at 7:30am, health at 7:50am, entertainment at 8:15am, and news signals at 8:40am — matching when each category is actually useful.

---

## v2 Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│  CRON  6:00am                    CRON  6:03am                   │
│                                                                  │
│  sync.js                         ai-sync.py                     │
│  ├── Fitbit API  ─────────┐      ├── reads data.json            │
│  ├── Google Calendar ICS  ├──→   ├── reads preferences/*.json   │
│  └── Weather API          ┘      ├── calls Claude (8 generators) │
│        │                         └── writes ai-data.json         │
│        ▼                                    │                    │
│   dashboard/data.json ◄──── POST /archana-health                │
│   (steps, calendar,         (iOS Shortcut on Archana's iPhone)  │
│    weather, events)                         │                    │
│                                             ▼                    │
│                             ai/output/ai-data.json              │
│                                             │                    │
└─────────────────────────────────────────────────────────────────┘
                    │                         │
                    └──────────┬──────────────┘
                               ▼
              Express server (port 3000)
              ├── GET /data       → data.json
              ├── GET /ai-data    → ai-data.json
              ├── POST /update-data
              └── POST /archana-health

                               │
                               ▼
              dashboard/public/index.html
              ├── fetchAll()  (parallel fetch on load)
              ├── state.data  + state.aiData
              └── 6 Tab Modules
                  ├── HomeTab      → quote, domain, why-today
                  ├── WordsTab     → vocabulary + spaced repetition
                  ├── FocusTab     → career micro-task + journey ladder
                  ├── HealthTab    → Fitbit chart + AI workout picks
                  ├── TogetherTab  → movie / book / restaurant (Mondays)
                  └── SignalTab    → 3 curated stories per person

                               │
                               ▼
         Samsung Tab S6 Lite — Fully Kiosk Browser
         wall-mounted, fullscreen, auto-wakes at 6am
```

---

## End-to-End Workflow

### Stage 1 — Live data sync (6:00am, `sync.js`)

`sync.js` runs via cron at exactly 6:00am. It fires three parallel fetches:

- **Fitbit API** — OAuth2 token refresh → today's step count and 7-day step history for Ajay
- **Google Calendar ICS** — parses both household calendars → next event, deep-work blocks
- **Weather API** — current conditions and temperature for `Campbell, CA`

Results are merged and written to `dashboard/data.json`. This file is the single source of truth for all live sensor data.

Archana's step data arrives separately via an **iOS Shortcut** on her iPhone that posts to `POST /archana-health`. The server normalises the payload (handles batched multi-day values, sums hourly chunks) and upserts into her `steps_history` array.

### Stage 2 — AI content generation (6:03am, `ai-sync.py`)

Three minutes later, `ai-sync.py` runs. The three-minute gap ensures `data.json` is always fresh before Claude reads it. The script:

1. Loads `data.json` (Fitbit stats, weather, calendar events)
2. Loads `preferences/ajay.json`, `preferences/archana.json`, `preferences/family.json`
3. Loads seen lists for deduplication (`seen/quotes.json`, `seen/words_ajay.json`, etc.)
4. Calls eight independent Claude generators — each reads a `.txt` prompt template, substitutes variables, and returns structured JSON
5. Writes the merged result to `ai/output/ai-data.json`
6. Appends new recommendations to the relevant seen lists

Entertainment (movie, book, restaurant) is generated only on Mondays (`is_monday` flag). On other days those keys remain `{}` and the Together tab shows a quiet empty state — intentional, not a bug.

### Stage 3 — Dashboard render (browser, `index.html`)

On page load (or every 60-second refresh), the browser calls `fetchAll()`:

```
Promise.allSettled([GET /data, GET /ai-data])
  → state.data + state.aiData
  → renderAll()  → Header + active tab
```

Each tab module is a self-contained JavaScript object (`HomeTab`, `WordsTab`, etc.) that reads from `state.aiData` and `state.data` and writes directly into its `#tab-*` element. Tab switching is instant — no network round-trip.

The **auto-schedule** silently rotates tabs at fixed morning times:

| Time  | Tab       | Why                                |
|-------|-----------|------------------------------------|
| 6:00  | Home      | Day overview — quote, weather, agenda |
| 7:00  | Words     | Vocabulary before the commute       |
| 7:30  | Focus     | Career micro-task before standup    |
| 7:50  | Health    | Step goal check-in after breakfast  |
| 8:15  | Together  | Weekend pick planning (Mondays)     |
| 8:40  | Signal    | News brief before first meeting     |
| 9:00  | Home      | Returns to overview for the day     |

---

## The Six Tabs

### Home
Shared household tab. Displays the day's Claude-generated quote with attribution, a domain-of-focus pill (changes daily), and a "Why today?" narrative card that connects the quote to something meaningful happening that day.

### Words
One new vocabulary word per person each morning. Each card shows: word, part of speech, phonetic pronunciation, definition, two contextual example sentences (drawn from that person's professional world), synonyms, and antonyms. Yesterday's word flashes at the top for spaced-repetition recall.

### Focus
Career coaching tab, fully personalised to each person's role and next-level aspirations. Shows: current role banner → one achievable micro-task for today → a three-column NOW / NEXT / FUTURE journey board → a "What you could become" card describing the skills and identity shift needed to reach the next level.

### Health
Live Fitbit data rendered as a 7-day step bar chart with today highlighted. The AI reads the actual step count and history, then recommends a PRIMARY workout and an ALTERNATIVE if the primary isn't accessible — both sized to fill the remaining step gap for the day. An observation card interprets the weekly pattern in plain language.

### Together
Monday-only entertainment picks for the household. Three categories — Movie, Book, Restaurant — each as a rich card with genre tags, a "Why this week?" rationale connecting the pick to something relevant that week, and must-order dishes (restaurant) or key themes (book/film). Each pick is deduped against a growing seen list so nothing repeats.

### Signal
Three curated news stories per person, each matched to their specific professional domain and curiosity areas. Each story card has: headline, one-paragraph summary, source attribution, and "Why it matters" — a personalised sentence connecting the story to that person's work or goals.

---

## Project Structure

```
the-organized-mind/
│
├── dashboard/                    # Node.js layer
│   ├── server.js                 # Express server, all API routes
│   ├── sync.js                   # Cron runner: Fitbit + Calendar + Weather
│   ├── auth-fitbit.js            # One-time OAuth2 setup
│   ├── data.json                 # Live sensor data (written by sync.js)
│   ├── lib/
│   │   ├── fitbit.js             # Fitbit API client + token refresh
│   │   └── google-calendar.js    # ICS parser
│   └── public/
│       ├── index.html            # Dashboard shell + bootstrap
│       ├── css/
│       │   ├── tokens.css        # Design tokens (colours, type scale)
│       │   ├── layout.css        # Grid, tab panels, nav
│       │   └── cards.css         # Card component styles
│       ├── components/
│       │   ├── header.js         # Clock + weather strip
│       │   ├── nav.js            # Tab navigation bar
│       │   └── person-switcher.js # Ajay / Archana toggle
│       └── tabs/
│           ├── home.js
│           ├── words.js
│           ├── focus.js
│           ├── health.js
│           ├── together.js
│           └── signal.js
│
├── ai/                           # Python AI layer
│   ├── ai-sync.py                # Orchestrator — runs all generators
│   ├── claude_client.py          # Anthropic SDK wrapper + retry logic
│   ├── prompt_loader.py          # Loads .txt templates + preferences/*.json
│   ├── seen_lists.py             # Read/write deduplication lists
│   ├── weather.py                # Fetches live weather for prompt context
│   ├── preferences/
│   │   ├── ajay.json             # Career, interests, health goals
│   │   ├── archana.json          # Career, interests, health goals
│   │   └── family.json           # Shared tastes: cuisine, genres, budget
│   ├── prompts/                  # One .txt prompt template per generator
│   │   ├── quote.txt
│   │   ├── word.txt
│   │   ├── focus.txt
│   │   ├── health.txt
│   │   ├── signal.txt
│   │   ├── movie.txt
│   │   ├── book.txt
│   │   └── restaurant.txt
│   ├── generators/               # One Python module per content type
│   │   ├── quote.py
│   │   ├── word.py
│   │   ├── focus.py
│   │   ├── health.py
│   │   ├── signal.py
│   │   ├── movie.py
│   │   ├── book.py
│   │   └── restaurant.py
│   └── output/
│       └── ai-data.json          # Generated content (read by dashboard)
│
└── home-automation/
    ├── apple-shortcut.md         # iOS Shortcut setup for Archana's steps
    ├── rasperrib-kiosk.md        # Raspberry Pi kiosk OS setup
    └── kiosk-ops-runbook.md      # Day-to-day ops: PM2, cron, reboots
```

---

## Stack

| Layer | Technology |
|-------|-----------|
| Server | Node.js 22 / Express 5 |
| Process manager | PM2 |
| AI | Anthropic Claude (claude-sonnet-4-5) via Python SDK |
| Python runtime | Python 3.12 + `uv` for dependency management |
| Health data | Fitbit Web API (OAuth2) — Ajay |
| Health data | iOS Shortcut → POST /archana-health — Archana |
| Calendar | Google Calendar ICS (node-ical) |
| Display | Samsung Tab S6 Lite, Fully Kiosk Browser, wall-mounted |

---

## Setup

### Prerequisites

- Raspberry Pi (or any Linux server) on your home network
- Node.js 18+ and Python 3.12+
- `uv` installed (`curl -LsSf https://astral.sh/uv/install.sh | sh`)
- PM2 installed globally (`npm install -g pm2`)
- Anthropic API key
- Fitbit developer account

### 1. Clone and install

```bash
git clone https://github.com/ajaycloud9/the-organized-mind.git
cd the-organized-mind

# Node dependencies
cd dashboard && npm install && cd ..

# Python dependencies
cd ai && uv sync && cd ..
```

### 2. Configure dashboard environment

```bash
cp dashboard/.env.example dashboard/.env
# Fill in: FITBIT_CLIENT_ID, FITBIT_CLIENT_SECRET, GOOGLE_CALENDAR_ICS_URL
```

### 3. Authorize Fitbit (one-time)

```bash
cd dashboard && node auth-fitbit.js
# Opens browser → approve → tokens auto-saved to .env
```

### 4. Configure AI environment

```bash
# Create ai/.env
echo "ANTHROPIC_API_KEY=sk-ant-..." >> ai/.env
echo "MODEL=claude-sonnet-4-5"     >> ai/.env
```

### 5. Fill in your preferences

Edit the three JSON files in `ai/preferences/`:

- `ajay.json` — career role, skills, health goals, interests
- `archana.json` — same structure, different person
- `family.json` — shared cuisine preferences, entertainment genres, location, budget

### 6. Start the server

```bash
cd dashboard
pm2 start server.js --name organised-mind
pm2 save
```

### 7. Set up cron

```bash
crontab -e
```

Add:
```
0 6 * * * cd /home/homelab/the-organized-mind/dashboard && node sync.js >> /home/homelab/log 2>&1
3 6 * * * cd /home/homelab/the-organized-mind/ai && uv run python3 ai-sync.py >> /home/homelab/log 2>&1
```

### 8. Run a test sync

```bash
# Node sync (Fitbit + Calendar)
cd dashboard && node sync.js

# AI generation (Claude)
cd ai && uv run python3 ai-sync.py
```

Dashboard is live at `http://<your-pi-ip>:3000/`

---

## Home Automation Guides

- [Apple Watch → Dashboard via iOS Shortcut](home-automation/apple-shortcut.md)
- [Raspberry Pi Kiosk Setup](home-automation/rasperrib-kiosk.md)
- [Ops Runbook](home-automation/kiosk-ops-runbook.md)

---

*v1 was a single-page widget grid. v2 is a full AI morning briefing system — same screen, completely different soul.*
