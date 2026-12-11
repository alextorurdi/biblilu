#!/usr/bin/env python3
"""Chromium validation for the seven structural previews."""
import json,threading,functools,http.server
from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]; O=R/'build/rum02/site'
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(O))
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
report=[]
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for w in (320,390,1440):
            p=browser.new_page(viewport={'width':w,'height':900})
            errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
            p.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
            for k in ('codo','diezmo','kibra','qesita','quinto','sea','siclo'):
                response=p.goto(base+f'apendices/medidas/{k}/index.html')
                assert response.ok,k
                assert p.locator('article h1').count()==1
                assert p.locator('nav[aria-label="Principal"] a').count()==4
                assert p.locator('h2').filter(has_text='Características, equivalencias y usos').count()==1
                assert p.locator('article .crumb').inner_text().endswith('Unidades y medidas')
                assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(w,k)
                if k=='siclo':
                    assert p.locator('article table').count()==1
                if k in ('kibra','qesita','quinto','siclo'):
                    d=p.locator('article details.p6-backlinks')
                    assert d.count()==1,k
                    d.locator('summary').click()
                    assert d.evaluate('(d)=>d.open'),k
                    a=d.locator('a[data-p6-backref]').first
                    assert a.is_visible()
                    anchor=a.get_attribute('data-p6-backref')
                    with p.expect_navigation() as nav:a.click()
                    assert nav.value.ok and p.locator('#'+anchor).count()==1,(k,anchor)
                    p.go_back()
                p.screenshot(path=str(R/f'build/rum02/{k}-{w}.png'),full_page=True)
            assert not errors,errors
            report.append({'width':w,'pages':7,'p6_clicks':4,'js_errors':0})
            p.close()
        browser.close()
finally:server.shutdown()
(R/'build/rum02/browser.json').write_text(json.dumps(report,indent=2)+'\n')
print('RUM-02 BROWSER OK',json.dumps(report))
