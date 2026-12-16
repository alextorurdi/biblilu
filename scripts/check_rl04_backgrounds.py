"""Verify V3 offline, then exercise the served candidate and failovers in Chromium."""
from argparse import ArgumentParser
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "editorial/rl-lugares/cartografia/rl04b2/consolidado"
PREFIX = "apendices/cartografia-detalle/"
DATA = json.loads((META / "variantes.json").read_text(encoding="utf-8"))["files"]

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

def must(value, label):
    if not value:
        raise AssertionError(label)

def check_assets(base):
    must(len({r['file'] for r in DATA}) == len(DATA) == 14, '14 fondos')
    for r in DATA:
        with urlopen(base + PREFIX + 'v3/' + r['file'], timeout=10) as res:
            data = res.read()
            must(res.status == 200 and len(data) == r['bytes'] and
                 sha256(data).hexdigest() == r['sha256'], r['file'])
            must(res.headers.get_content_type() == "image/"+r["file"].split(".")[-1],res.headers)
    print("14/14 variantes verificadas por HTTP, SHA-256, bytes y MIME")

def run(base):
    from playwright.sync_api import sync_playwright
    regions = {"oriente-proximo":39, "canaan":32, "delta-nilo":4}
    scenarios, checked, covered = 0, 0, set()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for fallback in (False, True):
            ext = '.webp' if fallback else '.avif'
            for width in (320,390,1440):
                for dpr in (1,2,4):
                    errors = []
                    page=browser.new_page(viewport={"width":width,"height":900},device_scale_factor=dpr)
                    page.on('pageerror', lambda e: errors.append(str(e)))
                    if fallback:
                        page.route('**/*.avif', lambda route: route.abort())
                    page.goto(base+PREFIX+'visor-v3-candidato.html')
                    for name, count in regions.items():
                        page.locator('[data-region="'+name+'"]').click()
                        levels=sorted((r for r in DATA if r['region']==name and r['file'].endswith(ext)),
                                      key=lambda r:r['size'][0])
                        for zoom in (1,2,4):
                            if zoom>1:
                                page.locator("#plus").click()
                            info=page.evaluate("""() => {
                              const box=map.getBoundingClientRect(), r=regions[region];
                              const w=Math.min(box.width-2,(box.height-2)*r[2]/r[3]);
                              const ids=[...document.querySelectorAll('.marker[tabindex="0"]')].map(e=>+e.dataset.index)
                                .concat([...document.querySelectorAll('.cluster')].flatMap(e=>e.dataset.clusterKey.split(',').map(Number)));
                              const expected=markers.map((m,i)=>permitted(m)&&inside(m,view)?i:-1).filter(i=>i>=0);
                              return {width:w, zoom:r[2]/view[2], options:$('listing').options.length-1,
                                grouped:ids.sort((a,b)=>a-b).join(',')===expected.join(','),
                                rect:[...['x','y','width','height']].every((k,i)=>+$('base').getAttribute(k)===r[i]),
                                overflow:document.documentElement.scrollWidth>window.innerWidth+1};
                            }""")
                            must(abs(info['zoom']-zoom)<0.001 and info['rect'] and info['grouped'] and
                                 info['options']==count and not info['overflow'], (width,dpr,name,info))
                            demand = info['width'] * dpr * zoom
                            expected=next((r for r in levels if r['size'][0] >= demand-.001),levels[-1])
                            path='v3/'+expected['file']
                            page.wait_for_function("""target=>{const b=document.querySelector('#base');
                              return b.dataset.state==='ready' && b.getAttribute('href')===target}""",arg=path,timeout=5000)
                            covered.add(path)
                            checked+=1
                        scenarios+=1
                    must(not errors,errors)
                    page.close()
        must(len(covered)==14,sorted(covered))
        page=browser.new_page(viewport={"width":320,"height":900})
        page.route('**/*.avif',lambda route:route.abort())
        page.route('**/*-320.webp',lambda route:route.abort())
        page.goto(base+PREFIX+'visor-v3-candidato.html')
        page.wait_for_function("()=>$('base').dataset.state==='ready' && $('base').getAttribute('href')==='v3/oriente-proximo-v3.webp'",timeout=5000)
        page.route('**/*.webp',lambda route:route.abort())
        page.locator('[data-region=canaan]').click()
        page.locator('#base-status').wait_for(state="visible",timeout=5000)
        page.select_option('#listing',index=1)
        must(page.locator('#selection a').count()==1,'Debe quedar la lista sin relieve')
        print(json.dumps(dict(browser=browser.version,scenarios=scenarios,zoom_checks=checked,
                              files_in_browser=len(covered),webp_full_and_list_fallback=True)))
        browser.close()

if __name__=="__main__":
    parser=ArgumentParser()
    parser.add_argument("--http-only",action="store_true")
    args=parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(ROOT/"docs"))) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        try:
            base=f"http://127.0.0.1:{server.server_port}/"
            check_assets(base)
            if not args.http_only:
                run(base)
        finally:
            server.shutdown()
