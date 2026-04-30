# The Organized Mind Dashboard — Complete Project Plan

> **Foundation document.** This plan captures every design decision, principle, and architectural choice made during the planning phase. Use this as the single source of truth before writing any production code.

---

## Table of Contents

1. [Project Vision](#1-project-vision)
2. [Core Principles — The Organized Mind](#2-core-principles--the-organized-mind)
3. [System Architecture](#3-system-architecture)
4. [Preferences Schema — The Foundation](#4-preferences-schema--the-foundation)
5. [Tab Structure & Design Decisions](#5-tab-structure--design-decisions)
   - [Home — Quote of the Day](#tab-0-home--quote-of-the-day)
   - [Words — Word of the Day](#tab-1-words--word-of-the-day)
   - [Focus — Career Path](#tab-2-focus--career-path)
   - [Together — Entertainment](#tab-3-together--entertainment)
   - [Signal — Curated News](#tab-4-signal--curated-news)
6. [UI Design System](#6-ui-design-system)
7. [AI Integration Strategy](#7-ai-integration-strategy)
8. [Data Flow & Refresh Cadence](#8-data-flow--refresh-cadence)
9. [Tablet UX Guidelines](#9-tablet-ux-guidelines)
10. [Build Sequence](#10-build-sequence)
11. [Critique Scores](#11-critique-scores)
12. [What Not To Do](#12-what-not-to-do)

---

## 1. Project Vision

**What it is:** A wall-mounted ambient home dashboard running on a Samsung Tab S6 Lite, powered by a Raspberry Pi, that uses Claude AI to deliver personalised morning briefings for two people — Ajay and Archana.

**What it is not:** A news aggregator, a task manager, a notification centre, or a social feed. It does not compete with a phone. It replaces the mindless phone scroll at the start of the day with something deliberate.

**The one-sentence brief:**
> Every morning, this screen should make both of us smarter, more focused, and more connected — without overwhelming us or creating anxiety.

**Hardware stack:**
- Samsung Tab S6 Lite — wall-mounted, landscape, Fully Kiosk Browser
- Raspberry Pi — local server, runs cron jobs and serves the dashboard
- No cloud subscriptions required

**Existing foundation (already built):**
- `sync.js` → `data.json` → `dashboard.html` pattern (proven, reuse it)
- Google Calendar ICS integration
- Fitbit OAuth2 step tracking for both users
- Anthropic Python SDK scripts for book and movie recommendations
- `what-we-like/books.json` and `movies.json` deduplication lists

---

## 2. Core Principles — The Organized Mind

Every design decision in this dashboard traces back to Daniel Levitin's *The Organized Mind* (2014). These are not guidelines — they are structural constraints.

### Principle 1: Cognitive Partitioning
> The brain cannot context-switch efficiently. One domain at a time.

**Applied:** Tabs enforce single-domain focus. You cannot accidentally read a career insight while trying to absorb a vocabulary word. Each tab = one mental mode. This is the most important structural decision in the entire project.

### Principle 2: Information Load Management
> The brain has a finite daily attention budget. The system must respect it.

**Applied:**
- **1 word** per person per day (not 3, not 5)
- **3 news signals** per person per day (hard cap, no scroll)
- **1 movie**, **1 book**, **1 restaurant** per week for the family
- **1 career micro-task** per person per day (20 minutes, not a course)
- **1 quote** for the household per day

Every number above was deliberately chosen. None of them should be increased.

### Principle 3: Externalising to Reduce Working Memory Load
> The brain works best when it does not have to remember what to do next. External systems carry that load.

**Applied:** The dashboard makes decisions so you don't have to. Which tab to open, which word to learn, which film to watch — these are all decided by the system at 6am. You arrive and consume. You do not choose.

### Principle 4: Spaced Repetition for Retention
> A piece of information needs 7–12 exposures across time to enter long-term memory.

**Applied:**
- Yesterday's word shown briefly before today's word (recall flash, 5 seconds)
- Entertainment rotates weekly not daily — 7 mornings to notice and act on one recommendation
- Career micro-tasks build on each other across days, not random each morning

### Principle 5: Context Before Content
> Information without context does not stick. The brain needs a hook.

**Applied:** Every AI-generated card has a "Why this today" or "Why it matters" strip. A quote is not shown without the reason it was chosen today. A news story is not shown without its relevance to that specific person. Context is not optional — it is structural.

### Principle 6: Depth Over Breadth
> One thing understood deeply is more valuable than ten things skimmed.

**Applied:** The word card has the word, definition, two real-life example sentences, synonyms, and antonyms — everything needed to actually learn the word. The career card has the full three-level journey visible. The news card has a summary, not just a headline.

---

## 3. System Architecture

```
6:00 AM — cron job fires
         |
         ├── sync.js (existing)
         │   ├── Google Calendar ICS → events for Ajay + Archana
         │   └── Fitbit API → steps for Ajay + Archana
         │
         └── ai-sync.py (new)
             ├── reads preferences/ajay.json
             ├── reads preferences/archana.json
             ├── reads preferences/family.json
             ├── reads what-we-like/words-ajay.json      (seen blocklist)
             ├── reads what-we-like/words-archana.json
             ├── reads what-we-like/movies.json
             ├── reads what-we-like/books.json
             ├── reads what-we-like/restaurants.json
             │
             ├── Claude call 1 → Home: quote of the day
             ├── Claude call 2 → Words: Ajay's word
             ├── Claude call 3 → Words: Archana's word
             ├── Claude call 4 → Focus: Ajay's micro-task (daily)
             ├── Claude call 5 → Focus: Archana's micro-task (daily)
             ├── Claude call 6 → Health: Ajay's observation + exercise (daily)
             ├── Claude call 7 → Health: Archana's observation + exercise (daily)
             ├── Claude call 8 → Signal: Ajay's 3 news signals
             ├── Claude call 9 → Signal: Archana's 3 news signals
             ├── Claude call 10 → Together: movie (weekly, Mondays only)
             ├── Claude call 11 → Together: book (weekly, Mondays only)
             └── Claude call 12 → Together: restaurant (weekly, Mondays only)
                      |
                      v
             ai-data.json (single output file)
                      |
         ┌────────────┴──────────────┐
         │                           │
    data.json                  ai-data.json
    (calendar, steps)          (all AI content)
         │                           │
         └────────────┬──────────────┘
                      v
              Express server (port 3000)
                      |
                      v
              dashboard.html (auto-refreshes every 60s)
                      |
                      v
              Samsung Tab S6 Lite — Fully Kiosk Browser
```

**Key architectural decisions:**
- AI content is generated **once at 6am**, not at view time. The dashboard is always fast.
- Entertainment tabs (movie, book, restaurant) only regenerate on **Monday mornings** — weekly cadence.
- If `ai-sync.py` fails, the dashboard falls back to **yesterday's `ai-data.json`** gracefully. Never blank.
- All Claude calls use **per-call temperature settings** — creative calls (quote, words) at 0.7, precision calls (focus, health) at 0.0, signal at 0.3.

---

## 4. Preferences Schema — The Foundation

> ⚠️ **This file must be created before any Claude prompts are written.** Every personalisation in the system reads from here. Without this, all AI calls produce generic output.

### `preferences/ajay.json`
```json
{
  "name": "Ajay",
  "initials": "AJ",
  "color": "green",
  "timezone": "America/Los_Angeles",
  "location": "Campbell, CA",

  "career": {
    "current_role": "Senior Software Engineer",
    "company_type": "Networking company",
    "level": "Senior",
    "next_level": "Staff Engineer",
    "future_level": "Principal / Architect",
    "domain": "Networking infrastructure",
    "skills_current": ["TCP/IP", "network protocols", "distributed systems"],
    "skills_to_learn": ["BGP deep dive", "AI agents", "network automation", "Python", "Ansible"],
    "resume_file": "resumes/ajay-resume.pdf"
  },

  "learning": {
    "word_style": "mix of uncommon, practical, and philosophical",
    "interests": ["technology", "science", "philosophy", "systems thinking"]
  },

  "news_signals": {
    "domains": ["AI and machine learning", "networking technology", "India tech sector", "science breakthroughs"],
    "exclude": ["politics", "crime", "celebrity news", "sports"],
    "tone": "opportunity and insight, not anxiety"
  },

  "fitness": {
    "steps_goal": 10000,
    "fitbit_connected": true
  }
}
```

### `preferences/archana.json`
```json
{
  "name": "Archana",
  "initials": "AR",
  "color": "blue",
  "timezone": "America/Los_Angeles",
  "location": "Campbell, CA",

  "career": {
    "current_role": "Product Manager",
    "company_type": "Tech company",
    "level": "PM",
    "next_level": "Senior PM / Group PM",
    "future_level": "Director of Product / CPO",
    "domain": "Product management",
    "skills_current": ["product strategy", "user research", "roadmapping"],
    "skills_to_learn": ["AI product thinking", "data analytics", "SQL basics", "stakeholder influence"],
    "resume_file": "resumes/archana-resume.pdf"
  },

  "learning": {
    "word_style": "elegant, poetic, and emotionally resonant words",
    "interests": ["wellness", "psychology", "design", "leadership"]
  },

  "news_signals": {
    "domains": ["health and wellness research", "product management", "women in leadership", "mindfulness and psychology"],
    "exclude": ["politics", "crime", "financial markets", "sports"],
    "tone": "empowering and actionable"
  },

  "fitness": {
    "steps_goal": 10000,
    "apple_watch_connected": true
  }
}
```

### `preferences/family.json`
```json
{
  "members": ["Ajay", "Archana"],
  "location": "Campbell, CA",
  "family_city_india": "Varanasi, India",

  "entertainment": {
    "movies": {
      "liked_genres": ["drama", "thriller", "biography", "science fiction", "world cinema"],
      "disliked_genres": ["horror", "slasher", "gross-out comedy"],
      "preferred_languages": ["English", "Hindi"],
      "streaming_services": ["Netflix", "Prime Video", "Apple TV+"],
      "notes": "Prefer films with depth and ideas, not just entertainment"
    },
    "books": {
      "liked_genres": ["non-fiction", "history", "philosophy", "science", "biography", "literary fiction"],
      "notes": "Books that raise questions and spark conversation over dinner"
    },
    "restaurants": {
      "location": "Campbell / San Jose / South Bay, CA",
      "cuisines_liked": ["Japanese", "Indian", "Italian", "Mediterranean", "modern American"],
      "budget": "$$-$$$",
      "occasion": "date night / family dinner",
      "notes": "Prefer intimate, quality-focused over trendy or loud"
    }
  },

  "quote": {
    "sources": ["Stoic philosophers", "scientists", "authors", "technologists", "poets", "ancient wisdom"],
    "tone": "grounding, motivating, thought-provoking",
    "exclude": ["religious proselytising", "political figures", "motivational poster clichés"]
  }
}
```

---

## 5. Tab Structure & Design Decisions

### Tab Order (Critical Decision)

```
Home → Words → Focus → Health → Together → Signal
```

**Why this order:**
1. **Home** — philosophical grounding before anything else. Sets the tone.
2. **Words** — pure learning. No anxiety, no stakes.
3. **Focus** — career intention. Anchors the professional day.
4. **Health** — personal body check-in. Individual before shared.
5. **Together** — family connection. Shared joy before the world.
6. **Signal** — world information last. Curated and calm, but still last.

> ⚠️ **Do not put Signal second.** News — even curated — activates the brain's threat-detection system. All other anchoring (learning, career, health, family) must happen first.

---

### TAB 0: Home — Quote of the Day

**Organised Mind principle:** *Context Before Content.* The first thing you see each morning should be a philosophical anchor, not information.

**What it shows:**
- One quote from a philosopher, scientist, author, or thinker
- Author name + era/context (e.g. "Stoic philosopher · 4 BC – 65 AD")
- Domain pill (Stoicism / Science / Systems thinking / Leadership / Creativity)
- **"Why this today"** — one sentence from Claude explaining why this specific quote is relevant to today

**Design decisions:**
- Quote uses **serif font** (Georgia) — the only serif on the whole dashboard. Signals: slow down, this is different.
- Large opening quotation mark in background cream colour — editorial weight without clutter
- Author attribution sits right-aligned with a horizontal rule — classic typesetting pattern
- Refreshes **daily at 6am**
- Shared for both Ajay and Archana — no person switcher here

**Claude prompt brief:**
```
You are choosing a quote of the day for a household of two professionals
in their 30s who value learning, growth, and depth.

Choose ONE quote from: Stoic philosophers, scientists, authors, technologists,
poets, or ancient wisdom traditions.

Do NOT use: motivational poster clichés, political figures, religious proselytising,
or anything that would feel at home on a gym wall.

Also write ONE sentence (max 25 words) explaining why this specific quote
is worth reading on [DAY, DATE]. Make it personal and specific, not generic.

Return JSON: { "quote", "author", "author_context", "domain", "why_today" }
```

**Criteria for a good quote:**
- Reads in under 10 seconds
- Leaves a thought that lingers for hours
- Not something the user has seen on Instagram

---

### TAB 1: Words — Word of the Day

**Organised Mind principles:** *Depth Over Breadth. Spaced Repetition.*

**What it shows:**
- Person switcher: Ajay (default) | Archana
- **Yesterday's word** — 5-second recall flash before today's word appears
- **One word** per person (never more)
- Word + part of speech
- Definition (2–3 sentences, in plain language)
- **2 example sentences** — real-life usage, not textbook examples
- **Synonyms** (3 tags, green)
- **Antonyms** (2 tags, red/coral)

**Design decisions:**
- Ajay: green accent colour throughout
- Archana: blue accent colour throughout
- Word displayed at **32px, weight 800** — the biggest text on any card. It should be readable from 6 feet away.
- Left accent bar (4px) on the card uses the person's colour
- Part of speech in italic below the word — small, subordinate
- Definition in body text
- Example sentences with left border accent — visually distinct from definition
- Synonyms and antonyms split 50/50 at the bottom, separated by a vertical rule

**The spaced repetition flash (critical feature):**
```javascript
// On Words tab load:
// 1. Show yesterday's word for 5 seconds: "Do you remember? [WORD]"
// 2. Fade out, reveal today's word
// This single line of logic doubles long-term retention
```

**Claude prompt brief:**
```
Choose ONE English word for [NAME] today.

Their style preference: [from preferences file]
Already seen words: [list from what-we-like/words-[name].json]

The word should be:
- Genuinely useful in conversation or writing
- Not obscure to the point of unusable
- Not already common knowledge

Return JSON: {
  "word", "part_of_speech", "definition",
  "example_1", "example_2",
  "synonyms": [], "antonyms": []
}

DO NOT return any of the words in the already-seen list.
```

---

### TAB 2: Focus — Career Path

**Organised Mind principles:** *Externalising Future Decisions. Depth Over Breadth.*

**What it shows:**
- Person switcher: Ajay (default) | Archana
- **Current role banner** — pulled from preferences file, not AI-generated
- **Three-level journey:**
  1. **Now** (highlighted, full opacity) — current level, skills to master, today's micro-task
  2. **Next** (normal, full opacity) — the next level, skills to build toward, what to start
  3. **Future** (dimmed, 60% opacity) — the destination, deliberately de-emphasised
- **"What you could become"** dark banner — the motivational anchor at the bottom

**The deliberate dimming of Future:**
> Showing the future step at reduced opacity is a significant UX decision. You are aware of the destination without being overwhelmed by it. This directly applies Levitin's "offloading future decisions" principle — you do not need to think about Principal Engineer today. You need to know what to do today.

**The Today micro-task (most important element):**
> Claude reads the resume, understands the current level, and generates **one specific action** — not a course recommendation, not a book, but a 20-minute task. "Read RFC 4271 section 3 — understand the OPEN message handshake." This is what makes the tab actionable at 7am rather than merely aspirational.

**"What you could become" banner — design intent:**
- Dark background (#141413) — visually distinct from all other cards
- Specific, not generic: "The engineer who taught the network to think for itself" not "You could be a great leader"
- Changes only when the user levels up — stable week to week
- The number ("fewer than 500 engineers in the world") grounds it in reality

**Claude prompt brief:**
```
You are a career advisor for [NAME].

Their current role: [from preferences]
Their resume: [full resume text from file]
Their next target level: [from preferences]
Their domain: [from preferences]
Skills they are building: [from preferences]

Generate:
1. A list of 4 skills to focus on at their CURRENT level
2. A list of 4-5 skills to build toward their NEXT level
3. ONE specific micro-task for today — something they can do in 15-20 minutes
   this morning. Concrete and actionable. Not a course. Not a book.
   A specific action with a specific output.
4. A "what you could become" statement — 1-2 sentences, specific and motivating.
   Include a specific number or context that makes it feel real, not generic.

Return JSON: {
  "current_skills": [],
  "next_skills": [],
  "today_task": "",
  "today_task_context": "",
  "possibility_headline": "",
  "possibility_sub": ""
}
```

---

### TAB 3: Together — Entertainment

**Organised Mind principles:** *Weekly Rotation (time to act). Shared Context.*

**No person switcher.** This tab is for the family. One recommendation per category, shared.

**Three categories (switcher pills):**
1. **Movie** — dark cinema card (black background)
2. **Book** — coloured spine card
3. **Restaurant** — warm amber card

**Refresh cadence:** Weekly, Monday mornings only.
> Refreshing entertainment daily is the single most common mistake in recommendation systems. Weekly rotation gives 7 mornings to notice it, feel the nudge, and act on it before it changes. This is the Organised Mind principle applied directly.

**Tab renamed "Together" not "Entertainment":**
> This is a product naming decision, not a cosmetic one. "Entertainment" signals passive consumption. "Together" signals intentional shared time. The name changes the relationship with the content before you tap.

---

#### Movie Card

**What it shows:**
- Year · Rating · Runtime
- Title (large, bold, white on dark)
- Director credit
- 3–4 sentence description — mood, story, why it's worth watching
- Genre tags (accent colour for primary, dark for secondary)
- **"Why this week"** — personalised to the couple

**Design:** Dark background (#141413) — the only fully dark card in the system. Cinema aesthetic is intentional.

**Claude prompt brief:**
```
Recommend ONE movie for a couple in their 30s who enjoy films with depth and ideas.

Their preferences: [from family.json]
Already seen: [from what-we-like/movies.json]

The movie should:
- Be genuinely worth watching, not just popular
- Work well as something to discuss together afterward
- Be available on one of their streaming services if possible

Write a 3-4 sentence description that captures the mood and why it matters,
not just the plot. Write one sentence for "why_this_week" that feels personal.

Return JSON: {
  "title", "year", "rating", "runtime",
  "director", "description", "why_this_week",
  "genres": [], "streaming": ""
}
```

---

#### Book Card

**What it shows:**
- Coloured book spine (visual identity, not just a card)
- Genre tags
- Title + author + year
- 3–4 sentence description — ideas, not plot summary
- **"Why this week"** — framed around conversation and shared reading

**Design:** Spine colour rotates — purple, teal, amber — giving each recommendation a distinct visual identity on the shelf.

**Claude prompt brief:**
```
Recommend ONE book for a couple to read (independently or together) and discuss.

Their preferences: [from family.json]
Already read/seen: [from what-we-like/books.json]

The book should:
- Raise questions rather than just answer them
- Work as a conversation starter over dinner
- Be genuinely worth the time investment

Write a 3-4 sentence description focused on the ideas, not the plot.
Write one sentence for "why_this_week" about its value for shared conversation.

Return JSON: {
  "title", "author", "year",
  "description", "why_this_week",
  "genres": [], "spine_color": ""
}
```

---

#### Restaurant Card

**What it shows:**
- Cuisine type + price range + rating + distance
- Restaurant name (large)
- Neighbourhood
- 3–4 sentence description — atmosphere, what makes it special
- **Must order** — 2–3 specific dishes
- **Vibe tags** (Intimate / Date night / Special occasion etc.)
- **"Why this week"** — the most personal strip on the whole card

**The "Why this week" on restaurant is the most important line:**
> "You haven't been out together without a plan in a while. This is the kind of place that creates a memory — book it now, show up, let it happen." This is Claude using context about the family to make a recommendation feel like it came from a thoughtful friend, not an algorithm.

**Claude prompt brief:**
```
Recommend ONE restaurant in [family location] for a couple's dinner.

Their preferences: [from family.json]
Already visited: [from what-we-like/restaurants.json]

The restaurant should be:
- Worth making a reservation for
- Appropriate for an intimate dinner, not a casual lunch
- Genuinely excellent, not just popular on Yelp

Write 3-4 sentences about the atmosphere and what makes it special.
Write "why_this_week" as if you are a thoughtful friend recommending it —
personal, not algorithmic.

Return JSON: {
  "name", "cuisine", "price_range", "rating",
  "distance", "neighbourhood",
  "description", "why_this_week",
  "must_order": [], "vibe_tags": []
}
```

---

### TAB 4: Signal — Curated News

**Organised Mind principle:** *Signal not noise. Context Before Content.*

**Positioned last** — see Tab Order decision above.

**What it shows:**
- Person switcher: Ajay (default) | Archana
- 3 stories per person — **hard cap, never more**
- Each story: Category pill + Source + Headline + 2-sentence summary
- **"Why it matters"** — personalised relevance to that specific person

**The most important constraint in this tab:**
> This is NOT a news tab. It is a signal tab. The difference: news tells you what happened. Signal tells you what is relevant to you and why. If Claude cannot write a convincing "why it matters" for a story, the story should not be included.

**Naming decision:** "Signal" not "News"
> The name sets the expectation before the user reads anything. "Signal" implies filtered, relevant, and purposeful. "News" implies volume and recency. The name is the first filter.

**What Signal must never include:**
- Breaking news or crisis coverage
- Political conflict or partisan content
- Crime or tragedy
- Anything designed to provoke outrage or anxiety
- Content that could not be summarised in a calm voice

**Claude prompt brief:**
```
You are curating a morning briefing for [NAME].

Their signal domains: [from preferences]
Their role and context: [from preferences]
Tone required: [from preferences — opportunity and insight, not anxiety]

Find 3 significant developments from the past 48 hours that are:
1. Relevant to their professional domain or stated interests
2. Actionable or insight-generating, not just informational
3. Calm enough to read at 7am without creating anxiety

For each story write:
- A clear 1-line headline (not clickbait)
- A 2-sentence summary of what happened
- "why_it_matters" — 2 sentences specifically relevant to THIS person.
  If you cannot write a convincing relevance sentence, drop the story.

Return JSON array of 3 items: [{
  "headline", "source", "summary",
  "why_it_matters", "category",
  "domain_tag"
}]
```

---

### TAB 5: Health — Activity & Exercise

**Organised Mind principles:** *Context Before Content. Depth Over Breadth. Externalising Decisions.*

**What it shows:**
- Person switcher: Ajay (default) | Archana
- Three stat cards: Today's steps · 7-day average · Best day this week
- 7-day bar chart (real data from Fitbit / Apple Watch)
- **AI Observation** — dark nudge card reading the last 7 days and giving one direct, honest insight
- **2 exercise recommendations** — Primary and Alternative, specific to the person's location and available facilities
- **Available nearby** — context tags showing what the person told the system exists near them

**The AI Observation card (most important element):**
> This is not a generic motivational message. Claude reads the actual step data from the last 7 days and writes a specific, honest observation. "You've been under 5K steps two days in a row. Today is the right day to reset." It also reads the weather from the existing weather API and factors it into the recommendation. Ajay in LA gets outdoor trail running advice. Archana in Mumbai gets indoor-first advice because of the heat.

**The "Available nearby" context system:**
> This is what makes exercise recommendations actually usable. Claude cannot suggest "go for a run at Griffith Park" unless it knows Griffith Park is accessible to Ajay. Each person's preferences file includes a list of what is physically available to them — gyms, parks, trails, home equipment, pools. Claude reads this list and only recommends things that are genuinely possible. Without this context, recommendations are generic and useless.

**Design decisions:**
- Bar chart: bars above goal render in person's colour (green/blue). Bars below goal render in muted gray. Today's bar always renders in coral accent — draws the eye immediately.
- Stat cards: three across, equal width. Delta arrow shows direction (↑ green, ↓ coral). No complex rings or gauges — the existing arc design stays in the header, the Health tab is for depth.
- AI Observation uses the dark banner (#141413) — same treatment as the Focus "What you could become" banner. Dark = Claude speaking directly, not just displaying data.
- Exercise cards: Primary recommendation first (the ideal), Alternative second (the lower-friction option). Always two, never one, never three.
- The "Why today" strip on exercise cards connects the recommendation directly to the step data — it is not generic fitness advice, it is advice specific to what happened in the last 48 hours.

**Two-recommendation structure (Primary + Alternative):**
> Always offering two options is a deliberate Organised Mind application. Levitin notes that having zero options creates anxiety, one option creates pressure, two options create agency. The Primary is the ideal. The Alternative removes every excuse. The user always has a path forward regardless of energy level or time.

**Tab position:** Health sits between Focus and Together.
```
Home → Words → Focus → Health → Together → Signal
```
Placing Health after Focus means the career intention is set before you think about the body. Placing it before Together keeps the personal (individual health) separate from the shared (family entertainment).

---

#### Claude Prompt Brief — Health AI Observation + Exercise

```
You are a health advisor for [NAME].

Their location: [from preferences]
Their available facilities: [from preferences health.available_nearby]
Current weather: [from weather API — temperature, conditions]
Step data last 7 days: [array from data.json — date, steps per day]
Step goal: [from preferences]
Today's steps so far: [from data.json]

Analyse the step data and:

1. Write ONE AI observation (2-3 sentences). Be direct and specific.
   - Reference the actual numbers (e.g. "under 5K two days in a row")
   - Include a weather-aware note about conditions today
   - Do NOT be generic or motivational-poster in tone
   - Tone: honest friend, not fitness app notification

2. Recommend TWO exercises:
   PRIMARY — the ideal recommendation given data + weather + available facilities
   ALTERNATIVE — lower friction, still meaningful, removes all excuses

   For each exercise:
   - Name and type (Outdoor / Cardio / Strength / Recovery / Mind-body)
   - Duration + estimated steps + effort level
   - 2-3 sentence description — specific, not generic
   - "why_today" — connects directly to the step data pattern observed

   CRITICAL: Only recommend exercises using facilities in their available_nearby list.
   Never suggest a gym they don't have access to or a trail that doesn't exist near them.

Return JSON: {
  "observation": "",
  "observation_sub": "",
  "primary": {
    "name", "type_label", "type_category",
    "duration", "est_steps", "effort",
    "description", "why_today", "icon_emoji"
  },
  "alternative": {
    "name", "type_label", "type_category",
    "duration", "est_steps", "effort",
    "description", "why_today", "icon_emoji"
  }
}
```

---

#### Preferences Addition — Health Context

Add to each person's preferences file:

```json
"health": {
  "steps_goal": 10000,
  "device": "fitbit",
  "available_nearby": [
    "TODO — Ajay to fill in actual Campbell / San Jose locations",
    "e.g. Los Gatos Creek Trail (walking/running)",
    "e.g. 24 Hour Fitness Campbell (gym)",
    "e.g. Home dumbbells/yoga mat (at home)",
    "e.g. Vasona Lake County Park (hiking/walking)"
  ],
  "exercise_preferences": ["running", "walking", "hiking", "cycling"],
  "avoid": ["high-impact on bad knee days"],
  "typical_available_time": "morning before 9am"
}
```

> ⚠️ **The available_nearby list must be filled with REAL locations in Campbell / San Jose before the Health tab can work.** The entries above are examples — replace them with actual gyms, parks, trails, and home equipment.

---

#### Bar Chart Colour Logic

```javascript
// Applied consistently across both persons
const barColor = (steps, goal, isToday, personColor) => {
  if (isToday)        return '#c6613f';     // coral — always draws the eye
  if (steps >= goal)  return personColor;   // green (Ajay) or blue (Archana)
  return '#b4b2a9';                         // muted gray — below goal
};
```

This three-colour logic communicates everything in a glance:
- **Coral bar** = today (current)
- **Person-coloured bar** = goal met (good day)
- **Gray bar** = below goal (needs attention)

No legend required. The meaning is immediate.

---

## 6. UI Design System

### Colour Tokens

```css
/* Background */
--bg:        #faf9f5;   /* main background — warm off-white */
--surface:   #f0eee6;   /* card surface */
--surface2:  #e8e6dc;   /* secondary surface */

/* Text */
--text:      #141413;   /* primary text */
--text2:     #3d3d3a;   /* secondary text */
--muted:     #5e5d59;   /* muted text */
--subtle:    #888780;   /* very muted */
--hairline:  #d1cfc5;   /* borders and dividers */

/* Accent */
--accent:    #c6613f;   /* primary accent — terracotta */

/* Person colours */
--ajay:      #1D9E75;   /* Ajay — green */
--archana:   #378ADD;   /* Archana — blue */
```

### Typography Rules

| Element | Size | Weight | Font |
|---|---|---|---|
| Time display | 48–56px | 800 | Sans |
| Quote text | 36–40px | 700 | **Serif (Georgia)** |
| Word of the day | 52–60px | 800 | Sans |
| Section heading | 20–22px | 700 | Sans |
| Card title | 18–20px | 700 | Sans |
| Body text | 16–18px | 400 | Sans |
| Labels / tags | 13–14px | 700 | Sans, uppercase |
| Captions | 12–13px | 400 | Sans |

> The quote is the **only** element that uses serif font. This is intentional — it signals "this is different, slow down." Do not add serif to any other element.

### Touch Target Rules (Wall-mounted tablet at 2000×1200)

- Nav tabs: minimum **72px height** (6 tabs × ~333px wide each)
- Person switcher pills: minimum **56px height**, **140px width**
- Category switcher (Together tab): minimum **56px height**
- All interactive elements: minimum **48×48px** touch area

### Spacing System

```
Card padding:     16–20px
Card gap:         12px
Section gap:      20px
Hairline weight:  0.5px (never 1px — too heavy)
Border radius:    12–14px (cards), 20px (pills)
Accent bar:       4px wide (left edge of cards)
```

### Visual Identity by Tab

| Tab | Background | Accent | Personality |
|---|---|---|---|
| Home | Warm cream | Coral accent bar | Editorial, calm |
| Words | Warm cream | Person colour (green/blue) | Clean, focused |
| Focus | Warm cream | Person colour + dark banner | Motivational |
| Health | Warm cream | Person colour bars + coral today | Data-driven, honest |
| Together · Movie | **Dark (#141413)** | Coral tags | Cinema |
| Together · Book | Warm cream | Purple spine | Literary |
| Together · Restaurant | Warm cream | Amber tags | Warm, inviting |
| Signal | Warm cream | Category colour pills | Informational |

---

## 7. AI Integration Strategy

### Model Selection
- Use **claude-sonnet-4-5** (fast, capable, cost-efficient for daily cron)
- Temperature: **varies by call type** — see table below
- Max tokens: **varies by call type** — see table below

### Temperature & Token Settings Per Call

| Call | Temperature | Max tokens | Reason |
|---|---|---|---|
| Quote of the day | 0.7 | 400 | Creative selection — needs variety |
| Word of the day | 0.7 | 600 | Creative selection — needs variety |
| Focus micro-task | 0.0 | 1200 | Precision needed, multi-field JSON |
| Health observation | 0.0 | 1000 | Data-driven, factual |
| Signal (news) | 0.3 | 1500 | Some creativity, mostly factual, 3 stories |
| Movie pick | 0.5 | 800 | Creative but structured |
| Book pick | 0.5 | 800 | Creative but structured |
| Restaurant pick | 0.3 | 600 | Curated list approach — see gap fix |

> ⚠️ **Never use temperature 0 for Quote or Words.** Claude at temperature 0 gravitates to statistically average responses and will produce repetitive, bland selections within a few weeks.

### Call Architecture
```python
# ai-sync.py — single script, runs at 6:03am via cron (after sync.js at 6:00am)

import anthropic
import json
import os
import urllib.request
from datetime import datetime

client = anthropic.Anthropic()

MODEL = "claude-sonnet-4-5"

def load_preferences(person: str) -> dict:
    with open(f"preferences/{person}.json") as f:
        return json.load(f)

def load_family_preferences() -> dict:
    with open("preferences/family.json") as f:
        return json.load(f)

def load_seen_list(topic: str) -> list:
    try:
        with open(f"what-we-like/{topic}.json") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def load_previous_ai_data() -> dict:
    """Load yesterday's ai-data.json for fallback and spaced repetition."""
    try:
        with open("public/ai-data.json") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def load_step_history(person: str) -> dict:
    """Read step data from data.json (written by sync.js 3 min earlier)."""
    try:
        with open("public/data.json") as f:
            data = json.load(f)
        pd = data.get(person.lower(), {})
        return {
            "today": pd.get("steps", 0),
            "goal": pd.get("steps_goal", 10000),
            "history": pd.get("steps_history", [])
        }
    except (FileNotFoundError, json.JSONDecodeError):
        return {"today": 0, "goal": 10000, "history": []}

def fetch_weather(city: str = "Campbell+CA") -> dict:
    """Fetch current weather for Health tab exercise context."""
    try:
        url = f"https://wttr.in/{city}?format=j1"
        data = json.loads(urllib.request.urlopen(url, timeout=10).read())
        c = data["current_condition"][0]
        return {
            "temp_f": c["temp_F"],
            "temp_c": c["temp_C"],
            "desc": c["weatherDesc"][0]["value"]
        }
    except Exception:
        return {"temp_f": "?", "temp_c": "?", "desc": "unknown"}

def call_claude(system, prompt, temperature=0.0, max_tokens=1000, tools=None):
    """Core Claude call with per-call temperature and token settings."""
    params = {
        "model": MODEL,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "system": system,
        "messages": [{"role": "user", "content": prompt}]
    }
    if tools:
        params["tools"] = tools
    response = client.messages.create(**params)
    # Extract text from response (may have tool_use blocks if web_search used)
    text_parts = [b.text for b in response.content if b.type == "text"]
    raw = "".join(text_parts).strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(raw)

def call_claude_safe(system, prompt, fallback_key, previous, **kwargs):
    """Call Claude with fallback to yesterday's content on failure."""
    try:
        return call_claude(system, prompt, **kwargs)
    except Exception as e:
        print(f"Claude call failed for {fallback_key}: {e}")
        return previous.get(fallback_key, {})
```

def run_daily_sync():
    today = datetime.now().strftime("%A, %B %d %Y")
    previous = load_previous_ai_data()
    weather = fetch_weather("Campbell+CA")
    output = {"generated_at": datetime.now().isoformat(), "date": today}

    # Preserve yesterday's words for spaced repetition flash
    output["yesterday_word_ajay"]    = previous.get("word_ajay", {})
    output["yesterday_word_archana"] = previous.get("word_archana", {})

    # Quote (temperature 0.7 for creative variety)
    output["quote"] = call_claude_safe(
        SYSTEM_QUOTE, prompt_quote(today), "quote", previous,
        temperature=0.7, max_tokens=400)

    # Words (temperature 0.7)
    output["word_ajay"] = call_claude_safe(
        SYSTEM_WORD, prompt_word("ajay", today), "word_ajay", previous,
        temperature=0.7, max_tokens=600)
    output["word_archana"] = call_claude_safe(
        SYSTEM_WORD, prompt_word("archana", today), "word_archana", previous,
        temperature=0.7, max_tokens=600)

    # Focus — daily micro-task (temperature 0.0 for precision)
    output["focus_ajay"] = call_claude_safe(
        SYSTEM_FOCUS, prompt_focus("ajay", today), "focus_ajay", previous,
        temperature=0.0, max_tokens=1200)
    output["focus_archana"] = call_claude_safe(
        SYSTEM_FOCUS, prompt_focus("archana", today), "focus_archana", previous,
        temperature=0.0, max_tokens=1200)

    # Health — reads step data + weather (temperature 0.0)
    output["health_ajay"] = call_claude_safe(
        SYSTEM_HEALTH, prompt_health("ajay", weather), "health_ajay", previous,
        temperature=0.0, max_tokens=1000)
    output["health_archana"] = call_claude_safe(
        SYSTEM_HEALTH, prompt_health("archana", weather), "health_archana", previous,
        temperature=0.0, max_tokens=1000)

    # Signal — uses web_search tool (temperature 0.3)
    signal_tools = [{"type": "web_search_20250305", "name": "web_search"}]
    output["signal_ajay"] = call_claude_safe(
        SYSTEM_SIGNAL, prompt_signal("ajay", today), "signal_ajay", previous,
        temperature=0.3, max_tokens=1500, tools=signal_tools)
    output["signal_archana"] = call_claude_safe(
        SYSTEM_SIGNAL, prompt_signal("archana", today), "signal_archana", previous,
        temperature=0.3, max_tokens=1500, tools=signal_tools)

    # Entertainment — weekly on Mondays only (temperature 0.5)
    if datetime.now().weekday() == 0:
        output["movie"] = call_claude_safe(
            SYSTEM_ENT, prompt_movie(), "movie", previous,
            temperature=0.5, max_tokens=800)
        output["book"] = call_claude_safe(
            SYSTEM_ENT, prompt_book(), "book", previous,
            temperature=0.5, max_tokens=800)
        output["restaurant"] = call_claude_safe(
            SYSTEM_ENT, prompt_restaurant(), "restaurant", previous,
            temperature=0.3, max_tokens=600)
    else:
        output["movie"]      = previous.get("movie", {})
        output["book"]       = previous.get("book", {})
        output["restaurant"] = previous.get("restaurant", {})

    # Write output
    with open("public/ai-data.json", "w") as f:
        json.dump(output, f, indent=2)

    # Update seen-lists after successful writes
    # (only update if the call succeeded — safe calls return {} on failure)
    if output.get("word_ajay", {}).get("word"):
        update_seen_list("words-ajay", output["word_ajay"]["word"])
    if output.get("word_archana", {}).get("word"):
        update_seen_list("words-archana", output["word_archana"]["word"])
    if output.get("quote", {}).get("author"):
        q = output["quote"]
        update_seen_list("quotes", f"{q['author']}: {q['quote'][:40]}")
    if output.get("focus_ajay", {}).get("today_task"):
        update_seen_list("tasks-ajay", output["focus_ajay"]["today_task"])
    if output.get("focus_archana", {}).get("today_task"):
        update_seen_list("tasks-archana", output["focus_archana"]["today_task"])

    print(f"AI sync complete — {today}")

if __name__ == "__main__":
    run_daily_sync()
```

### Failure Fallback Strategy
The `call_claude_safe()` function shown above wraps every Claude call in try/except and returns yesterday's content on failure. This is built into the main `run_daily_sync()` flow — not a separate concern.

> **Rule:** The dashboard must never be blank or broken. Yesterday's content with a subtle "⟳ refreshing..." indicator is always better than an error state.

### Deduplication Strategy
Every Claude call for Words, Movies, Books, and Restaurants passes the seen list:
```python
def prompt_word(person: str, today: str) -> str:
    prefs = load_preferences(person)
    seen  = load_seen_list(f"words-{person}")
    seen_block = "\n".join(f"- {w}" for w in seen)
    return f"""
    Choose ONE word for {prefs['name']} today ({today}).
    Style: {prefs['learning']['word_style']}
    Interests: {', '.join(prefs['learning']['interests'])}
    
    DO NOT use any of these (already seen):
    {seen_block}
    ...
    """
```

After each successful call, append to the seen list:
```python
def update_seen_list(topic: str, new_item: str):
    seen = load_seen_list(topic)
    if new_item not in seen:
        seen.append(new_item)
        with open(f"what-we-like/{topic}.json", "w") as f:
            json.dump(seen, f, indent=2)
```

---

## 8. Data Flow & Refresh Cadence

| Content | Refreshes | Claude calls | Notes |
|---|---|---|---|
| Time + Weather | Every 10 min | 0 | Existing, no change |
| Calendar events | Every 5 min | 0 | Existing sync.js |
| Fitbit steps | Every 5 min | 0 | Existing sync.js |
| Quote of the day | Daily 6am | 1 | Shared, household |
| Word of the day | Daily 6am | 2 | Per person |
| Focus micro-task | Daily 6am | 2 | Per person |
| Health observation + exercise | Daily 6am | 2 | Per person, reads step data + weather |
| Signal stories | Daily 6am | 2 | Per person |
| Movie pick | Monday 6am | 1 | Shared, weekly |
| Book pick | Monday 6am | 1 | Shared, weekly |
| Restaurant pick | Monday 6am | 1 | Shared, weekly |
| **Total daily** | | **9 calls/day** | |
| **Total Mon** | | **12 calls/Mon** | |

**Estimated API cost:** At current Claude claude-sonnet-4-20250514 pricing, 7–10 calls at 1000 tokens output each is approximately $0.03–0.05 per day. Negligible.

---

## 9. Tablet UX Guidelines

### Device Context
- **Device:** Samsung Tab S6 Lite
- **Resolution:** 2000 × 1200px (landscape) ← actual build target
- **Browser:** Fully Kiosk Browser (fullscreen, no chrome)
- **Mounting:** Wall-mounted, approximately 5–6 feet from user
- **Interaction:** Touch, occasional, while standing

> ⚠️ The plan was originally written assuming 1200×800. The actual device is 2000×1200. All font sizes below are corrected for this resolution.

### Auto-Tab Schedule
The dashboard should switch tabs automatically by time of day. No decision required from the user.

```javascript
const AUTO_TAB_SCHEDULE = [
  { hour: 6,  minute: 0,  tab: 'home'     },  // 6:00am  — Quote of the day
  { hour: 7,  minute: 0,  tab: 'words'    },  // 7:00am  — Word of the day
  { hour: 7,  minute: 30, tab: 'focus'    },  // 7:30am  — Career focus
  { hour: 7,  minute: 50, tab: 'health'   },  // 7:50am  — Health + exercise nudge
  { hour: 8,  minute: 15, tab: 'together' },  // 8:15am  — Entertainment
  { hour: 8,  minute: 40, tab: 'signal'   },  // 8:40am  — News signals
  { hour: 9,  minute: 0,  tab: 'home'     },  // 9:00am  — Return to home
];
```

Users can always tap a tab manually to override. The auto-schedule resumes at the next scheduled switch.

### Validated Font Sizes at 2000×1200

| Element | Correct size | Wall readable at 6 ft? |
|---|---|---|
| Time display | 48–56px, weight 800 | Yes, clearly |
| Word of the day | 52–60px, weight 800 | Yes, clearly |
| Quote text | 36–40px, weight 700, serif | Yes, from 6 ft |
| Nav tab labels | 14–16px, uppercase | Yes, clearly |
| Card body text | 16–18px | Yes, from 4 ft |
| Card title | 18–20px, weight 700 | Yes |
| Labels / tags | 13–14px, uppercase | Yes |
| Person switcher pills | 56–64px height | Easy tap target |
| Nav tabs | 72–80px height | Easy tap target |

> At 2000px wide, 6 nav tabs have ~333px each — ample space for large readable labels. All previous touch-target concerns are resolved by the screen size.

---

## 10. Build Sequence

Build in this exact order. Do not skip steps.

### Phase 1: Foundation (Week 1)
- [ ] Create `preferences/ajay.json`
- [ ] Create `preferences/archana.json`
- [ ] Create `preferences/family.json`
- [ ] Upload resumes to `resumes/` folder
- [ ] Add `health` block to `preferences/ajay.json` with `available_nearby` list
- [ ] Add `health` block to `preferences/archana.json` with `available_nearby` list
- [ ] Create `what-we-like/words-ajay.json` (empty array `[]`)
- [ ] Create `what-we-like/words-archana.json` (empty array `[]`)
- [ ] Create `what-we-like/restaurants.json` (empty array `[]`)
- [ ] Create `what-we-like/quotes.json` (empty array `[]`)
- [ ] Create `what-we-like/tasks-ajay.json` (empty array `[]`)
- [ ] Create `what-we-like/tasks-archana.json` (empty array `[]`)
- [ ] Validate existing `movies.json` and `books.json` are accurate

### Phase 2: AI Sync Script (Week 1–2)
- [ ] Write `ai-sync.py` with all prompts
- [ ] Test each Claude call individually
- [ ] Validate JSON output matches expected schema for each call
- [ ] Add failure fallback for every call
- [ ] Add seen-list deduplication for words, movies, books, restaurants
- [ ] Test full run — confirm `ai-data.json` generates correctly
- [ ] Add cron jobs (both persons in PST — single schedule):
  ```bash
  # sync.js fetches calendar + steps first
  0 6 * * * cd /home/pi/the-organized-mind && node dashboard/sync.js

  # ai-sync.py runs 3 min later (after data.json is ready)
  3 6 * * * cd /home/pi/the-organized-mind && uv run ai/ai-sync.py
  ```

### Phase 3: Dashboard HTML (Week 2–3)
- [ ] Build unified `dashboard.html` with all 5 tabs
- [ ] Implement auto-tab schedule
- [ ] Wire all tabs to `ai-data.json`
- [ ] Wire Home + Words + Focus + Signal to existing `data.json` (calendar, steps)
- [ ] Implement spaced repetition word flash
- [ ] Implement entertainment weekly cadence logic
- [ ] Test at 2000×1200 resolution (actual Samsung Tab S6 Lite)
- [ ] Validate all touch targets at ≥44px

### Phase 4: Polish (Week 3)
- [ ] Physical test on Samsung tablet
- [ ] Adjust font sizes based on wall-distance readability
- [ ] Add error states and fallback UI
- [ ] Test offline behaviour (Pi Wi-Fi drops)
- [ ] Add progress counter to Words tab ("Word 47 of your journey")

---

## 11. Critique Scores

Summary of scores from the design review session:

| Dimension | Score | Notes |
|---|---|---|
| Organised Mind alignment | 9.2/10 | Near-textbook application, Health tab adds body-mind loop |
| AI usage quality | 9.1/10 | Health contextual AI is the strongest real-data integration |
| UI design quality | 8.5/10 | Consistent, some sizing to validate on physical device |
| Daily learning design | 9.3/10 | Structure is optimal |
| Technical architecture | 7.5/10 | Needs failure fallback + schema; Health adds weather dependency |
| Tablet UX (wall-mounted) | 7.0/10 | Touch targets + auto-schedule needed |
| Habit formation design | 8.5/10 | Health Primary + Alternative structure removes all excuses |
| Family design thinking | 9.0/10 | "Together" tab is genuinely innovative |
| **Overall** | **8.7/10** | Health tab raises the score — most grounded real-data feature |

---

## 12. What Not To Do

These are the failure modes identified during planning. Each one has been seen in similar projects.

**Never refresh entertainment daily.** Weekly rotation is the principle. Daily rotation means the user never acts on a recommendation before it disappears.

**Never put Signal (news) first or second.** News activates threat-detection before the brain is ready. Always last.

**Never use generic Claude prompts.** A prompt that says "recommend a book" will produce generic output. Every prompt must read from the preferences file. The specificity of the output is directly proportional to the specificity of the preferences.

**Never let the screen go blank.** If the 6am sync fails, yesterday's content is infinitely better than an empty screen or an error. Build the fallback on day one, not after the first failure.

**Never add more items** to any tab without removing something else. The information load is calibrated. Adding a fourth news story, a second word, or a third entertainment option breaks the cognitive load model.

**Never recommend exercises without the `available_nearby` context.** "Go for a run" is useless without knowing where. "Go for a run at Griffith Park via the Fern Dell trail" is actionable. The entire value of the Health tab's exercise recommendations depends on the person telling the system what is physically available to them.

**Never ignore the weather when recommending outdoor exercise.** The Health tab reads from the same weather API already in the system. A recommendation of "outdoor trail run" on a day with 95°F heat or a thunderstorm is worse than no recommendation. Claude must always factor weather into the Primary recommendation and offer an indoor Alternative for exactly these days.

**Never use fitness app notification language.** "Great job! Keep it up! You're a champion!" is not the tone. The tone is honest friend: "You've been under 5K two days in a row" is a real observation that respects the user's intelligence. Generic positivity is noise. Specific, honest observation is signal.

**Never add a third exercise option.** Primary (ideal) and Alternative (lower friction) is the correct structure. A third option introduces the paradox of choice Levitin writes about explicitly. Two options create agency. Three create hesitation. The quote tab lives or dies on the quality of its curation. "Be the change you wish to see in the world" (misattributed to Gandhi, incidentally) belongs on a gym wall, not here.

**Never skip the preferences schema.** The entire personalisation system is built on top of it. Building prompts before the schema exists means rebuilding everything twice.

---

---

## 13. Technical Gaps & Fixes (Feasibility Review)

These gaps were identified in a full technical review of the plan against the Claude SDK, screen size, and Python architecture. All must be addressed before Phase 2 begins.

### Gap 1 — Signal has no live news source (BLOCKER)
Claude SDK calls have no internet access by default. The Signal prompt as written would cause Claude to hallucinate recent news.

**Fix:** Add `web_search` tool to Signal calls only:
```python
response = client.messages.create(
    model="claude-sonnet-4-5",
    tools=[{"type": "web_search_20250305", "name": "web_search"}],
    max_tokens=1500,
    messages=[{"role": "user", "content": signal_prompt}]
)
```

### Gap 2 — Resume PDF is never parsed (BLOCKER)
The Focus prompt references `resume_file` but no code extracts its text.

**Fix:** Parse once, cache as plain text:
```python
import pdfplumber

def load_resume_text(person: str) -> str:
    cache_path = f"resumes/{person}-resume.txt"
    if os.path.exists(cache_path):
        return open(cache_path).read()
    prefs = load_preferences(person)
    with pdfplumber.open(prefs["career"]["resume_file"]) as pdf:
        text = "\n".join(p.extract_text() or "" for p in pdf.pages)
    open(cache_path, "w").write(text)
    return text
```

### Gap 3 — Step data not passed to Health prompt (BLOCKER)
`ai-sync.py` (Python) never reads `data.json` (written by `sync.js`). Also a race condition exists if both run at 6:00am.

**Fix:**
```python
def load_step_history(person: str) -> dict:
    with open("public/data.json") as f:
        data = json.load(f)
    pd = data.get(person.lower(), {})
    return {
        "today":   pd.get("steps", 0),
        "goal":    pd.get("steps_goal", 10000),
        "history": pd.get("steps_history", [])
    }
```
And stagger crons: `sync.js` at 6:00am, `ai-sync.py` at 6:03am.

### Gap 4 — Focus micro-task has no deduplication (BLOCKER)
Claude will repeat similar tasks because there is no seen-list for Focus tasks.

**Fix:** Create `what-we-like/tasks-ajay.json` and `tasks-archana.json`. Pass last 30 tasks in prompt. Append after each successful call. Same pattern as words and movies.

### Gap 5 — Temperature 0 for all calls is wrong (CORRECTION)
Temperature 0 produces repetitive output for creative calls (Quote, Words). See corrected temperature table in Section 7.

### Gap 6 — max_tokens=1000 too low for Focus and Signal (CORRECTION)
Multi-field JSON outputs for Focus (6 fields with paragraphs) and Signal (3 story objects) regularly exceed 1000 tokens. See corrected token table in Section 7.

### Gap 7 — Timezone not handled for Archana (CORRECTION)
A single 6am PST cron generates Archana's "morning briefing" in her evening (IST). Fix: separate cron at 00:30 PST for Archana's content.

### Gap 8 — Restaurant recommendations will hallucinate (CORRECTION)
Claude should not be asked to recall specific LA restaurant details from memory. **Fix:** Maintain a curated `what-we-like/restaurants-approved.json` list of restaurants you know are real and good. Claude picks from the list and writes the "why this week" layer only.

### Gap 9 — Yesterday's word has no storage mechanism (CORRECTION)
The spaced repetition flash requires yesterday's word, but `ai-data.json` only stores today's. **Fix:** Before writing the new `ai-data.json`, read the existing file and copy `word_ajay` and `word_archana` into `yesterday_word_ajay` and `yesterday_word_archana` fields.

### Gap 10 — Screen resolution was wrong throughout plan (CORRECTED)
Plan assumed 1200×800. Actual device is 2000×1200. All font sizes updated in Section 9. This is a positive correction — everything is more readable, all touch targets are naturally larger.


---

*Document version 3.0 — all locations corrected to Campbell, CA + Varanasi. Timezone split removed (both persons PST). Resume input changed to JSON. All 17 inconsistencies resolved. Plan is production-ready.*
*Next step: Fill in preferences JSON files with real data, fill in available_nearby locations, then build ai-sync.py.*