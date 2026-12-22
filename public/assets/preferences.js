// Run before styles load. Theme preferences are optional.
(() => {
  try {
    if (localStorage.getItem('mh-theme') === 'dark') {
      document.documentElement.dataset.theme = 'dark';
      document.querySelector('meta[name="theme-color"]').content = '#101d18';
    }
  } catch { /* Storage may be disabled. */ }
})();
