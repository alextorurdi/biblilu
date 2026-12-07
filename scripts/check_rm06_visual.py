#!/usr/bin/env python3
"""RM-06d: actual browser modal tests with real triggers where available."""
import functools,threading,json
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];D=R/'docs';OUT=R/'build/rm06-control'
m=json.loads((R/'editorial/rm-materiales/rm06-modelo-integrado.json').read_text())['model']
data=json.loads((D/'assets/entries.json').read_text())
real=json.loads((OUT/'static.json').read_text())['disparadores_reales']
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(SimpleHTTPRequestHandler,directory=str(D)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
def trigger(page,id,path):
    page.goto(base+path,wait_until='domcontentloaded')
    loc=page.locator(f'a[data-entry="{id}"]').first
    if loc.count():return loc,True
    page.evaluate("""id=>{const a=document.createElement('a');a.id='rm06-fixture';a.href=(document.body.dataset.base||'')+'apendices/'+id+'/index.html';a.dataset.entry=id;a.textContent='RM06 fixture';document.querySelector('main').prepend(a)}""",id)
    return page.locator('#rm06-fixture'),False
report={}
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    for w,h in [(320,700),(390,844),(1280,900)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        dlg=page.locator('#entry-dialog');nreal=0;fixtures=[]
        for i,(id,x) in enumerate(m.items()):
            t,isreal=trigger(page,id,real.get(id,'genesis/1/index.html'))
            nreal+=isreal
            if not isreal:fixtures.append(id)
            t.click();dlg.wait_for(state='visible')
            title=dlg.locator('#dialog-title')
            assert title.evaluate('(n)=>n.firstChild.textContent')==x['name'],id
            assert title.locator('.material-title-secondary').inner_text()==x['transliteration'],id
            assert title.locator('.material-title-secondary').evaluate("(n)=>getComputedStyle(n).display")=='block',id
            assert dlg.locator('.eyebrow').inner_text().lower()=='materiales',id
            assert dlg.locator('.dialog-text').all_inner_texts()==x['paragraphs'],id
            assert dlg.locator('a.button').count()==1
            assert dlg.locator('a.button').get_attribute('href').endswith('apendices/'+id+'/index.html'),id
            assert dlg.locator('img,.map-links,.genealogy-person-links').count()==0,id
            assert dlg.evaluate('(d)=>d.scrollWidth<=d.clientWidth+2'),(w,id,'overflow')
            assert dlg.evaluate('(d)=>{let r=d.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1&&r.top>=-1&&r.bottom<=innerHeight+1}'),(w,id,'bounds')
            assert page.evaluate("document.activeElement===document.querySelector('#entry-dialog .close')"),id
            if id.split('/')[1] in ('plata','gofer','bronce','mirra','agua','piedra'):
                page.screenshot(path=str(OUT/f'{w}-{id.split("/")[1]}.png'))
            if i%2:page.keyboard.press('Escape')
            else:dlg.locator('.close').click()
            dlg.wait_for(state='hidden')
            assert t.evaluate('(a)=>document.activeElement===a'),(w,id,'focus')
            t.click();dlg.wait_for(state='visible')
            dlg.locator('a.button').click()
            page.wait_for_url('**/apendices/'+id+'/index.html')
            assert page.locator('h1 .material-title-secondary').inner_text()==x['transliteration'],id
        # Real representative triggers, preserve legacy behavior in other categories.
        regression=[]
        for id in ['tribus/israelitas','onomastico/noe','lugares/babel','objetos/arca-de-noe','animales/olivo']:
            path=next((str(p.relative_to(D)) for p in (D/'genesis').glob('*/index.html') if f'data-entry="{id}"' in p.read_text()),None)
            if path is None:
                # only for entries without an actual scene trigger
                path='genesis/10/index.html'
            t,isreal=trigger(page,id,path);t.click();dlg.wait_for(state='visible')
            y=data[id];tribe=y.get('tribe_modal')
            assert dlg.locator('.dialog-text').inner_text()==y['body'],id
            if tribe:
                assert dlg.locator('#dialog-title').evaluate('(n)=>n.firstChild.textContent')==tribe['name']
                assert dlg.locator('.map-links a').get_attribute('href').endswith('#pueblo='+tribe['canonical'].replace('/','%2F'))
            else:assert dlg.locator('#dialog-title').inner_text()==y['title'],id
            assert dlg.locator('.material-title-secondary').count()==0,id
            page.keyboard.press('Escape');dlg.wait_for(state='hidden')
            regression.append({'id':id,'real':isreal})
        assert not errors,errors
        report[str(w)]={'modales':27,'disparadores_reales':nreal,'fixtures':fixtures,'navegacion_ficha':27,'cierre_escape_foco':27,'regresion':regression,'desbordamiento':False,'errores_js':errors}
        page.close()
    browser.close()
server.shutdown()
(OUT/'visual.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('RM06 VISUAL',json.dumps(report,ensure_ascii=False),flush=True)
