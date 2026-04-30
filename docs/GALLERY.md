# Dashboard Gallery

Screenshots captured directly from the Samsung Tab S6 Lite (2000×1200, Fully Kiosk Browser).

---

## 1. Home

![Home tab](screenshots/01-home.png)

The morning command centre. Shows dual-city weather (Campbell, CA + Varanasi, India) with 2-day forecasts on dark cards, next 5 calendar events per person with color-coded backgrounds, and a daily AI-curated quote with contextual "why today" reasoning.

---

## 2. Words

![Words tab](screenshots/02-words.png)

Daily vocabulary builder. Claude selects a word aligned to each person's interests, provides definitions, example sentences in context, and synonym/antonym chips. Words are never repeated thanks to the seen-list deduplication system.

---

## 3. Focus

![Focus tab](screenshots/03-focus.png)

Career progression tracker. Displays current role, a concrete 15–20 minute micro-task for the day (generated from career goals in preferences), and a three-column journey ladder (Now → Next → Future) showing specific competencies to build.

---

## 4. Health

![Health tab](screenshots/04-health.png)

Fitbit-powered activity dashboard. Three stat cards (today's steps, 7-day average, best this week) with goal indicators, a 7-day bar chart with goal line, and an AI observation that synthesises the week's pattern with weather-aware nudges.

---

## 5. Together

![Together tab](screenshots/05-together.png)

Shared entertainment picks. Cycles through Movie, Book, and Restaurant recommendations. Each card includes metadata (year, rating, runtime), genre pills, a Claude-written pitch explaining *why* this pick suits the household, and streaming availability.

---

## 6. Signal

![Signal tab](screenshots/06-signal.png)

Personalised news intelligence. Surfaces 2–3 stories per person from their professional domains (ML infrastructure, network hardware, etc.) with source attribution, summaries, and "why it matters" analysis tied to their actual work context.

---

## Design System

- **Background**: Warm cream (`#faf9f5`) — easy on eyes in ambient lighting
- **Weather cards**: Dark surface (`#191918`) for contrast and visual weight
- **Calendar**: Person-tinted backgrounds (green for Ajay, blue for Archana)
- **Quote card**: Stone/beige (`#dbd5ca`) — warm and readable
- **Together card**: Dark surface with accent genre pills
- **Navigation**: Dark bottom bar with white active state
- **Typography**: System sans-serif, large for tablet readability at distance

All content refreshes daily at 6am via cron. The dashboard auto-rotates tabs on a morning schedule to match when each information category is most useful.
