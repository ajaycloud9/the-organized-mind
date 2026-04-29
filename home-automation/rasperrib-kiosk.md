# The Organized Mind — Samsung Kiosk Display Setup

> **Sub-plan of:** The Organized Mind (main technical plan)
> **Replaces:** Skylight Calendar 2 (Week 7 of main plan)
> **Goal:** Turn your Samsung tablet into a fully custom ambient display, served from your
> Raspberry Pi over local Wi-Fi, locked down with Fully Kiosk Browser.

**Effort:** ~3–5 hours total, one-time setup
**Cost:** €7.90 one-time Fully Kiosk Plus license (~$8.50). Everything else free.
**Prerequisites:** Raspberry Pi already running n8n (Week 1 of main plan complete)

---

## How It Works — Architecture in One Paragraph

Your Raspberry Pi runs a small local web server (Node.js/Express) alongside n8n. That server
hosts a single HTML dashboard page that reads a JSON data file. n8n writes fresh data to that
JSON file on a schedule (every 5 minutes or on-demand after creating a calendar event). The
Samsung tablet runs Fully Kiosk Browser in fullscreen kiosk mode, permanently pointed at
`http://raspberrypi.local:3000`. When the JSON updates, the dashboard auto-refreshes.
Fully Kiosk's REST API lets n8n remotely wake the screen, reload the page, or dim the display
at night — all over your home LAN. No cloud, no external services.

```
n8n workflows (on Pi)
        |
        | writes data.json every 5 min
        v
Express web server (on Pi, port 3000)
        |
        | serves dashboard.html + data.json over local Wi-Fi
        v
Samsung tablet (same Wi-Fi network)
        |
        | Fully Kiosk Browser — fullscreen, locked, always-on
        v
Your custom ambient display
        ^
        | REST API calls (wake screen, reload page, dim)
        |
n8n (remotely controls the display)
```

---

## Phase 1 — Raspberry Pi: Assign a Static Local IP

> **Why:** Your Pi gets a new IP from your router on every reboot by default. The tablet
> needs a fixed address to always find it. Fix this once and forget it.

### Step 1.1 — Find your Pi's current IP and MAC address

SSH into your Pi and run:

```bash
hostname -I
# Shows something like: 192.168.1.42

ip addr show eth0 | grep ether
# or for Wi-Fi:
ip addr show wlan0 | grep ether
# Shows MAC address like: dc:a6:32:xx:xx:xx
```

Note both values down.

### Step 1.2 — Reserve a static IP in your router

Log into your home router admin panel (usually `http://192.168.1.1` or `http://192.168.0.1`).

Navigate to: **DHCP Settings → DHCP Reservation** (label varies by router brand)

Add a reservation:
- MAC address: the value from Step 1.1
- Assigned IP: pick something like `192.168.1.100` (outside the router's DHCP pool range)
- Device name: `raspberrypi`

Save and reboot the Pi:

```bash
sudo reboot
```

Confirm the Pi now always gets the same IP:

```bash
hostname -I
# Should show 192.168.1.100 (your reserved IP)
```

### Step 1.3 — Enable mDNS hostname (optional but convenient)

This lets you use `raspberrypi.local` instead of the raw IP address everywhere.

```bash
# Check if avahi-daemon is running (it usually is on Raspberry Pi OS)
systemctl status avahi-daemon

# If not installed:
sudo apt install avahi-daemon -y
sudo systemctl enable avahi-daemon
sudo systemctl start avahi-daemon
```

Test from your Mac:

```bash
ping raspberrypi.local
# Should resolve to 192.168.1.100
```

> **References:**
> - Raspberry Pi static IP guide: https://www.raspberrypi.com/documentation/computers/configuration.html#static-ip-addresses
> - Avahi mDNS: https://avahi.org

---

## Phase 2 — Raspberry Pi: Dashboard Web Server

> **Stack:** Node.js + Express. Minimal, fast, already available on Pi OS.
> If you prefer Python/FastAPI that works too — same logic, different syntax.

### Step 2.1 — Install Node.js on the Pi

```bash
# Check if already installed
node --version

# If not installed (Raspberry Pi OS Bookworm):
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs

# Confirm
node --version   # v20.x.x
npm --version    # 10.x.x
```

### Step 2.2 — Create the project directory

```bash
mkdir -p ~/organized-mind/dashboard
cd ~/organized-mind/dashboard
npm init -y
npm install express
```

### Step 2.3 — Create the data file

This JSON file is what n8n writes to and the dashboard reads from.

```bash
cat > ~/organized-mind/dashboard/data.json << 'EOF'
{
  "updated_at": "2026-04-27T07:00:00",
  "date_display": "Monday, April 27",
  "top_priorities": [
    "Ship distributed caching RFC",
    "Review system design doc",
    "Weekly review — Sunday"
  ],
  "deep_work_blocks": [
    { "day": "Tuesday", "time": "9:00–11:00am", "label": "Caching RFC" },
    { "day": "Thursday", "time": "9:00–11:00am", "label": "Caching RFC" }
  ],
  "fitbit": {
    "sleep_score": 78,
    "sleep_label": "Good",
    "hrv": 42
  },
  "next_event": {
    "title": "Standup",
    "time": "11:00am"
  },
  "quote": "Protect your mornings."
}
EOF
```

### Step 2.4 — Create the Express server

```bash
cat > ~/organized-mind/dashboard/server.js << 'EOF'
const express = require('express');
const path = require('path');
const app = express();
const PORT = 3000;

// Serve static files (dashboard.html, assets)
app.use(express.static(path.join(__dirname, 'public')));

// API endpoint — n8n writes here, dashboard reads here
app.get('/data', (req, res) => {
  res.sendFile(path.join(__dirname, 'data.json'));
});

// Health check
app.get('/health', (req, res) => res.json({ status: 'ok' }));

app.listen(PORT, '0.0.0.0', () => {
  console.log(`Dashboard server running at http://raspberrypi.local:${PORT}`);
});
EOF
```

### Step 2.5 — Create the dashboard HTML

```bash
mkdir -p ~/organized-mind/dashboard/public

cat > ~/organized-mind/dashboard/public/dashboard.html << 'HTMLEOF'
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Organized Mind</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: #0f0f14;
      color: #e8e6de;
      font-family: -apple-system, 'Segoe UI', sans-serif;
      height: 100vh;
      display: grid;
      grid-template-rows: auto 1fr auto;
      padding: 28px 32px 20px;
      gap: 20px;
    }
    /* Header */
    .header { display: flex; justify-content: space-between; align-items: baseline; }
    .date { font-size: 15px; color: #888; }
    .time { font-size: 42px; font-weight: 300; letter-spacing: -1px; }
    /* Main grid */
    .main { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
    .card {
      background: #1a1a24;
      border-radius: 14px;
      padding: 20px 22px;
      border: 0.5px solid #2a2a38;
    }
    .card-label {
      font-size: 10px;
      font-weight: 600;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: #555;
      margin-bottom: 14px;
    }
    /* Priorities */
    .priority-item {
      font-size: 15px;
      color: #c8c6be;
      padding: 8px 0;
      border-bottom: 0.5px solid #222230;
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .priority-item:last-child { border-bottom: none; }
    .priority-dot {
      width: 7px; height: 7px;
      border-radius: 50%;
      background: #1D9E75;
      flex-shrink: 0;
    }
    /* Deep work blocks */
    .block {
      background: rgba(29, 158, 117, 0.12);
      border-left: 3px solid #1D9E75;
      border-radius: 0 8px 8px 0;
      padding: 10px 14px;
      margin-bottom: 10px;
    }
    .block:last-child { margin-bottom: 0; }
    .block-day { font-size: 11px; color: #1D9E75; font-weight: 500; margin-bottom: 3px; }
    .block-time { font-size: 14px; color: #e8e6de; }
    .block-label { font-size: 12px; color: #888; margin-top: 2px; }
    /* Fitbit */
    .stats { display: flex; gap: 16px; }
    .stat { flex: 1; text-align: center; padding: 14px 0; }
    .stat-val { font-size: 32px; font-weight: 300; color: #e8e6de; }
    .stat-label { font-size: 11px; color: #555; text-transform: uppercase; letter-spacing: 0.06em; margin-top: 4px; }
    .stat-sub { font-size: 11px; color: #1D9E75; margin-top: 2px; }
    /* Footer */
    .footer { display: flex; justify-content: space-between; align-items: center; }
    .next-event { font-size: 13px; color: #666; }
    .next-event span { color: #aaa; }
    .quote { font-size: 13px; color: #444; font-style: italic; }
    .updated { font-size: 11px; color: #333; }
  </style>
</head>
<body>
  <div class="header">
    <div class="date" id="date-display">—</div>
    <div class="time" id="clock">—</div>
  </div>

  <div class="main">
    <div class="card">
      <div class="card-label">Top priorities</div>
      <div id="priorities">—</div>
    </div>

    <div class="card">
      <div class="card-label">Deep work blocks</div>
      <div id="deep-work">—</div>
    </div>

    <div class="card">
      <div class="card-label">Last night — Fitbit</div>
      <div class="stats" id="fitbit-stats">—</div>
    </div>

    <div class="card">
      <div class="card-label">Next up</div>
      <div id="next-event" style="font-size:18px;color:#e8e6de;padding-top:8px">—</div>
    </div>
  </div>

  <div class="footer">
    <div class="next-event" id="quote">—</div>
    <div class="updated" id="updated">—</div>
  </div>

  <script>
    // Clock
    function updateClock() {
      const now = new Date();
      document.getElementById('clock').textContent =
        now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: true });
    }
    setInterval(updateClock, 1000);
    updateClock();

    // Load dashboard data
    async function loadData() {
      try {
        const res = await fetch('/data?t=' + Date.now());
        const d = await res.json();

        document.getElementById('date-display').textContent = d.date_display || '';

        // Priorities
        document.getElementById('priorities').innerHTML =
          (d.top_priorities || []).map(p =>
            `<div class="priority-item"><div class="priority-dot"></div>${p}</div>`
          ).join('');

        // Deep work blocks
        document.getElementById('deep-work').innerHTML =
          (d.deep_work_blocks || []).map(b =>
            `<div class="block">
              <div class="block-day">${b.day}</div>
              <div class="block-time">${b.time}</div>
              <div class="block-label">${b.label}</div>
            </div>`
          ).join('');

        // Fitbit
        if (d.fitbit) {
          document.getElementById('fitbit-stats').innerHTML = `
            <div class="stat">
              <div class="stat-val">${d.fitbit.sleep_score}</div>
              <div class="stat-label">Sleep score</div>
              <div class="stat-sub">${d.fitbit.sleep_label}</div>
            </div>
            <div class="stat">
              <div class="stat-val">${d.fitbit.hrv}</div>
              <div class="stat-label">HRV</div>
              <div class="stat-sub">ms</div>
            </div>`;
        }

        // Next event
        if (d.next_event) {
          document.getElementById('next-event').innerHTML =
            `<span style="color:#555">${d.next_event.time} — </span>${d.next_event.title}`;
        }

        // Quote + updated
        document.getElementById('quote').textContent = d.quote || '';
        document.getElementById('updated').textContent =
          'Updated ' + new Date(d.updated_at).toLocaleTimeString('en-US',
          { hour: '2-digit', minute: '2-digit' });

      } catch (e) {
        console.error('Data load failed:', e);
      }
    }

    // Load on start, then every 60 seconds
    loadData();
    setInterval(loadData, 60000);
  </script>
</body>
</html>
HTMLEOF
```

> **⚠️ DESIGN NOTE:** This is a functional starter dashboard. You will want to
> iterate on the layout, fonts, and content blocks as you use it. Treat this as
> a working foundation, not a final design.

### Step 2.6 — Run the server and test it

```bash
cd ~/organized-mind/dashboard
node server.js
# → Dashboard server running at http://raspberrypi.local:3000
```

Open from your Mac browser: `http://raspberrypi.local:3000/dashboard.html`

You should see the dashboard populated from `data.json`. ✓

### Step 2.7 — Run the server permanently with PM2

```bash
# Install PM2 (process manager — keeps server alive after reboot)
sudo npm install -g pm2

cd ~/organized-mind/dashboard
pm2 start server.js --name "organized-mind-dashboard"
pm2 save
pm2 startup
# Run the command it outputs (looks like: sudo env PATH=... pm2 startup ...)
```

Verify it auto-restarts:

```bash
pm2 status
# Should show: organized-mind-dashboard | online
```

> **References:**
> - PM2 process manager: https://pm2.keymetrics.io/docs/usage/quick-start/
> - Node.js Express: https://expressjs.com/en/starter/hello-world.html

---

## Phase 3 — n8n: Write Data to the Dashboard

> n8n is already running on your Pi from Week 1. This adds a new workflow that
> writes fresh data to `data.json` every 5 minutes.

### Step 3.1 — Add a "Write Dashboard Data" workflow in n8n

In n8n UI (`http://raspberrypi.local:5678`):

1. Create a new workflow: **"Dashboard Data Refresh"**
2. Add trigger: **Schedule** → every 5 minutes
3. Add nodes in sequence:

**Node 1 — Google Calendar (read today's events)**
- Operation: `Get Many`
- Calendar: your primary calendar
- Time range: today 00:00 → today 23:59

**Node 2 — Notion (read top priorities)**
- Operation: `Get Many` from your Goals database
- Filter: status = "Active", sorted by priority

**Node 3 — HTTP Request (read Fitbit sleep)**
- Method: GET
- URL: `https://api.fitbit.com/1.2/user/-/sleep/date/today.json`
- Auth: OAuth2 (Fitbit developer token — see Week 8 of main plan)

> **⚠️ EXPLORE FURTHER:** Fitbit OAuth token refresh logic needs to be handled
> in n8n using a credential with refresh token support. Set this up in Week 8.
> For now, hardcode placeholder Fitbit values in data.json and wire this node later.

**Node 4 — Code (assemble the JSON)**
```javascript
// Runs after Calendar, Notion, Fitbit nodes
const calEvents = $('Google Calendar').all();
const notionGoals = $('Notion').all();

// Find next upcoming event today
const now = new Date();
const upcoming = calEvents
  .map(e => e.json)
  .filter(e => new Date(e.start.dateTime) > now)
  .sort((a, b) => new Date(a.start.dateTime) - new Date(b.start.dateTime));

const nextEvent = upcoming[0] ? {
  title: upcoming[0].summary,
  time: new Date(upcoming[0].start.dateTime)
    .toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' })
} : { title: 'Nothing scheduled', time: '' };

// Deep work blocks (filter by color or title pattern)
const deepWork = calEvents
  .map(e => e.json)
  .filter(e => (e.summary || '').toLowerCase().includes('deep work'))
  .map(e => ({
    day: new Date(e.start.dateTime).toLocaleDateString('en-US', { weekday: 'long' }),
    time: new Date(e.start.dateTime).toLocaleTimeString('en-US',
      { hour: 'numeric', minute: '2-digit' }) + '–' +
      new Date(e.end.dateTime).toLocaleTimeString('en-US',
      { hour: 'numeric', minute: '2-digit' }),
    label: e.description || ''
  }));

// Top 3 active Notion goals
const priorities = notionGoals
  .slice(0, 3)
  .map(g => g.json.properties?.Name?.title?.[0]?.plain_text || '');

const payload = {
  updated_at: new Date().toISOString(),
  date_display: new Date().toLocaleDateString('en-US',
    { weekday: 'long', month: 'long', day: 'numeric' }),
  top_priorities: priorities,
  deep_work_blocks: deepWork,
  fitbit: { sleep_score: 78, sleep_label: 'Good', hrv: 42 }, // placeholder until Week 8
  next_event: nextEvent,
  quote: 'Protect your mornings.'
};

return [{ json: payload }];
```

**Node 5 — Write File (write data.json to disk)**
- Use n8n's **Execute Command** node:

```bash
# In the Execute Command node, command field:
echo '{{ $json | toJSON }}' > /home/pi/organized-mind/dashboard/data.json
```

> **⚠️ NOTE:** n8n runs as a Docker container. The `/home/pi/` path inside the
> container maps to `n8n_data` volume by default. You have two options:
>
> **Option A (recommended):** Add a volume mount to your Docker run command so n8n
> can write directly to the dashboard directory:
> ```bash
> docker run -d \
>   --name n8n \
>   --restart unless-stopped \
>   -p 5678:5678 \
>   -v n8n_data:/home/node/.n8n \
>   -v /home/pi/organized-mind/dashboard:/data/dashboard \
>   n8nio/n8n
> ```
> Then write to `/data/dashboard/data.json` from the Execute Command node.
>
> **Option B:** Use n8n's HTTP Request node to POST the JSON to Express:
> Add a POST `/update-data` endpoint in `server.js` that writes the file.
> Cleaner — no volume mount needed. Recommended approach.

### Step 3.2 — Add POST endpoint to server.js (Option B above)

```javascript
// Add this to server.js before app.listen()
const fs = require('fs');

app.use(express.json());

app.post('/update-data', (req, res) => {
  const dataPath = path.join(__dirname, 'data.json');
  fs.writeFileSync(dataPath, JSON.stringify(req.body, null, 2));
  res.json({ status: 'ok', updated_at: new Date().toISOString() });
});
```

In n8n replace the Execute Command node with an **HTTP Request** node:
- Method: POST
- URL: `http://raspberrypi.local:3000/update-data`
- Body: JSON → `{{ $json }}`

This is the cleanest architecture — n8n stays in its container, calls the server's API.

> **References:**
> - n8n Execute Command node: https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.executecommand/
> - n8n HTTP Request node: https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/
> - n8n Code node: https://docs.n8n.io/code/code-node/

---

## Phase 4 — Samsung Tablet: Fully Kiosk Browser Setup

> Install Fully Kiosk on the Samsung tablet. Point it at your Pi's dashboard URL.
> Lock it down so it behaves as a dedicated ambient display.

### Step 4.1 — Install Fully Kiosk Browser

On the Samsung tablet:

1. Open **Google Play Store**
2. Search: **"Fully Kiosk Browser"** — publisher: Fully Factory GmbH
3. Install the free version (all features work, watermark shown until licensed)

Direct Play Store link: https://play.google.com/store/apps/details?id=de.ozerov.fully

Alternatively, install via APK (latest always at): https://www.fully-kiosk.com/en/#download

### Step 4.2 — Configure the Start URL

1. Open Fully Kiosk Browser on the tablet
2. Tap the **settings icon** (gear, top right) → enter default PIN: `1234`
3. Go to: **Web Content Settings → Start URL**
4. Enter: `http://192.168.1.100:3000/dashboard.html`
   (use your Pi's reserved IP, not `raspberrypi.local` — mDNS is unreliable on Android)
5. Tap **Load Start URL** — your dashboard should appear

> **⚠️ IMPORTANT:** Always use the raw IP address (`192.168.1.100`) in Fully Kiosk,
> not the `.local` hostname. Android's mDNS resolution is inconsistent and will
> cause the display to go blank intermittently.

### Step 4.3 — Enable Kiosk Mode (lockdown)

In Fully Kiosk settings:

- **Kiosk Mode** → enable **"Enable Kiosk Mode"**
- **Kiosk Mode** → enable **"Prevent Sleep Mode"** (screen stays on)
- **Kiosk Mode** → enable **"Keep Screen On"**
- **Kiosk Mode** → enable **"Hide Navigation Bar"**
- **Kiosk Mode** → enable **"Hide Status Bar"**
- **Kiosk Mode** → enable **"Lock Home Screen"** (prevents exit to Android home)

This locks the tablet to your dashboard. To exit kiosk mode, use the PIN or the
Fully Kiosk Remote Admin panel.

### Step 4.4 — Enable Remote Admin (REST API)

This is the key feature that lets n8n control the display:

- **Remote Administration** → enable **"Enable Remote Admin"**
- Set a **Remote Admin Password** (e.g. `organizedmind123` — not security-critical, LAN only)
- Note your tablet's IP address: **Settings → About Device → IP Address**
  (e.g. `192.168.1.55`) — you'll use this in n8n

Test the REST API from your Mac terminal:

```bash
# Replace 192.168.1.55 with your tablet IP and your password

# Wake screen
curl "http://192.168.1.55:2323/?cmd=screenOn&password=organizedmind123"

# Reload the dashboard page
curl "http://192.168.1.55:2323/?cmd=loadURL&url=http://192.168.1.100:3000/dashboard.html&password=organizedmind123"

# Dim screen (brightness 0–255)
curl "http://192.168.1.55:2323/?cmd=setScreenBrightness&brightness=20&password=organizedmind123"
```

> **References:**
> - Fully Kiosk REST API full command reference: https://www.fully-kiosk.com/en/#rest
> - Fully Kiosk Remote Admin docs: https://www.fully-kiosk.com/en/#remoteadmin

### Step 4.5 — Configure screen schedule (auto-dim at night)

In Fully Kiosk settings:

- **Screen & Display** → **"Screen Off Timer"** → set to: never (we control this via n8n)
- **Screen & Display** → **"Screen Brightness"** → set to: 100% (full during day)

In n8n, create a **"Display Control"** workflow:

```
Schedule: 10:30pm daily → HTTP Request: dim screen (brightness=10)
Schedule: 6:30am daily  → HTTP Request: wake screen (brightness=200)
```

```bash
# n8n HTTP Request node — dim at night
URL: http://192.168.1.55:2323/?cmd=setScreenBrightness&brightness=10&password=organizedmind123
Method: GET

# n8n HTTP Request node — brighten in morning
URL: http://192.168.1.55:2323/?cmd=setScreenBrightness&brightness=200&password=organizedmind123
Method: GET
```

### Step 4.6 — Buy the Fully Kiosk Plus license (removes watermark)

Once everything works:

1. In Fully Kiosk settings → **"About / Purchase"**
2. Tap **"Buy Fully Plus"** — €7.90 one-time (~$8.50)
3. Tied to your Google account, transfers to new devices

Or buy directly: https://license.fully-kiosk.com/license/single

### Step 4.7 — Keep the tablet plugged in

Mount the tablet on a wall, countertop, or desk stand. Keep it connected to power.

**Battery health tip:** Android degrades battery when kept at 100% indefinitely.
Use a smart plug (e.g. TP-Link Kasa) to cut power when battery hits 80%.
Alternatively, Samsung DeX Mode or "Battery Protection" in Settings → Battery can
cap charging at 85% natively on newer Galaxy tablets.

---

## Phase 5 — n8n: Control Display from Automation Workflows

> Now that the REST API is live, hook it into your existing n8n workflows so the
> display responds intelligently to what's happening in your ecosystem.

### Step 5.1 — Wake display when a new calendar event is created

In your **"Calendar Intent → Create Event"** workflow (Week 6 of main plan),
add a final step after creating the Google Calendar event:

```
[Google Calendar: Create Event]
        |
[HTTP Request: POST /update-data on Pi]   ← refresh data.json immediately
        |
[HTTP Request: Wake tablet screen]        ← show the user the new block
        |
[Wait: 3 seconds]
        |
[HTTP Request: Reload dashboard URL]      ← page picks up fresh data.json
```

Reload command:
```
http://192.168.1.55:2323/?cmd=loadURL&url=http://192.168.1.100:3000/dashboard.html&password=organizedmind123
```

### Step 5.2 — Add tablet IP to n8n environment variables

Avoid hardcoding the tablet IP everywhere. In your Pi's n8n Docker run command,
add environment variables:

```bash
docker run -d \
  --name n8n \
  --restart unless-stopped \
  -p 5678:5678 \
  -v n8n_data:/home/node/.n8n \
  -e TABLET_IP=192.168.1.55 \
  -e KIOSK_PASSWORD=organizedmind123 \
  -e DASHBOARD_IP=192.168.1.100 \
  n8nio/n8n
```

Then reference in n8n HTTP Request nodes as `{{ $env.TABLET_IP }}`.

> **References:**
> - Fully Kiosk REST API: https://www.fully-kiosk.com/en/#rest
> - n8n environment variables: https://docs.n8n.io/hosting/configuration/environment-variables/
> - n8n HTTP Request node: https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/

---

## Phase 6 — Hardening and Reliability

### Step 6.1 — Watchdog: auto-recover if dashboard crashes

Add a health-check cron job on the Pi:

```bash
# Edit Pi crontab
crontab -e

# Add this line — pings the server every 5 min, restarts PM2 if it fails
*/5 * * * * curl -sf http://localhost:3000/health || pm2 restart organized-mind-dashboard
```

### Step 6.2 — Fallback page for when Pi is unreachable

In Fully Kiosk settings:

- **Web Content Settings → Error URL** →
  set to a local file: `file:///sdcard/organized-mind-offline.html`

Create a simple offline HTML file on the tablet (via Android file manager or ADB):

```html
<!-- /sdcard/organized-mind-offline.html -->
<!DOCTYPE html>
<html>
<body style="background:#0f0f14;color:#444;font-family:sans-serif;
             display:flex;align-items:center;justify-content:center;height:100vh;
             font-size:18px;text-align:center">
  <div>
    <div style="font-size:48px;margin-bottom:16px">⏸</div>
    Dashboard offline<br>
    <span style="font-size:13px;color:#333">Pi is restarting or unreachable</span>
  </div>
</body>
</html>
```

### Step 6.3 — Auto-reload Fully Kiosk after Android updates

Fully Kiosk sometimes loses accessibility permissions after a Samsung OS update.

In Fully Kiosk settings:
- **Kiosk Mode → "Restart on System Boot"** → enable
- **Remote Administration → "Restart Browser on Error"** → enable

If you see the Android home screen on the tablet unexpectedly:
1. Unlock the tablet
2. Open Fully Kiosk manually
3. Re-grant accessibility permissions when prompted
4. Done — happens ~1–2x per year

### Step 6.4 — Reserve tablet IP in router (same as Pi)

Just like the Pi, give the tablet a reserved DHCP IP so its REST API URL never changes.

In router admin → DHCP Reservation:
- MAC: tablet's Wi-Fi MAC (found in Settings → About Device → Wi-Fi MAC)
- Assigned IP: `192.168.1.55` (or your chosen address)

---

## Build Timeline (Fits into Week 7 of Main Plan)

| Day | Task | Time |
|---|---|---|
| Day 1 (1.5h) | Phase 1 + 2: Static IP, Node server, data.json, PM2 | 90 min |
| Day 1 (30 min) | Test dashboard from Mac browser, tweak layout | 30 min |
| Day 2 (1h) | Phase 3: n8n workflow writes to dashboard | 60 min |
| Day 2 (1h) | Phase 4: Fully Kiosk install + kiosk mode setup on tablet | 60 min |
| Day 2 (30 min) | Phase 5: REST API calls from n8n, test wake/reload | 30 min |
| Day 3 (30 min) | Phase 6: Watchdog, fallback page, tablet IP reservation | 30 min |
| **Total** | | **~5 hours** |

---

## Folder Structure on Raspberry Pi

```
/home/pi/organized-mind/
├── dashboard/
│   ├── server.js          ← Express server
│   ├── data.json          ← Live data written by n8n
│   ├── package.json
│   └── public/
│       └── dashboard.html ← The actual display page
└── scripts/               ← Any helper scripts (future use)
```

---

## Items Marked for Further Exploration

| # | Item | Notes |
|---|---|---|
| 1 | Fitbit OAuth in n8n (Phase 3, Node 3) | Wire up in Week 8 of main plan — skip for now, use placeholder values |
| 2 | Samsung tablet model + screen size | Confirm your exact model — Tab A8 (10.5") or larger works well as a wall display |
| 3 | ADB-based tablet management | For advanced users: ADB allows pushing files, screenshots, and commands from Pi to tablet over USB or Wi-Fi without Fully Kiosk REST API |
| 4 | Dashboard design iteration | The starter HTML is functional but plain — iterate on layout, colors, and content blocks as you learn what you actually glance at |
| 5 | Multi-page dashboard (swipe views) | Fully Kiosk supports auto-rotating between URLs — future option for a "goals view" and a "schedule view" on a timer |

---

## Cost Summary for This Sub-Plan

| Item | Cost |
|---|---|
| Fully Kiosk Plus license | €7.90 one-time (~$8.50) |
| Node.js + PM2 on Raspberry Pi | Free |
| Samsung tablet (already own) | $0 |
| Raspberry Pi server (already running) | $0 |
| Smart plug for battery management (optional) | ~$10–15 |
| **Total** | **~$8.50–23** |

**Savings vs Skylight Calendar 2:** ~$240 upfront + $79/yr after year 1

---

*Plan version: 1.0 — April 2026*
*Companion to: The Organized Mind — Technical Project Plan v1.0*
*All links and commands verified at time of writing.*