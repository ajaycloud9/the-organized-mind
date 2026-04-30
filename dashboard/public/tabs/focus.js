/* ── Tab: Focus — Career Path ─────────────────────────────────────────────────
   Reads: aiData.focus_ajay, aiData.focus_archana
   Shows: role banner, 3-level journey (Now / Next / Future), dark "What you could become" banner.
── */

var FocusTab = (() => {
  const el = document.getElementById('tab-focus');
  let currentPerson = 'ajay';

  // Minimal role labels from preferences (populated via ai-data or defaults)
  const ROLES = {
    ajay:    { current: 'Senior Software Engineer', next: 'Staff Engineer',   future: 'Principal / Architect' },
    archana: { current: 'Product Manager',           next: 'Group PM',         future: 'VP of Product'         },
  };

  const PERSON_COLOR = { ajay: 'var(--ajay)', archana: 'var(--archana)' };

  function render(aiData) {
    if (!aiData) {
      el.innerHTML = `<div class="empty-state">Generating focus briefing…</div>`;
      return;
    }

    el.innerHTML = '';

    const switcher = PersonSwitcher.create(['ajay', 'archana'], currentPerson, (person) => {
      currentPerson = person;
      renderFocus(aiData);
    });
    el.appendChild(switcher.el);

    const focusArea = document.createElement('div');
    focusArea.id = 'focus-area';
    el.appendChild(focusArea);

    renderFocus(aiData);
  }

  function renderFocus(aiData) {
    const area = document.getElementById('focus-area');
    if (!area) return;

    const data = aiData?.[`focus_${currentPerson}`];
    const roles = ROLES[currentPerson];
    const color = PERSON_COLOR[currentPerson];

    if (!data) {
      area.innerHTML = `<div class="empty-state">Focus data not yet generated.</div>`;
      return;
    }

    area.innerHTML = `
      <div class="fade-up">

        <!-- Role banner -->
        <div style="
          background: ${color};
          color: white;
          border-radius: var(--radius);
          padding: 14px 20px;
          margin-bottom: 20px;
          display: flex;
          align-items: center;
          justify-content: space-between;
        ">
          <div>
            <div style="font-size: 12px; font-weight: 700; letter-spacing: 0.07em; text-transform: uppercase; opacity: 0.8;">
              Current role
            </div>
            <div style="font-size: 20px; font-weight: 700; margin-top: 2px;">${roles.current}</div>
          </div>
        </div>

        <!-- Today's micro-task (most prominent) -->
        <div class="card" style="border-left: var(--accent-bar) solid ${color}; margin-bottom: 20px;">
          <div style="font-size: 12px; font-weight: 700; letter-spacing: 0.07em; text-transform: uppercase;
                      color: var(--subtle); margin-bottom: 10px;">Today's micro-task · 15–20 min</div>
          <div style="font-size: 17px; font-weight: 600; color: var(--text); line-height: 1.5;">
            ${data.today_task || 'Task not generated.'}
          </div>
          ${data.today_task_context ? `
            <div style="font-size: 14px; color: var(--muted); margin-top: 8px; line-height: 1.5;">
              ${data.today_task_context}
            </div>
          ` : ''}
        </div>

        <!-- 3-level journey -->
        <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: var(--card-gap); margin-bottom: 20px;">

          <!-- NOW (highlighted) -->
          <div class="card" style="border-left: var(--accent-bar) solid ${color};">
            <div style="font-size: 11px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
                        color: ${color}; margin-bottom: 10px;">Now — ${roles.current}</div>
            ${(data.current_skills || []).map(s => `
              <div style="display:flex; align-items:flex-start; gap:8px; margin-bottom:7px;">
                <span style="color:${color}; font-size:14px; flex-shrink:0; margin-top:2px;">●</span>
                <span style="font-size:14px; color:var(--text2); line-height:1.4;">${s}</span>
              </div>
            `).join('')}
          </div>

          <!-- NEXT -->
          <div class="card">
            <div style="font-size: 11px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
                        color: var(--muted); margin-bottom: 10px;">Next — ${roles.next}</div>
            ${(data.next_skills || []).map(s => `
              <div style="display:flex; align-items:flex-start; gap:8px; margin-bottom:7px;">
                <span style="color:var(--muted); font-size:14px; flex-shrink:0; margin-top:2px;">○</span>
                <span style="font-size:14px; color:var(--text2); line-height:1.4;">${s}</span>
              </div>
            `).join('')}
          </div>

          <!-- FUTURE (dimmed) -->
          <div class="card" style="opacity: 0.55;">
            <div style="font-size: 11px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
                        color: var(--subtle); margin-bottom: 10px;">Future — ${roles.future}</div>
            <div style="font-size: 13px; color: var(--subtle); line-height: 1.5; font-style: italic;">
              Where the path leads — focus on Now first.
            </div>
          </div>

        </div>

        <!-- What you could become (dark banner) -->
        ${data.possibility_headline ? `
          <div class="card-dark" style="padding: 20px 22px;">
            <div style="font-size: 12px; font-weight: 700; letter-spacing: 0.07em; text-transform: uppercase;
                        color: rgba(240,238,230,0.4); margin-bottom: 10px;">What you could become</div>
            <div style="font-size: 18px; font-weight: 700; line-height: 1.5; color: #f0eee6;">
              ${data.possibility_headline}
            </div>
            ${data.possibility_sub ? `
              <div style="font-size: 14px; color: rgba(240,238,230,0.65); margin-top: 8px; line-height: 1.5;">
                ${data.possibility_sub}
              </div>
            ` : ''}
          </div>
        ` : ''}

      </div>
    `;
  }

  return { render };
})();
