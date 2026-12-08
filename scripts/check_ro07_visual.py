#!/usr/bin/env python3
"""RO-07: real Chromium checks and full-page image loading and screenshot evidence at three viewport widths."""
import functools,threading,json,re
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];D=R/'docs';OUT=R/'build/ro07-control'
m=json.loads((R/'editorial/ro-objetos/ro06-modelo-integrado.json').read_text())['model']
data=json.loads((D/'assets/entries.json').read_text())
real=json.loads((R/'build/ro06-control/static.json').read_text())['disparadores_reales']
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(D)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
def trigger(page,id,path=None):
    if path is None:
        path=next((str(p.relative_to(D)) for p in (D/'genesis').glob('*/index.html') if f'data-entry="{id}"' in p.read_text()),'genesis/1/index.html')
    page.goto(base+path,wait_until='domcontentloaded')
    loc=page.locator(f'a[data-entry="{id}"]:visible').first
    if loc.count():return loc,True
    page.evaluate("""id=>{const a=document.createElement('a');a.id='ro06-fixture';a.href=(document.body.dataset.base||'')+'apendices/'+id+'/index.html';a.dataset.entry=id;a.textContent='RO06 fixture';document.querySelector('main').prepend(a)}""",id)
    return page.locator('#ro06-fixture'),False
def bounds(d,w,id):
    assert d.evaluate('(d)=>d.scrollWidth<=d.clientWidth+2'),(w,id,'overflow')
    assert d.evaluate('(d)=>{let r=d.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1&&r.top>=-1&&r.bottom<=innerHeight+1}'),(w,id,'bounds')
report={}
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    for w,h in [(320,700),(390,844),(1280,900)]:
        page=browser.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        dlg=page.locator('#entry-dialog');nreal=0;fixtures=[];images=0
        for id,x in m.items():
            t,isreal=trigger(page,id,real.get(id));nreal+=isreal
            if not isreal:fixtures.append(id)
            t.click();dlg.wait_for(state='visible')
            title=dlg.locator('#dialog-title')
            assert title.evaluate('(n)=>n.firstChild.textContent')==x['name'],id
            sub=title.locator('.object-title-secondary')
            assert sub.inner_text()==x['transliteration'] and sub.evaluate('(n)=>getComputedStyle(n).display')=='block',id
            assert dlg.locator('.eyebrow').inner_text().lower()=='objetos y símbolos',id
            assert dlg.locator('.dialog-text').all_inner_texts()==x['paragraphs'],id
            assert dlg.locator('a.button').count()==1
            assert dlg.locator('a.button').get_attribute('href').endswith('apendices/'+id+'/index.html'),id
            assert dlg.locator('img,figure,.map-links,.genealogy-person-links').count()==0,id
            assert not re.search(r'###|\*\*|\[[^\]]+\]\(',dlg.locator('#dialog-content').inner_text()),id
            bounds(dlg,w,id)
            assert page.evaluate("document.activeElement===document.querySelector('#entry-dialog .close')"),id
            page.screenshot(path=str(OUT/f'{w}-{id.split("/")[1]}.png'))
            dlg.locator('.close').click();dlg.wait_for(state='hidden')
            assert t.evaluate('(a)=>document.activeElement===a'),(w,id,'focus button')
            t.click();dlg.wait_for(state='visible');page.keyboard.press('Escape');dlg.wait_for(state='hidden')
            assert t.evaluate('(a)=>document.activeElement===a'),(w,id,'focus escape')
            t.click();dlg.wait_for(state='visible');dlg.locator('a.button').click()
            page.wait_for_url('**/apendices/'+id+'/index.html')
            assert page.locator('h1 .object-title-secondary').inner_text()==x['transliteration'],id
            assert page.locator('nav[aria-label="Principal"] a').count()==4,id
            for img in page.locator('article figure img').all():
                img.scroll_into_view_if_needed()
                img.evaluate("(i)=>{i.loading='eager'}")
                img.evaluate("(i)=>i.decode()")
                assert img.evaluate("(i)=>i.complete&&i.naturalWidth>0"),(w,id,'image load')
                images+=1

        assert images==38,(w,images)
        regression=[]
        for id in ['materiales/piedra','tribus/israelitas','onomastico/noe','lugares/babel','animales/olivo']:
            t,isreal=trigger(page,id);t.click();dlg.wait_for(state='visible')
            y=data[id];tribe=y.get('tribe_modal');mat=y.get('material_modal')
            assert dlg.locator('.object-title-secondary').count()==0,id
            assert dlg.locator('.dialog-text').all_inner_texts()==(mat['paragraphs'] if mat else [y['body']]),id
            if mat:
                assert dlg.locator('.material-title-secondary').inner_text()==mat['transliteration'],id
            elif tribe:
                assert dlg.locator('#dialog-title').evaluate('(n)=>n.firstChild.textContent')==tribe['name'],id
                assert dlg.locator('.map-links a').get_attribute('href').endswith('#pueblo='+tribe['canonical'].replace('/','%2F')),id
            else:assert dlg.locator('#dialog-title').inner_text()==y['title'],id
            page.keyboard.press('Escape');dlg.wait_for(state='hidden');regression.append(dict(id=id,real=isreal))
        assert not errors,errors
        report[str(w)]=dict(modales=36,imagenes_cargadas=images,disparadores_reales=nreal,fixtures=fixtures,navegacion_ficha=36,cierre_boton_escape_foco=36,regresion=regression,desbordamiento=False,errores_js=errors)
        page.close()
    browser.close()
server.shutdown()
(OUT/'visual.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('RO07 VISUAL',json.dumps(report,ensure_ascii=False),flush=True)
