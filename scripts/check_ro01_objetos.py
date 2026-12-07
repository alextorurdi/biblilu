#!/usr/bin/env python3
"""RO-01: validate the approved index in a real browser."""
import functools,json,shutil,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/ro01-visual'
OUT.mkdir(parents=True,exist_ok=True)
handler=functools.partial(SimpleHTTPRequestHandler,directory=str(ROOT/'docs'))
server=ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
url=base+'apendices/objetos/index.html'
report={}
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
    for w,h in [(1280,900),(390,844),(320,700)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        r=page.goto(url,wait_until='load');assert r.status==200
        rows=page.locator('.entry-row.objetos')
        assert rows.count()==36 and rows.filter(visible=True).count()==36
        assert rows.locator('.object-index-original em').count()==35
        assert rows.locator('.object-index-mark').count()==7
        names=rows.locator('strong').evaluate_all("a=>a.map(x=>x.firstChild.textContent.trim())")
        assert page.evaluate("(a)=>a.every((x,i)=>i===0||a[i-1].localeCompare(x,'es')<=0)",names)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),w
        geometry=rows.evaluate_all("""a=>a.map(x=>{let r=x.getBoundingClientRect(),s=x.querySelector('strong').getBoundingClientRect(),t=x.querySelector('.entry-row-tail').getBoundingClientRect();return {left:r.left,right:r.right,overlap:s.right>t.left+1,visible:r.height>0,overflow:x.scrollWidth>x.clientWidth+2}})""")
        assert all(x['left']>=-1 and x['right']<=w+1 and not x['overlap'] and x['visible'] and not x['overflow'] for x in geometry),(w,geometry)
        page.screenshot(path=str(OUT/f'{w}-indice.png'),full_page=True,animations='disabled')
        search=page.locator('#entry-search')
        for q,expected in [('torre de babel',1),('tunica',1),('sullām',1),('majano',1),('zzzz-no-existe',0),('',36)]:
            search.fill(q)
            assert rows.filter(visible=True).count()==expected,(w,q,rows.filter(visible=True).count())
        assert rows.locator('.entry-row-tail').count()==36
        assert page.locator('header nav a').count()==4
        for slug in ['altar','majano','abrevadero']:
            page.goto(url)
            page.locator(f'.entry-row[href="{slug}/index.html"]').click()
            assert page.url.endswith(f'/objetos/{slug}/index.html')
        assert not errors,errors
        report[str(w)]={'filas':36,'transliteraciones':35,'iconos':7,'busquedas':6,'fichas_comprobadas':3,'desbordamientos':0,'errores_js':0}
        page.close()
    browser.close()
server.shutdown()
(OUT/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('RO-01 VISUAL',json.dumps(report,ensure_ascii=False),flush=True)
