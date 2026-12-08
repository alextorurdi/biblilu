#!/usr/bin/env python3
"""RSV-04d: browser-based validation at 320, 390 and 1280 px."""
import functools,threading,json,re
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];D=R/'docs';OUT=R/'build/rsv04d';OUT.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(D)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
alias={'almendra','asno-montes','becerro','burro','carnero','cordero','matorral','palomino','vaca','vina'}
report={};failures=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    for w,h in [(320,700),(390,844),(1280,900)]:
        page=browser.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
        errors=[];http=[];remote=[];issues=[];count=0;returns=0;shots=0;layouts=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('response',lambda r:http.append([r.status,r.url]) if r.status>=400 else None)
        def route(r):
            if r.request.url.startswith(base):r.continue_()
            else:remote.append(r.request.url);r.abort()
        page.route('**/*',route)
        page.goto(base+'apendices/animales/index.html',wait_until='load')
        rows=page.locator('a.entry-row.animales');assert rows.count()==46
        assert page.locator('.living-index-mark').count()==45
        assert page.locator('a[href="nefilim/index.html"] .living-index-mark').count()==0
        paths=[x.get_attribute('href') for x in rows.all()]
        page.screenshot(path=str(OUT/f'{w}-indice.png'));shots+=1
        for path in paths:
            slug=path.split('/')[0];url=base+'apendices/animales/'+path
            page.goto(url,wait_until='load')
            assert page.locator('nav[aria-label="Principal"] a').count()==4,slug
            ims=page.locator('article img')
            assert ims.count()==(0 if slug in alias|{'nefilim'} else 2 if slug=='alamo' else 1),slug
            for i in range(ims.count()):
                im=ims.nth(i);im.scroll_into_view_if_needed();im.evaluate("(i)=>{i.loading='eager'}");im.evaluate("(i)=>i.decode()")
                size=im.evaluate("""i=>{const r=i.getBoundingClientRect(),s=getComputedStyle(i);return {natural:[i.naturalWidth,i.naturalHeight],display:[r.width,r.height],left:r.left,right:r.right,fit:s.objectFit,complete:i.complete,doc:document.documentElement.scrollWidth,viewport:innerWidth}}""")
                assert size['complete'] and min(size['natural'])>0 and min(size['display'])>0,(w,slug,size)
                ratio=abs(size['display'][0]/size['display'][1]/(size['natural'][0]/size['natural'][1])-1)
                if size['left']<-1 or size['right']>w+1 or size['doc']>w+2:issues.append({'slug':slug,'img':i,'tipo':'overflow','size':size})
                if ratio>.02:issues.append({'slug':slug,'img':i,'tipo':'proporcion_caja','ratio':round(ratio,3),'fit':size['fit']})
                fig=im.locator('xpath=ancestor::figure');cap=fig.locator('figcaption')
                assert cap.is_visible() and cap.inner_text().strip(),(slug,i)
                if cap.evaluate('(e)=>e.scrollWidth>e.clientWidth+2'):issues.append({'slug':slug,'img':i,'tipo':'pie_desbordado'})
                fs=cap.evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)')
                assert fs>=12,(slug,fs)
                fig.screenshot(path=str(OUT/f'{w}-{slug}-{i+1}.png'));shots+=1
                href=im.locator('xpath=parent::a').get_attribute('href')
                im.locator('xpath=parent::a').click()
                page.wait_for_url('**/'+href.split('/')[-1]);assert page.url.endswith('.webp')
                assert page.locator('img').first.evaluate('(i)=>i.naturalWidth>0'),(slug,'ampliacion')
                page.go_back(wait_until='load');assert page.url==url
                count+=1;returns+=1;layouts.append({'ficha':slug,'n':i+1,'size':size,'caption_font_px':fs})
            if page.evaluate('document.documentElement.scrollWidth>innerWidth+2'):issues.append({'slug':slug,'tipo':'pagina_desbordada'})
        assert count==36 and returns==36 and shots==37
        report[str(w)]={'fichas':46,'imagenes':count,'ampliacion_y_regreso':returns,'capturas':shots,'incidencias':issues,'errores_js':errors,'errores_http':http,'solicitudes_externas':remote,'layout':layouts}
        print('RSV04D VISUAL',json.dumps({'ancho':w,**{k:v for k,v in report[str(w)].items() if k!='layout'}},ensure_ascii=False),flush=True)
        if issues or errors or http or remote:failures.append(w)
        page.close()
    browser.close()
server.shutdown()
(OUT/'visual.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
assert not failures,failures
