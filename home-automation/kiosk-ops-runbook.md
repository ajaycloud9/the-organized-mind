# Kiosk Dashboard — Ops Runbook & AI Session Handoff

> Last updated: April 28, 2026 (Apple Watch / iOS Shortcut integration added; PM2 configured)
> Use this file to bootstrap any new AI session working on this project.

---

## 1. What This Is

An ambient always-on dashboard displayed on a **Samsung Galaxy Tab S6 Lite** wall-mounted in the home.
Served by a **Raspberry Pi** running an Express.js server.
Styled with exact **Anthropic brand guidelines** (fonts, colors, border-radius).
Shows: IST + PT world clocks, live weather for both cities, top priorities, deep work blocks, **steps today** (Fitbit), next calendar event, a daily quote, and house member avatars (Ajay + Archana).

---

## 2. Infrastructure

| Thing | Value |
|---|---|
| Raspberry Pi IP | `10.0.0.171` (also `10.0.0.170`, `172.17.0.1`) |
| Pi username | `homelab` |
| Pi Node.js version | v20.19.5 |
| Dashboard project path | `~/organized-mind/dashboard/` |
| Express port | `3000` (bound `0.0.0.0`) |
| Dashboard URL | `http://10.0.0.171:3000/dashboard.html` |
| Tablet model | Samsung Galaxy Tab S6 Lite (SM-P613) |
| Tablet IP | `10.0.0.69` |
| Tablet OS | Android 14, 2000×1200px landscape |
| Fully Kiosk version | v1.60.1-play (free — has watermark overlay) |
| Fully Kiosk REST API | `http://10.0.0.69:2323` |
| Fully Kiosk REST password | `1234` |
| Tablet MAC (for DHCP reservation) | `36:D6:D3:69:65:EA` |

---

## 3. Key Files

```
~/organized-mind/dashboard/
├── server.js           # Express server (port 3000)
├── sync.js             # Cron orchestrator — fetches Calendar + Fitbit, writes data.json
├── auth-fitbit.js      # One-time Fitbit OAuth2 setup script (run once via SSH tunnel)
├── data.json           # Live data store; polled by dashboard every 60s
├── .env                # All credentials (gitignored)
├── .env.example        # Template with placeholder values (committed)
├── .gitignore          # Ignores .env, fitbit-tokens.json, node_modules/
├── package.json        # Dependencies: express, node-ical, dotenv
├── lib/
│   ├── google-calendar.js  # Fetches + parses Google Calendar ICS → next_event, deep_work_blocks
│   └── fitbit.js           # Fetches Fitbit step count with rolling token refresh
└── public/
    ├── dashboard.html  # The dashboard page (single-file app)
    ├── ajay.png        # Ajay's comic avatar
    └── archana.png     # Archana's comic avatar

/home/homelab/git/home-automation/
├── kiosk-ops-runbook.md      ← this file
├── google-calander-secret.txt  # Google Calendar ICS secret URL (already in .env)
├── ajay.png                  # source copy of Ajay avatar
└── archana.png               # source copy of Archana avatar
```

---

## 4. Server (server.js)

**Endpoints:**
- `GET /dashboard.html` — serves the dashboard (Express static middleware)
- `GET /data` — returns `data.json` to the dashboard frontend (polled every 60s)
- `POST /update-data` — writes `req.body` to `data.json` (merge, not replace)
- `POST /archana-health` — receives Apple Watch step data from iOS Shortcut on Archana's iPhone
- `GET /health` — returns `{"status":"ok"}`

**Managed via PM2 (installed April 28, 2026 — auto-starts on reboot):**
```bash
pm2 status                           # check process is online
pm2 restart organized-mind-dashboard  # after code changes
pm2 logs organized-mind-dashboard     # live log output
pm2 save                             # persist after any pm2 changes
```

**To re-register PM2 startup if needed:**
```bash
pm2 startup  # prints the sudo command — copy and run it
pm2 save
```

**Check server is running:**
```bash
curl http://10.0.0.171:3000/health
# → {"status":"ok"}
```

---

## 5. Live Data Sync (sync.js + cron)

`sync.js` is the orchestrator that runs every 5 minutes via cron. It:
1. Calls `lib/google-calendar.js` to fetch the ICS feed → writes `next_event` + `deep_work_blocks`
2. Calls `lib/fitbit.js` to fetch today's steps → writes `fitbit.steps` + `fitbit.steps_goal`
3. Reads current `data.json`, merges in the new values (preserving `quote`, `top_priorities`, etc.), writes back

**Install the cron job (already installed):**
```bash
crontab -e
# Add this line:
*/5 * * * * cd /home/homelab/organized-mind/dashboard && node sync.js >> /tmp/sync.log 2>&1
```

**Run manually to test:**
```bash
cd ~/organized-mind/dashboard && node sync.js
```

**Check the log:**
```bash
tail -20 /tmp/sync.log
# Expected: [ISO timestamp] sync done — calendar: fulfilled | fitbit: fulfilled (11166 / 10000 steps)
```

---

## 6. Google Calendar ICS Integration

**Approach: ICS secret feed — no OAuth2, no Google API keys required.**

### How to get the ICS URL
1. Open Google Calendar → Settings → click the calendar name on the left
2. Scroll to "Integrate calendar"
3. Copy the **Secret address in iCal format** URL
4. Paste into `.env` as `GOOGLE_CALENDAR_ICS_URL`

> **Reference:** [Google Calendar ICS integration docs](https://support.google.com/calendar/answer/37648)
> The "Secret address" URL is read-only and requires no authentication — treat it like a password (keep it in `.env`, not in git).

### Key file: `lib/google-calendar.js`
- Uses `node-ical` package (`ical.async.fromURL`)
- Expands **recurring events** using `ev.rrule.between(now, windowEnd)` — critical for repeating events
- Filters **deep work blocks** by event color: checks `ev.color` against `DEEP_WORK_COLOR` env var (default: `sage`)
- Returns `{ next_event: { title, time }, deep_work_blocks: [{ day, time, label }] }`

### `.env` vars
```
GOOGLE_CALENDAR_ICS_URL=https://calendar.google.com/calendar/ical/YOUR_EMAIL/private-SECRET/basic.ics
DISPLAY_TIMEZONE=Asia/Kolkata
DEEP_WORK_COLOR=sage
```

### Deep work color matching
In Google Calendar, color a focus event **Sage** (the olive-green swatch). The `lib/google-calendar.js` checks `ev.color` against a known set: `{sage, basil, teal, green, emerald}`. To change the target color, update `DEEP_WORK_COLOR` in `.env`.

---

## 7. Fitbit Step Count Integration

**Approach: Fitbit Web API v1 (legacy) with OAuth2 + rolling refresh token.**

> ⚠️ **Deprecation notice**: The legacy Fitbit Web API is deprecated and will be shut down **September 2026**.
> Migration path: **Google Health API** (see Section 12 — Future Migration).

### Reference links (used during setup)
| Resource | URL |
|---|---|
| Fitbit developer console | https://dev.fitbit.com/apps |
| Fitbit OAuth2 docs | https://dev.fitbit.com/build/reference/web-api/developer-guide/authorization/ |
| Fitbit Activities API | https://dev.fitbit.com/build/reference/web-api/activity/get-daily-activity-summary/ |
| Google Health API scopes | https://developers.google.com/health/scopes |
| Google Health API setup | https://developers.google.com/health/setup |
| Google Health daily rollup | https://developers.google.com/health/reference/rest/v4/users.dataTypes.dataPoints/dailyRollUp |

### One-time setup: Register a Fitbit app
1. Go to https://dev.fitbit.com/apps → **Register an App**
2. Application type: **Personal**
3. OAuth 2.0 Application Type: **Personal**
4. Redirect URI: `http://localhost:8081/callback` (Fitbit never visits this — it's just a local callback)
5. Required scope: `activity` (covers steps, daily summary)
6. Save — note the **Client ID** and **Client Secret** → paste into `.env`

### One-time setup: Run auth-fitbit.js
```bash
# On your Mac/laptop, open SSH tunnel so localhost:8081 is forwarded to Pi:
ssh -L 8081:localhost:8081 homelab@10.0.0.171

# In another terminal on Pi:
cd ~/organized-mind/dashboard && node auth-fitbit.js
# → Opens browser for OAuth consent → saves FITBIT_ACCESS_TOKEN + FITBIT_REFRESH_TOKEN to .env
```

### `.env` vars
```
FITBIT_CLIENT_ID=23VJBX
FITBIT_CLIENT_SECRET=<your_secret>
FITBIT_ACCESS_TOKEN=<set by auth-fitbit.js>
FITBIT_REFRESH_TOKEN=<set by auth-fitbit.js — rolling>
```

### Key file: `lib/fitbit.js`
- **Rolling refresh token pattern**: reads `.env` fresh each call → calls `refreshToken()` → immediately writes new `FITBIT_ACCESS_TOKEN` + `FITBIT_REFRESH_TOKEN` back to `.env` using regex upsert → then fetches steps
- **Date format**: Fitbit rejects the string `"today"`. Must use `YYYY-MM-DD` format. `todayDate()` helper computes this from `new Date()`
- **Endpoint**: `GET /1/user/-/activities/date/YYYY-MM-DD.json`
- Returns `{ steps: Number, steps_goal: Number }`

### Confirmed working
Live test on April 28, 2026: **11,166 / 10,000 steps** returned correctly from API.

---

## 8. Dashboard Design (dashboard.html)

### Brand
- Based on exact **Anthropic brand guidelines** — colors and fonts extracted from `ant-brand.shared.ce0c0ba6b.min.css`
- Fonts loaded from Anthropic's CDN (`cdn.prod.website-files.com`)
  - **Anthropic Sans** (Roman + Italic, weight 300–800) — times, headings, labels
  - **Anthropic Serif** (Roman + Italic) — priority text body copy, quote

### Anthropic Color Tokens
| CSS var | Hex | Anthropic swatch name |
|---|---|---|
| `--bg` | `#faf9f5` | `--swatch--ivory-light` |
| `--surface` | `#f0eee6` | `--swatch--ivory-medium` (card bg) |
| `--surface2` | `#e8e6dc` | `--swatch--ivory-dark` |
| `--text` | `#141413` | `--swatch--slate-dark` |
| `--text2` | `#3d3d3a` | `--swatch--slate-medium` |
| `--muted` | `#5e5d59` | `--swatch--slate-light` |
| `--hairline` | `#d1cfc5` | `--swatch--cloud-light` |
| `--accent` | `#c6613f` | terracotta accent |
| `--clay` | `#d97757` | clay accent variant |

### Layout
```
┌─────────────────────────────────────────────────────────────────┐
│  DATE LABEL                                   ARCHANA  AJAY     │
│  Mumbai·IST  |  Los Angeles·PT                Organized Mind   │
│  ☀️ 28°C         ☀️ 18°C                                         │
├─────────────────────────────────────────────────────────────────┤
│  PRIORITIES   │  DEEP WORK   │  STEPS TODAY  │  NEXT UP        │
│               │              │  [step arc]   │                  │
│               │              │  Daily Goal   │                  │
├─────────────────────────────────────────────────────────────────┤
│  "Protect your mornings."                    Updated 4:00 PM   │
└─────────────────────────────────────────────────────────────────┘
```

### Key CSS decisions
- `grid-template-rows: auto 1px 1fr auto` (header / divider / cards / footer)
- Cards: `border-radius: 20px`, `border: 1px solid var(--hairline)`
- Deep work blocks inside card: `border-radius: 14px`
- Avatars: `48px` circles, `object-position: top center`, green status dot `#6bbf7c`
- Main grid: `1.15fr 0.95fr 0.82fr 0.82fr`

### Android WebView Dark Mode Fix
Android 14 WebView algorithmically inverts page colors even when system dark mode is OFF.
**Fix — all three lines are required:**
```html
<meta name="color-scheme" content="light only">
```
```css
:root { color-scheme: light only; }
html { background: #faf9f5; forced-color-adjust: none; }
* { forced-color-adjust: none; }
```
The word `only` in `light only` is critical — `light` alone is not enough.

---

## 9. data.json Schema (current — as of April 28, 2026)

> **Note**: Legacy top-level `fitbit` and `next_event` fields are preserved in the file but not read by the current dashboard. The dashboard reads `ajay.*` and `archana.*` only.
> `archana.events` is populated once `ARCHANA_CALENDAR_ICS_URL` is added to `.env`.

```json
{
  "updated_at": "2026-04-28T06:00:00.000Z",
  "date_display": "Tuesday, April 28",
  "top_priorities": ["Task 1", "Task 2", "Task 3"],
  "deep_work_blocks": [],
  "quote": "Protect your mornings.",
  "ajay": {
    "events": [
      { "title": "🌅 Morning Routine", "time": "6:30 PM", "day": "Today", "is_next": true }
    ],
    "steps": 11273,
    "steps_goal": 10000,
    "steps_history": [
      { "date": "2026-04-22", "value": 9800 },
      { "date": "2026-04-23", "value": 11200 },
      { "date": "2026-04-24", "value": 8430 },
      { "date": "2026-04-25", "value": 10100 },
      { "date": "2026-04-26", "value": 9200 },
      { "date": "2026-04-27", "value": 11273 },
      { "date": "2026-04-28", "value": 11273 }
    ]
  },
  "archana": {
    "events": [],
    "steps": 7842,
    "steps_goal": 10000,
    "steps_history": [
      { "date": "2026-04-22", "value": 7320 },
      { "date": "2026-04-23", "value": 14114 },
      { "date": "2026-04-24", "value": 20932 },
      { "date": "2026-04-25", "value": 11641 },
      { "date": "2026-04-26", "value": 7618 },
      { "date": "2026-04-27", "value": 22395 },
      { "date": "2026-04-28", "value": 7842 }
    ]
  }
}
```

**Manually update priorities or quote from Pi:**
```bash
curl -X POST http://10.0.0.171:3000/update-data \
  -H "Content-Type: application/json" \
  -d '{"top_priorities": ["New task 1", "New task 2"], "quote": "Ship it."}'
```

---

## 10. Weather

Uses [wttr.in](https://wttr.in) — no API key required.
- Mumbai: `https://wttr.in/Mumbai?format=j1`
- Los Angeles: `https://wttr.in/Los+Angeles?format=j1`

Refreshes every **10 minutes** client-side via `setInterval`. Temps in °C.
Falls back silently (console.warn) if offline.

---

## 11. Fully Kiosk Remote Commands

Base: `http://10.0.0.69:2323/?cmd=COMMAND&password=1234&type=json`

| Command | Purpose |
|---|---|
| `getDeviceInfo` | Confirm tablet is reachable |
| `loadUrl&url=URL` | Navigate to a URL |
| `clearCache` | Clear WebView cache |
| `getScreenshot` | Download PNG screenshot |
| `listSettings` | Dump all current settings as JSON |
| `setStringSetting&setting=KEY&value=VALUE` | Change a setting remotely |

**Full refresh workflow (always use this after editing dashboard.html):**
```bash
TS=$(date +%s) && \
  curl -s "http://10.0.0.69:2323/?cmd=clearCache&password=1234&type=json" && \
  sleep 2 && \
  curl -s "http://10.0.0.69:2323/?cmd=loadUrl&url=http://10.0.0.171:3000/dashboard.html?v=${TS}&password=1234&type=json" && \
  sleep 3 && \
  curl -s "http://10.0.0.69:2323/?cmd=getScreenshot&password=1234" -o /tmp/tablet.png && echo "screenshot done"
```

---

## 12. Fully Kiosk Settings To Configure (Manual on tablet)

| Setting | Location in app | Target value |
|---|---|---|
| Start URL | Web Content Settings | `http://10.0.0.171:3000/dashboard.html` |
| Show Action Bar | Web Content Settings | **OFF** (removes "Fully Kiosk Browser" title bar) |
| Show Address Bar | Web Content Settings | **OFF** |
| Keep Screen On | Device Management | **ON** |
| Kiosk Mode | Kiosk Settings | **ON** |
| Hide Navigation Bar | Device Management | **ON** |
| Hide Status Bar | Device Management | **ON** |
| Enable Remote Admin | Remote Administration | **ON** |
| Remote Admin from Local Network | Remote Administration | **ON** ← required for REST API |

---

## 13. TODO / Pending

- [x] **PM2**: Installed — server auto-starts on reboot via `pm2-homelab` systemd service
- [x] **Apple Watch / iOS Shortcut**: Archana's steps flow into dashboard via `/archana-health` — see Section 16
- [ ] **Archana's Google Calendar**: Add `ARCHANA_CALENDAR_ICS_URL=<ics_url>` to `.env` — sync.js picks it up automatically
- [ ] **Fully Kiosk — Hide Address Bar**: Currently visible — go to Web Content Settings → Show Address Bar → OFF
- [ ] **Fully Kiosk — Hide Action Bar**: Disable the "Fully Kiosk Browser" toolbar
- [ ] **Fully Kiosk — Kiosk Mode**: Enable lockdown mode, keep screen on, hide nav/status bars
- [ ] **Router DHCP reservation**: Reserve tablet MAC `36:D6:D3:69:65:EA` → `10.0.0.69`
- [ ] **Fully Kiosk license**: €7.90 PLUS license removes the watermark overlay
- [ ] **Fitbit API migration** (before Sept 2026): Migrate from legacy Fitbit Web API to Google Health API — see Section 14

---

## 14. Future: Fitbit → Google Health API Migration (before Sept 2026)

The legacy **Fitbit Web API v1** is deprecated and shuts down **September 2026**.
Replace it with the **Google Health API** which Google acquired from Fitbit.

### Key reference links
| Resource | URL |
|---|---|
| Google Health API overview | https://developers.google.com/health |
| OAuth2 + project setup | https://developers.google.com/health/setup |
| Available data scopes | https://developers.google.com/health/scopes |
| Daily rollup endpoint | https://developers.google.com/health/reference/rest/v4/users.dataTypes.dataPoints/dailyRollUp |

### Relevant scopes for this dashboard
| Scope | Data |
|---|---|
| `https://www.googleapis.com/auth/health.activity` | Steps, active minutes, distance |
| `https://www.googleapis.com/auth/health.heart_rate` | HRV, resting heart rate |
| `https://www.googleapis.com/auth/health.sleep` | Sleep score, stages |

### Migration plan
1. Enable Google Health API in Google Cloud Console (same project as Calendar if already set up)
2. Add the `health.activity` scope to OAuth consent screen
3. Run a one-time OAuth2 flow (similar to `auth-fitbit.js` — can reuse the pattern)
4. Replace `lib/fitbit.js` with a `lib/google-health.js` that calls:
   - `GET https://health.googleapis.com/v4/users/-/dataTypes/com.google.step_count.delta/dataPoints:dailyRollUp`
5. Update `sync.js` to call `fetchHealth()` instead of `fetchSteps()`
6. Keep `fitbit.steps` / `fitbit.steps_goal` keys in `data.json` unchanged — dashboard HTML needs no changes

---

## 15. Lessons Learned

1. **Android WebView dark mode** — auto-inverts even when system dark mode is OFF. Must use `color-scheme: light only` (the `only` keyword blocks algorithmic inversion). `forced-color-adjust: none` on `*` is belt-and-suspenders.
2. **Fully Kiosk REST port 2323** — requires "Remote Admin from Local Network" enabled. This is a *separate* toggle from "Enable Remote Admin" — both must be ON.
3. **Cache busting** — After any HTML/CSS change, always run `clearCache` before `loadUrl`, and append `?v=$(date +%s)` to the URL. Skipping this shows stale content.
4. **Fully Kiosk free watermark** — The "Please Get a License" overlay is the free-tier watermark. The dashboard design is correct underneath it.
5. **Express server binding** — Must bind to `0.0.0.0` (not `localhost`) so the tablet on the LAN can reach it.
6. **Fitbit date format** — The Fitbit activities endpoint rejects the string `"today"`. Must pass the actual date as `YYYY-MM-DD`. Use `new Date()` to compute it, not a static string.
7. **Rolling refresh token** — Fitbit OAuth2 tokens are single-use. After each token refresh, the new `FITBIT_REFRESH_TOKEN` must be written back to `.env` immediately. Failing to do so means the next sync call gets a 401 and can't recover.
8. **Fitbit app type for local OAuth** — When registering on dev.fitbit.com, set application type to **Personal**. The redirect URI `http://localhost:8081/callback` is valid — Fitbit only redirects the browser, it never makes a server-side request to the URL.
9. **ICS recurring events** — `node-ical` parses the RRULE but only exposes the *base* event start/end unless you call `ev.rrule.between(now, windowEnd)` explicitly. Without this, recurring events (daily standup, morning routine) appear to be in the past.
10. **Google Calendar ICS secret URL** — Treat the secret ICS URL as a credential. It's unauthenticated — anyone with the URL can read your calendar. Store it in `.env` only, never commit to git.
11. **dotenvx** — If `dotenvx` is installed globally, running `node sync.js` via cron may show `◇ injected env (7)` in the log. This is the dotenvx wrapper injecting env vars — not an error.
12. **iOS Shortcuts no Content-Type** — iOS Shortcuts does not always send `Content-Type: application/json` even when the body is JSON. `express.json()` silently ignores such requests. Fix: add `express.raw({ type: '*/*' })` middleware and manually parse `Buffer.toString('utf8')` in the route.
13. **Multi-day batch date mapping** — When the Shortcut sends `N` newline-separated step values with only an end date, map each value to `endDate - (N-1-i)` days to reconstruct the per-day dates (oldest-first order).
14. **`archana.steps` from history, not batch** — Always derive `archana.steps` from `history[history.length-1].value` after sorting — not from the last item in the incoming payload. This prevents an older batch overwriting a newer day already stored.
15. **Apple UTC vs local timezone mismatch** — Apple Watch steps group by UTC day internally. A Shortcut using "Group by Day" uses the device local timezone (PST). Steps near midnight may appear on different calendar days vs. what Apple Fitness shows. Mitigation: show a 7-day average line on Archana's chart — it's immune to single-day noise.
16. **PM2 startup requires manual sudo** — `pm2 startup` only *prints* the command to register the systemd service. You must copy-paste and run that `sudo env PATH=...` command manually, then `pm2 save`.

---

## 16. Apple Watch → Dashboard via iOS Shortcut (Archana)

**Approach: Free. No third-party app. Uses iOS Shortcuts + Apple HealthKit.**

Archana runs a Shortcut on her iPhone that reads 7 days of step counts from Apple Health and POSTs them to the Pi. The server upserts each day into a rolling 7-day history in `data.json`. The dashboard picks it up on its 60-second poll.

### Flow
```
Apple Watch → Apple Health (on iPhone)
    ↓  iOS Shortcut (manual or daily automation)
iPhone  →  POST http://10.0.0.171:3000/archana-health
    ↓
Pi server upserts archana.steps + archana.steps_history in data.json
    ↓  dashboard polls /data every 60s
Tablet shows Archana's arc + 7-day bar chart + weekly average line
```

### Pi endpoint: `POST /archana-health`

**Request body (JSON):**
```json
{ "date": "2026-04-27", "steps": "7320\n14114\n20932\n11641\n7618\n22395\n7842" }
```
- `date` — most recent day in the batch (ISO 8601: `2026-04-27`)
- `steps` — newline-separated values, oldest first (one per day)

**Response:**
```json
{ "ok": true, "date": "2026-04-27", "days": 7, "steps": 7842 }
```

The server handles:
- Multi-day batch (newline-separated, all in one POST)
- Single-day POST
- Missing `Content-Type` header (iOS Shortcuts quirk) via `express.raw({ type: '*/*' })`
- Any JS-parseable date format (ISO 8601, RFC 2822, etc.) via `new Date(body.date)`

### iOS Shortcut configuration

**Option A — Repeat loop (7 separate POSTs, one per day):**
1. `Find Health Samples` → Type: Step Count, Group By: Day, Sort: Start Date Oldest First, Limit: 7
2. `Repeat with Each` over the result
3. Inside loop: `Get Contents of URL`
   - URL: `http://10.0.0.171:3000/archana-health`
   - Method: POST, Body: JSON
   - Field `date`: `Repeat Item → Start Date → ISO 8601` → gives `2026-04-27`
   - Field `steps`: `Repeat Item → Value`
4. End Repeat

**Option B — Single POST (all 7 values, newline-joined):**
1. `Find Health Samples` → same as above, no limit
2. `Get Contents of URL` with `steps` = the list variable (Shortcuts joins list items with newlines automatically), `date` = today in ISO 8601

### Automating the Shortcut
Shortcuts app → Automations → New → Time of Day (e.g. 9:00 PM daily) → select this shortcut → **Ask Before Running: OFF**

### Timezone caveat
Apple Health stores data in UTC; the Shortcut "Group by Day" uses device local time (PST). Steps near midnight may appear on different calendar days vs. Apple Fitness. **Mitigation**: Archana's bar chart shows a solid **7-day average line** alongside the dashed goal line — the average is robust to single-day misattribution.

### Debugging
```bash
# Live log
pm2 logs organized-mind-dashboard

# Check stored data
python3 -c "import json; d=json.load(open('/home/homelab/organized-mind/dashboard/data.json')); a=d['archana']; print('steps today:', a['steps']); [print(' ', x['date'], x['value']) for x in a['steps_history']]"

# Manual test
curl -s -X POST http://10.0.0.171:3000/archana-health \
  -H "Content-Type: application/json" \
  -d '{"date":"2026-04-28","steps":"8500"}'
```

