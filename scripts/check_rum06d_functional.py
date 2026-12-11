#!/usr/bin/env python3
"""Functional tests for every approved measure link and canonical return."""
import json,threading,functools,http.server,re
from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]; O=R/'build/rum06b/site'; E=R/'editorial/rum-medidas'
C=json.loads((E/'rum05c-matriz.json').read_text())
A={x['id']:x for x in json.loads((E/'rum06-candidato-editorial.json').read_text())['registros']}
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(O)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
results=[]
try:
 with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for w in (390,1440):
      p=browser.new_page(viewport={'width':w,'height':900})
      errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
      p.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
      seen={}
      for x in C['entrantes_proyectados']:
        url=base+'genesis/'+x['scene']+'/index.html'
        p.goto(url)
        key=(x['scene'],x['anchor'],x['id'],x['label'])
        i=seen.get(key,0);seen[key]=i+1
        loc=p.locator('#'+x['anchor']+' a[data-entry="'+x['id']+'"]').filter(has_text=re.compile('^'+re.escape(x['label'])+'.nth(i)
        # Note links can be below the reading area; click the actual anchor.
        loc.scroll_into_view_if_needed();loc.click()
        d=p.locator('#entry-dialog')
        d.wait_for(state='visible')
        assert d.locator('#dialog-title').inner_text()==A[x['id']]['title'],(w,x)
        assert d.locator('.eyebrow').text_content()=='Unidades y medidas'
        assert d.locator('.eyebrow').inner_text().casefold()=='unidades y medidas'
        assert d.locator('.dialog-text').inner_text()==A[x['id']]['modal_intro']
        full=d.locator('a.button')
        assert full.evaluate('(a)=>a.href')==base+'apendices/'+x['id']+'/index.html'
        d.locator('.close').click()
        assert not d.is_visible()
        p.wait_for_function('(a)=>a===document.activeElement',arg=loc.element_handle())
        results.append({'width':w,'kind':'modal','id':x['id'],'anchor':x['anchor']})
      for x in C['retornos_canonicos']:
        p.goto(base+'apendices/'+x['id']+'/index.html')
        a=p.locator('[data-rum-canonical] a').filter(has_text=re.compile('^'+re.escape(x['ref'])+'
        assert a.count()==1,(x,a.count())
        dest=base+x['href'].removeprefix('../../../')
        a.click();p.wait_for_url(dest)
        assert p.locator('#'+dest.split('#')[1]).count()==1
        results.append({'width':w,'kind':'return','id':x['id'],'ref':x['ref']})
      p.goto(base+'apendices/medidas/index.html')
      p.locator('#entry-search').fill('beka')
      assert p.locator('.entry-row:visible').count()==1
      p.locator('.entry-row:visible').click()
      p.wait_for_url(base+'apendices/medidas/beka/index.html')
      assert not errors,errors
      p.close()
    browser.close()
finally:server.shutdown()
report={'fase':'RUM-06d.2','modales':sum(r['kind']=='modal' for r in results),'retornos':sum(r['kind']=='return' for r in results),'resoluciones':[390,1440],'resultados':results,'publicacion':False}
(R/'build/rum06b/functional-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RUM-06d FUNCTIONAL OK',report['modales'],report['retornos'])
)).nth(i)
        # Note links can be below the reading area; click the actual anchor.
        loc.scroll_into_view_if_needed();loc.click()
        d=p.locator('#entry-dialog')
        d.wait_for(state='visible')
        assert d.locator('#dialog-title').inner_text()==A[x['id']]['title'],(w,x)
        assert d.locator('.eyebrow').inner_text()=='Unidades y medidas'
        assert d.locator('.dialog-text').inner_text()==A[x['id']]['modal_intro']
        full=d.locator('a.button')
        assert full.evaluate('(a)=>a.href')==base+'apendices/'+x['id']+'/index.html'
        d.locator('.close').click()
        assert not d.is_visible()
        assert loc.evaluate('(a)=>a===document.activeElement'),(w,x,'focus')
        results.append({'width':w,'kind':'modal','id':x['id'],'anchor':x['anchor']})
      for x in C['retornos_canonicos']:
        p.goto(base+'apendices/'+x['id']+'/index.html')
        a=p.locator('[data-rum-canonical] a').filter(has_text=x['ref'])
        assert a.count()==1,(x,a.count())
        dest=base+x['href'].removeprefix('../../../')
        a.click();p.wait_for_url(dest)
        assert p.locator('#'+dest.split('#')[1]).count()==1
        results.append({'width':w,'kind':'return','id':x['id'],'ref':x['ref']})
      p.goto(base+'apendices/medidas/index.html')
      p.locator('#entry-search').fill('beka')
      assert p.locator('.entry-row:visible').count()==1
      p.locator('.entry-row:visible').click()
      p.wait_for_url(base+'apendices/medidas/beka/index.html')
      assert not errors,errors
      p.close()
    browser.close()
finally:server.shutdown()
report={'fase':'RUM-06d.2','modales':sum(r['kind']=='modal' for r in results),'retornos':sum(r['kind']=='return' for r in results),'resoluciones':[390,1440],'resultados':results,'publicacion':False}
(R/'build/rum06b/functional-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RUM-06d FUNCTIONAL OK',report['modales'],report['retornos'])
))
        assert a.count()==1,(x,a.count())
        dest=base+x['href'].removeprefix('../../../')
        a.click();p.wait_for_url(dest)
        assert p.locator('#'+dest.split('#')[1]).count()==1
        results.append({'width':w,'kind':'return','id':x['id'],'ref':x['ref']})
      p.goto(base+'apendices/medidas/index.html')
      p.locator('#entry-search').fill('beka')
      assert p.locator('.entry-row:visible').count()==1
      p.locator('.entry-row:visible').click()
      p.wait_for_url(base+'apendices/medidas/beka/index.html')
      assert not errors,errors
      p.close()
    browser.close()
finally:server.shutdown()
report={'fase':'RUM-06d.2','modales':sum(r['kind']=='modal' for r in results),'retornos':sum(r['kind']=='return' for r in results),'resoluciones':[390,1440],'resultados':results,'publicacion':False}
(R/'build/rum06b/functional-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RUM-06d FUNCTIONAL OK',report['modales'],report['retornos'])
)).nth(i)
        # Note links can be below the reading area; click the actual anchor.
        loc.scroll_into_view_if_needed();loc.click()
        d=p.locator('#entry-dialog')
        d.wait_for(state='visible')
        assert d.locator('#dialog-title').inner_text()==A[x['id']]['title'],(w,x)
        assert d.locator('.eyebrow').inner_text()=='Unidades y medidas'
        assert d.locator('.dialog-text').inner_text()==A[x['id']]['modal_intro']
        full=d.locator('a.button')
        assert full.evaluate('(a)=>a.href')==base+'apendices/'+x['id']+'/index.html'
        d.locator('.close').click()
        assert not d.is_visible()
        assert loc.evaluate('(a)=>a===document.activeElement'),(w,x,'focus')
        results.append({'width':w,'kind':'modal','id':x['id'],'anchor':x['anchor']})
      for x in C['retornos_canonicos']:
        p.goto(base+'apendices/'+x['id']+'/index.html')
        a=p.locator('[data-rum-canonical] a').filter(has_text=x['ref'])
        assert a.count()==1,(x,a.count())
        dest=base+x['href'].removeprefix('../../../')
        a.click();p.wait_for_url(dest)
        assert p.locator('#'+dest.split('#')[1]).count()==1
        results.append({'width':w,'kind':'return','id':x['id'],'ref':x['ref']})
      p.goto(base+'apendices/medidas/index.html')
      p.locator('#entry-search').fill('beka')
      assert p.locator('.entry-row:visible').count()==1
      p.locator('.entry-row:visible').click()
      p.wait_for_url(base+'apendices/medidas/beka/index.html')
      assert not errors,errors
      p.close()
    browser.close()
finally:server.shutdown()
report={'fase':'RUM-06d.2','modales':sum(r['kind']=='modal' for r in results),'retornos':sum(r['kind']=='return' for r in results),'resoluciones':[390,1440],'resultados':results,'publicacion':False}
(R/'build/rum06b/functional-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RUM-06d FUNCTIONAL OK',report['modales'],report['retornos'])
