#!/usr/bin/env python3
import json,threading,functools,http.server
from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];O=R/'build/rum06b/site'
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(O)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
results=[]
try:
 with sync_playwright() as pw:
    browser=pw.chromium.launch()
    # Inspect rendered SVG text geometry in its own viewport.
    svg_results=[]
    for k in ('beka','codo','diezmo','quinto','sea','siclo'):
      q=browser.new_page(viewport={'width':720,'height':440})
      q.goto(base+f'assets/rum04-medidas/{k}.svg')
      v=q.evaluate("""() => {
        const s=document.documentElement,b=s.viewBox.baseVal;
        const texts=[...s.querySelectorAll('text')].map(t=>{const r=t.getBBox();return {text:t.textContent,x:r.x,y:r.y,w:r.width,h:r.height}});
        return {title:s.querySelector('title')?.textContent,desc:s.querySelector('desc')?.textContent,width:b.width,height:b.height,texts,
          outside:texts.filter(r=>r.x < 0 || r.y < 0 || r.x+r.w>b.width || r.y+r.h>b.height)};
      }""")
      assert v['title'] and v['desc'] and not v['outside'],(k,v)
      svg_results.append({'id':k,**v})
      q.close()
    for w in (320,390,1440):
      p=browser.new_page(viewport={'width':w,'height':900})
      errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
      p.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
      p.goto(base+'apendices/medidas/index.html');assert p.locator('.entry-row').count()==8
      for k in ('beka','codo','diezmo','kibra','qesita','quinto','sea','siclo'):
        p.goto(base+f'apendices/medidas/{k}/index.html')
        imgs=p.locator('figure[data-rum04] img');n=imgs.count();assert n==(3 if k=='codo' else 0 if k in ('kibra','qesita') else 1)
        geometry=[]
        for im in imgs.all():
          im.scroll_into_view_if_needed();im.evaluate('(i)=>i.decode()')
          assert im.evaluate('(i)=>i.naturalWidth>0 and i.alt.length>0'.replace(' and ',' && '))
          geom=im.evaluate("""i=>{const r=i.getBoundingClientRect(),f=i.closest('figure').getBoundingClientRect();return {width:r.width,height:r.height,left:r.left,right:r.right,figureWidth:f.width,caption:i.closest('figure').querySelector('figcaption').textContent.trim(),src:i.currentSrc}}""")
          assert geom['width']>0 and geom['height']>0 and geom['left']>=-2 and geom['right']<=w+2 and geom['caption'],(k,w,geom)
          geometry.append(geom)
          assert p.request.get(geom['src']).ok
          assert im.evaluate('(i)=>i.parentElement.getAttribute("href")===i.getAttribute("src")')
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(w,k)
        p.screenshot(path=str(R/f'build/rum06b/{k}-{w}.png'),full_page=True)
        results.append({'width':w,'id':k,'figures':n,'geometry':geometry})
      assert not errors,errors;p.close()
    browser.close()
finally:server.shutdown()
(R/'build/rum06b/browser.json').write_text(json.dumps(results,indent=2)+'\n')
(R/'build/rum06b/svg-geometry.json').write_text(json.dumps(svg_results,ensure_ascii=False,indent=2)+'\n')
print('RUM-06b BROWSER OK',len(results),'SVG GEOMETRY OK',len(svg_results),'figure geometries',sum(len(r['geometry']) for r in results))
