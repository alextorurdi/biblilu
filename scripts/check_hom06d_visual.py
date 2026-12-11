#!/usr/bin/env python3
"""HOM-06d.3: responsive browser checks and representative screenshots."""
import json, functools, threading
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
D=R/'docs'; OUT=R/'build/hom06d/visual'; OUT.mkdir(parents=True,exist_ok=True)
m=json.loads((R/'editorial/hom-menciones/hom06c-candidato.json').read_text())
changed={p.removeprefix('docs/') for p in m['modificados']+m['nuevos'] if p.endswith('.html')}
regression={'index.html','genesis/index.html','genesis/1/index.html','apendices/index.html','apendices/tribus/index.html','apendices/objetos/index.html','apendices/animales/index.html','apendices/instrumentos/index.html','apendices/instrumentos/kinnor/index.html','apendices/atlas-pueblos/index.html','articulos/index.html','sobre/index.html'}
capture={'genesis/20/index.html','genesis/37/index.html','genesis/41-46/index.html','apendices/materiales/ladano/index.html','apendices/materiales/index.html','apendices/tribus/heteo/index.html','apendices/objetos/puerta/index.html','apendices/animales/nefilim/index.html','bibliografia/index.html'}
LABELS=['Los libros','Apéndices','Bibliografía','Artículos']
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(D)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
report={'changed_pages':len(changed),'regression_pages':len(regression-changed),'checks':[],'issues':[],'screenshots':[]}
def check(ok,path,width,kind,detail=None):
    if not ok:report['issues'].append({'page':path,'width':width,'issue':kind,'detail':detail})
def snap(page,width,name,full=False):
    p=OUT/f'{width}-{name}.png'
    page.screenshot(path=str(p),full_page=full,animations='disabled')
    report['screenshots'].append(p.name)
def bounds(d):
    return d.evaluate('(d)=>{const r=d.getBoundingClientRect();return d.scrollWidth<=d.clientWidth+2&&r.left>=-1&&r.right<=innerWidth+1&&r.top>=-1&&r.bottom<=innerHeight+1}')
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width,height in [(320,700),(390,844),(1440,900)]:
            page=browser.new_page(viewport={'width':width,'height':height})
            page.set_default_timeout(12000)
            # Keep the audit deterministic; external sites are not part of this test.
            page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            for path in sorted(changed|regression):
                errors.clear()
                response=page.goto(base+path,wait_until='domcontentloaded')
                check(response and response.ok,path,width,'http',response.status if response else None)
                nav=page.locator('nav[aria-label="Principal"] a')
                check(nav.all_text_contents()==LABELS,path,width,'navigation_labels',nav.all_text_contents())
                for a in nav.all():
                    b=a.bounding_box()
                    check(a.is_visible() and b and b['x']>=-1 and b['x']+b['width']<=width+1,path,width,'navigation_bounds',b)
                scroll=page.evaluate('document.documentElement.scrollWidth')
                check(scroll<=width+2,path,width,'page_overflow',scroll)
                if path in capture:
                    snap(page,width,path.removesuffix('/index.html').replace('/','-'),full=path=='apendices/materiales/ladano/index.html')
                if path=='apendices/materiales/ladano/index.html':
                    sizes=[]
                    for img in page.locator('figure[data-hom] img').all():
                        img.scroll_into_view_if_needed()
                        img.evaluate('(i)=>i.decode()')
                        sizes.append(img.evaluate('(i)=>[i.naturalWidth,i.naturalHeight]'))
                        b=img.bounding_box()
                        check(img.is_visible() and b and b['x']>=-1 and b['x']+b['width']<=width+1,path,width,'image_bounds',b)
                    check(sizes==[[600,495],[1200,800]],path,width,'ladano_images',sizes)
                    check(page.locator('figure[data-hom] figcaption').count()==2,path,width,'captions')
                if path in ('genesis/37/index.html','genesis/41-46/index.html'):
                    num=217 if '/37/' in path else 238
                    page.locator(f'a[data-note="{num}"]').first.click()
                    nd=page.locator('#note-dialog');nd.wait_for(state='visible')
                    check(bounds(nd),path,width,'note_dialog_bounds')
                    snap(page,width,f'note-{num}')
                    nd.locator('a[data-entry="materiales/ladano"]').click()
                    d=page.locator('#entry-dialog');d.wait_for(state='visible')
                    check(bounds(d),path,width,'entry_dialog_bounds')
                    check(d.evaluate('(d)=>document.activeElement===d.querySelector(".close")'),path,width,'entry_focus')
                    snap(page,width,f'ladano-modal-{num}')
                    d.locator('.close').click();nd.locator('.close').click()
                check(not errors,path,width,'javascript',list(errors))
                report['checks'].append({'page':path,'width':width,'scroll_width':scroll})
            page.close()
        browser.close()
finally:
    server.shutdown()
    (OUT/'visual.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'changed_pages':report['changed_pages'],'regression_pages':report['regression_pages'],'page_viewports':len(report['checks']),'screenshots':len(report['screenshots']),'issues':report['issues']},ensure_ascii=False,indent=2))
if report['issues']:raise RuntimeError('Visual issues require investigation')
