(() => {
  // URL state survives Back, refresh and language changes without storage.
  const params = new URLSearchParams(location.search);
  const groups = ['all', 'ops', 'apps', 'markets'];
  let topic = groups.find(g => g === params.get('topic')) || 'all';
  let list = params.get('view') === 'list';
  const grid = document.querySelector('.collection');
  const cards = [...document.querySelectorAll('.card')];
  const controls = document.querySelector('.toolbar');

  function render(update) {
    const state = new URLSearchParams();
    if (topic !== 'all') state.set('topic', topic);
    if (list) state.set('view', 'list');
    for (const link of document.querySelectorAll('.language-switch, .card a, .crumb a, .back a.all-projects')) {
      link.search = state.toString();
    }
    if (!grid) return;
    if (update) {
      const url = new URL(location.href);
      for (const key of ['topic', 'view']) {
        if (state.has(key)) url.searchParams.set(key, state.get(key));
        else url.searchParams.delete(key);
      }
      history.replaceState(null, '', url);
    }
    let count = 0;
    grid.classList.toggle('list', list);
    for (const card of cards) {
      card.hidden = topic !== 'all' && card.dataset.group !== topic;
      if (!card.hidden) count++;
    }
    for (const button of controls.querySelectorAll('button')) {
      const {filter, mode} = button.dataset;
      button.setAttribute('aria-pressed', filter ? filter === topic : (mode === 'list') === list);
    }
    document.getElementById('status').textContent = count + (document.documentElement.lang === 'es' ? ' proyectos' : ' projects');
  }
  render(false);
  if (grid) {
    controls.hidden = false;
    controls.addEventListener('click', event => {
      const button = event.target.closest('button');
      if (!button) return;
      if (button.dataset.filter) topic = button.dataset.filter;
      if (button.dataset.mode) list = button.dataset.mode === 'list';
      render(true);
    });
    grid.addEventListener('keydown', event => {
      if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      const links = [...grid.querySelectorAll('.card:not([hidden]) a')];
      const index = links.indexOf(event.target);
      const next = {Home: 0, End: links.length - 1, ArrowRight: index + 1, ArrowLeft: index - 1}[event.key];
      if (index >= 0 && links[next]) {
        event.preventDefault();
        links[next].focus();
      }
    });
  }

  // A horizontal swipe on the illustration follows the adjacent case.
  // Plain links remain available for keyboard and single-tap navigation.
  const art = document.querySelector('.splash .art');
  if (art) {
    let start;
    art.addEventListener('pointerdown', e => {
      if (!e.isPrimary || e.button !== 0) return;
      start = e;
      art.setPointerCapture(e.pointerId);
    });
    art.addEventListener('lostpointercapture', () => { start = null; });
    art.addEventListener('pointerup', e => {
      if (start?.pointerId !== e.pointerId) return;
      const dx = e.clientX - start.clientX;
      const dy = e.clientY - start.clientY;
      start = null;
      if (Math.abs(dx) > Math.max(48, 1.5 * Math.abs(dy))) {
        document.querySelector(dx < 0 ? '.case a[rel=next]' : '.case a[rel=prev]').click();
      }
    });
  }

  const dialog = document.querySelector('.project-film');
  if (!dialog?.showModal) return;
  const video = dialog.querySelector('video');
  const button = document.querySelector('.movie-btn');
  button.hidden = false;
  button.addEventListener('click', () => {
    video.src = button.dataset.video;
    dialog.showModal();
    video.play().catch(() => {});
  });
  dialog.querySelector('button').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const b = dialog.getBoundingClientRect();
    if (event.clientX < b.left || event.clientX > b.right || event.clientY < b.top || event.clientY > b.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => {
    video.pause();
    video.removeAttribute('src');
    video.load();
    button.focus({preventScroll: true});
  });
})();
