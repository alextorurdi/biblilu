"""Exercise all tribal modals in actual Chromium; real scene triggers when present."""
import functools,threading,shutil,json
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'build/rt06-control'
D=ROOT/'docs'
m=json.loads((ROOT/'editorial/rt-tribus/rt06-modelo-integrado.json').read_text())['model']
data=json.loads((D/'assets/entries.json').read_text())
real=json.loads((OUT/'estatico.json').read_text())['entradas_con_disparador_real']
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(SimpleHTTPRequestHandler,directory=str(D)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
report={}
def setup_trigger(page,id,path):
    page.goto(base+path,wait_until='domcontentloaded')
    loc=page.locator('a[data-entry="'+id+'"]').first
    if loc.count():return loc,True
    page.evaluate("""id=>{const a=document.createElement('a');a.id='rt06-fixture';a.href=(document.body.dataset.base||'')+'apendices/'+id+'/index.html';a.dataset.entry=id;a.textContent='RT06 fixture';document.querySelector('main').prepend(a)}""",id)
    return page.locator('#rt06-fixture'),False
with sync_playwright() as pw:
    executable=shutil.which('google-chrome') or shutil.which('chromium')
    browser=pw.chromium.launch(executable_path=executable,headless=True,args=['--no-sandbox'])
    for w,h in [(320,700),(390,844),(1280,900)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        tested_real=0;fixtures=0;dialog=page.locator('#entry-dialog')
        for id,x in m.items():
            if id not in data:continue
            trigger,is_real=setup_trigger(page,id,real.get(id,'genesis/10/index.html'))
            tested_real+=is_real;fixtures+=not is_real
            trigger.click();dialog.wait_for(state='visible')
            assert dialog.locator('.dialog-text').inner_text()==x['body'],id
            title=dialog.locator('#dialog-title')
            assert title.evaluate("(n)=>n.firstChild.textContent")==x['name'],id
            sub=title.locator('.tribe-title-secondary')
            assert (sub.inner_text() if sub.count() else '')==x['transliteration'],id
            assert dialog.locator('a.button').get_attribute('href').endswith('apendices/'+x['canonical']+'/index.html')
            atlas=dialog.locator('.map-links a')
            assert atlas.inner_text()==x['atlas_label']
            assert atlas.get_attribute('href').endswith('#pueblo='+x['canonical'].replace('/','%2F'))
            assert dialog.evaluate('(d)=>d.scrollWidth<=d.clientWidth+2'),(w,id,'overflow')
            assert dialog.evaluate('(d)=>{let r=d.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1&&r.top>=-1&&r.bottom<=innerHeight+1}'),(w,id,'bounds')
            assert page.evaluate("document.activeElement===document.querySelector('#entry-dialog .close')"),id
            if id in ('tribus/arvadeo','tribus/israelitas','tribus/hebreos','tribus/levitas','tribus/zuzitas'):
                page.screenshot(path=str(OUT/f'{w}-{id.split("/")[1]}.png'))
            if tested_real%2:page.keyboard.press('Escape')
            else:dialog.locator('.close').click()
            dialog.wait_for(state='hidden')
            assert trigger.evaluate('(a)=>document.activeElement===a'),(w,id,'focus')
        for id in ['tribus/arvadeo','tribus/hebreos','tribus/levitas','tribus/zuzitas']:
            x=m[id];trigger,_=setup_trigger(page,id,real.get(id,'genesis/10/index.html'))
            trigger.click();dialog.wait_for(state='visible');dialog.locator('.map-links a').click()
            page.wait_for_function("(name)=>document.querySelector('#atlas-details h2')?.textContent===name",arg=m[x['canonical']]['name'])
            if id=='tribus/levitas':assert 'Sin territorio compacto' in page.locator('#atlas-details').inner_text()
            if id=='tribus/zuzitas':assert 'Localización desconocida' in page.locator('#atlas-details').inner_text()
            page.locator('#atlas-details .atlas-detail-link').click()
            assert page.url.endswith('/apendices/'+x['canonical']+'/index.html')
        trigger,_=setup_trigger(page,'tribus/israel','genesis/10/index.html')
        trigger.click();dialog.wait_for(state='visible');dialog.locator('a.button').click()
        assert page.url.endswith('/apendices/tribus/israelitas/index.html')
        page.goto(base+'apendices/tribus/amorreo/index.html')
        page.wait_for_url('**/apendices/tribus/amorreos/index.html')
        for id in ['onomastico/noe','lugares/babel']:
            trigger,is_real=setup_trigger(page,id,'genesis/10/index.html');assert is_real
            trigger.click();dialog.wait_for(state='visible')
            assert dialog.locator('#dialog-title').inner_text()==data[id]['title']
            assert dialog.locator('.dialog-text').inner_text()==data[id]['body']
            page.keyboard.press('Escape');dialog.wait_for(state='hidden')
        # RT-07: verify every approved related link through a real scene trigger.
        approved=json.loads((ROOT/'editorial/rt-tribus/rt07-control-preliminar.json').read_text())['propuestas']['RT-07a.3']
        for origin,destination in approved.items():
            path=next((p.relative_to(D).as_posix() for p in sorted((D/'genesis').glob('*/index.html')) if 'data-entry="'+origin+'"' in p.read_text()),None)
            assert path,(origin,'no real trigger')
            trigger,is_real=setup_trigger(page,origin,path)
            assert is_real,origin
            trigger.click();dialog.wait_for(state='visible')
            related=dialog.locator('.related-tribe-links a')
            assert related.count()==1,origin
            assert related.get_attribute('href').endswith('apendices/'+destination+'/index.html'),origin
            assert dialog.locator('#dialog-title').inner_text()==data[origin]['title'],origin
            assert dialog.evaluate('(d)=>d.scrollWidth<=d.clientWidth+2'),(w,origin)
            related.click()
            assert page.url.endswith('/apendices/'+destination+'/index.html'),origin
        assert not errors,errors
        report[str(w)]={'modales':46,'disparadores_reales':tested_real,'fixtures_para_no_mencionados':fixtures,'atlas_y_ficha':True,'remisiones':True,'escape_cierre_foco':True,'regresion_onomastico_lugares':True,'desbordamiento':False,'errores_js':errors,'accesos_relacionados_RT07':len(approved)}
        page.close()
    browser.close()
server.shutdown()
(OUT/'visual.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('RT06 VISUAL',json.dumps(report,ensure_ascii=False))
