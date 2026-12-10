#!/usr/bin/env python3
"""Read-only browser check of the Ládano card and directory."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
import json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/hom06b2'
OUT.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT/'docs')))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
report=[]
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        for width,height in [(1280,900),(390,844),(320,700)]:
            page=browser.new_page(viewport={'width':width,'height':height})
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            response=page.goto(base+'/apendices/materiales/ladano/index.html',wait_until='domcontentloaded')
            assert response.status==200
            assert page.locator('header nav a').count()==4
            imgs=page.locator('figure[data-hom] img')
            assert imgs.count()==2
            sizes=[]
            for img in imgs.all():
                img.scroll_into_view_if_needed()
                img.evaluate("(i) => i.decode()")
                assert img.is_visible()
                sizes.append(img.evaluate("(i) => [i.naturalWidth,i.naturalHeight]"))
            assert sizes==[[600,495],[1200,800]],sizes
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
            assert page.locator('figure[data-hom] figcaption').count()==2
            for details in page.locator('details.p6-backlinks').all():
                details.locator('summary').click()
                assert details.locator('a[data-p6-backref]').first.is_visible()
            page.screenshot(path=str(OUT/f'ladano-{width}.png'),full_page=True,animations='disabled')
            response=page.goto(base+'/apendices/materiales/index.html')
            assert response.status==200
            assert page.locator('a.entry-row.materiales').count()==28
            assert page.locator('a[href="ladano/index.html"] .material-index-mark').is_visible()
            assert not errors,errors
            report.append({'viewport':[width,height],'images':sizes,'overflow':False,'js_errors':errors,'directory_entries':28})
            page.close()
        browser.close()
finally:
    server.shutdown()
(OUT/'visual.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
