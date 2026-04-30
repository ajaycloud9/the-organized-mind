/* ── Tab: Health — Activity & Exercise ───────────────────────────────────────
   Reads: data.ajay / data.archana (steps, steps_history)
          aiData.health_ajay / aiData.health_archana
   Reuses SVG arc + bar chart logic extracted from dashboard.html.v1.bak.
── */

var HealthTab = (() => {
  const el = document.getElementById('tab-health');
  let currentPerson = 'ajay';

  const PERSON_COLOR = { ajay: '#1D9E75', archana: '#378ADD' };

  function render(data, aiData) {
    if (!data && !aiData) {
      el.innerHTML = `<div class="empty-state">Loading health data…</div>`;
      return;
    }

    el.innerHTML = '';

    const switcher = PersonSwitcher.create(['ajay', 'archana'], currentPerson, (person) => {
      currentPerson = person;
      renderHealth(data, aiData);
    });
    el.appendChild(switcher.el);

    const healthArea = document.createElement('div');
    healthArea.id = 'health-area';
    el.appendChild(healthArea);

    renderHealth(data, aiData);
  }

  function renderHealth(data, aiData) {
    const area = document.getElementById('health-area');
    if (!area) return;

    const personData = data?.[currentPerson] || {};
    const aiHealth   = aiData?.[`health_${currentPerson}`] || {};
    const color      = PERSON_COLOR[currentPerson];

    const steps      = personData.steps || 0;
    const goal       = personData.steps_goal || 10000;
    const history    = personData.steps_history || [];
    const pct        = Math.min(Math.round((steps / goal) * 100), 100);

    // 7-day average
    const avg7 = history.length
      ? Math.round(history.reduce((s, d) => s + (d.value || 0), 0) / history.length)
      : 0;

    // Best day
    const best7 = history.length
      ? Math.max(...history.map(d => d.value || 0))
      : 0;

    area.innerHTML = `
      <div class="fade-up">

        <!-- Stat cards -->
        <div class="grid-3" style="margin-bottom: 20px;">
          <div class="stat-card">
            <div class="stat-value" style="color:${color};">${steps.toLocaleString()}</div>
            <div class="stat-label">Today's steps</div>
            <div class="stat-delta ${steps >= goal ? 'up' : 'down'}">
              ${steps >= goal ? '✓ Goal met' : `${(goal - steps).toLocaleString()} to go`}
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-value">${avg7.toLocaleString()}</div>
            <div class="stat-label">7-day average</div>
            <div class="stat-delta ${avg7 >= goal ? 'up' : 'down'}">
              ${avg7 >= goal ? '↑ Above goal' : '↓ Below goal'}
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-value">${best7.toLocaleString()}</div>
            <div class="stat-label">Best this week</div>
            <div class="stat-delta ${best7 >= goal ? 'up' : ''}">
              ${best7 >= goal ? '✓ Hit goal' : 'Keep pushing'}
            </div>
          </div>
        </div>

        <!-- Bar chart -->
        <div class="card" style="margin-bottom: 20px;">
          <div class="section-heading">7-Day Activity</div>
          <div id="bar-chart-${currentPerson}"></div>
        </div>

        <!-- AI Observation (dark card) -->
        ${aiHealth.observation ? `
          <div class="card-dark" style="margin-bottom: 20px; padding: 18px 20px;">
            <div style="font-size: 12px; font-weight: 700; letter-spacing: 0.07em; text-transform: uppercase;
                        color: rgba(240,238,230,0.45); margin-bottom: 10px;">Observation</div>
            <div style="font-size: 16px; color: #f0eee6; line-height: 1.6;">${aiHealth.observation}</div>
            ${aiHealth.observation_sub ? `
              <div style="font-size: 14px; color: rgba(240,238,230,0.6); margin-top: 6px;">${aiHealth.observation_sub}</div>
            ` : ''}
          </div>
        ` : ''}

        <!-- Exercise cards -->
        <div class="grid-2" style="margin-bottom: 20px;">
          ${renderExerciseCard(aiHealth.primary,   color, 'Primary')}
          ${renderExerciseCard(aiHealth.alternative, color, 'Alternative')}
        </div>

      </div>
    `;

    // Render bar chart after DOM is updated
    renderBarChart(`bar-chart-${currentPerson}`, history, goal, color);
  }

  function renderExerciseCard(ex, color, label) {
    if (!ex?.name) return `<div class="empty-state" style="height:120px;">Not generated.</div>`;
    return `
      <div class="card" style="border-left: var(--accent-bar) solid ${color};">
        <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:10px;">
          <span style="font-size:12px; font-weight:700; letter-spacing:0.07em; text-transform:uppercase; color:var(--subtle);">
            ${label}
          </span>
          <span style="font-size:24px;">${ex.icon_emoji || '🏃'}</span>
        </div>
        <div style="font-size:18px; font-weight:700; color:var(--text); margin-bottom:4px;">${ex.name}</div>
        <div style="font-size:13px; color:var(--muted); margin-bottom:10px;">${ex.type_label || ''}</div>
        <div style="display:flex; gap:12px; margin-bottom:12px;">
          ${ex.duration  ? `<span class="tag tag-muted">${ex.duration}</span>` : ''}
          ${ex.est_steps ? `<span class="tag tag-muted">~${ex.est_steps} steps</span>` : ''}
          ${ex.effort    ? `<span class="tag tag-muted">${ex.effort} effort</span>` : ''}
        </div>
        <div style="font-size:14px; color:var(--text2); line-height:1.55; margin-bottom:10px;">${ex.description || ''}</div>
        ${ex.why_today ? `
          <div class="why-strip" style="border-top-color: var(--hairline);">
            <strong>Why today:</strong> ${ex.why_today}
          </div>
        ` : ''}
      </div>
    `;
  }

  function renderBarChart(containerId, history, goal, color) {
    const container = document.getElementById(containerId);
    if (!container || !history.length) return;

    const W = container.clientWidth || 600;
    const H = 100;
    const barW = Math.floor((W - (history.length - 1) * 6) / history.length);
    const maxVal = Math.max(...history.map(d => d.value || 0), goal) * 1.1;

    // Today's date key
    const todayKey = new Date().toLocaleDateString('en-CA');

    const bars = history.map((entry, i) => {
      const val     = entry.value || 0;
      const barH    = Math.round((val / maxVal) * H);
      const x       = i * (barW + 6);
      const y       = H - barH;
      const isToday = entry.date === todayKey;
      const barColor = isToday ? '#c6613f' : (val >= goal ? color : '#b4b2a9');

      const day = new Date(entry.date + 'T00:00:00').toLocaleDateString('en-US', {
        weekday: 'short', timeZone: 'America/Los_Angeles'
      });

      return `
        <rect x="${x}" y="${y}" width="${barW}" height="${barH}" rx="4" fill="${barColor}"/>
        <text x="${x + barW / 2}" y="${H + 16}" text-anchor="middle"
              font-size="11" fill="var(--subtle)" font-family="var(--font-sans)">${day}</text>
      `;
    }).join('');

    // Goal line
    const goalY = H - Math.round((goal / maxVal) * H);
    const goalLine = `
      <line x1="0" y1="${goalY}" x2="${W}" y2="${goalY}"
            stroke="var(--hairline)" stroke-width="1" stroke-dasharray="4 4"/>
    `;

    container.innerHTML = `
      <svg width="${W}" height="${H + 24}" style="overflow:visible;">
        ${goalLine}
        ${bars}
      </svg>
    `;
  }

  return { render };
})();
