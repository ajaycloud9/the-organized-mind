# The Organized Mind

An ambient always-on home dashboard running on a Raspberry Pi, displayed on a wall-mounted Samsung tablet. Shows real-time calendar events, Fitbit steps, world clocks, top priorities, and family health metrics — no cloud subscriptions required.

![Dashboard running on Samsung Tab S6 Lite](dashboard/public/screenshots/dashboard.png)

> Live on a wall-mounted Samsung Tab S6 Lite — Mumbai IST + LA PT clocks, live weather, shared calendars, and 7-day step history for both household members.

## Architecture

```
sync.js (cron every 5 min)
    |
    ├── Google Calendar ICS → next_event, deep_work_blocks
    └── Fitbit API          → steps today
          |
          v
    data.json  ←──  iOS Shortcut (Archana's steps via POST /archana-health)
          |
          v
    Express server (port 3000)
          |
          v
    dashboard.html (auto-refreshes every 60s)
          |
          v
    Samsung Tab S6 Lite — Fully Kiosk Browser, fullscreen, wall-mounted
```

## Stack

- **Node.js / Express** — local web server on Raspberry Pi
- **node-ical** — parses Google Calendar ICS feeds
- **Fitbit Web API** — step count via OAuth2
- **iOS Shortcuts** — pushes Apple Watch health data from iPhone
- **Fully Kiosk Browser** — Android kiosk mode for the tablet display

## Setup

### 1. Clone and install

```bash
git clone https://github.com/ajaycloud9/the-organized-mind.git
cd the-organized-mind/dashboard
npm install
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your credentials (see comments inside)
```

You'll need:
- **Google Calendar ICS URL** — from Google Calendar → Settings → "Secret address in iCal format"
- **Fitbit credentials** — create a Personal app at [dev.fitbit.com](https://dev.fitbit.com/apps/new)

### 3. Authorize Fitbit (one-time)

```bash
node auth-fitbit.js
# Opens browser → approve access → tokens saved to .env automatically
```

### 4. Start the server

```bash
node server.js
# Dashboard: http://localhost:3000/dashboard.html
```

### 5. Start sync (cron)

```bash
node sync.js
# Runs every 5 minutes, updates data.json
```

## Home Automation Guides

- [Apple Watch → Dashboard via iOS Shortcut](home-automation/apple-shortcut.md)
- [Raspberry Pi Kiosk Setup](home-automation/rasperrib-kiosk.md)
- [Ops Runbook](home-automation/kiosk-ops-runbook.md)

## Project Structure

```
dashboard/
├── server.js           # Express server
├── sync.js             # Cron: fetches Calendar + Fitbit → data.json
├── auth-fitbit.js      # One-time Fitbit OAuth2 setup
├── .env.example        # Credential template (copy to .env)
├── lib/
│   ├── fitbit.js           # Fitbit API client
│   └── google-calendar.js  # ICS parser
└── public/
    └── dashboard.html      # Single-page dashboard UI

home-automation/
├── apple-shortcut.md       # iOS Shortcut setup guide
├── rasperrib-kiosk.md      # Pi + Samsung tablet kiosk setup
└── kiosk-ops-runbook.md    # Ops reference & session handoff doc
```
