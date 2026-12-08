#!/usr/bin/env python3
"""RSV-02e: final static and browser controls, with remote photos excluded."""
import functools,json,re,subprocess,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];D=R/'docs';A=D/'apendices/animales';OUT=R/'build/rsv02'
BASE='9642c64f6d0030e94c46b2a172d97aef2ff4db52'
def parse(s):return BeautifulSoup(s,'html.parser')
def tx(t):return t.get_text(' ',strip=True)
def old(path):return parse(subprocess.check_output(['git','show',BASE+':'+path],cwd=R))
idx=parse((A/'index.html').read_text())
rows=idx.select('a.entry-row.animales')
assert len(rows)==46
assert (A/'index.html').read_bytes()==subprocess.check_output(['git','show',BASE+':docs/apendices/animales/index.html'],cwd=R)
expected={}
n=0;aliases=0;refs=0;related=0
for row in rows:
    p=A/row['href'];s=parse(p.read_text());prior=old(p.relative_to(R).as_posix())
    body=s.select_one('.entry-body.animales');alias=not body.find('h2',string='Hechos bíblicos') and tx(body).startswith('Ver ')
    aliases+=alias
    h1=s.h1
    tr=row.select_one('.living-index-original em')
    if tr:
        assert tx(h1.select_one('.living-title-secondary em'))==tx(tr),p
    else:assert p.parent.name in ('almendra','serpiente')
    assert len(s.select('nav[aria-label="Principal"] a'))==4,p
    headings=[tx(h) for h in s.select('main h2')]
    assert not set(headings)&{'Menciones bíblicas','Referencias adicionales','En la lectura disponible','Fuentes citadas'},p
    want=int(not alias or p.parent.name in ('carnero','vaca'))
    assert headings.count('Referencias')==want,p;refs+=want
    assert [str(x) for x in s.select('details.p6-backlinks')]==[str(x) for x in prior.select('details.p6-backlinks')],p
    ret=len(s.select('[data-p6-backref]'));n+=ret
    for d in s.select('details.p6-backlinks'):
        assert d.parent==body,p
        assert tx(d.find_previous_sibling('h2'))=='Referencias',p
    if 'Fichas relacionadas' in headings:
        assert headings[-1]=='Fichas relacionadas',p;related+=1
    assert {a['href'] for a in s.select('a[href],link[href]')}=={a['href'] for a in prior.select('a[href],link[href]')},p
    assert [str(x) for x in s.select('figure')]==[str(x) for x in prior.select('figure')],p
    if alias:assert body.select_one('p a')['href']==prior.select_one('.entry-body.animales p a')['href'],p
    expected[row['href']]={'alias':alias,'refs':want,'p6':ret,'related':'Fichas relacionadas' in headings,'tr':tx(tr) if tr else None}
assert (n,aliases,refs,related)==(99,10,38,8)
diff=subprocess.check_output(['git','diff','--name-only',BASE,'--','docs','data','assets','scripts/build.py'],cwd=R,text=True).splitlines()
assert diff and all(re.fullmatch(r'docs/apendices/animales/[^/]+/index.html',x) for x in diff),diff
OUT.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(D)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
report={}
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    for w,h in [(320,700),(390,844),(1280,900)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        # External image licenses, availability and load are deliberately out of scope.
        page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
        for href,x in expected.items():
            slug=href.split('/')[0]
            r=page.goto(base+'apendices/animales/'+href,wait_until='domcontentloaded');assert r.status==200,slug
            assert page.locator('nav[aria-label="Principal"] a').count()==4,slug
            assert page.locator('main h2').filter(has_text=re.compile('^Referencias$')).count()==x['refs'],slug
            if x['tr']:assert page.locator('h1 .living-title-secondary em').inner_text()==x['tr'],slug
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(w,slug,'overflow')
            if x['p6']:
                d=page.locator('details.p6-backlinks')
                d.locator('summary').click()
                assert d.locator('[data-p6-backref]').filter(visible=True).count()==x['p6'],slug
                d.locator('summary').click()
            if slug in ('alamo','camello','carnero','vaca','querubin','serpiente','serpiente-natural','arbol-de-la-ciencia-del-bien-y-del-mal'):
                page.screenshot(path=str(OUT/f'{w}-{slug}.png'),full_page=True,animations='disabled')
        assert not errors,errors
        report[str(w)]={'paginas':46,'referencias':38,'retornos_p6':99,'remisiones':10,'relacionadas':8,'desbordamientos':0,'errores_js':0}
        page.close()
    browser.close()
server.shutdown()
(OUT/'visual.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RSV02 VISUAL',json.dumps(report,ensure_ascii=False),flush=True)
