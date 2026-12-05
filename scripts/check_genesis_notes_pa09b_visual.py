#!/usr/bin/env python3
"""PA-09b: test of real computed style and note layout at two viewport widths."""
import json,re,sys,shutil,threading,functools,os
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from renumber_genesis_pa09a import ROOT,SCENES
from fix_genesis_note_margins_pa09d import OVERLAY as MARGINS
def check_visual(page,path,out=None):
    notes=page.locator('li[id^="fn-"]')
    count=notes.count()
    if not count:
        assert page.locator('section.genesis-notes').count()==0,path
        return {'notas':0}
    section=page.locator('section.genesis-notes')
    assert section.count()==1 and section.locator('h2').inner_text()=='Notas del editor',path
    result=section.evaluate("""s=>{const ol=s.querySelector(':scope > ol');const heading=s.querySelector(':scope > h2');const items=[...ol.children];const css=e=>getComputedStyle(e);const h=css(heading);return {heading:[h.fontFamily,h.fontSize,h.lineHeight,h.fontWeight],list:css(ol).listStyleType,indent:css(ol).paddingInlineStart,items:items.map(x=>{const n=x.querySelector(':scope > b'),d=x.querySelector(':scope > div'),c=css(x),a=css(n),b=css(d),r=x.getBoundingClientRect(),nr=n.getBoundingClientRect(),dr=d.getBoundingClientRect();return {id:x.id,num:n.textContent.trim(),marker:getComputedStyle(x,'::marker').content,list:c.listStyleType,display:c.display,font:[c.fontFamily,c.fontSize,c.lineHeight,c.marginBottom,c.paddingInlineStart],number:[a.fontFamily,a.fontSize,a.fontWeight],body:[b.fontFamily,b.fontSize,b.lineHeight],fits:nr.left>=r.left-1&&dr.left>=r.left-1&&dr.right<=r.right+1,visible:r.width>0&&r.height>0,overflow:x.scrollWidth>x.clientWidth+2}})}}""")
    assert result['list']=='none' and result['indent']=='0px',(path,result)
    assert len(result['items'])==count,path
    first=result['items'][0]
    for x in result['items']:
        assert x['id']=='fn-'+x['num'] and x['marker']=='none' and x['list']=='none',(path,x)
        assert x['display'] in ('block','grid') and x['fits'] and x['visible'] and not x['overflow'],(path,x)
        assert x['font']==first['font'] and x['number']==first['number'] and x['body']==first['body'],(path,x)
    margin=None
    if MARGINS.is_file():
        margin=section.evaluate("""s=>{const r=s.getBoundingClientRect(),h=s.querySelector('h2').getBoundingClientRect(),o=s.querySelector('ol').getBoundingClientRect(),l=document.querySelector('.reading-layout'),lr=l.getBoundingClientRect(),c=getComputedStyle(l);return {width:innerWidth,left:r.left,right:innerWidth-r.right,heading:h.left,list:o.left,standalone:s.parentElement.tagName==='MAIN',readingLeft:lr.left+parseFloat(c.paddingLeft),readingRight:innerWidth-lr.right+parseFloat(c.paddingRight)}}""")
        assert abs(margin['left']-margin['heading'])<=1 and abs(margin['left']-margin['list'])<=1,(path,margin)
        if margin['width']<=850:
            assert margin['left']>=margin['width']*.04 and margin['right']>=margin['width']*.04,(path,margin)
            if margin['standalone']:
                assert abs(margin['left']-margin['readingLeft'])<=2 and abs(margin['right']-margin['readingRight'])<=2,(path,margin)
        elif margin['standalone']:
            assert margin['left']>=margin['width']*.045 and margin['right']>=margin['width']*.045,(path,margin)
    signature={k:first[k] for k in ('font','number','body','display')}
    signature['heading']=result['heading']
    if out and path in ('genesis/1/index.html','genesis/10/index.html','genesis/11/index.html','genesis/24/index.html','genesis/25-19/index.html','genesis/50/index.html'):
        # Screenshot the actual notes rather than the top of the scene.
        section.locator('h2').scroll_into_view_if_needed()
        page.evaluate("window.scrollTo(0,document.querySelector('.genesis-notes').getBoundingClientRect().top+scrollY-20)")
        page.screenshot(path=str(out/(str(page.viewport_size['width'])+'-notas-'+path.split('/')[1]+'.png')),animations='disabled')
    return {'notas':count,'estilo':signature,'numeros_automaticos':0,**({'margenes':margin} if margin is not None else {})}
def local():
    out=ROOT/'build/pa09b-visual';out.mkdir(parents=True,exist_ok=True)
    handler=functools.partial(SimpleHTTPRequestHandler,directory=str(ROOT/'docs'))
    server=ThreadingHTTPServer(('127.0.0.1',0),handler);threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}/'
    report={}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
        for w,h in [(1280,900),(390,844)]:
            page=browser.new_page(viewport={'width':w,'height':h})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            rows=[]
            for path in SCENES:
                r=page.goto(base+path,wait_until='load');assert r.status==200,path
                rows.append(check_visual(page,path,out))
            assert sum(x['notas'] for x in rows)==260 and sum(bool(x['notas']) for x in rows)==33
            sigs=[x['estilo'] for x in rows if x['notas']]
            assert all(x==sigs[0] for x in sigs),(w,sigs)
            assert not errors,errors
            report[str(w)]={'escenas':34,'con_notas':33,'notas':260,'estilo':sigs[0],'numeros_automaticos':0,'errores_js':0}
            if MARGINS.is_file():report[str(w)]['margenes']=[{'ruta':p,**x['margenes']} for p,x in zip(SCENES,rows) if 'margenes' in x]
            page.close()
        browser.close()
    server.shutdown()
    (out/'visual.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('PA-09b VISUAL',json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':local()
