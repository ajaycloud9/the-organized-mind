/* ── Tab: Together — Entertainment ───────────────────────────────────────────
   Reads: aiData.movie, aiData.book, aiData.restaurant
   Category switcher: Movie (default) | Book | Restaurant
   No person switcher — shared family view.
── */

var TogetherTab = (() => {
  const el = document.getElementById('tab-together');
  let activeCategory = 'movie';

  const CATEGORIES = [
    { id: 'movie',      label: 'Movie'      },
    { id: 'book',       label: 'Book'       },
    { id: 'restaurant', label: 'Restaurant' },
    { id: 'research',   label: 'Research'   },
  ];

  const SPINE_COLORS = {
    purple: '#7B5EA7',
    teal:   '#1D9E75',
    amber:  '#D97706',
    coral:  '#c6613f',
    slate:  '#64748B',
  };

  function render(aiData) {
    if (!aiData) {
      el.innerHTML = `<div class="empty-state">Loading this week's picks…</div>`;
      return;
    }

    el.innerHTML = `
      <!-- Category switcher -->
      <div id="cat-switcher" style="display:flex; gap:8px; margin-bottom:20px;"></div>
      <!-- Content area -->
      <div id="together-content"></div>
    `;

    buildCategorySwitcher(aiData);
    renderCategory(aiData, activeCategory);
  }

  function buildCategorySwitcher(aiData) {
    const sw = document.getElementById('cat-switcher');
    sw.innerHTML = CATEGORIES.map(cat => {
      const isActive = cat.id === activeCategory;
      return `
        <button data-cat="${cat.id}" style="
          height: var(--pill-height);
          min-width: var(--pill-min-width);
          padding: 0 24px;
          border-radius: var(--radius-pill);
          border: 2px solid ${isActive ? 'var(--accent)' : 'var(--hairline)'};
          background: ${isActive ? 'var(--accent)' : 'transparent'};
          color: ${isActive ? '#fff' : 'var(--muted)'};
          font-family: var(--font-sans);
          font-size: 16px;
          font-weight: 700;
          cursor: pointer;
          -webkit-tap-highlight-color: transparent;
        ">${cat.label}</button>
      `;
    }).join('');

    sw.addEventListener('click', e => {
      const btn = e.target.closest('button[data-cat]');
      if (!btn) return;
      activeCategory = btn.dataset.cat;
      render(aiData);  // re-render with new active category
    });
  }

  function renderCategory(aiData, category) {
    const content = document.getElementById('together-content');
    if (!content) return;

    const renderers = {
      movie:      () => renderMovie(aiData?.movie),
      book:       () => renderBook(aiData?.book),
      restaurant: () => renderRestaurant(aiData?.restaurant),
      research:   () => renderResearch(aiData?.papers),
    };

    content.innerHTML = '';
    const node = renderers[category]?.();
    if (node) content.appendChild(node);
  }

  // ── Movie ──────────────────────────────────────────────────────────────────
  function renderMovie(m) {
    const div = document.createElement('div');
    div.className = 'fade-up';

    if (!m?.title) {
      div.innerHTML = `<div class="empty-state">Movie pick not yet generated.</div>`;
      return div;
    }

    div.innerHTML = `
      <div style="
        background: var(--dark);
        border-radius: var(--radius);
        padding: 28px;
        color: #f0eee6;
      ">
        <!-- Meta row -->
        <div style="display:flex; gap:8px; align-items:center; margin-bottom:14px;">
          ${m.year     ? `<span class="tag" style="background:rgba(240,238,230,0.1);color:rgba(240,238,230,0.6);">${m.year}</span>` : ''}
          ${m.rating   ? `<span class="tag" style="background:rgba(240,238,230,0.1);color:rgba(240,238,230,0.6);">${m.rating}</span>` : ''}
          ${m.runtime  ? `<span class="tag" style="background:rgba(240,238,230,0.1);color:rgba(240,238,230,0.6);">${m.runtime}</span>` : ''}
        </div>

        <!-- Title -->
        <h2 style="font-size:32px; font-weight:800; color:#f0eee6; margin-bottom:6px; letter-spacing:-0.01em;">
          ${m.title}
        </h2>

        <!-- Director -->
        ${m.director ? `
          <div style="font-size:14px; color:rgba(240,238,230,0.55); margin-bottom:16px;">
            dir. ${m.director}
          </div>
        ` : ''}

        <!-- Genres -->
        <div class="tags-row" style="margin-bottom:16px;">
          ${(m.genres || []).map((g, i) => `
            <span class="tag" style="
              background: ${i === 0 ? 'var(--accent)' : 'rgba(240,238,230,0.1)'};
              color: ${i === 0 ? '#fff' : 'rgba(240,238,230,0.6)'};
            ">${g}</span>
          `).join('')}
        </div>

        <!-- Description -->
        <div style="font-size:16px; color:rgba(240,238,230,0.85); line-height:1.65; margin-bottom:16px;">
          ${m.description || ''}
        </div>

        <!-- Streaming -->
        ${m.streaming ? `
          <div style="font-size:13px; color:rgba(240,238,230,0.45); margin-bottom:16px;">
            Available on: ${m.streaming}
          </div>
        ` : ''}

        <!-- Why this week -->
        ${m.why_this_week ? `
          <div style="border-top:0.5px solid rgba(240,238,230,0.12); padding-top:14px; margin-top:4px;">
            <span style="font-size:12px; font-weight:700; letter-spacing:0.06em; text-transform:uppercase;
                         color:rgba(240,238,230,0.4);">Why this week</span>
            <div style="font-size:15px; color:rgba(240,238,230,0.7); margin-top:6px; line-height:1.5;">
              ${m.why_this_week}
            </div>
          </div>
        ` : ''}
      </div>
    `;
    return div;
  }

  // ── Book ───────────────────────────────────────────────────────────────────
  function renderBook(b) {
    const div = document.createElement('div');
    div.className = 'fade-up';

    if (!b?.title) {
      div.innerHTML = `<div class="empty-state">Book pick not yet generated.</div>`;
      return div;
    }

    const spineColor = SPINE_COLORS[b.spine_color] || SPINE_COLORS.teal;

    div.innerHTML = `
      <div style="display:flex; gap:20px;">

        <!-- Book spine -->
        <div style="
          width: 32px;
          flex-shrink: 0;
          background: ${spineColor};
          border-radius: 6px;
          min-height: 200px;
        "></div>

        <!-- Book content -->
        <div class="card" style="flex:1;">
          <!-- Genres -->
          <div class="tags-row" style="margin-bottom:12px;">
            ${(b.genres || []).map(g => `<span class="tag tag-muted">${g}</span>`).join('')}
          </div>

          <!-- Title & author -->
          <h2 style="font-size:26px; font-weight:800; color:var(--text); margin-bottom:4px; letter-spacing:-0.01em;">
            ${b.title}
          </h2>
          <div style="font-size:15px; color:var(--muted); margin-bottom:14px;">
            ${b.author || ''}${b.year ? ` · ${b.year}` : ''}
          </div>

          <hr class="divider">

          <!-- Description -->
          <div style="font-size:16px; color:var(--text2); line-height:1.65; margin-bottom:14px;">
            ${b.description || ''}
          </div>

          <!-- Why this week -->
          ${b.why_this_week ? `
            <div class="why-strip">
              <strong>Why this week:</strong> ${b.why_this_week}
            </div>
          ` : ''}
        </div>

      </div>
    `;
    return div;
  }

  // ── Restaurant ─────────────────────────────────────────────────────────────
  function renderRestaurant(r) {
    const div = document.createElement('div');
    div.className = 'fade-up';

    if (!r?.name) {
      div.innerHTML = `<div class="empty-state">Restaurant pick not yet generated.</div>`;
      return div;
    }

    div.innerHTML = `
      <div class="card" style="border-left: var(--accent-bar) solid #D97706;">

        <!-- Meta row -->
        <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap; margin-bottom:14px;">
          ${r.cuisine     ? `<span class="tag" style="background:rgba(217,119,6,0.12);color:#B45309;">${r.cuisine}</span>` : ''}
          ${r.price_range ? `<span class="tag tag-muted">${r.price_range}</span>` : ''}
          ${r.rating      ? `<span class="tag tag-muted">★ ${r.rating}</span>` : ''}
          ${r.distance    ? `<span class="tag tag-muted">${r.distance}</span>` : ''}
        </div>

        <!-- Name -->
        <h2 style="font-size:28px; font-weight:800; color:var(--text); margin-bottom:4px;">${r.name}</h2>
        ${r.neighbourhood ? `<div style="font-size:14px; color:var(--muted); margin-bottom:14px;">${r.neighbourhood}</div>` : ''}

        <hr class="divider">

        <!-- Description -->
        <div style="font-size:16px; color:var(--text2); line-height:1.65; margin-bottom:14px;">${r.description || ''}</div>

        <!-- Must order -->
        ${r.must_order?.length ? `
          <div style="margin-bottom:12px;">
            <div style="font-size:12px; font-weight:700; letter-spacing:0.07em; text-transform:uppercase;
                        color:var(--subtle); margin-bottom:6px;">Must order</div>
            <div class="tags-row">
              ${r.must_order.map(d => `<span class="tag" style="background:rgba(217,119,6,0.12);color:#B45309;">${d}</span>`).join('')}
            </div>
          </div>
        ` : ''}

        <!-- Vibe tags -->
        ${r.vibe_tags?.length ? `
          <div class="tags-row" style="margin-bottom:12px;">
            ${r.vibe_tags.map(t => `<span class="tag tag-muted">${t}</span>`).join('')}
          </div>
        ` : ''}

        <!-- Why this week -->
        ${r.why_this_week ? `
          <div class="why-strip">
            <strong>Why this week:</strong> ${r.why_this_week}
          </div>
        ` : ''}
      </div>
    `;
    return div;
  }

  // ── Research Papers ────────────────────────────────────────────────────────
  function renderResearch(papers) {
    const div = document.createElement('div');
    div.className = 'fade-up';

    if (!Array.isArray(papers) || !papers.length) {
      div.innerHTML = `<div class="empty-state">Research picks not yet generated.</div>`;
      return div;
    }

    const DOMAIN_COLORS = {
      quantum: { bg: 'rgba(16,163,127,0.1)', text: '#10A37F' },
      ai:      { bg: 'rgba(29,158,117,0.1)', text: 'var(--ajay)' },
    };

    div.innerHTML = `
      <div style="display:flex; flex-direction:column; gap:20px;">
        ${papers.map((p, i) => {
          const domain = (p.domain || '').toLowerCase();
          const colors = DOMAIN_COLORS[domain] || { bg: 'rgba(198,97,63,0.1)', text: 'var(--accent)' };
          const delay = i === 1 ? 'fade-up-delay-1' : '';
          return `
            <div class="card ${delay}" style="border-left: var(--accent-bar) solid ${colors.text};">
              <!-- Domain badge + date -->
              <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:10px;">
                <span class="tag" style="background:${colors.bg}; color:${colors.text};">
                  ${p.domain || 'Research'}
                </span>
                ${p.date ? `<span style="font-size:11px; color:var(--subtle);">${p.date}</span>` : ''}
              </div>

              <!-- Title (clickable) -->
              <div style="font-size:17px; font-weight:700; color:var(--text); line-height:1.4; margin-bottom:8px;">
                ${p.url
                  ? `<a href="${p.url}" target="_blank" rel="noopener" style="color:var(--text); text-decoration:none; border-bottom:1px dashed var(--subtle);">${p.title || ''}</a>`
                  : (p.title || '')}
              </div>

              <!-- Authors -->
              ${p.authors ? `
                <div style="font-size:13px; color:var(--subtle); margin-bottom:10px;">
                  ${p.authors}
                </div>
              ` : ''}

              <!-- Summary -->
              ${p.summary ? `
                <div style="font-size:15px; color:var(--text2); line-height:1.6; margin-bottom:12px;">
                  ${p.summary}
                </div>
              ` : ''}

              <!-- Why read -->
              ${p.why_read ? `
                <div class="why-strip">
                  <strong>Why read this:</strong> ${p.why_read}
                </div>
              ` : ''}
            </div>
          `;
        }).join('')}
      </div>
    `;
    return div;
  }

  return { render };
})();
