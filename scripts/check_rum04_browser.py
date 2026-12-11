#!/usr/bin/env python3
import json,threading,functools,http.server
from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];O=R/'build/rum04/site'
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(O)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
results=[]
try:
 with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for w in (320,390,1440):
      p=browser.new_page(viewport={'width':w,'height':900})
      errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
      p.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
      p.goto(base+'apendices/medidas/index.html');assert p.locator('.entry-row').count()==8
      for k in ('beka','codo','diezmo','kibra','qesita','quinto','sea','siclo'):
        p.goto(base+f'apendices/medidas/{k}/index.html')
        imgs=p.locator('figure[data-rum04] img');n=imgs.count();assert n==(3 if k=='codo' else 0 if k in ('kibra','qesita') else 1)
        for im in imgs.all():
          im.scroll_into_view_if_needed();im.evaluate('(i)=>i.decode()')
          assert im.evaluate('(i)=>i.naturalWidth>0 and i.alt.length>0'.replace(' and ',' && '))
          assert im.evaluate('(i)=>i.parentElement.getAttribute("href")===i.getAttribute("src")')
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(w,k)
        p.screenshot(path=str(R/f'build/rum04/{k}-{w}.png'),full_page=True)
        results.append({'width':w,'id':k,'figures':n})
      assert not errors,errors;p.close()
    browser.close()
finally:server.shutdown()
(R/'build/rum04/browser.json').write_text(json.dumps(results,indent=2)+'\n')
print('RUM-04 BROWSER OK',len(results))
