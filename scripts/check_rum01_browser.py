#!/usr/bin/env python3
"""Exercise RUM-01 index in Chromium at the approved viewport widths."""
import json,threading,functools,http.server
from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]; O=R/'build/rum01/site'
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(O))
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
cases={'codo':['codo'],'décima parte':['diezmo'],'kibra':['kibra'],'quesitá':['qesita'],'quinta parte':['quinto'],'capacidad':['sea'],'shekel':['siclo'],'fracción':['diezmo','quinto'],'valor':['qesita','siclo'],'kibrāh':['kibra'],'qəśîṭāh':['qesita'],'ʾammāh':['codo'],'səʾāh':['sea'],'šeqel':['siclo'],'zzzz-no-match':[]}
report=[]
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for w in (320,390,1440):
            p=browser.new_page(viewport={'width':w,'height':900})
            errors=[]; p.on('pageerror',lambda e:errors.append(str(e)))
            p.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
            url=base+'apendices/medidas/index.html'
            p.goto(url); assert p.locator('h1').inner_text()=='Unidades y medidas'
            assert p.locator('nav[aria-label="Principal"] a').count()==4
            assert p.locator('a.entry-row:visible').count()==7
            assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),w
            inp=p.locator('#entry-search');assert p.locator('label[for="entry-search"]').count()==1
            for q,expected in cases.items():
                inp.fill(q)
                actual=p.locator('a.entry-row:visible').evaluate_all("(a)=>a.map(x=>x.getAttribute('href').split('/')[0])")
                assert actual==expected,(w,q,actual,expected)
                status=p.locator('#result-count').inner_text()
                assert status==(f'{len(expected)} '+('entrada' if len(expected)==1 else 'entradas') if expected else 'No hay entradas que coincidan con tu búsqueda.'),(q,status)
            inp.fill('')
            p.screenshot(path=str(R/f'build/rum01/index-{w}.png'),full_page=True)
            for k in ['codo','diezmo','kibra','qesita','quinto','sea','siclo']:
                p.goto(url)
                with p.expect_navigation() as nav:p.locator(f'a.entry-row[href="{k}/index.html"]').click()
                assert nav.value.ok and p.url.endswith(k+'/index.html'),k
            assert not errors,errors
            report.append({'width':w,'searches':len(cases),'destinations':7,'js_errors':0})
            p.close()
        browser.close()
finally:server.shutdown()
(R/'build/rum01/browser.json').write_text(json.dumps(report,indent=2)+'\n')
print('RUM-01 BROWSER OK',json.dumps(report))
