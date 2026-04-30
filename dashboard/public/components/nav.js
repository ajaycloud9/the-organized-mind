/* ── Nav ─────────────────────────────────────────────────────────────────────
   6-tab navigation bar. Calls switchTab(id) on tap.
   Auto-schedule is handled in index.html; Nav only handles rendering + active state.
── */

var Nav = (() => {
  const el = document.getElementById('nav');
  let _switchTab = null;

  const TABS = [
    { id: 'home',     icon: '✦',  label: 'Home'     },
    { id: 'words',    icon: 'A',  label: 'Words'    },
    { id: 'focus',    icon: '◎',  label: 'Focus'    },
    { id: 'health',   icon: '♡',  label: 'Health'   },
    { id: 'together', icon: '⊕',  label: 'Together' },
    { id: 'signal',   icon: '⚡', label: 'Signal'   },
  ];

  function init(switchTabFn) {
    _switchTab = switchTabFn;
    el.innerHTML = TABS.map(tab => `
      <button class="nav-tab" data-tab="${tab.id}">
        <span class="nav-icon">${tab.icon}</span>
        <span>${tab.label}</span>
      </button>
    `).join('');

    el.addEventListener('click', e => {
      const btn = e.target.closest('.nav-tab');
      if (btn) _switchTab(btn.dataset.tab);
    });

    setActive('home');
  }

  function setActive(tabId) {
    el.querySelectorAll('.nav-tab').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.tab === tabId);
    });
  }

  return { init, setActive };
})();
