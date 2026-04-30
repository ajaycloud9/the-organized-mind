/* ── Tab: Words — Word of the Day ────────────────────────────────────────────
   Reads: aiData.word_ajay, aiData.word_archana,
          aiData.yesterday_word_ajay, aiData.yesterday_word_archana
   Spaced repetition: shows yesterday's word for 5s, then fades to today's.
── */

var WordsTab = (() => {
  const el = document.getElementById('tab-words');
  let currentPerson = 'ajay';
  let switcher = null;
  let flashTimeout = null;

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
    clearTimeout(flashTimeout);
    const wordArea = document.getElementById('word-area');
    if (!wordArea) return;

    const todayKey     = `word_${currentPerson}`;
    const yesterdayKey = `yesterday_word_${currentPerson}`;
    const today     = aiData?.[todayKey];
    const yesterday = aiData?.[yesterdayKey];

    // Show yesterday's word flash if available
    if (yesterday?.word) {
      renderFlash(wordArea, yesterday);
      flashTimeout = setTimeout(() => {
        renderTodayWord(wordArea, today);
      }, 5000);
    } else {
      renderTodayWord(wordArea, today);
    }
  }

  function renderFlash(container, wordData) {
    const color = PERSON_COLOR[currentPerson];
    container.innerHTML = `
      <div class="fade-up" style="
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        min-height: 300px;
        text-align: center;
      ">
        <div style="font-size: 13px; font-weight: 700; letter-spacing: 0.07em; text-transform: uppercase;
                    color: var(--subtle); margin-bottom: 20px;">Do you remember yesterday's word?</div>
        <div style="font-size: 46px; font-weight: 800; color: ${color}; letter-spacing: -0.02em;">
          ${wordData.word}
        </div>
        <div style="font-size: 15px; font-style: italic; color: var(--subtle); margin-top: 8px;">
          ${wordData.part_of_speech || ''}
        </div>
        <div style="margin-top: 24px; display: flex; gap: 6px; align-items: center; color: var(--subtle); font-size: 13px;">
          <div style="width: 24px; height: 3px; background: ${color}; border-radius: 2px;
                      animation: shrink 5s linear forwards;"></div>
          today's word arriving…
        </div>
        <style>
          @keyframes shrink { from { width: 80px; } to { width: 0; } }
        </style>
      </div>
    `;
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
        <div style="font-size: 17px; color: var(--text2); line-height: 1.65; margin-bottom: 18px;">
          ${wordData.definition || ''}
        </div>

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

  return { render };
})();
