'use strict';

// Sync orchestrator — runs every 5 minutes via cron.
// Fetches Ajay's Google Calendar + optional Archana's Calendar + Fitbit steps in parallel.
// Writes per-person data under data.ajay.* and data.archana.*
//
// Cron entry (add via: crontab -e):
//   */5 * * * * cd /home/homelab/organized-mind/dashboard && node sync.js >> /tmp/sync.log 2>&1

require('dotenv').config();

const fs   = require('fs');
const path = require('path');

const { fetchCalendar } = require('./lib/google-calendar');
const { fetchSteps }    = require('./lib/fitbit');
const { fetchWeather }  = require('./lib/weather');

const DATA_PATH = path.join(__dirname, 'data.json');

async function sync() {
  // Load existing data.json — preserve fields we don't own (quote, etc.)
  let current = {};
  try {
    current = JSON.parse(fs.readFileSync(DATA_PATH, 'utf8'));
  } catch {
    console.warn('data.json not found or unreadable — starting fresh');
  }

  // Compute date/time fields in display timezone
  const now = new Date();
  const tz  = process.env.DISPLAY_TIMEZONE || 'Asia/Kolkata';

  const updates = {
    updated_at:   now.toISOString(),
    date_display: now.toLocaleDateString('en-US', {
      weekday: 'long', month: 'long', day: 'numeric', timeZone: tz
    })
  };

  // ICS URLs — Archana's is optional
  const ajayIcsUrl    = process.env.GOOGLE_CALENDAR_ICS_URL;
  const archanaIcsUrl = process.env.ARCHANA_CALENDAR_ICS_URL || null;

  // Run all fetches in parallel — failure in one never blocks others
  const [ajayCalResult, archanaCalResult, fitbitResult, weatherResult] = await Promise.allSettled([
    fetchCalendar(ajayIcsUrl),
    archanaIcsUrl
      ? fetchCalendar(archanaIcsUrl)
      : Promise.resolve({ events: [] }),
    fetchSteps(),
    fetchWeather()
  ]);

  // Build ajay data — preserve any existing fields not being updated
  const ajay = { ...(current.ajay || {}) };

  if (ajayCalResult.status === 'fulfilled') {
    ajay.events = ajayCalResult.value.events;
  } else {
    console.warn('[ajay-calendar]  ⚠️  fetch failed:', ajayCalResult.reason?.message);
  }

  if (fitbitResult.status === 'fulfilled') {
    const { steps, steps_goal, steps_history } = fitbitResult.value;
    ajay.steps         = steps;
    ajay.steps_goal    = steps_goal;
    ajay.steps_history = steps_history;
  } else {
    console.warn('[fitbit]         ⚠️  fetch failed:', fitbitResult.reason?.message);
  }

  // Build archana data — preserve any existing fields, events from optional calendar
  const archana = { ...(current.archana || {}) };

  if (archanaCalResult.status === 'fulfilled') {
    archana.events = archanaCalResult.value.events;
  } else if (archanaIcsUrl) {
    console.warn('[archana-calendar] ⚠️  fetch failed:', archanaCalResult.reason?.message);
  }

  // Archana fitness defaults — null until a tracker is connected
  if (archana.steps === undefined) archana.steps         = null;
  if (archana.steps_goal === undefined) archana.steps_goal    = null;
  if (archana.steps_history === undefined) archana.steps_history = null;

  updates.ajay    = ajay;
  updates.archana = archana;

  // Weather for both cities
  if (weatherResult.status === 'fulfilled') {
    updates.weather = weatherResult.value;
  } else {
    console.warn('[weather]        ⚠️  fetch failed:', weatherResult.reason?.message);
  }

  // Merge — fields not in `updates` (quote, etc.) are preserved from current
  const merged = { ...current, ...updates };
  fs.writeFileSync(DATA_PATH, JSON.stringify(merged, null, 2));

  console.log(
    `[${now.toISOString()}] sync done —`,
    `ajay-cal: ${ajayCalResult.status}`,
    `| archana-cal: ${archanaIcsUrl ? archanaCalResult.status : 'skipped'}`,
    `| fitbit: ${fitbitResult.status}`,
    `| weather: ${weatherResult.status}`,
    fitbitResult.status === 'fulfilled'
      ? `(${fitbitResult.value.steps} / ${fitbitResult.value.steps_goal} steps)`
      : ''
  );
}

sync().catch(err => {
  console.error('[sync] fatal:', err.message);
  process.exit(1);
});
