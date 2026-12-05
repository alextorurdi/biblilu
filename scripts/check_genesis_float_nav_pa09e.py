#!/usr/bin/env python3
"""Check visible floating navigation, layout, and destinations in all scenes."""
import json,shutil,threading,functools
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from renumber_genesis_pa09a import ROOT,SCENES
from restore_genesis_float_nav_pa09e import expected
def check_navigation(page,path):
    i=SCENES.index(path)
    nav=page.locator('nav.scene-float-nav')
    assert nav.count()==1 and nav.is_visible(),path
    assert nav.locator('a').evaluate_all("(a)=>a.map(x=>x.getAttribute('href'))")==expected(i),path
    result=nav.evaluate("""n=>{const r=n.getBoundingClientRect(),c=getComputedStyle(n);return {fixed:c.position==='fixed',left:r.left,right:r.right,top:r.top,bottom:r.bottom,width:innerWidth,height:innerHeight,links:[...n.querySelectorAll('a')].map(a=>{const b=a.getBoundingClientRect(),hit=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2);return {left:b.left,right:b.right,top:b.top,bottom:b.bottom,width:b.width,height:b.height,hit:!!hit&&a.contains(hit),visible:getComputedStyle(a).visibility==='visible',overflow:a.scrollWidth>a.clientWidth+2}})}}""")
    assert result['fixed'] and result['left']>=-1 and result['right']<=result['width']+1 and result['top']>=0 and 0<=result['height']-result['bottom']<=50,(path,result)
    for x in result['links']:
        assert x['hit'] and x['visible'] and not x['overflow'] and x['width']>0 and x['height']>=40 and x['left']>=result['left']-1 and x['right']<=result['right']+1,(path,result)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),path
    return result
def local():
    out=ROOT/'build/pa09e-visual';out.mkdir(parents=True,exist_ok=True)
    handler=functools.partial(SimpleHTTPRequestHandler,directory=str(ROOT/'docs'))
    server=ThreadingHTTPServer(('127.0.0.1',0),handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}/'
    report={}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
        for w,h in [(1280,900),(390,844),(320,700)]:
            page=browser.new_page(viewport={'width':w,'height':h})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            count=0
            for path in SCENES:
                r=page.goto(base+path,wait_until='load');assert r.status==200,path
                check_navigation(page,path)
                page.evaluate('window.scrollTo(0,document.documentElement.scrollHeight/2)')
                page.wait_for_timeout(100)
                result=check_navigation(page,path);count+=len(result['links'])
                if path in ('genesis/24/index.html','genesis/25/index.html','genesis/25-19/index.html','genesis/50/index.html'):
                    page.locator('.scene-float-nav').screenshot(path=str(out/(str(w)+'-barra-'+path.split('/')[1]+'.png')))
            page.goto(base+SCENES[14])
            page.locator('.scene-float-nav a[href="../25/index.html"]').click();assert page.url.endswith('/genesis/25/index.html')
            page.locator('.scene-float-nav a[href="../24/index.html"]').click();assert page.url.endswith('/genesis/24/index.html')
            page.locator('.scene-float-nav a[href="../index.html"]').click();assert page.url.endswith('/genesis/index.html')
            assert not errors,errors
            report[str(w)]={'escenas':34,'barras_visibles':34,'enlaces':count,'transiciones_verificadas':3,'errores_js':0}
            page.close()
        browser.close()
    server.shutdown()
    (out/'visual.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('PA-09e VISUAL',json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':local()
