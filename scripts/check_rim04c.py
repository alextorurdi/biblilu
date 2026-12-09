#!/usr/bin/env python3
"""Independent RIM-04c integration checks, including actual Chromium loads."""
import functools,hashlib,json,re,subprocess,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from bs4 import BeautifulSoup
from PIL import Image
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]; D=R/'docs'; O=R/'build/rim04c-control'
BASE='44b2e5368c60b8957a006a296a7001e0ba9fe7ea'
manifest=json.loads((R/'editorial/rim-instrumentos/rim04c-recursos.json').read_text())
records={x['id']:x for x in manifest['recursos']}
expected={'kinnor':['K0','K1'],'tof':['T0','T1'],'ugab':['U0','U2']}
assert set(records)=={'K0','K1','T0','T1','U0','U2'}
def old(path):return subprocess.check_output(['git','show',BASE+':'+str(path.relative_to(R))],cwd=R)
def soup(x):return BeautifulSoup(x,'html.parser')
def strip(s):
    s=re.sub(r'<div class="p5-imagenes"[^>]*><figure\b[\s\S]*?</figure></div>','',s)
    return re.sub(r'<figure\b[\s\S]*?</figure>','',s)
for code,x in records.items():
    p=R/x['archivo'];raw=p.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==x['sha256_local']
    assert len(raw)==x['bytes_local']
    if x.get('conservado_sin_cambios'):assert raw==old(p)
    if p.suffix!='.svg':
        with Image.open(p) as im:
            im.load()
            assert list(im.size)==x['dimensiones_local']
            if code in ['K1','T1','U2']:assert im.format=='WEBP' and max(im.size)<=1600
for slug,codes in expected.items():
    p=D/'apendices/instrumentos'/slug/'index.html';s=p.read_text();b=old(p).decode()
    assert strip(s)==strip(b),slug
    doc=soup(s);figs=doc.select('article figure')
    assert [f['data-rim04'] for f in figs]==codes
    assert doc.select_one('.entry-body').find(recursive=False)==figs[0]
    assert figs[1].find_previous_sibling('h2').get_text(strip=True)=='Características y usos'
    for f in figs:
        x=records[f['data-rim04']]
        assert x['pie_aprobado'] in f.figcaption.get_text()
        assert f.img['alt']==x['alt'] and f.a['href']==f.img['src']
        assert f.a['aria-label'].startswith('Ampliar imagen:')
        assert (p.parent/f.img['src']).resolve()==(R/x['archivo']).resolve()
        assert f.img['loading']=='lazy' and f.img['decoding']=='async'
        if x.get('licencia_url'):
            links={a['href'] for a in f.figcaption.select('a[href]')}
            assert {x['licencia_url'],x['fuente']}<=links
    assert len(doc.select('nav[aria-label="Principal"] a'))==4
diff=set(subprocess.check_output(['git','diff','--name-only',BASE,'--','docs','data'],cwd=R,text=True).splitlines())
assert diff=={f'docs/apendices/instrumentos/{s}/index.html' for s in expected}|{records[c]['archivo'] for c in ['K1','T1','U2']},diff
print('RIM04C INDEPENDENT STATIC OK: 6 hashes, 3 original bytes, 6 figures, academic HTML intact, scope exact',flush=True)
O.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(D)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
report={}
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    for w,h in [(320,700),(390,844),(1280,900)]:
        context=browser.new_context(viewport={'width':w,'height':h})
        page=context.new_page()
        errors=[];http=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        context.on('response',lambda r:http.append([r.url,r.status]) if r.url.startswith(url) and r.status>=400 else None)
        imgs=0;zooms=0;focus=0
        for slug,codes in expected.items():
            assert page.goto(url+'apendices/instrumentos/'+slug+'/index.html',wait_until='load').status==200
            assert page.locator('article figure').count()==2
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
            for code in codes:
                f=page.locator('figure[data-rim04="'+code+'"]')
                img=f.locator('img')
                img.scroll_into_view_if_needed()
                img.evaluate('(i)=>i.decode()')
                assert img.evaluate('(i)=>i.naturalWidth>0&&i.naturalHeight>0')
                assert f.evaluate('(f)=>{let r=f.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1&&f.scrollWidth<=f.clientWidth+2}')
                assert f.locator('figcaption').is_visible()
                imgs+=1
                a=f.locator('a.instrument-photo-view')
                a.focus()
                assert a.evaluate('(a)=>document.activeElement===a')
                focus+=1
                with page.expect_popup() as pop:
                    a.press('Enter')
                pp=pop.value
                pp.wait_for_load_state('load')
                assert pp.url==url+records[code]['archivo'].removeprefix('docs/'),pp.url
                assert pp.locator('img').count() or pp.locator('svg').count()
                pp.close()
                zooms+=1
            page.screenshot(path=str(O/f'{w}-{slug}.png'),full_page=True,animations='disabled')
        assert not errors and not http,(errors,http)
        report[str(w)]={'fichas':3,'imagenes_decodificadas':imgs,'ampliaciones_teclado':zooms,'foco':focus,'desbordamientos':0,'errores_js':0,'errores_http_locales':0}
        print('RIM04C BROWSER',w,json.dumps(report[str(w)],ensure_ascii=False),flush=True)
        context.close()
    browser.close()
server.shutdown()
(O/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RIM04C CONTROL OK',flush=True)
