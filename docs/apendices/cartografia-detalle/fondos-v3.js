/* Solo cambia el ráster. La extensión y los anclajes pertenecen al SVG. */
(() => {
  'use strict';
  const levels = {
    'oriente-proximo': [320, 800, 1600],
    canaan: [336, 672],
    'delta-nilo': [348, 696]
  };
  const failed = new Set();
  const status = document.getElementById('base-status');
  let active;
  function paint() {
    const matrix = map.getScreenCTM();
    if (!matrix || !matrix.a) return;
    const [x, y, width, height] = regions[region];
    // El CTM incluye el zoom, la escala del viewBox y las bandas laterales.
    const demand = width * Math.hypot(matrix.a, matrix.b) * (window.devicePixelRatio || 1);
    const sizes = levels[region];
    const max = sizes[sizes.length - 1];
    const chosen = sizes.find(w => w >= demand - 0.001) || max;
    const key = region + '/' + chosen;
    if (active === key) return;
    active = key;
    const stem = 'v3/' + region + '-v3';
    const name = stem + (chosen === max ? '' : '-' + chosen);
    const candidates = [...new Set([name + '.avif', name + '.webp', stem + '.webp'])];
    status.hidden = true;
    function install() {
      if (key !== active) return;
      const next = candidates.find(url => !failed.has(url));
      const prev = $('base');
      if (!next) {
        prev.removeAttribute('href');
        prev.dataset.state = 'error';
        status.hidden = false;
        return;
      }
      const node = document.createElementNS(ns, 'image');
      for (const [k,v] of Object.entries({id:'base', x, y, width, height, preserveAspectRatio:'none'})) {
        node.setAttribute(k, v);
      }
      node.dataset.state = 'loading';
      node.addEventListener('load', () => {
        if (node.isConnected) node.dataset.state = 'ready';
      }, {once:true});
      node.addEventListener('error', () => {
        if (!node.isConnected || key !== active) return;
        failed.add(next);
        install();
      }, {once:true});
      prev.replaceWith(node);
      node.setAttribute('href', next);
    }
    install();
  }
  const groupLayout = layout;
  layout = function () { groupLayout(); paint(); };
  if ('ResizeObserver' in window) new ResizeObserver(() => layout()).observe(map);
  function watchDensity() {
    const mq = window.matchMedia('(resolution: ' + window.devicePixelRatio + 'dppx)');
    if (mq.addEventListener) mq.addEventListener('change', () => { watchDensity(); paint(); }, {once:true});
  }
  watchDensity();
  paint();
})();
