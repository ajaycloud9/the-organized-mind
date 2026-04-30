const express = require('express');
const path = require('path');
const fs = require('fs');
const app = express();
const PORT = 3000;
const DATA_PATH = path.join(__dirname, 'data.json');
const AI_DATA_PATH = path.join(__dirname, '..', 'ai', 'output', 'ai-data.json');

app.use(express.json());
app.use(express.text());
app.use(express.raw({ type: '*/*' })); // catch-all: no Content-Type (iOS Shortcuts quirk)

// Serve static files (dashboard.html, assets)
app.use(express.static(path.join(__dirname, 'public')));

// API endpoint — dashboard reads fresh data here
app.get('/data', (req, res) => {
  res.sendFile(DATA_PATH);
});

// API endpoint — dashboard reads AI-generated content here
app.get('/ai-data', (req, res) => {
  if (!fs.existsSync(AI_DATA_PATH)) {
    return res.status(404).json({ error: 'ai-data.json not yet generated — run ai-sync.py' });
  }
  res.sendFile(AI_DATA_PATH);
});

// POST endpoint — sync.js or manual curl writes data here (merge, not replace)
app.post('/update-data', (req, res) => {
  let current = {};
  try { current = JSON.parse(fs.readFileSync(DATA_PATH, 'utf8')); } catch {}
  const merged = { ...current, ...req.body };
  fs.writeFileSync(DATA_PATH, JSON.stringify(merged, null, 2));
  res.json({ status: 'ok', updated_at: new Date().toISOString() });
});

// POST /archana-health — receives step data from iOS Shortcut on Archana's iPhone
// Shortcut sends JSON: { date: "YYYY-MM-DD", steps: "val1\nval2\n..." }
// steps can be newline-separated hourly values (sum them) or a single number
app.post('/archana-health', (req, res) => {
  try {
    console.log(`[archana-health] raw body:`, JSON.stringify(req.body));
    console.log(`[archana-health] content-type:`, req.headers['content-type']);

    // Normalise body — handles JSON-parsed object, plain string, raw Buffer, or undefined
    let rawBody = req.body;
    if (Buffer.isBuffer(rawBody)) rawBody = rawBody.toString('utf8');
    const body = typeof rawBody === 'string' ? JSON.parse(rawBody) : (rawBody || {});

    // Parse steps — newline-separated = multi-day batch (oldest first), single = today
    const rawSteps = String(body.steps || '0');
    const stepValues = rawSteps.split('\n').map(s => parseFloat(s.trim()) || 0);

    // Normalise date — the sent date = the LAST (most recent) day in the batch
    const rawDate = body.date ? new Date(body.date) : new Date();
    const endDate = isNaN(rawDate) ? new Date() : rawDate;

    // Read current data.json
    let data = {};
    try { data = JSON.parse(fs.readFileSync(DATA_PATH, 'utf8')); } catch {}

    const archana = data.archana || {};
    let history = archana.steps_history || [];

    // Upsert each day: day[i] = endDate - (N-1-i) days  (oldest first order)
    stepValues.forEach((val, i) => {
      const d = new Date(endDate);
      d.setDate(d.getDate() - (stepValues.length - 1 - i));
      const dateKey = d.toLocaleDateString('en-CA');
      const idx = history.findIndex(e => e.date === dateKey);
      if (idx >= 0) history[idx].value = Math.round(val);
      else history.push({ date: dateKey, value: Math.round(val) });
    });

    // Keep only last 7 days, sorted ascending
    history = history.sort((a, b) => a.date.localeCompare(b.date)).slice(-7);

    // steps = the most recent date's value in the final history (not just the batch end)
    const latest = history[history.length - 1];
    const todaySteps = latest.value;
    const dateStr = latest.date;

    archana.steps         = todaySteps;
    archana.steps_goal    = archana.steps_goal ?? 10000;
    archana.steps_history = history;

    data.archana = archana;
    fs.writeFileSync(DATA_PATH, JSON.stringify(data, null, 2));

    console.log(`[${new Date().toISOString()}] archana-health: ${stepValues.length} days, ${todaySteps} steps today (${dateStr})`);
    res.json({ ok: true, date: dateStr, days: stepValues.length, steps: todaySteps });
  } catch (err) {
    console.error('[archana-health] parse error:', err.message);
    res.status(400).json({ error: err.message });
  }
});

// Health check
app.get('/health', (req, res) => res.json({ status: 'ok' }));

app.listen(PORT, '0.0.0.0', () => {
  console.log(`Dashboard server running at http://10.0.0.171:${PORT}`);
  console.log(`Dashboard: http://10.0.0.171:${PORT}/dashboard.html`);
});
