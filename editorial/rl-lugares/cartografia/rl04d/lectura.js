// Prototipo de RL-04d para el visor narrativo. Se instala al terminar de abrir cada mapa.
(({ host, m, svg, label, original, apply, status }) => {
  const box = document.getElementById('map-canvas');
  let nav = host.querySelector('#rl04-lectura');
  if (!nav) {
    const sheet = document.createElement('style');
    sheet.textContent = [
      '#rl04-lectura{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:.45rem;align-items:center;margin:.6rem 0;min-width:0}',
      '#rl04-lectura label,#rl04-lectura output{grid-column:1/-1;text-align:start}',
      '#rl04-lectura label{font-size:.875rem;font-weight:650}',
      '#rl04-lectura select,#rl04-lectura button{min-height:44px;font-size:16px;box-sizing:border-box;font-family:inherit}',
      '#rl04-lectura select{width:100%;min-width:0;border:1px solid currentColor;border-radius:.45rem;background:transparent;color:inherit;padding:.45rem}',
      '#rl04-lectura option{color:CanvasText;background:Canvas}',
      '#rl04-lectura button{border:0;border-radius:.45rem;padding:.5rem .75rem;background:#28564d;color:white;cursor:pointer}',
      '#rl04-lectura :focus-visible{outline:2px solid currentColor;outline-offset:3px}',
      '#rl04-lectura output{font-size:17px;font-weight:650;line-height:1.35;overflow-wrap:anywhere}',
      '#rl04-lectura [hidden]{display:none}',
      '#rl04-lectura:has(button[hidden]) select{grid-column:1/-1}'
    ].join('\n');
    nav = document.createElement('div');
    nav.id = 'rl04-lectura';
    nav.innerHTML = '<label for="rl04-nombre">Leer un rótulo</label><select id="rl04-nombre"></select>' +
      '<button type="button" aria-controls="map-canvas">Centrar</button>' +
      '<output for="rl04-nombre" aria-live="polite"></output>';
    box.before(sheet, nav);
  }
  const names = nav.querySelector('select');
  const center = nav.querySelector('button');
  const output = nav.querySelector('output');
  const raster = m.kind === 'raster';
  // Dos líneas de un único nombre en Promesas. Se conservan ambos enlaces históricos.
  const combined = index => m.id === 'promesas' && (index === 9 || index === 10);
  const title = l => combined(l.index) ? 'Brazo oriental del Nilo' :
    l.label.replace('MarMediterráneo','Mar Mediterráneo');
  const hash = new URLSearchParams(location.hash.slice(1));
  const context = (m.contextos || []).find(c => c.id === hash.get('contexto'));
  const opts = [new Option('Ver el mapa completo', '')];
  for (const l of m.labels) {
    if (combined(l.index) && l.index === 10) continue;
    opts.push(new Option(title(l), String(l.index)));
  }
  for (const c of m.contextos || []) opts.push(new Option(c.label+' (contexto)', c.id));
  names.replaceChildren(...opts);
  names.value = label ? String(combined(label.index) ? 9 : label.index) : (context?.id || '');
  output.textContent = label ? title(label) : (context ? context.label+' · Contexto' : '');
  output.hidden = !output.textContent;
  center.hidden = raster || !label;
  names.onchange = () => {
    const q = new URLSearchParams({mapa:m.id});
    if (names.value) q.set(names.value.includes('/') ? 'contexto' : 'rotulo',names.value);
    location.hash = q.toString();
  };
  if (!label || raster) {
    center.onclick = null;
    return;
  }
  if (combined(label.index)) status.textContent='Brazo oriental del Nilo · Referencia de orientación.';
  function focusLabel() {
    const texts = svg.querySelectorAll('text');
    const chosen = combined(label.index) ? [texts[9],texts[10]] : [texts[label.index]];
    // La altura del texto explicativo puede variar al seleccionar un nombre.
    // Usar la matriz local del SVG para independizar la vista del desplazamiento de la página.
    const inverse = svg.getCTM().inverse();
    const corners = chosen.flatMap(t => {
      const b = t.getBBox();
      const transform = inverse.multiply(t.getCTM());
      return [b.x,b.x+b.width].flatMap(x => [b.y,b.y+b.height].map(y =>
        new DOMPoint(x,y).matrixTransform(transform)));
    });
    const xs = corners.map(p=>p.x), ys = corners.map(p=>p.y);
    const left=Math.min(...xs), right=Math.max(...xs), top=Math.min(...ys), bottom=Math.max(...ys);
    const [ox,oy,w,h] = original;
    const rect = svg.getBoundingClientRect();
    const scale = Math.min(rect.width/w,rect.height/h);
    if (!scale || !Number.isFinite(scale)) return;
    const font = Math.min(...chosen.map(t=>{
      const mat=inverse.multiply(t.getCTM());
      return parseFloat(getComputedStyle(t).fontSize)*Math.hypot(mat.c,mat.d);
    }));
    // Reservar márgenes y respetar los límites del mapa y el zoom nativo del visor.
    const magnification = Math.max(1,Math.min(8,17/(font*scale),
      .88*w/Math.max(1,right-left),.88*h/Math.max(1,bottom-top)));
    const nw=w/magnification, nh=h/magnification;
    const clamp = (v,lo,hi) => Math.min(hi,Math.max(lo,v));
    const next = [clamp((left+right-nw)/2,ox,ox+w-nw),clamp((top+bottom-nh)/2,oy,oy+h-nh),nw,nh];
    apply(next.map(value => +value.toFixed(6)));
  }
  center.onclick = focusLabel;
  focusLabel();
})
