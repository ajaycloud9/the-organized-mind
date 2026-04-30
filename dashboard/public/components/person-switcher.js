/* ── PersonSwitcher ──────────────────────────────────────────────────────────
   Reusable person toggle used by Words, Focus, Health, Signal tabs.
   Usage:
     const switcher = PersonSwitcher.create(['ajay', 'archana'], 'ajay', (person) => {
       currentPerson = person;
       renderCard(person);
     });
     container.appendChild(switcher.el);
── */

var PersonSwitcher = (() => {
  const LABELS = { ajay: 'Ajay', archana: 'Archana' };
  const COLORS  = { ajay: 'var(--ajay)', archana: 'var(--archana)' };

  function create(people, defaultPerson, onChange) {
    const el = document.createElement('div');
    el.className = 'person-switcher';
    el.style.cssText = `
      display: flex;
      gap: 8px;
      margin-bottom: 20px;
    `;

    let active = defaultPerson;

    function render() {
      el.innerHTML = '';
      people.forEach(person => {
        const btn = document.createElement('button');
        btn.textContent = LABELS[person] || person;
        const isActive = person === active;
        btn.style.cssText = `
          height: var(--pill-height);
          min-width: var(--pill-min-width);
          padding: 0 24px;
          border-radius: var(--radius-pill);
          border: 2px solid ${isActive ? COLORS[person] : 'var(--hairline)'};
          background: ${isActive ? COLORS[person] : 'transparent'};
          color: ${isActive ? '#fff' : 'var(--muted)'};
          font-family: var(--font-sans);
          font-size: 16px;
          font-weight: 700;
          cursor: pointer;
          transition: all 0.15s;
          -webkit-tap-highlight-color: transparent;
        `;
        btn.addEventListener('click', () => {
          if (active === person) return;
          active = person;
          render();
          onChange(person);
        });
        el.appendChild(btn);
      });
    }

    render();
    return { el, getActive: () => active };
  }

  return { create };
})();
