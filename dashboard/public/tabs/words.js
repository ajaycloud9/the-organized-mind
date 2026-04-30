/* ── Tab: Words — Word of the Day ────────────────────────────────────────────
   Reads: aiData.word_ajay, aiData.word_archana,
          aiData.word_history_ajay, aiData.word_history_archana
   Two-column: today's word (left) + recent words sidebar (right).
── */

var WordsTab = (() => {
  const el = document.getElementById('tab-words');
  let currentPerson = 'ajay';
  let switcher = null;

  const PERSON_COLOR = { ajay: 'var(--ajay)', archana: 'var(--archana)' };

  function render(aiData) {
    if (!aiData) {
      el.innerHTML = `<div class="empty-state">Generating today's words…</div>`;
      return;
    }

    el.innerHTML = '';

    // Person switcher
    switcher = PersonSwitcher.create(['ajay', 'archana'], currentPerson, (person) => {
      currentPerson = person;
      renderWord(aiData);
    });
    el.appendChild(switcher.el);

    // Word area
    const wordArea = document.createElement('div');
    wordArea.id = 'word-area';
    el.appendChild(wordArea);

    renderWord(aiData);
  }

  function renderWord(aiData) {
    const wordArea = document.getElementById('word-area');
    if (!wordArea) return;

    const todayKey   = `word_${currentPerson}`;
    const historyKey = `word_history_${currentPerson}`;
    const today   = aiData?.[todayKey];
    const history = aiData?.[historyKey] || [];

    if (history.length > 0) {
      // Two-column layout
      wordArea.innerHTML = `
        <div style="display: grid; grid-template-columns: 1fr 320px; gap: 24px; align-items: start;">
          <div id="word-today"></div>
          <div id="word-history"></div>
        </div>
      `;
      renderTodayWord(document.getElementById('word-today'), today);
      renderHistory(document.getElementById('word-history'), history);
    } else {
      // Full width if no history
      wordArea.innerHTML = `<div id="word-today"></div>`;
      renderTodayWord(document.getElementById('word-today'), today);
    }
  }

  function renderTodayWord(container, wordData) {
    const color = PERSON_COLOR[currentPerson];

    if (!wordData?.word) {
      container.innerHTML = `<div class="empty-state">Word not yet generated.</div>`;
      return;
    }

    container.innerHTML = `
      <div class="card card-accent fade-up" style="
        border-left-color: ${color};
        background: var(--surface);
      ">

        <!-- Word -->
        <div style="margin-bottom: 4px;">
          <div style="font-size: 46px; font-weight: 800; color: ${color}; letter-spacing: -0.02em;">
          ${wordData.word}
        </div>
        </div>
        <div style="font-size: 15px; font-style: italic; color: var(--subtle); margin-bottom: 14px;">
          ${wordData.part_of_speech || ''}
        </div>

        <hr class="divider">

        <!-- Definition -->
        <div style="font-size: 17px; font-weight: 500; color: var(--text2); line-height: 1.65; margin-bottom: 18px;">
          ${wordData.definition || ''}
        </div>

        <!-- Daily Use pill -->
        ${wordData.example_1 ? `
          <div style="margin-bottom: 14px;">
            <span style="background: var(--dark); color: #fff; font-size: 11px; font-weight: 600;
                         padding: 3px 10px; border-radius: 12px; letter-spacing: 0.05em;
                         text-transform: uppercase;">Daily Use</span>
          </div>
        ` : ''}

        <!-- Example sentences -->
        ${wordData.example_1 ? `
          <div style="border-left: 3px solid ${color}; padding-left: 14px; margin-bottom: 10px;">
            <div style="font-size: 15px; color: var(--muted); line-height: 1.6;">${wordData.example_1}</div>
          </div>
        ` : ''}
        ${wordData.example_2 ? `
          <div style="border-left: 3px solid ${color}; padding-left: 14px; margin-bottom: 18px;">
            <div style="font-size: 15px; color: var(--muted); line-height: 1.6;">${wordData.example_2}</div>
          </div>
        ` : ''}

        <hr class="divider">

        <!-- Synonyms & Antonyms -->
        <div style="display: grid; grid-template-columns: 1fr 0.5px 1fr; gap: 16px; align-items: start;">
          <div>
            <div style="font-size: 12px; font-weight: 700; letter-spacing: 0.07em; text-transform: uppercase;
                        color: var(--subtle); margin-bottom: 8px;">Synonyms</div>
            <div class="tags-row">
              ${(wordData.synonyms || []).map(s =>
                `<span class="tag" style="background:rgba(29,158,117,0.12); color:var(--ajay);">${s}</span>`
              ).join('')}
            </div>
          </div>
          <div style="background: var(--hairline); width: 0.5px; height: 100%;"></div>
          <div>
            <div style="font-size: 12px; font-weight: 700; letter-spacing: 0.07em; text-transform: uppercase;
                        color: var(--subtle); margin-bottom: 8px;">Antonyms</div>
            <div class="tags-row">
              ${(wordData.antonyms || []).map(a =>
                `<span class="tag tag-accent">${a}</span>`
              ).join('')}
            </div>
          </div>
        </div>

      </div>
    `;
  }

  function renderHistory(container, history) {
    const color = PERSON_COLOR[currentPerson];
    const labels = ['Yesterday', '2 days ago', '3 days ago', '4 days ago'];

    container.innerHTML = `
      <div class="card fade-up" style="background: var(--dark); padding: 20px; border-radius: 16px;">
        <div style="font-size: 12px; font-weight: 700; letter-spacing: 0.07em; text-transform: uppercase;
                    color: rgba(255,255,255,0.5); margin-bottom: 16px;">Recent Words</div>
        ${history.map((h, i) => `
          <div style="margin-bottom: ${i < history.length - 1 ? '14px' : '0'}; padding-bottom: ${i < history.length - 1 ? '14px' : '0'};
                      border-bottom: ${i < history.length - 1 ? '1px solid rgba(255,255,255,0.1)' : 'none'};
                      opacity: ${1 - (i * 0.15)};">
            <div style="font-size: 11px; color: rgba(255,255,255,0.4); margin-bottom: 4px;">${labels[i]}</div>
            <div style="font-size: 20px; font-weight: 700; color: ${color}; margin-bottom: 4px;">${h.word}</div>
            <div style="font-size: 12px; font-style: italic; color: rgba(255,255,255,0.5); margin-bottom: 4px;">${h.part_of_speech || ''}</div>
            <div style="font-size: 13px; color: rgba(255,255,255,0.7); line-height: 1.5;
                        display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;">
              ${h.definition || ''}
            </div>
          </div>
        `).join('')}
      </div>
    `;
  }

  return { render };
})();
