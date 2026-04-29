# Apple Watch → Home Dashboard
### iOS Shortcut Setup + Raspberry Pi Verification

---

## What This Guide Covers

1. Build the iOS Shortcut that reads your Apple Watch data and pushes it to your Raspberry Pi
2. curl commands to run on the Pi to confirm data is arriving correctly

---

## Prerequisites

- iPhone on the same Wi-Fi as your Raspberry Pi
- Raspberry Pi running with Node.js server already started on port 3000
- Your Pi's local IP address — find it by running `hostname -I` on the Pi

---

## Part 1 — Build the iOS Shortcut

Open the **Shortcuts** app on your iPhone. Tap **+** to create a new shortcut.

---

### Action 1 — Heart Rate

Tap **Add Action**, search for **Find Health Samples**, and add it. Configure:

- **Type:** Heart Rate
- **Sort by:** Start Date
- **Order:** Oldest First
- Limit: OFF

Tap the result variable label and rename it to `HeartRate`

---

### Action 2 — Step Count

Add another **Find Health Samples**. Configure:

- **Type:** Step Count
- **Group by:** Hour
- **Sort by:** Start Date
- **Order:** Oldest First

Rename the result to `Steps`

---

### Action 3 — Active Calories

Add another **Find Health Samples**. Configure:

- **Type:** Active Energy Burned
- **Group by:** Hour
- **Sort by:** Start Date
- **Order:** Oldest First

Rename the result to `Calories`

---

### Action 4 — Heart Rate Variability

Add another **Find Health Samples**. Configure:

- **Type:** Heart Rate Variability
- **Sort by:** Start Date
- **Order:** Oldest First

Rename the result to `HRV`

---

### Action 5 — Resting Heart Rate

Add another **Find Health Samples**. Configure:

- **Type:** Resting Heart Rate
- **Sort by:** Start Date
- **Order:** Oldest First
- **Limit:** 1

Rename the result to `RestingHR`

---

### Action 6 — Sleep

Add another **Find Health Samples**. Configure:

- **Type:** Sleep Analysis
- **Group by:** Day
- **Sort by:** Start Date
- **Order:** Oldest First
- **Limit:** 1

Rename the result to `Sleep`

---

### Action 7 — Get Current Date

Add **Get Current Date**. No configuration needed. Rename the result to `Today`

---

### Action 8 — Send to Your Pi

Add **Get Contents of URL**. This action does the actual sending. Configure it:

**URL:**
```
http://YOUR_PI_IP:3000/ingest/yourname
```
Replace `YOUR_PI_IP` with your Pi's actual local IP (e.g. `192.168.1.50`).
Replace `yourname` with your first name in lowercase, no spaces (e.g. `alex`).

**Method:** POST

**Request Body:** JSON

Now add each field below. For each one, tap **Add new field**, set the Key, then tap the Value area and select the matching variable from your earlier actions.

| Key | Value to select | Notes |
|---|---|---|
| `date` | Today | After inserting, tap the variable → choose **Custom format** → type `yyyy-MM-dd` |
| `heart_rate` | HeartRate | Select **Value** when prompted |
| `heart_rate_dates` | HeartRate | Select **Start Date** when prompted |
| `steps` | Steps | Select **Value** |
| `step_dates` | Steps | Select **Start Date** |
| `calories` | Calories | Select **Value** |
| `calorie_dates` | Calories | Select **Start Date** |
| `hrv` | HRV | Select **Value** |
| `hrv_dates` | HRV | Select **Start Date** |
| `resting_hr` | RestingHR | Select **Value** |
| `sleep_hours` | Sleep | Select **Value** |

---

### Name and Save

Tap the name field at the top and name it **Push Health Data**. Tap **Done**.

---

### Run It Once Manually

Tap the play button (triangle) at the bottom. The first run will ask for permission to access each health data type — **tap Allow for every one of them**. If you skip any, that metric will be empty.

After it finishes (5–15 seconds), move to Part 2 to confirm data arrived on your Pi.

---

### Set Up the Hourly Automation

Once you have confirmed data is arriving, automate it:

1. Tap the **Automation** tab at the bottom of Shortcuts
2. Tap **New Automation**
3. Tap **Time of Day**
4. Set **Repeat:** Hourly, starting at 7:00 AM
5. Tap **Next**
6. Tap **Add Action** → search for **Run Shortcut** → select it
7. Tap **Shortcut** inside the action → choose **Push Health Data**
8. **Toggle off "Ask Before Running"** — critical, otherwise it pauses every hour waiting for you
9. Tap **Done**

---

## Part 2 — Verify on Your Raspberry Pi

Run these commands in your Pi's terminal to confirm the Shortcut is pushing data correctly.

---

### Check the server is running

```bash
curl http://localhost:3000/data
```

**Expected response:**
```json
{"people":[]}
```

An empty array is correct before any data arrives. If you get `connection refused`, the server is not running — start it with `node server.js` in the `~/health-dashboard` folder.

---

### Check your data file was created

Replace `yourname` with the name you used in the Shortcut URL:

```bash
curl http://localhost:3000/data/yourname
```

**Expected response after a successful Shortcut run:**
```json
{
  "person": "yourname",
  "source": "apple_watch",
  "synced_at": "2026-04-27T14:30:00.000Z",
  "date": "2026-04-27",
  "heart_rate": [ ... ],
  "steps": [ ... ],
  "calories": [ ... ],
  "hrv": [ ... ],
  "resting_hr": [ ... ],
  "spo2": [],
  "sleep": [ ... ]
}
```

If you get `{"error":"No data yet for this person"}`, the Shortcut has not successfully pushed yet — check the name in the Shortcut URL matches exactly what you typed here.

---

### Check a specific metric arrived with values

Pull just the heart rate array and count the entries:

```bash
curl -s http://localhost:3000/data/yourname | python3 -c "
import json, sys
d = json.load(sys.stdin)
hr = d.get('heart_rate', [])
print(f'Heart rate entries : {len(hr)}')
if hr:
    print(f'Latest reading     : {hr[-1][\"value\"]} bpm at {hr[-1][\"date\"]}')
    print(f'Earliest reading   : {hr[0][\"value\"]} bpm at {hr[0][\"date\"]}')
"
```

**Expected output:**
```
Heart rate entries : 47
Latest reading     : 74 bpm at 2026-04-27T13:45:00-07:00
Earliest reading   : 58 bpm at 2026-04-27T00:12:00-07:00
```

If the count is 0 but the file exists, heart rate permission was not granted in the Shortcut — go to Settings → Privacy & Security → Health → Shortcuts and enable Heart Rate read access, then run the Shortcut manually again.

---

### Check all metrics at once

This shows a one-line summary of every metric:

```bash
curl -s http://localhost:3000/data/yourname | python3 -c "
import json, sys
d = json.load(sys.stdin)
metrics = ['heart_rate','steps','calories','hrv','resting_hr','spo2','sleep']
print(f'Person    : {d.get(\"person\")}')
print(f'Synced at : {d.get(\"synced_at\")}')
print()
for m in metrics:
    entries = d.get(m, [])
    status = f'{len(entries)} entries' if entries else 'EMPTY — check permissions'
    print(f'  {m:<18} {status}')
"
```

**Expected output:**
```
Person    : yourname
Synced at : 2026-04-27T14:30:00.000Z

  heart_rate         47 entries
  steps              24 entries
  calories           24 entries
  hrv                3 entries
  resting_hr         1 entries
  spo2               EMPTY — check permissions
  sleep              1 entries
```

`spo2` being empty is normal if your Apple Watch model does not have a blood oxygen sensor, or if the sensor has regional restrictions. All other metrics should have entries.

---

### Watch for incoming requests in real time

While you run the Shortcut manually on your iPhone, watch the server log on the Pi:

```bash
# If running directly with node:
# (the log prints to the terminal where you ran node server.js)

# If running with PM2:
pm2 logs health-dashboard --lines 20
```

When the Shortcut fires, you should see a line like:

```
[2026-04-27T14:30:05.123Z] Received data from yourname (11 fields)
```

If you see nothing, the request is not reaching the server — double-check the URL in the Shortcut and confirm both devices are on the same Wi-Fi.

---

### Send a test POST manually from the Pi (optional)

You can simulate what the Shortcut sends without touching your iPhone, to confirm the server parses correctly:

```bash
curl -s -X POST http://localhost:3000/ingest/test \
  -H "Content-Type: application/json" \
  -d '{
    "date": "2026-04-27",
    "heart_rate": "72\n68\n74\n81",
    "heart_rate_dates": "2026-04-27T08:00:00-07:00\n2026-04-27T09:00:00-07:00\n2026-04-27T10:00:00-07:00\n2026-04-27T11:00:00-07:00",
    "steps": "0\n1240\n3500\n2100",
    "step_dates": "2026-04-27T00:00:00-07:00\n2026-04-27T06:00:00-07:00\n2026-04-27T07:00:00-07:00\n2026-04-27T08:00:00-07:00",
    "resting_hr": "58",
    "sleep_hours": "7.5"
  }' | python3 -m json.tool
```

**Expected response:**
```json
{
    "ok": true,
    "person": "test",
    "synced_at": "2026-04-27T14:30:05.123Z"
}
```

Then read it back to confirm the file was written and parsed correctly:

```bash
curl -s http://localhost:3000/data/test | python3 -m json.tool
```

Once this works, you know the server is healthy. Clean up the test file when done:

```bash
rm ~/health-dashboard/data/test.json
```

---

## What a Successful Setup Looks Like

You are done when all of the following are true:

- `curl http://localhost:3000/data` lists your name in the `people` array
- `curl http://localhost:3000/data/yourname` returns a JSON object with a recent `synced_at` timestamp
- The metrics summary shows at least `heart_rate`, `steps`, and `sleep` with entries
- The hourly automation is set with "Ask Before Running" turned off

At that point data is flowing. The next step is the dashboard HTML that reads and displays it.