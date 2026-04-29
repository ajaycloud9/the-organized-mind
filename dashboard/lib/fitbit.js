'use strict';

// Fetches today's step count from Fitbit Web API.
// Uses rolling refresh token — each call gets a new access token + saves a new refresh token.
// Scope required: activity

const fs   = require('fs');
const path = require('path');

const TOKEN_URL  = 'https://api.fitbit.com/oauth2/token';
const ENV_PATH   = path.join(__dirname, '..', '.env');

function todayDate() {
  // YYYY-MM-DD in local system time
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

// Read the current .env file into a key-value map
function readEnv() {
  const lines = fs.readFileSync(ENV_PATH, 'utf8').split('\n');
  const env = {};
  for (const line of lines) {
    const m = line.match(/^([^#=\s][^=]*)=(.*)$/);
    if (m) env[m[1].trim()] = m[2].trim();
  }
  return env;
}

// Write a single key back to .env (upsert)
function writeEnvKey(key, value) {
  let content = fs.readFileSync(ENV_PATH, 'utf8');
  const re = new RegExp(`^${key}=.*`, 'm');
  if (re.test(content)) {
    content = content.replace(re, `${key}=${value}`);
  } else {
    content = content.trimEnd() + `\n${key}=${value}\n`;
  }
  fs.writeFileSync(ENV_PATH, content);
}

async function refreshToken(clientId, clientSecret, refreshToken) {
  const creds = Buffer.from(`${clientId}:${clientSecret}`).toString('base64');
  const res = await fetch(TOKEN_URL, {
    method: 'POST',
    headers: {
      'Authorization': `Basic ${creds}`,
      'Content-Type':  'application/x-www-form-urlencoded'
    },
    body: new URLSearchParams({
      grant_type:    'refresh_token',
      refresh_token: refreshToken
    })
  });
  if (!res.ok) {
    const txt = await res.text();
    throw new Error(`Fitbit token refresh failed ${res.status}: ${txt}`);
  }
  return res.json();
}

async function fetchSteps() {
  // Re-read .env every call — the refresh token changes on each use
  const env = readEnv();

  const clientId      = env.FITBIT_CLIENT_ID;
  const clientSecret  = env.FITBIT_CLIENT_SECRET;
  const currentRefresh = env.FITBIT_REFRESH_TOKEN;

  if (!clientId || !clientSecret || !currentRefresh) {
    throw new Error('Fitbit credentials missing — run: node auth-fitbit.js');
  }

  // Exchange refresh token for a new access token + new refresh token
  const tokens = await refreshToken(clientId, clientSecret, currentRefresh);

  // Immediately save the new refresh token (rolling pattern)
  writeEnvKey('FITBIT_REFRESH_TOKEN', tokens.refresh_token);
  writeEnvKey('FITBIT_ACCESS_TOKEN',  tokens.access_token);

  // Fetch today's activity summary
  const res = await fetch(`https://api.fitbit.com/1/user/-/activities/date/${todayDate()}.json`, {
    headers: { 'Authorization': `Bearer ${tokens.access_token}` }
  });
  if (!res.ok) {
    const txt = await res.text();
    throw new Error(`Fitbit activities fetch failed ${res.status}: ${txt}`);
  }

  const data = await res.json();

  const steps      = data.summary?.steps ?? 0;
  const steps_goal = data.goals?.steps   ?? 10000;

  // Also fetch 7-day step history (single extra API call, same access token)
  let steps_history = null;
  try {
    const histRes = await fetch(
      'https://api.fitbit.com/1/user/-/activities/steps/date/today/7d.json',
      { headers: { 'Authorization': `Bearer ${tokens.access_token}` } }
    );
    if (histRes.ok) {
      const histData = await histRes.json();
      steps_history = (histData['activities-steps'] || []).map(d => ({
        date:  d.dateTime,
        value: parseInt(d.value, 10) || 0
      }));
    }
  } catch (e) {
    // Non-fatal — dashboard gracefully handles null history
    console.warn('[fitbit] 7-day history fetch failed:', e.message);
  }

  return { steps, steps_goal, steps_history };
}

module.exports = { fetchSteps };
