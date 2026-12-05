#!/usr/bin/env python3
"""T8-03 browser test: two viewports, candidate and baseline regression."""
import json,re,threading,functools,hashlib,shutil
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/t8-reports'
SITE=ROOT/'build/t8-site'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
url=base+'/build/t8-site/'
old=base+'/docs/'
src={f"gn-{v['chapter']}-{v['verse']}":v['text'] for v in load(ROOT/'data/genesis_1_24_bes.json')}
entries=load(SITE/'assets/entries.json')
report={'fase':'T8','lote':'T8-03','viewports':{},'errors':[],'warnings':[],'publicacion':False}
def ck(ok,msg):
    if not ok:report['errors'].append(msg)
def shot(page,name):
    page.screenshot(path=str(OUT/(name+'.png')),full_page=False,animations='disabled',timeout=20000)
def goto(page,path,root=url):
    page.goto(root+path,wait_until='load',timeout=30000)
    page.evaluate("document.fonts.ready")
def collect(page):
    return page.evaluate("""async()=>{const imgs=[...document.querySelectorAll('img')];for(const im of imgs)im.loading='eager';await Promise.all(imgs.map(im=>im.decode().catch(()=>{})));return {width:document.documentElement.scrollWidth, viewport:innerWidth, ids:[...document.querySelectorAll('[id]')].map(e=>e.id), verses:[...document.querySelectorAll('.verse-inline')].map(v=>{let b=v.querySelector('.bes-text');if(!b)return [v.id,v.textContent];b=b.cloneNode(true);b.querySelectorAll('[data-source-char]').forEach(x=>x.replaceWith(document.createTextNode(x.dataset.sourceChar)));return [v.id,b.textContent]}), images:imgs.map(im=>({src:im.getAttribute('src'),ok:im.naturalWidth>0})), links:document.querySelectorAll('article.verses a.entry-link').length,notes:document.querySelectorAll('sup.fn-marker a[data-note]').length,sidebar:!!document.querySelector('.t5-side')&&getComputedStyle(document.querySelector('.t5-side')).display!=='none', resource:[...document.querySelectorAll('.t5-figure')].map(x=>x.dataset.asset)}}""")
with sync_playwright() as pw:
    chrome=shutil.which('google-chrome') or shutil.which('google-chrome-stable') or shutil.which('chromium') or shutil.which('chromium-browser')
    if not chrome:raise RuntimeError('No hay Chrome/Chromium instalado')
    browser=pw.chromium.launch(executable_path=chrome,headless=True,args=['--no-sandbox'])
    for label,w,h in [('escritorio',1280,900),('movil',390,844)]:
        context=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1)
        page=context.new_page()
        bad=[];js=[]
        page.on('response',lambda r:bad.append({'url':r.url,'status':r.status}) if r.status>=400 and r.url.startswith(base) else None)
        page.on('pageerror',lambda e:js.append(str(e)))
        goto(page,'genesis/index.html')
        routes=page.locator('.chapter-grid').first.locator('a').evaluate_all("(a)=>a.map(x=>'genesis/'+x.getAttribute('href'))")
        ck(len(routes)==34,label+' índice 34')
        result={'scenes':0,'verses':0,'entity_links':0,'notes':0,'resource_unique':0,'modal_tests':0,'note_tests':0,'reader_control_tests':0,'regression_scenes':0,'screenshots':0}
        for i,path in enumerate(routes[:15],1):
            try:
                goto(page,path);r=collect(page)
                ck(r['width']<=w+1,f'{label} escena {i} overflow {r["width"]}')
                ck(len(r['ids'])==len(set(r['ids'])),f'{label} escena {i} duplicate ids')
                ck(all(src.get(k)==v for k,v in r['verses']),f'{label} escena {i} texto')
                ck(all(x['ok'] for x in r['images']),f'{label} escena {i} imagen fallida: '+str([x['src'] for x in r['images'] if not x['ok']]))
                ck(r['sidebar']==(label=='escritorio'),f'{label} escena {i} panel lateral')
                result['scenes']+=1;result['verses']+=len(r['verses']);result['entity_links']+=r['links'];result['notes']+=r['notes'];result['resource_unique']+=len(set(r['resource']))
                shot(page,f'{label}-escena-{i:02}');result['screenshots']+=1
                a=page.locator('article.verses a.entry-link').first
                if a.count():
                    id=a.get_attribute('data-entry');a.click()
                    d=page.locator('#entry-dialog')
                    d.wait_for(state='visible',timeout=5000)
                    ck(d.locator('#dialog-title').inner_text()==entries[id]['title'],f'{label} escena {i} modal titulo')
                    ck(d.locator('.dialog-text').text_content()==entries[id]['body'],f'{label} escena {i} modal cuerpo')
                    href=d.locator('a.button').first.get_attribute('href')
                    ck(href.endswith('/apendices/'+id+'/index.html'),f'{label} escena {i} modal ruta')
                    d.locator('.close').click();result['modal_tests']+=1
                a=page.locator('sup.fn-marker a[data-note]').first
                if a.count():
                    n=a.get_attribute('data-note');a.click()
                    d=page.locator('#note-dialog');d.wait_for(state='visible',timeout=5000)
                    ck(d.locator('#note-dialog-title').inner_text()=='Nota '+n,f'{label} escena {i} nota titulo')
                    # Exact cloned markup, not rendered whitespace (modal layout differs).
                    ck(d.locator('#note-dialog-content > div').inner_html()==page.locator('#fn-'+n+' > div').inner_html(),f'{label} escena {i} nota cuerpo HTML')
                    ck(d.locator('#note-dialog-content > div').text_content()==page.locator('#fn-'+n+' > div').text_content(),f'{label} escena {i} nota texto')
                    d.locator('.close').click();result['note_tests']+=1
                if page.locator('#toggle-images').count():
                    page.locator('#toggle-images').click()
                    ck(page.locator('body').evaluate("(b)=>b.classList.contains('hide-images')") and page.locator('.resource-slot').first.is_hidden(),f'{label} escena {i} ocultar imágenes')
                    page.locator('#toggle-images').click()
                    page.locator('#toggle-colors').click();ck(page.locator('body').evaluate("(b)=>b.classList.contains('hide-colors')"),f'{label} escena {i} colores')
                    page.locator('#toggle-colors').click()
                    a=page.locator('#font-plus');before=page.locator('.verses').evaluate("(e)=>getComputedStyle(e).fontSize")
                    a.click();after=page.locator('.verses').evaluate("(e)=>getComputedStyle(e).fontSize")
                    ck(before!=after,f'{label} escena {i} tamaño letra');page.locator('#font-minus').click();result['reader_control_tests']+=1
                if label=='escritorio' and page.locator('.t5-side-nav button').count()>1:
                    b=page.locator('.t5-side-nav button').last;b.click()
                    ck(b.get_attribute('aria-pressed')=='true',f'{label} escena {i} seleccionar panel')
            except Exception as e:report['errors'].append(f'{label} escena {i}: {type(e).__name__}: {str(e)[:350]}')
        for i,path in enumerate(routes[15:],16):
            try:
                goto(page,path,old);b=collect(page)
                goto(page,path);c=collect(page)
                ck(b['verses']==c['verses'],f'{label} regresión {i} texto')
                ck([x['src'] for x in b['images']]==[x['src'] for x in c['images']],f'{label} regresión {i} recursos')
                ck(sum(not x['ok'] for x in c['images'])<=sum(not x['ok'] for x in b['images']),f'{label} regresión {i} imagen')
                ck(c['width']<=max(w+1,b['width']),f'{label} regresión {i} overflow')
                result['regression_scenes']+=1
                if i in (16,24,34):shot(page,f'{label}-regresion-{i:02}');result['screenshots']+=1
            except Exception as e:report['errors'].append(f'{label} regresión {i}: {str(e)[:300]}')
        for id in ['lugares/el-paran','lugares/montes-de-ararat','lugares/encina-de-more','objetos/abrevadero','objetos/brazalete','onomastico/ada','onomastico/cain']:
            try:
                goto(page,'apendices/'+id+'/index.html')
                ck(page.locator('.entry h1').inner_text()==entries[id]['title'],f'{label} ficha {id} título')
                ck(page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),f'{label} ficha {id} ancho')
                if id in ['objetos/abrevadero','objetos/brazalete']:
                    headings=page.locator('.entry-body h2').all_text_contents()
                    ck(all(h in headings for h in ['Características y usos','Simbolismo','Bibliografía de apoyo']),f'{label} ficha {id} secciones PA-08')
                    ck(all(x in entries[id]['body'] for x in ['### Características y usos','### Simbolismo']),f'{label} ficha {id} catálogo PA-08')
            except Exception as e:report['errors'].append(f'{label} ficha {id}: {str(e)[:200]}')
        for hashv,phrase in [('mapa=ararat&lugar=lugares/montes-de-ararat','Ararat'),('mapa=viaje-1&contexto=lugares%2Fencina-de-more','sin punto propio'),('mapa=guerra-2&lugar=lugares/el-paran','El-Parán')]:
            try:
                goto(page,'apendices/mapas/index.html#'+hashv)
                page.wait_for_function("(s)=>document.querySelector('#map-status')?.textContent.includes(s)",arg=phrase,timeout=10000)
                ck(page.locator('#map-select option').count()==26,f'{label} mapas catálogo')
                if hashv.startswith('mapa=ararat'):
                    before=page.locator('#map-canvas').evaluate("(e)=>e.shadowRoot.querySelector('svg').getAttribute('viewBox')")
                    page.locator('#map-in').click();after=page.locator('#map-canvas').evaluate("(e)=>e.shadowRoot.querySelector('svg').getAttribute('viewBox')")
                    ck(before!=after,f'{label} zoom Ararat');page.locator('#map-reset').click()
                    shot(page,f'{label}-ararat');result['screenshots']+=1
            except Exception as e:report['errors'].append(f'{label} visor {hashv}: {str(e)[:200]}')
        for sheet,name in [('03','Asquenaz'),('04','Put')]:
            try:
                goto(page,'assets/genealogias/visor.html#lamina='+sheet)
                page.wait_for_function("(s)=>document.querySelector('#viewer svg')?.textContent.includes(s)",arg=name,timeout=10000)
                if sheet=='04':ck(page.locator('#viewer svg title').evaluate_all("(a)=>a.some(t=>t.textContent==='casluhim->filisteos')"),label+' PA-04a')
            except Exception as e:report['errors'].append(f'{label} genealogía {sheet}: {str(e)[:200]}')
        result['http_errors']=bad;result['js_errors']=js
        report['viewports'][label]=result
        context.close()
    browser.close()
server.shutdown()
save(OUT/'auditoria-navegador.json',report)
print(json.dumps(report,ensure_ascii=False))
