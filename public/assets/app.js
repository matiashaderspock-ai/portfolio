(() => {
  const root = document.documentElement;
  const home = root.lang === 'es' ? '/es/' : '/';
  const saved = key => {
    try { return localStorage.getItem(key); } catch { return null; }
  };
  function remember(key, value) {
    try { localStorage.setItem(key, value); } catch { /* Optional preference. */ }
  }

  // Only the bare home URL follows a saved preference. Explicit routes keep
  // their language, even when opened from someone else's bookmark.
  if (location.pathname === '/' && saved('mh-language') === 'es' &&
      !document.referrer.startsWith(location.origin + '/')) {
    location.replace('/es/' + location.search + location.hash);
    return;
  }
  const language = document.querySelector('.language-switch');
  if (location.pathname === home) remember('mh-language', root.lang);
  language.addEventListener('click', () => remember('mh-language', language.hreflang));

  function syncFragment() {
    const hash = location.hash;
    language.hash = hash && document.getElementById(hash.slice(1)) ? hash : '';
    if (location.pathname !== home) return;
    // Preserve links to the earlier single-page project browser.
    const target = document.getElementById(hash.slice(1));
    if (target?.matches('.bookmarks a')) location.replace(target.href);
    for (const a of document.querySelectorAll('.mast nav a')) {
      const active = a.hash ? a.hash === hash || (a.hash === '#experience' && hash === '#about')
                            : a.pathname === home && !['#experience', '#about', '#contact'].includes(hash);
      if (active) a.setAttribute('aria-current', 'location');
      else a.removeAttribute('aria-current');
    }
  }
  syncFragment();
  window.addEventListener('hashchange', syncFragment);

  const theme = document.querySelector('.theme-toggle');
  function label() {
    const dark = root.dataset.theme === 'dark';
    theme.setAttribute('aria-label', dark ? theme.dataset.lightLabel : theme.dataset.darkLabel);
    document.querySelector('meta[name="theme-color"]').content = dark ? '#101d18' : '#ffffff';
  }
  theme.hidden = false;
  label();
  theme.addEventListener('click', () => {
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    remember('mh-theme', root.dataset.theme);
    label();
  });
  const print = document.querySelector('.print-button');
  if (print) {
    print.hidden = false;
    print.addEventListener('click', () => window.print());
  }
})();
