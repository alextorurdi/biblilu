#!/usr/bin/env python3
"""RSV-01: preserve published data and validate the index in Chromium."""
import collections,functools,json,re,subprocess,threading,unicodedata
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];D=R/'docs';P=D/'apendices/animales/index.html';OUT=R/'build/rsv01'
BASE='262826d5809d36c06beac9950fb55c8f111e0c30'
def soup(s):return BeautifulSoup(s,'html.parser')
def rows(s):return {a['href']:a for a in s.select('a.entry-row.animales')}
old=soup(subprocess.check_output(['git','show',BASE+':docs/apendices/animales/index.html'],cwd=R,text=True))
new=soup(P.read_text())
a,b=rows(old),rows(new)
assert len(a)==len(b)==46 and a.keys()==b.keys()
assert all(a[k]['data-search']==b[k]['data-search'] for k in a)
assert str(old.select_one('nav[aria-label="Principal"]'))==str(new.select_one('nav[aria-label="Principal"]'))
assert len(new.select('.entry-row-tail'))==46
assert len(new.select('.living-index-original em'))==44
assert all(not x.get_text(strip=True).startswith('(') for x in new.select('.living-index-original em'))
assert collections.Counter(x['aria-label'] for x in new.select('.living-index-mark'))=={'Animal':22,'Vegetal':19,'Ser sobrenatural':5}
for k,row in b.items():
    prev=a[k].select_one('.living-index-mark')
    if prev:assert str(prev)==str(row.select_one('.living-index-mark')),k
    p=P.parent/k;assert p.is_file()
    ficha=soup(p.read_text())
    body=ficha.select_one('.entry-body.animales')
    alias=body.find('a') if body.get_text(' ',strip=True).startswith('Ver ') and not body.find('h2') else None
    labels=[x.get_text(strip=True) for x in row.select('.living-index-original') if x.get_text(strip=True).startswith('· Ver ')]
    if alias:assert len(labels)==1 and labels[0]=='· Ver '+alias.get_text(strip=True),k
    else:assert not labels,k
    name=row.select_one('strong').contents[0].strip()
    assert name==a[k].select_one('strong').contents[0].strip(),k
assert len([x for x in new.select('.living-index-original') if x.get_text(strip=True).startswith('· Ver ')])==10
diff=subprocess.check_output(['git','diff','--name-only',BASE,'--','docs','data','assets','scripts/build.py'],cwd=R,text=True).splitlines()
assert diff==['docs/apendices/animales/index.html'],diff
OUT.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(D)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/apendices/animales/index.html'
report={}
def norm(x):return ''.join(c for c in unicodedata.normalize('NFD',x.lower()) if not '\u0300'<=c<='\u036f')
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    for w,h in [(320,700),(390,844),(1280,900)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        r=page.goto(url,wait_until='load');assert r.status==200
        rs=page.locator('.entry-row.animales')
        assert rs.count()==rs.filter(visible=True).count()==46
        assert rs.locator('.living-index-mark').count()==46
        assert rs.locator('.living-index-original em').count()==44
        names=rs.locator('strong').evaluate_all("a=>a.map(x=>x.firstChild.textContent.trim())")
        assert page.evaluate("(a)=>a.every((x,i)=>i===0||a[i-1].localeCompare(x,'es')<=0)",names)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),w
        geom=rs.evaluate_all("""a=>a.map(x=>{let r=x.getBoundingClientRect(),s=x.querySelector('strong').getBoundingClientRect(),t=x.querySelector('.entry-row-tail').getBoundingClientRect();return {left:r.left,right:r.right,overlap:s.right>t.left+1,visible:r.height>0,overflow:x.scrollWidth>x.clientWidth+2}})""")
        assert all(x['left']>=-1 and x['right']<=w+1 and not x['overlap'] and x['visible'] and not x['overflow'] for x in geom),(w,geom)
        assert page.locator('nav[aria-label="Principal"] a').count()==4
        page.screenshot(path=str(OUT/f'{w}-indice.png'),full_page=True,animations='disabled')
        searches={}
        for q in ['alamo','almendra','ḥămôr','serpiente','onagro','trigo','zzzz-no-existe','']:
            expected=sum(norm(q) in norm(x['data-search']) for x in a.values())
            page.locator('#entry-search').fill(q)
            assert rs.filter(visible=True).count()==expected,(w,q,expected)
            searches[q]=expected
        for slug in ['alamo','almendra','burro','asno-montes','serpiente','serpiente-natural']:
            page.goto(url);page.locator(f'.entry-row[href="{slug}/index.html"]').click()
            assert page.url.endswith(f'/animales/{slug}/index.html')
        assert not errors,errors
        report[str(w)]={'filas':46,'transliteraciones':44,'iconos':46,'remisiones':10,'busquedas':searches,'accesos':6,'desbordamientos':0,'errores_js':0}
        page.close()
    browser.close()
server.shutdown()
(OUT/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RSV01 VISUAL',json.dumps(report,ensure_ascii=False),flush=True)
