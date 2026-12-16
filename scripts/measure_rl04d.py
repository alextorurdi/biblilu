"""Medir el visor narrativo en Chromium, sin edición de mapas ni descarga externa.

Necesita Playwright con Chromium. Lee los originales de docs, no el prototipo.
Emite una fila JSON por mapa para conservar el expediente de esta revisión.
"""
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


DOCS = Path(__file__).resolve().parents[1] / 'docs'
WIDTHS = (320, 390, 1440)
MEASURE = r"""async m => {
  await document.fonts.ready;
  const canvas = document.getElementById('map-canvas');
  const svg = canvas.shadowRoot.querySelector('svg');
  const view = () => svg.viewBox.baseVal;
  const all = [...svg.querySelectorAll('text')];
  const initial = svg.getAttribute('viewBox');
  const w = view().width;
  const size = svg.getBoundingClientRect();
  const scale = el => {
    const t = el.getScreenCTM();
    return Math.hypot(t.c,t.d);
  };
  if (!w || !size.width || !size.height || !scale(svg)) throw Error('sin superficie');
  const decimal = n => +n.toFixed(2);
  const out = {canvas:[decimal(size.width),decimal(size.height)],
    desborde:Math.max(0,document.documentElement.scrollWidth-window.innerWidth)};
  if (m.kind === 'raster') {
    const image = svg.querySelector('image');
    if (!image || view().width !== m.width || view().height !== m.height) throw Error(m.id);
    out.escala_px = decimal(scale(svg));
  } else {
    const boxes = m.labels.map(l=>{
      const t=all[l.index];
      if (!t || t.textContent!==l.label) throw Error(m.id+' '+l.index);
      const rect=t.getBoundingClientRect();
      if (!(rect.width>0 && rect.height>0)) throw Error('caja vacía '+m.id);
      return {k:l.index,rect,font:parseFloat(getComputedStyle(t).fontSize)*scale(t)};
    });
    const collisions=[];
    const outside=[];
    for (let i=0;i<boxes.length;i++){
      const a=boxes[i].rect;
      if(a.left<size.left-.5 || a.top<size.top-.5 || a.right>size.right+.5 || a.bottom>size.bottom+.5)
        outside.push(boxes[i].k);
      for (let j=i+1;j<boxes.length;j++){
        const b=boxes[j].rect;
        const x=Math.min(a.right,b.right)-Math.max(a.left,b.left);
        const y=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
        if (x>0 && y>0) collisions.push([boxes[i].k,boxes[j].k]);
      }
    }
    const fonts=boxes.map(x=>x.font);
    out.px=[decimal(Math.min(...fonts)),decimal(Math.max(...fonts))];
    out.menos_12=fonts.filter(v=>v<12).length;
    out.solapes=collisions;
    out.fuera=outside;
    out.rotulos=fonts.length;
  }
  for(let n=0;n<8;n++) document.getElementById('map-in').click();
  out.zoom=decimal(w/view().width);
  if(m.kind!=='raster')out.min_ampliado=decimal(Math.min(...m.labels.map(l=>
    parseFloat(getComputedStyle(all[l.index]).fontSize)*scale(all[l.index]))));
  else out.escala_ampliada=decimal(scale(svg));
  const x=view().x;
  canvas.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));
  if(view().x===x)throw Error('teclado '+m.id);
  document.getElementById('map-reset').click();
  if (initial.split(/[\s,]+/).map(Number).join() !==
       svg.getAttribute('viewBox').split(/[\s,]+/).map(Number).join()) throw Error('reinicio '+m.id);
  return out;
}"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def check(ok, *context):
    if not ok:
        raise ValueError(context)


def measure(url):
    catalog = json.loads((DOCS/'assets/mapas/catalogo.json').read_text(encoding="utf-8"))
    results = {m["id"]:{} for m in catalog}
    check(len(catalog)==len(results)==26, "catálogo")
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in WIDTHS:
            page = browser.new_page(viewport={"width":width,"height":920},device_scale_factor=1)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.set_default_timeout(12000)
            for m in catalog:
                mid = m["id"]
                # Un documento nuevo impide confundir dos mapas de la misma escena.
                page.goto(url+'?vista='+mid+'#mapa='+mid,wait_until="domcontentloaded")
                page.wait_for_function("""mid => {
                    const el=document.querySelector('#map-canvas');
                    return document.querySelector('#map-select')?.value===mid &&
                      el.shadowRoot?.querySelector('svg') && document.querySelector('#map-caption a')!==null;
                }""",arg=mid)
                value = page.evaluate(MEASURE,m)
                check(value['zoom']==8 and not errors,mid,width,errors)
                results[mid][str(width)] = value
            check(sum(rows[str(width)].get('rotulos',0) for rows in results.values())==143,width)
            page.close()
        for mid,values in results.items():
            print("RL04D_JSON "+json.dumps({"id":mid,"mediciones":values},separators=(',',':')))
        print(json.dumps({"chromium":browser.version,"mapas":len(results),
                          "anchos":WIDTHS,"zoom_teclado_reinicio":len(WIDTHS)*len(results)}))
        browser.close()


if __name__=="__main__":
    with ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(DOCS))) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        try:
            measure(f"http://127.0.0.1:{server.server_port}/apendices/mapas/index.html")
        finally:
            server.shutdown()
