/* ── Header ──────────────────────────────────────────────────────────────────
   Clock (Campbell PT + Varanasi IST), date, weather, avatars.
   Reads from state.data (written by sync.js via /data).
── */

var Header = (() => {
  const el = document.getElementById('header');
  let clockInterval = null;

  function formatTime(tz) {
    return new Date().toLocaleTimeString('en-US', {
      timeZone: tz,
      hour: 'numeric',
      minute: '2-digit',
      hour12: true,
    });
  }

  function formatDate() {
    return new Date().toLocaleDateString('en-US', {
      timeZone: 'America/Los_Angeles',
      weekday: 'long',
      month: 'long',
      day: 'numeric',
    });
  }

  function render(data) {
    const weather = data?.weather?.campbell || {};
    const weatherStr = weather.temp_f
      ? `${weather.temp_f}°F · ${weather.desc || ''}`
      : '';

    el.innerHTML = `
      <div style="display:flex; align-items:center; gap:28px; flex:1;">

        <!-- Clocks -->
        <div style="display:flex; gap:20px; align-items:baseline;">
          <div>
            <span id="clock-pt" style="font-size:32px; font-weight:800; letter-spacing:-0.02em; color:var(--text);">
              ${formatTime('America/Los_Angeles')}
            </span>
            <span style="font-size:12px; font-weight:700; letter-spacing:0.06em; text-transform:uppercase;
                         color:var(--subtle); margin-left:5px;">PT</span>
          </div>
          <div style="width:0.5px; height:24px; background:var(--hairline);"></div>
          <div>
            <span id="clock-ist" style="font-size:22px; font-weight:600; color:var(--muted);">
              ${formatTime('Asia/Kolkata')}
            </span>
            <span style="font-size:11px; font-weight:700; letter-spacing:0.06em; text-transform:uppercase;
                         color:var(--subtle); margin-left:4px;">Varanasi</span>
          </div>
        </div>

        <!-- Date -->
        <div style="font-size:15px; font-weight:500; color:var(--muted);">${formatDate()}</div>

        <div style="flex:1;"></div>

      </div>

      <!-- Avatars with names -->
      <div style="display:flex; gap:14px; align-items:center; flex-shrink:0;">
        <div style="display:flex; align-items:center; gap:6px;">
          <img src="/ajay.png" alt="Ajay"
               style="width:40px; height:40px; border-radius:50%; border:2px solid var(--ajay); object-fit:cover;">
          <span style="font-size:13px; font-weight:700; color:var(--ajay);">Ajay</span>
        </div>
        <div style="display:flex; align-items:center; gap:6px;">
          <img src="/archana.png" alt="Archana"
               style="width:40px; height:40px; border-radius:50%; border:2px solid var(--archana); object-fit:cover;">
          <span style="font-size:13px; font-weight:700; color:var(--archana);">Archana</span>
        </div>
      </div>
    `;
  }

  function init() {
    // Tick clock every second
    clockInterval = setInterval(() => {
      const ptEl  = document.getElementById('clock-pt');
      const istEl = document.getElementById('clock-ist');
      if (ptEl)  ptEl.textContent  = formatTime('America/Los_Angeles');
      if (istEl) istEl.textContent = formatTime('Asia/Kolkata');
    }, 1000);

    // Initial render with no data
    render(null);
  }

  return { init, render };
})();
