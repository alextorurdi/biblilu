#!/usr/bin/env python3
"""RT-01: validate the approved index in a real browser."""
import functools,json,shutil,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/rt01-visual'
OUT.mkdir(parents=True,exist_ok=True)
handler=functools.partial(SimpleHTTPRequestHandler,directory=str(ROOT/'docs'))
server=ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
url=base+'apendices/tribus/index.html'
report={}
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
    for w,h in [(1280,900),(390,844),(320,700)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        r=page.goto(url,wait_until='load');assert r.status==200
        rows=page.locator('.entry-row.tribus')
        assert rows.count()==46 and rows.filter(visible=True).count()==46
        assert rows.locator('.tribe-index-original em').count()==44
        assert rows.locator('.tribe-index-mark').count()==21
        names=rows.locator('strong').evaluate_all("a=>a.map(x=>x.firstChild.textContent.trim())")
        assert page.evaluate("(a)=>a.every((x,i)=>i===0||a[i-1].localeCompare(x,'es')<=0)",names)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),w
        geometry=rows.evaluate_all("""a=>a.map(x=>{let r=x.getBoundingClientRect(),s=x.querySelector('strong').getBoundingClientRect(),t=x.querySelector('.entry-row-tail').getBoundingClientRect();return {left:r.left,right:r.right,overlap:s.right>t.left+1,visible:r.height>0,overflow:x.scrollWidth>x.clientWidth+2}})""")
        assert all(x['left']>=-1 and x['right']<=w+1 and not x['overlap'] and x['visible'] and not x['overflow'] for x in geometry),(w,geometry)
        page.screenshot(path=str(OUT/f'{w}-indice.png'),full_page=True,animations='disabled')
        search=page.locator('#entry-search')
        for q,expected in [('edomitas',1),('ruben',1),('kaśdîm',1),('israel',2),('zzzz-no-existe',0),('',46)]:
            search.fill(q)
            assert rows.filter(visible=True).count()==expected,(w,q,rows.filter(visible=True).count())
        for slug in ['hebreos','israel']:
            page.goto(url)
            a=page.locator(f'.entry-row[href="{slug}/index.html"]')
            assert 'Ver Israelitas' in a.inner_text()
            a.click();assert page.url.endswith(f'/tribus/{slug}/index.html')
            page.locator('.entry-body a[href$="/tribus/israelitas/index.html"]').click()
            assert page.url.endswith('/tribus/israelitas/index.html')
        assert not errors,errors
        report[str(w)]={'filas':46,'transliteraciones':44,'remisiones':2,'iconos':21,'busquedas':6,'remisiones_comprobadas':2,'desbordamientos':0,'errores_js':0}
        page.close()
    browser.close()
server.shutdown()
(OUT/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('RT-01 VISUAL',json.dumps(report,ensure_ascii=False),flush=True)
