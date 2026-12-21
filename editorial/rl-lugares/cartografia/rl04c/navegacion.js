// Prototipo de navegación de RL-04c. Se carga solo en el servidor de ensayo.
// Los HTML, el catálogo público y los recursos servidos por el sitio se conservan.
((changes) => {
  const match = location.pathname.match(/\/apendices\/(lugares\/[^/]+)\/(?:index\.html)?$/);
  const base = document.body.dataset.base || '';
  if (document.querySelector('#map-viewer')) {
    function canonical() {
      const q = new URLSearchParams(location.hash.slice(1));
      if (q.get('mapa') === 'familia' && q.get('lugar') === 'lugares/tigris') {
        q.set('lugar', 'lugares/hidekel');
        history.replaceState(history.state, '', '#' + q.toString());
      }
    }
    canonical();
    addEventListener('hashchange', canonical);
  }
  if (!match) return;
  const id = match[1];
  for (const change of changes) {
    if (change.ficha !== id) continue;
    const find = [...document.querySelectorAll('main a[href*="#mapa="]')].find(a =>
      new URLSearchParams(a.hash.slice(1)).get('mapa') === change.mapa);
    if (change.accion === 'retirar') {
      if (!find) continue;
      const group = find.closest('.map-links');
      find.remove();
      if (group && !group.querySelector('a')) group.remove();
      continue;
    }
    if (find) continue;
    const container = change.modulo_externo ? document.querySelector('main') :
      document.querySelector('main article.entry');
    let nav = container.querySelector(change.modulo_externo ? ':scope > .rl04-extra' : '.map-links');
    if (!nav) {
      nav = document.createElement('nav');
      nav.className = 'map-links rl04-extra';
      const title = document.createElement('strong');
      title.textContent = change.modulo_externo ? 'Otros mapas de Egipto' : 'En los mapas';
      nav.setAttribute('aria-label', title.textContent);
      nav.append(title);
      if (change.modulo_externo) container.querySelector('article.entry').after(nav);
      else container.append(nav);
    }
    const a = document.createElement('a');
    a.href = base + 'apendices/mapas/index.html' + change.ancla;
    a.textContent = change.titulo + ' ↗';
    nav.append(a);
  }
})(/*CAMBIOS_RL04C*/[]);
