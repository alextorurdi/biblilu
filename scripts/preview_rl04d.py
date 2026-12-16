"""Verificar el prototipo de lectura o servirlo en la máquina local. Sin escribir en docs."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import json
from threading import Thread

from audit_rl04c import DOCS, RL, check, keyed, simulate
from preview_rl04c import Local, overlay


def replacements(catalog, report):
    data = overlay(catalog,report)
    code = (DOCS/'assets/mapas/visor.js').read_text(encoding="utf-8")
    hook = "let drag,moved=false;"
    check(code.count(hook)==1,"Cambió la estructura del visor")
    reading = (RL/'cartografia/rl04d/lectura.js').read_text(encoding='utf-8')
    insert = reading+"({host,m,svg,label,original,apply: v => {view=v;setView()},status});\n"
    data["/assets/mapas/visor.js"]=("application/javascript",code.replace(hook,insert+hook).encode())
    return data


# Las pruebas eligen cada opción por su valor, como en la interfaz.
TEST = r"""async m => {
  const select = document.querySelector('#rl04-nombre');
  const out = document.querySelector('#rl04-lectura output');
  const canvas = document.querySelector('#map-canvas');
  const center = document.querySelector('#rl04-lectura button');
  const svg = () => canvas.shadowRoot.querySelector('svg');
  const view = () => svg().getAttribute('viewBox');
  const initial=view();
  const options = [...select.options].filter(o=>o.value).map(o=>[o.value,o.text]);
  const raster = m.kind==='raster';
  const count = m.labels.length+(m.contextos||[]).length-Number(m.id==='promesas');
  if (options.length!==count) throw Error('opciones '+m.id);
  const result={svg:0,ilustrados:0,contextos:0,rotulos:0,min:Infinity,pequenos:0};
  async function choose(value) {
    const old=svg();
    select.value=value;
    select.dispatchEvent(new Event('change'));
    const end=performance.now()+4000;
    while(old===svg()){
      if(performance.now()>end)throw Error('espera '+m.id+' '+value);
      await new Promise(resolve=>setTimeout(resolve,10));
    }
  }
  for(const [value,name] of options){
    await choose(value);
    const text=out.textContent;
    const bounds=out.getBoundingClientRect();
    if (out.hidden || !bounds.width || !bounds.height || parseFloat(getComputedStyle(out).fontSize)<16 ||
        bounds.left<-.5 || bounds.right>innerWidth+.5 || document.documentElement.scrollWidth>innerWidth)
      throw Error('lectura exterior '+m.id+' '+name);
    if(value.includes('/')){
      if(!center.hidden || !text.startsWith('Encina de More') || view()!==initial)throw Error('contexto');
      result.contextos++;
      continue;
    }
    const label=m.labels.find(l=>String(l.index)===value);
    if(text!==name || select.value!==value || !label)throw Error('nombre '+m.id+' '+value);
    const links=[...document.querySelectorAll('#map-caption a')].map(a=>a.pathname);
    if(!label.entries.every(e=>links.includes('/apendices/'+e+'/index.html')))throw Error('enlace '+name);
    if(raster){
      if(!center.hidden || view()!==initial || svg().querySelector('rect')) throw Error('posición falsa '+m.id);
      result.ilustrados++;
      continue;
    }
    if(center.hidden) throw Error('control '+name);
    const focused=view();
    document.getElementById('map-reset').click();
    if(view()!==initial)throw Error('reinicio '+m.id);
    center.click();
    if(view()!==focused)throw Error('centrado '+m.id+' '+value+' ['+focused+'] ['+view()+']');
    const b=svg().getBoundingClientRect();
    const indexes=m.id==='promesas' && value==='9' ? [9,10] : [Number(value)];
    for(const n of indexes) {
      const el=svg().querySelectorAll('text')[n];
      const r=el.getBoundingClientRect();
      if(r.left<b.left-1 || r.right>b.right+1 || r.top<b.top-1 || r.bottom>b.bottom+1)
        throw Error('recorte '+m.id+' '+name);
      const mat=el.getScreenCTM();
      const font=parseFloat(getComputedStyle(el).fontSize)*Math.hypot(mat.c,mat.d);
      result.min=Math.min(result.min,font);
      if(font<12)result.pequenos++;
      result.rotulos++;
    }
    result.svg++;
  }
  await choose('');
  if(view()!==initial || !out.hidden) throw Error('volver '+m.id);
  return result;
}"""


def test(base,catalog):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320,390,1440):
            page = browser.new_page(viewport={"width":width,"height":920})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.set_default_timeout(10000)
            totals = dict(svg=0,ilustrados=0,contextos=0,rotulos=0,pequenos=0)
            minima = []
            for mid,m in keyed(catalog).items():
                page.goto(base+'?map='+mid+'#mapa='+mid,wait_until='domcontentloaded')
                page.locator('#rl04-nombre').wait_for()
                v = page.evaluate(TEST,m)
                check(not errors,mid,width,errors)
                for k in totals:
                    totals[k] += v[k]
                if v['rotulos']:
                    minima.append(v['min'])
            check(totals['svg']==142 and totals['rotulos']==143 and totals['ilustrados']==31
                  and totals['contextos']==1,width,totals)
            print('RL04D_PRUEBA '+json.dumps(dict(ancho=width,chromium=browser.version,
                  minimo_svg=round(min(minima),2),**totals)),flush=True)
            page.close()
        browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test',action='store_true')
    args=parser.parse_args()
    catalog,report = simulate()
    handler = partial(Local,directory=str(DOCS),replacements=replacements(catalog,report))
    with ThreadingHTTPServer(('127.0.0.1',0),handler) as server:
        base=f'http://127.0.0.1:{server.server_port}/apendices/mapas/index.html'
        if args.test:
            Thread(target=server.serve_forever,daemon=True).start()
            try:
                test(base,catalog)
            finally:
                server.shutdown()
        else:
            print(base+'#mapa=cam',flush=True)
            server.serve_forever()


if __name__=="__main__":
    main()
