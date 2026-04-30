# Dashboard UI Guidelines & Troubleshooting Runbook

> Last updated: April 29, 2026
> Document all UI decisions, Android WebView gotchas, and debugging techniques
> so future investigations can skip the rabbit holes we already explored.

---

## 1. Target Device & Display

| Property | Value |
|----------|-------|
| Device | Samsung Galaxy Tab S6 Lite (SM-P613) |
| Android | 14 (Build UP1A.231005.007) |
| Screen (physical) | 2000 × 1200 px (landscape) |
| Device Pixel Ratio | 1.5 |
| CSS screen size | 1334 × 800 DIP |
| WebView | Chrome 147 Android WebView |
| Kiosk browser | Fully Kiosk Browser v1.60.1-play |
| Orientation | Landscape (`screenOrientation: 90`) |

### Key Insight: viewport `width` vs actual visibility

The WebView renders at `layout viewport` dimensions, then zooms to fit the physical screen.
- A viewport `width=2000` creates a 2000 CSS px layout. With DPR 1.5 and 2000 physical px, it auto-zooms to `2000/2000 = 1.0x` — but that means `100vh = 1199px`, while only 800 DIP are visible vertically (800/1199 = 66%).
- A viewport `width=1200` creates a 1200 CSS px layout. Browser zooms to fit: `1334/1200 ≈ 1.11x`. The vertical layout is `~720px CSS` fitting in `800 DIP` — everything visible.

**RULE: Use `width=1200, user-scalable=no` for this device.** No `initial-scale` (let the browser auto-compute the scale factor).

---

## 2. The `const` vs `var` Trap (Android WebView)

### Problem
All component scripts used:
```js
const Nav = (() => { ... })();
```

In Chrome desktop, `const` at the top level of a classic `<script>` tag creates a global *lexical binding* but also adds a property to `window` in practice. **In Android WebView (and per ES6 spec), `const`/`let` at top level do NOT become `window.*` properties.**

### Symptoms
- `window.Nav === undefined` → `if (window.Nav) Nav.init(...)` never fires
- All `window.HomeTab && HomeTab.render(...)` guards return false
- Dashboard renders as blank page (header/nav/content all empty)

### Fix
Change all top-level component declarations from `const` to `var`:
```js
var Nav = (() => { ... })();      // ✅ creates window.Nav
const Nav = (() => { ... })();    // ❌ no window.Nav in WebView
```

### Affected files (9 total)
- `components/nav.js`
- `components/header.js`
- `components/person-switcher.js`
- `tabs/home.js`, `tabs/words.js`, `tabs/focus.js`
- `tabs/health.js`, `tabs/together.js`, `tabs/signal.js`

### How to verify
Inject a script probe in `index.html` (between component scripts and bootstrap):
```html
<script>
var names = ['Nav','Header','HomeTab','WordsTab','FocusTab','HealthTab','TogetherTab','SignalTab'];
var defined = names.filter(function(n){ return typeof window[n] !== 'undefined'; });
var missing = names.filter(function(n){ return typeof window[n] === 'undefined'; });
alert('Defined: ' + defined.join(', ') + '\nMissing: ' + missing.join(', '));
</script>
```

---

## 3. Viewport Configuration

### Final working viewport meta
```html
<meta name="viewport" content="width=1200, user-scalable=no">
```

### What each option does

| Setting | Effect on this tablet |
|---------|----------------------|
| `width=2000` | Layout at 2000 CSS px. Zooms to 67% to fit. Everything tiny. |
| `width=1200` | Layout at 1200 CSS px. Zooms to ~111%. Perfect fit. |
| `width=device-width` | Layout at 1334 CSS px (DIP width). Also viable. |
| `initial-scale=1.0` | **BAD** — forces 1:1 CSS→DIP mapping. Only 800px visible vertically. Nav pushed below fold. |
| `user-scalable=no` | Prevents pinch zoom (kiosk doesn't need it). |

### Why `initial-scale=1.0` breaks things
When set, the browser doesn't auto-zoom. The layout viewport becomes 2000×1199 CSS px, but only 1334×800 DIP are physically visible. Content at y > 800 (like the nav at y≈1127) is off-screen — user must scroll to see it. Since `overflow: hidden` is set, the nav is just invisible.

**RULE: Never use `initial-scale` with a fixed `width` on this device.**

---

## 4. CSS Layout Architecture

### Structure
```
#app (flex column, 100vw × 100vh, overflow:hidden)
├── #header (flex-shrink:0, height:68px)
├── #content (flex:1, min-height:0, overflow:hidden, position:relative)
│   └── .tab-panel (position:absolute, inset:0, overflow-y:auto)
└── #nav (flex-shrink:0, height:66px)
```

### Critical CSS rules

```css
#app {
  display: flex;
  flex-direction: column;
  width: 100vw;
  height: 100vh;
  overflow: hidden;      /* prevents page scroll */
}

#content {
  flex: 1;
  min-height: 0;         /* CRITICAL: allows flex child to shrink below content size */
  overflow: hidden;
  position: relative;
}

.tab-panel {
  position: absolute;
  inset: 0;              /* fills #content exactly */
  overflow-y: auto;      /* individual tabs scroll */
}
```

### Why `min-height: 0` matters
Without it, a flex child with `overflow: hidden` won't shrink below its content's intrinsic height. The content area grows, pushing nav off-screen.

### Why NOT `position: fixed` for nav
We tried `position: fixed; bottom: 0` on `#nav`. It didn't work because `position: fixed` uses the *visual viewport* (800px), but the layout is 1200px. The fixed element renders at y=800 in the layout coordinate space — potentially invisible or overlapping. **Stick with flex layout.**

---

## 5. Size Tokens (Design System)

All sizes are designed for `viewport width=1200` displayed on a 2000×1200 physical pixel screen.

### tokens.css
```css
:root {
  --card-pad:    22px;
  --card-gap:    14px;
  --section-gap: 22px;
  --radius:      14px;
  --radius-pill: 22px;
  --accent-bar:  4px;
  --nav-height:  66px;
  --pill-height: 52px;
  --pill-min-width: 130px;
}
```

### layout.css
```css
body { font-size: 18px; }
#header { height: 68px; }
.tab-panel { padding: 28px 32px; }
.nav-tab { font-size: 12px; }
.nav-tab .nav-icon { font-size: 22px; }
```

### Typography scale
| Element | Size | Weight |
|---------|------|--------|
| Base body | 18px | 400 |
| Clock PT | 32px | 800 |
| Clock IST | 22px | 600 |
| Section heading | 12px | 700 (uppercase, tracked) |
| Quote text | 34px | 700 (serif) |
| Word of day | 46px | 800 |
| Card body text | 16-17px | 400-500 |
| Why strip | 15px | 400 |
| Nav labels | 12px | 700 (uppercase) |
| Category pills | 16px | 700 |
| Movie title | 32px | 800 |
| Book title | 26px | 800 |
| Author context | 13px | 400 |

### Max-width philosophy
**Do not use `max-width` on content.** At `viewport width=1200`, the full width IS the correct reading width. Cards and panels should fill the available space. The `padding: 28px 32px` on `.tab-panel` provides breathing room.

---

## 6. Font Stack

```css
--font-sans: -apple-system, "Segoe UI", Roboto, "Noto Sans", system-ui, sans-serif;
--font-serif: Georgia, "Times New Roman", serif;
```

### Why no web fonts
- Anthropic's `fonts.anthropic.com` CDN DNS fails on this network
- External font CDNs add 200-500ms FOIT (flash of invisible text)
- System fonts render instantly and are highly readable on Android

**RULE: No external font dependencies. Native system fonts only.**

---

## 7. Color System

```css
--bg:        #faf9f5;     /* page background (warm off-white) */
--surface:   #f0eee6;     /* cards, header, nav background */
--surface2:  #e8e6dc;     /* hover/active states */
--dark:      #141413;     /* dark cards (movie, observations) */
--text:      #141413;     /* primary text */
--text2:     #3d3d3a;     /* secondary text */
--muted:     #5e5d59;     /* tertiary text */
--subtle:    #888780;     /* labels, hints */
--hairline:  #d1cfc5;     /* borders */
--accent:    #c6613f;     /* active states, coral */
--ajay:      #1D9E75;     /* Ajay's color (green) */
--archana:   #378ADD;     /* Archana's color (blue) */
```

---

## 8. Fully Kiosk Settings

### Applied via REST API
```bash
# Hide address bar (fullscreen web content)
curl "http://10.0.0.69:2323/?cmd=setBooleanSetting&key=showAddressBar&value=false&password=1234&type=json"

# Hide Android status bar
curl "http://10.0.0.69:2323/?cmd=setBooleanSetting&key=hideStatusBar&value=true&password=1234&type=json"

# Hide Android navigation bar
curl "http://10.0.0.69:2323/?cmd=setBooleanSetting&key=hideNavigationBar&value=true&password=1234&type=json"
```

### Settings that affect rendering
| Setting | Value | Effect |
|---------|-------|--------|
| `showAddressBar` | false | Full-height WebView |
| `hideStatusBar` | true | No 32px Android status bar |
| `hideNavigationBar` | true | No Android 3-button nav |
| `kioskMode` | false (for now) | Allows exit during dev |

---

## 9. Debugging Toolkit

### Screenshot from terminal
```bash
curl -s "http://10.0.0.69:2323/?cmd=getScreenshot&password=1234" -o /tmp/tablet.png
```
Returns full 2000×1200 RGBA PNG regardless of CSS viewport.

### Force reload with cache bust
```bash
TS=$(date +%s) && \
curl -s "http://10.0.0.69:2323/?cmd=clearCache&password=1234&type=json" && \
sleep 1 && \
curl -s "http://10.0.0.69:2323/?cmd=loadUrl&url=http://10.0.0.171:3000/?v=${TS}&password=1234&type=json"
```

### Full deploy + screenshot cycle
```bash
cd /home/homelab/the-organized-mind && make deploy && sleep 2 && \
TS=$(date +%s) && \
curl -s "http://10.0.0.69:2323/?cmd=clearCache&password=1234&type=json" > /dev/null && \
sleep 1 && \
curl -s "http://10.0.0.69:2323/?cmd=loadUrl&url=http://10.0.0.171:3000/?v=${TS}&password=1234&type=json" > /dev/null && \
sleep 7 && \
curl -s "http://10.0.0.69:2323/?cmd=getScreenshot&password=1234" -o /tmp/tablet.png
```

### Diagnostic endpoint (add temporarily to server.js)
```js
app.get('/diag', (req, res) => {
  res.send(`<!DOCTYPE html><html><head>
  <meta name="viewport" content="width=1200, user-scalable=no">
  <style>body{font:20px monospace;padding:40px;background:#faf9f5;line-height:2}</style>
  </head><body><div id="out">...</div>
  <script>
    document.getElementById('out').innerHTML = [
      'innerWidth: ' + window.innerWidth,
      'innerHeight: ' + window.innerHeight,
      'devicePixelRatio: ' + window.devicePixelRatio,
      'visualViewport: ' + (visualViewport ? visualViewport.width+'x'+visualViewport.height : 'N/A'),
    ].join('<br>');
  </script></body></html>`);
});
```

### Pixel analysis for debugging visibility
```python
from PIL import Image
img = Image.open('/tmp/tablet.png')
# Check if nav (surface color) exists at the bottom
for y in [1080, 1100, 1120, 1140, 1160, 1180]:
    row = img.crop((0, y, 400, y+4))
    pixels = list(row.getdata())
    avg = tuple(int(sum(p[i] for p in pixels)/len(pixels)) for i in range(3))
    print(f'y={y}: RGB{avg}')
# Expected: --bg is (250,249,245), --surface is (240,238,230)
```

---

## 10. Common Failure Modes & Fixes

### Blank page (nothing renders)
1. **Check `window.*` globals**: Did someone use `const` instead of `var`?
2. **Check script load order**: Components must load before the bootstrap `<script>` in `index.html`
3. **Check fetch errors**: Open `/data` and `/ai-data` in browser — 404 means data not generated

### Nav not visible
1. **Viewport issue**: Is `initial-scale=1.0` set? Remove it.
2. **Height overflow**: Is `min-height: 0` on `#content`? Without it, content pushes nav down.
3. **Zoom check**: Screenshot is 2000×1200 but nav should be at y≈1134 (= 1200 - 66px). Check pixels there.

### Content looks tiny
1. **Viewport too wide**: `width=2000` → change to `width=1200`
2. **Max-width constraints**: Remove all `max-width` from cards — they limit content at the new zoom level

### CSS not updating on tablet
1. Always use `clearCache` before `loadUrl`
2. Append `?v=${timestamp}` to the URL
3. Verify the served file: `curl -s http://localhost:3000/css/layout.css | grep "the-thing-you-changed"`

### Fonts not loading / 404
- Don't use external font CDNs. Use native system font stack.
- The `--font-sans` variable must NOT reference any `url()` fonts.

---

## 11. Decision Log

| Date | Decision | Rationale |
|------|----------|-----------|
| 2026-04-29 | `const` → `var` for all components | ES6 spec: `const`/`let` don't create `window.*` properties in classic scripts |
| 2026-04-29 | Viewport `width=1200` | Best fit for 2000px physical / 1.5 DPR. Content readable at arm's length. |
| 2026-04-29 | Removed `initial-scale=1.0` | It prevents auto-zoom, making only 800 DIP visible vertically |
| 2026-04-29 | Added `user-scalable=no` | Kiosk — no pinch zoom needed |
| 2026-04-29 | Removed all `max-width` from cards | At 1200px viewport, full width IS the correct reading width |
| 2026-04-29 | Base font 16→18px | Compensates for slight zoom and improves readability |
| 2026-04-29 | `--nav-height` 72→66px | Shorter nav saves vertical space; text still readable at effective zoom |
| 2026-04-29 | Removed Anthropic font CDN | DNS fails on this network; system fonts render instantly |
| 2026-04-29 | Hide status/address/nav bars | Maximizes WebView height for content |
| 2026-04-29 | `min-height: 0` on `#content` | Prevents flex overflow pushing nav off-screen |
| 2026-04-29 | NO `position: fixed` on nav | Fixed positioning uses visual viewport coords, not layout — unreliable |

---

## 12. Quick Validation Checklist

After any UI change, verify all of these:

- [ ] `make deploy` succeeds with health check ✓
- [ ] Screenshot shows header at top (clocks, date, avatars)
- [ ] Screenshot shows nav at bottom (6 tabs, active indicator)
- [ ] Content fills the middle area without excessive whitespace
- [ ] Text is readable (no squinting needed at arm's length ~60cm)
- [ ] No horizontal scrollbar / content overflow
- [ ] `curl http://localhost:3000/css/layout.css` shows latest changes
- [ ] All 6 tabs render content (switch via Fully Kiosk touch or auto-schedule)
