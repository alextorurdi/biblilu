"""Simulación de RL-04c por HTTP local sin editar docs.

python scripts/preview_rl04c.py --test   # requiere Playwright y Chromium
python scripts/preview_rl04c.py          # consultar hasta Ctrl+C
"""
import argparse
from collections import defaultdict
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from threading import Thread
from urllib.parse import parse_qs, urlsplit

from audit_rl04c import DOCS, EVIDENCE, check, encode, keyed, simulate


def overlay(catalog, report):
    index = keyed(catalog)
    changes = [dict(r, titulo=index[r['mapa']]['title']) for r in report['retornos']
               if r['accion']!='conservar']
    script = (EVIDENCE/'navegacion.js').read_text(encoding='utf-8')
    data = json.dumps(changes, ensure_ascii=False)
    check(script.count('/*CAMBIOS_RL04C*/[]')==1, "plantilla")
    script = script.replace('/*CAMBIOS_RL04C*/[]', data)
    app = (DOCS/'assets/app.js').read_text(encoding='utf-8')
    # El modal anterior sólo consulta labels. El contexto tiene un parámetro propio.
    old = "m.labels.some(l=>l.entries.includes(link.dataset.entry))"
    old_param = "m.id+'&lugar='+encodeURIComponent(link.dataset.entry)"
    check(app.count(old)==app.count(old_param)==1, "revisar versión de modales")
    context = "(m.contextos||[]).some(c=>c.id===link.dataset.entry)"
    app = app.replace(old, old+"||"+context).replace(old_param,
          "m.id+("+context+"?'&contexto=':'&lugar=')+encodeURIComponent(link.dataset.entry)")
    return {"/assets/app.js":("application/javascript", (script+'\n'+app).encode()),
            "/assets/mapas/catalogo.json":("application/json",encode(catalog))}


class Local(SimpleHTTPRequestHandler):
    def __init__(self,*args,replacements,**kwargs):
        self.replacements = replacements
        super().__init__(*args,**kwargs)

    def log_message(self,*args):
        pass

    def do_GET(self):
        path = urlsplit(self.path).path
        if path not in self.replacements:
            return super().do_GET()
        mime,body = self.replacements[path]
        self.send_response(200)
        self.send_header('Content-Type', mime+'; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def test(root,catalog,report):
    from playwright.sync_api import sync_playwright
    byplace = defaultdict(set)
    for r in report['retornos']:
        if r['accion']!='retirar':
            byplace[r['ficha']].add(r['mapa'])
    ids = keyed(catalog)
    maps = root+'apendices/mapas/index.html'
    routes, passes, negatives, modals = 0, 0, 0, 0
    widths = (320,390,1440)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in widths:
            page = browser.new_page(viewport={"width":width,"height":920}, service_workers='block')
            page.set_default_timeout(8000)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            for i, expected in sorted(byplace.items()):
                url = root+'apendices/'+i+'/index.html'
                response = page.goto(url, wait_until='domcontentloaded')
                check(response.ok, i)
                anchors = page.locator('main a[href*="#mapa="]').evaluate_all('(links)=>links.map(a=>a.href)')
                actual = [parse_qs(urlsplit(h).fragment)['mapa'][0] for h in anchors]
                check(set(actual)==expected and len(actual)==len(expected),width,i,actual,expected)
                if i=='lugares/egipto':
                    check(page.locator("main > .rl04-extra a").count()==2 and
                          page.locator('article a[href*="#mapa=p6-"]').count()==0, 'Egipto')
                for target in anchors:
                    fragment = parse_qs(urlsplit(target).fragment)
                    mid = fragment['mapa'][0]
                    check(target.startswith(maps+'#') and
                          fragment.get('lugar',fragment.get('contexto'))==[i],target)
                    passes += 1
                    # Navegar por el enlace leído y comprobar la vuelta que emite el visor.
                    page.goto(target,wait_until='domcontentloaded')
                    selector = '#map-caption a[href$="/'+i+'/index.html"]'
                    page.locator(selector).first.wait_for(state='attached')
                    scene = root+'genesis/'+ids[mid]['scene']+'/index.html'
                    check(page.locator('#map-caption a').first.evaluate('a=>a.href') == scene and
                          page.locator('#map-viewer select').input_value()==mid,mid,i)
                    status = page.locator('#map-status').inner_text()
                    if ids[mid].get("kind")=='raster':
                        check('Mapa ilustrado' in status and
                              page.locator('#map-canvas svg image').count()==1, mid, status)
                    elif 'contexto' in fragment:
                        check('sin punto propio' in status,mid,status)
                    else:
                        label = next(l['label'] for l in ids[mid]['labels'] if i in l['entries'])
                        check(status.startswith('Rótulo resaltado: '+label+'.'),mid,status,label)
                    check(page.locator(selector).first.evaluate('a=>a.href') == url,mid,i)
                    with page.expect_navigation(wait_until='domcontentloaded') as nav:
                        page.locator(selector).first.evaluate('a=>a.click()')
                    check(nav.value.ok and page.url==url,width,mid,i)
                    routes += 1
            page.goto(root+'apendices/lugares/save/index.html')
            check(not page.locator('main a[href*="#mapa=guerra-2"]').count(),'Save')
            page.goto(maps+'#mapa=familia&lugar=lugares/tigris')
            page.locator('#map-caption a[href$="/lugares/hidekel/index.html"]').first.wait_for()
            check(page.locator('#map-caption a[href*="/lugares/"]').count()==1,'Tigris')
            page.goto(maps+'#mapa=guerra-2&rotulo=3')
            page.locator('#map-caption a[href$="/lugares/save-quiriataim/index.html"]').first.wait_for()
            check(not page.locator('#map-caption a[href$="/lugares/save/index.html"]').count(),'Save Quiriataim')
            negatives += 3
            page.goto(root+'genesis/12/index.html')
            page.locator('a[data-entry="lugares/encina-de-more"]').first.evaluate('a=>a.click()')
            link = page.locator('#dialog-content a[href*="mapa=viaje-1"]')
            link.first.wait_for(state="attached")
            check(parse_qs(urlsplit(link.first.evaluate('a=>a.href')).fragment).get('contexto') ==
                  ['lugares/encina-de-more'], 'modal de contexto')
            modals += 1
            check(not errors, errors[:4])
            page.close()
            print(json.dumps({"ancho":width, "recorridos_acumulados":routes}),flush=True)
        check(routes == passes == 127*len(widths),"parejas")
        print(json.dumps({"chromium":browser.version,"widths":widths,"round_trips":routes,
                          "alias_and_exclusions":negatives,"context_modals":modals},ensure_ascii=False))
        browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test",action='store_true')
    args = parser.parse_args()
    catalog,report = simulate()
    handler = partial(Local,directory=str(DOCS),replacements=overlay(catalog,report))
    with ThreadingHTTPServer(('127.0.0.1',0),handler) as server:
        root = f'http://127.0.0.1:{server.server_port}/'
        if args.test:
            Thread(target=server.serve_forever,daemon=True).start()
            try:
                test(root,catalog,report)
            finally:
                server.shutdown()
        else:
            print(root+'apendices/mapas/index.html',flush=True)
            server.serve_forever()


if __name__=="__main__":
    main()
