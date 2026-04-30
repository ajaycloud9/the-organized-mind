/* ── Tab: Signal — Curated News ──────────────────────────────────────────────
   Reads: aiData.signal_ajay, aiData.signal_archana
   Shows: 3 stories per person. Hard cap — never more.
── */

var SignalTab = (() => {
  const el = document.getElementById('tab-signal');
  let currentPerson = 'ajay';

  // Category pill colours (map to tailwind-style accent colours)
  const CATEGORY_COLORS = {
    default: { bg: 'rgba(198,97,63,0.1)', text: 'var(--accent)' },
  };

  function getCategoryStyle(cat) {
    if (!cat) return CATEGORY_COLORS.default;
    const lower = cat.toLowerCase();
    if (lower.includes('ai') || lower.includes('machine'))
      return { bg: 'rgba(29,158,117,0.1)', text: 'var(--ajay)' };
    if (lower.includes('health') || lower.includes('wellness'))
      return { bg: 'rgba(55,138,221,0.1)', text: 'var(--archana)' };
    if (lower.includes('leader') || lower.includes('product'))
      return { bg: 'rgba(123,94,167,0.1)', text: '#7B5EA7' };
    if (lower.includes('science') || lower.includes('research'))
      return { bg: 'rgba(16,163,127,0.1)', text: '#10A37F' };
    return CATEGORY_COLORS.default;
  }

  function render(aiData) {
    if (!aiData) {
      el.innerHTML = `<div class="empty-state">Loading signal…</div>`;
      return;
    }

    el.innerHTML = '';

    const switcher = PersonSwitcher.create(['ajay', 'archana'], currentPerson, (person) => {
      currentPerson = person;
      renderSignal(aiData);
    });
    el.appendChild(switcher.el);

    const signalArea = document.createElement('div');
    signalArea.id = 'signal-area';
    el.appendChild(signalArea);

    renderSignal(aiData);
  }

  function renderSignal(aiData) {
    const area = document.getElementById('signal-area');
    if (!area) return;

    const stories = aiData?.[`signal_${currentPerson}`];

    if (!Array.isArray(stories) || !stories.length) {
      area.innerHTML = `<div class="empty-state">Signal not yet generated.</div>`;
      return;
    }

    // Hard cap: never more than 3
    const capped = stories.slice(0, 3);

    area.innerHTML = `
      <div style="display: flex; flex-direction: column; gap: var(--card-gap);" class="fade-up">
        ${capped.map((story, i) => renderStory(story, i)).join('')}
      </div>
    `;
  }

  function renderStory(story, index) {
    const catStyle = getCategoryStyle(story.category);
    const delay = ['', 'fade-up-delay-1', 'fade-up-delay-2'][index] || '';

    return `
      <div class="card ${delay}" style="border-left: var(--accent-bar) solid ${catStyle.text};">

        <!-- Top row: category + source + date -->
        <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:10px;">
          <span class="tag" style="background:${catStyle.bg}; color:${catStyle.text};">
            ${story.category || story.domain_tag || 'Signal'}
          </span>
          <div style="display:flex; align-items:center; gap:8px;">
            ${story.date ? `<span style="font-size:11px; color:var(--subtle);">${story.date}</span>` : ''}
            ${story.source ? `<span style="font-size:12px; color:var(--subtle); font-weight:600;">${story.source}</span>` : ''}
          </div>
        </div>

        <!-- Headline (clickable if url available) -->
        <div style="font-size:18px; font-weight:700; color:var(--text); line-height:1.4; margin-bottom:10px;">
          ${story.url
            ? `<a href="${story.url}" target="_blank" rel="noopener" style="color:var(--text); text-decoration:none; border-bottom:1px dashed var(--subtle);">${story.headline || ''}</a>`
            : (story.headline || '')}
        </div>

        <!-- Summary -->
        ${story.summary ? `
          <div style="font-size:15px; color:var(--text2); line-height:1.6; margin-bottom:12px;">
            ${story.summary}
          </div>
        ` : ''}

        <!-- Why it matters -->
        ${story.why_it_matters ? `
          <div class="why-strip">
            <strong>Why it matters:</strong> ${story.why_it_matters}
          </div>
        ` : ''}
      </div>
    `;
  }

  return { render };
})();
