/* ── Tab: Home — Morning Dashboard ───────────────────────────────────────────
   3-section layout: Weather (both cities) → Calendar (next 3 per person) → Quote
   Reads: data.weather, data.ajay.events, data.archana.events, aiData.quote
── */

var HomeTab = (() => {
  const el = document.getElementById('tab-home');

  // ── Weather code → emoji mapping (wttr.in codes) ──────────────────────────
  const WEATHER_ICONS = {
    113: '☀️',   // Sunny / Clear
    116: '⛅',   // Partly cloudy
    119: '☁️',   // Cloudy
    122: '☁️',   // Overcast
    143: '🌫️',  // Mist
    176: '🌦️',  // Patchy rain nearby
    179: '🌨️',  // Patchy snow nearby
    182: '🌧️',  // Patchy sleet
    185: '🌧️',  // Patchy freezing drizzle
    200: '⛈️',   // Thundery outbreaks
    227: '❄️',   // Blowing snow
    230: '❄️',   // Blizzard
    248: '🌫️',  // Fog
    260: '🌫️',  // Freezing fog
    263: '🌦️',  // Patchy light drizzle
    266: '🌧️',  // Light drizzle
    281: '🌧️',  // Freezing drizzle
    284: '🌧️',  // Heavy freezing drizzle
    293: '🌦️',  // Patchy light rain
    296: '🌧️',  // Light rain
    299: '🌧️',  // Moderate rain at times
    302: '🌧️',  // Moderate rain
    305: '🌧️',  // Heavy rain at times
    308: '🌧️',  // Heavy rain
    311: '🌧️',  // Light freezing rain
    314: '🌧️',  // Heavy freezing rain
    317: '🌨️',  // Light sleet
    320: '🌨️',  // Moderate/heavy sleet
    323: '🌨️',  // Patchy light snow
    326: '❄️',   // Light snow
    329: '❄️',   // Patchy moderate snow
    332: '❄️',   // Moderate snow
    335: '❄️',   // Heavy snow
    338: '❄️',   // Heavy snow
    350: '🌧️',  // Ice pellets
    353: '🌦️',  // Light rain shower
    356: '🌧️',  // Heavy rain shower
    359: '🌧️',  // Torrential rain
    362: '🌨️',  // Light sleet showers
    365: '🌨️',  // Heavy sleet showers
    368: '🌨️',  // Light snow showers
    371: '❄️',   // Heavy snow showers
    374: '🌧️',  // Light ice pellet showers
    377: '🌧️',  // Heavy ice pellet showers
    386: '⛈️',   // Patchy light rain with thunder
    389: '⛈️',   // Moderate/heavy rain with thunder
    392: '⛈️',   // Patchy light snow with thunder
    395: '⛈️',   // Heavy snow with thunder
  };

  function getWeatherIcon(code) {
    return WEATHER_ICONS[code] || '🌡️';
  }

  // ── Render ────────────────────────────────────────────────────────────────
  function render(data, aiData) {
    const weather = data?.weather || {};
    const ajayEvents = (data?.ajay?.events || []).slice(0, 5);
    const archanaEvents = (data?.archana?.events || []).slice(0, 5);
    const q = aiData?.quote;

    el.innerHTML = `
      <div class="fade-up" style="display:flex; flex-direction:column; gap:16px;">

        <!-- ═══ Weather Strip ═══ -->
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px;">
          ${renderWeatherCard(weather.campbell, 'Campbell, CA')}
          ${renderWeatherCard(weather.varanasi, 'Varanasi, India')}
        </div>

        <!-- ═══ Calendar Section ═══ -->
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px;">
          ${renderCalendarCard(ajayEvents, 'Ajay', 'var(--ajay)')}
          ${renderCalendarCard(archanaEvents, 'Archana', 'var(--archana)')}
        </div>

        <!-- ═══ Quote Section ═══ -->
        ${q?.quote ? renderQuote(q) : '<div class="empty-state">Generating today\'s quote…</div>'}

        <!-- ═══ AI Badge ═══ -->
        <div style="text-align:center; padding:2px 0;">
          <span class="ai-shimmer">✨ AI-curated for you · refreshes daily</span>
        </div>

      </div>
    `;
  }

  // ── Weather Card ──────────────────────────────────────────────────────────
  function renderWeatherCard(city, label) {
    if (!city || city.temp_c === null) {
      return `
        <div class="card" style="display:flex; flex-direction:column; gap:0; padding:16px 20px;
                    background:var(--weather-bg); border:none;">
          <div style="display:flex; align-items:center; gap:14px;">
            <span style="font-size:32px;">🌡️</span>
            <div>
              <div style="font-size:13px; font-weight:600; color:var(--weather-text); opacity:0.6;">${label}</div>
              <div style="font-size:15px; color:var(--weather-text); opacity:0.7;">Weather unavailable</div>
            </div>
          </div>
        </div>
      `;
    }

    const icon = getWeatherIcon(city.code);
    const forecast = (city.forecast || []).map(f => `
      <div style="display:flex; align-items:center; gap:6px;">
        <span style="font-size:14px;">${getWeatherIcon(f.code)}</span>
        <span style="font-size:12px; font-weight:600; color:var(--weather-text); opacity:0.8;">${f.day}</span>
        <span style="font-size:12px; color:var(--weather-text); opacity:0.55;">${f.high}°/${f.low}°</span>
      </div>
    `).join('');

    return `
      <div class="card" style="display:flex; flex-direction:column; gap:0; padding:16px 20px;
                  background:var(--weather-bg); border:none;">
        <div style="display:flex; align-items:center; gap:16px;">
          <span style="font-size:38px; line-height:1;">${icon}</span>
          <div style="flex:1;">
            <div style="font-size:12px; font-weight:700; letter-spacing:0.05em; text-transform:uppercase; color:var(--weather-text); opacity:0.6;">${label}</div>
            <div style="display:flex; align-items:baseline; gap:10px; margin-top:2px;">
              <span style="font-size:28px; font-weight:800; color:var(--weather-text); letter-spacing:-0.02em;">${city.temp_c}°C</span>
              <span style="font-size:15px; color:var(--weather-text); opacity:0.7; font-weight:500;">${city.desc}</span>
            </div>
          </div>
        </div>
        ${forecast ? `
          <div style="border-top:1px solid rgba(255,255,255,0.1); margin-top:12px; padding-top:10px;
                      display:flex; gap:16px;">
            ${forecast}
          </div>
        ` : ''}
      </div>
    `;
  }

  // ── Calendar Card ─────────────────────────────────────────────────────────
  function renderCalendarCard(events, name, color) {
    const eventRows = events.length
      ? events.map((ev, i) => `
        <div style="display:flex; align-items:center; gap:10px; padding:6px 0;
                    ${i < events.length - 1 ? 'border-bottom:0.5px solid var(--hairline);' : ''}">
          <span style="width:8px; height:8px; border-radius:50%; flex-shrink:0;
                       background:${i === 0 ? color : 'var(--hairline)'};"></span>
          <div style="flex:1; min-width:0;">
            <div style="font-size:15px; font-weight:${i === 0 ? '600' : '400'}; color:var(--text2);
                        white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${ev.title}</div>
          </div>
          <div style="flex-shrink:0; text-align:right;">
            <span style="font-size:13px; color:var(--muted);">${ev.time}</span>
            <span style="font-size:12px; color:var(--subtle); margin-left:6px;">${ev.day}</span>
          </div>
        </div>
      `).join('')
      : '<div style="font-size:14px; color:var(--subtle); padding:8px 0;">No upcoming events</div>';

    const bgVar = name === 'Ajay' ? 'var(--cal-ajay-bg)' : 'var(--cal-archana-bg)';
    return `
      <div class="card" style="border-top:3px solid ${color}; padding:16px 20px;
                  background:${bgVar}; border-left:none; border-right:none; border-bottom:none;">
        <div style="font-size:12px; font-weight:700; letter-spacing:0.06em; text-transform:uppercase;
                    color:${color}; margin-bottom:10px;">${name}'s Next</div>
        ${eventRows}
      </div>
    `;
  }

  // ── Quote (compact) ───────────────────────────────────────────────────────
  function renderQuote(q) {
    return `
      <div class="card" style="padding:18px 22px; background:var(--quote-bg); border:none;">
        <div style="display:flex; align-items:flex-start; gap:14px;">
          <div style="font-family:var(--font-serif); font-size:48px; line-height:0.8; color:rgba(0,0,0,0.12); user-select:none; flex-shrink:0;">"</div>
          <div style="flex:1; min-width:0;">
            <div style="display:flex; align-items:center; gap:10px; margin-bottom:8px;">
              <span style="font-size:11px; font-weight:700; letter-spacing:0.06em; text-transform:uppercase;
                          background:var(--dark); color:#fff; padding:3px 8px;
                          border-radius:4px;">${q.domain || 'Wisdom'}</span>
            </div>
            <blockquote style="
              font-family:var(--font-serif);
              font-size:20px;
              font-weight:600;
              line-height:1.4;
              color:var(--quote-text);
              margin:0 0 10px 0;
            ">${q.quote}</blockquote>
            <div style="font-size:14px; font-weight:600; color:var(--text2);">— ${q.author}</div>
            ${q.why_today ? `
              <div style="font-size:13px; color:var(--muted); margin-top:8px; line-height:1.5;">
                <strong style="color:var(--subtle);">Why today:</strong> ${q.why_today}
              </div>
            ` : ''}
          </div>
        </div>
      </div>
    `;
  }

  return { render };
})();
