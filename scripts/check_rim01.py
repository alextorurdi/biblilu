#!/usr/bin/env python3
"""RIM-01: preserve published data and validate the index in Chromium."""
import collections,functools,json,re,subprocess,threading,unicodedata
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];D=R/'docs';P=D/'apendices/instrumentos/index.html';OUT=R/'build/rim01'
BASE='dd65f0018e8c5acdde1c3a752192bdf93c5b03e3'
def soup(s):return BeautifulSoup(s,'html.parser')
def rows(s):return {a['href']:a for a in s.select('a.entry-row.instrumentos')}
old=soup(subprocess.check_output(['git','show',BASE+':docs/apendices/instrumentos/index.html'],cwd=R,text=True))
new=soup(P.read_text())
a,b=rows(old),rows(new)
assert list(a)==list(b)==['kinnor/index.html','tof/index.html','ugab/index.html']
assert [x.get_text(strip=True) for x in new.select('.instrument-index-original em')]==['kinnôr','tōf','ʿûḡāḇ']
assert [x['aria-label'] for x in new.select('.instrument-index-mark')]==['Cordófono: lira','Membranófono: tambor de marco','Probable aerófono: identificación incierta']
assert len(set(str(x) for x in new.select('.instrument-index-mark svg')))==3
assert str(a['kinnor/index.html'].select_one('svg'))==str(b['kinnor/index.html'].select_one('svg'))
for k,row in b.items():
    assert a[k]['data-search'].strip() in row['data-search']
    assert (P.parent/k).is_file()
    assert a[k].select_one('strong').contents[0].strip()==row.select_one('strong').contents[0].strip()
search_values=[x['data-search'] for x in b.values()]
for doc in (old,new):
    for row in doc.select('a.entry-row.instrumentos'):row.decompose()
assert str(old)==str(new)
diff=subprocess.check_output(['git','diff','--name-only',BASE,'--','docs','data','assets','scripts/build.py'],cwd=R,text=True).splitlines()
assert diff==['docs/apendices/instrumentos/index.html'],diff
print('RIM01 STATIC OK',flush=True)
OUT.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(D)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/apendices/instrumentos/index.html'
report={}
def norm(x):return ''.join(c for c in unicodedata.normalize('NFD',x.lower()) if not '\u0300'<=c<='\u036f')
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    for w,h in [(320,700),(390,844),(1280,900)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        r=page.goto(url,wait_until='load');assert r.status==200
        rs=page.locator('.entry-row.instrumentos')
        assert rs.count()==rs.filter(visible=True).count()==3
        assert rs.locator('.instrument-index-mark').count()==3
        assert rs.locator('.instrument-index-original em').count()==3
        names=rs.locator('strong').evaluate_all("a=>a.map(x=>x.firstChild.textContent.trim())")
        assert page.evaluate("(a)=>a.every((x,i)=>i===0||a[i-1].localeCompare(x,'es')<=0)",names)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),w
        geom=rs.evaluate_all("""a=>a.map(x=>{let r=x.getBoundingClientRect(),s=x.querySelector('strong').getBoundingClientRect(),t=x.querySelector('.entry-row-tail').getBoundingClientRect();return {left:r.left,right:r.right,overlap:s.right>t.left+1,visible:r.height>0,overflow:x.scrollWidth>x.clientWidth+2}})""")
        assert all(x['left']>=-1 and x['right']<=w+1 and not x['overlap'] and x['visible'] and not x['overflow'] for x in geom),(w,geom)
        assert page.locator('nav[aria-label="Principal"] a').count()==4
        page.screenshot(path=str(OUT/f'{w}-indice.png'),full_page=True,animations='disabled')
        searches={}
        for q in ['kinnor','kinnôr','lira','arpa','cuerda','cordofono','tof','tōf','tambor de marco','tamborin','pandero','percusion','membranofono','ugab','ʿûḡāḇ','ʿugab','flauta','viento','aerofono','zzzz-no-existe','']:
            expected=0 if q=='zzzz-no-existe' else 3 if not q else 1
            assert sum(norm(q) in norm(x) for x in search_values)==expected,(q,expected)
            page.locator('#entry-search').fill(q)
            assert rs.filter(visible=True).count()==expected,(w,q,expected)
            assert page.locator('#result-count').inner_text()==(f'{expected} entrada' if expected==1 else f'{expected} entradas' if expected else 'No hay entradas que coincidan con tu búsqueda.'),(w,q)
            searches[q]=expected
        for slug in ['kinnor','tof','ugab']:
            page.goto(url);page.locator(f'.entry-row[href="{slug}/index.html"]').click()
            assert page.url.endswith(f'/instrumentos/{slug}/index.html')
        assert not errors,errors
        report[str(w)]={'filas':3,'transliteraciones':3,'iconos':3,'remisiones':0,'busquedas':searches,'accesos':3,'desbordamientos':0,'errores_js':0}
        page.close()
    browser.close()
server.shutdown()
(OUT/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RIM01 VISUAL',json.dumps(report,ensure_ascii=False),flush=True)
