#!/usr/bin/env python3
"""HOM-06d.2: real scene triggers, editorial precedence, notes and related-card routes."""
import json, functools, threading
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urljoin, urlsplit
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]; D=R/'docs'; E=R/'editorial/hom-menciones'
OUT=R/'build/hom06d'; OUT.mkdir(parents=True,exist_ok=True)
def load(p):return json.loads(p.read_text(encoding='utf-8'))
models=load(D/'assets/entries.json')
source={x['id']:x for x in load(R/'data/entries.json')}
cats={'tribus','materiales','objetos','animales'}
triggers={}
for path in load(E/'hom00-inventario.json')['escenas']:
    h=BeautifulSoup((R/path).read_text(encoding='utf-8'),'html.parser')
    for section in h.select('.verse-inline[id^=gn-],li[id^=fn-]'):
        for a in section.select('a[data-entry]'):
            id=a['data-entry']
            if id.split('/')[0] in cats:
                triggers.setdefault(id,(path.removeprefix('docs/'),section['id'],id,' '.join(a.get_text().split())))
assert triggers and all(id in models for id in triggers),set(triggers)-models.keys()
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(D)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
report={'real_modal_triggers':[],'priority':[],'relations':[],'notes_ladano':[],'returns_ladano':[],'js_errors':[]}
def go(page,path):
    response=page.goto(base+path,wait_until='domcontentloaded')
    assert response and response.ok,(path,response)
def reveal(a):
    a.evaluate("(a)=>{for(let p=a.parentElement;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true}")
def modal(page,path,anchor,id,label):
    go(page,path)
    note=anchor.startswith('fn-')
    if note:
        marker=page.locator(f'a[data-note="{anchor[3:]}"]').first
        assert marker.count(),(path,anchor)
        marker.click()
        nd=page.locator('#note-dialog');nd.wait_for(state='visible')
        assert nd.locator('#note-dialog-title').inner_text()=='Nota '+anchor[3:]
        parent=nd
    else:parent=page.locator('#'+anchor)
    a=parent.locator(f'a[data-entry="{id}"]').filter(has_text=label).first
    assert a.count() and ' '.join(a.inner_text().split())==label,(path,anchor,id,label)
    href=a.get_attribute('href')
    a.click()
    d=page.locator('#entry-dialog');d.wait_for(state='visible')
    x=models[id]; model=next((x[k] for k in ('instrument_modal','living_modal','object_modal','material_modal','tribe_modal') if k in x),None)
    title=d.locator('#dialog-title').evaluate('(n)=>n.firstChild.textContent')
    assert title==(model['name'] if model else x['title']),(id,title)
    link=d.locator('a.button')
    target='apendices/'+model['canonical']+'/index.html' if model else urlsplit(urljoin(page.url,href)).path.lstrip('/')
    assert urlsplit(urljoin(page.url,link.get_attribute('href'))).path.lstrip('/')==target,(id,target)
    assert d.locator('.dialog-text').count()>=1
    assert d.evaluate('(d)=>document.activeElement===d.querySelector(".close")'),id
    d.locator('.close').click();d.wait_for(state='hidden')
    if note:
        nd.locator('.close').click();nd.wait_for(state='hidden')
    return target
priority=[
 ('genesis/14/index.html','gn-14-13','onomastico/abraham','Abram el hebreo'),
 ('genesis/14/index.html','gn-14-13','onomastico/mamre','Mamre el amorreo'),
 ('genesis/16/index.html','gn-16-3','onomastico/agar','Agar, su sierva egipcia'),
 ('genesis/11-10/index.html','gn-11-28','lugares/ur-de-los-caldeos','Ur de los caldeos'),
 ('genesis/20/index.html','gn-23-10','onomastico/efron','Efrón el hitita'),
 ('genesis/47-27/index.html','gn-49-24','onomastico/jacob','Israel')]
priority += [('genesis/20/index.html','gn-23-'+str(n),'tribus/heteo','hijos de Het') for n in (3,5,7,10,16,18,20)]
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        page=browser.new_page(viewport={'width':1440,'height':900})
        page.set_default_timeout(10000)
        page.on('pageerror',lambda e:report['js_errors'].append(str(e)))
        for id,case in sorted(triggers.items()):
            target=modal(page,*case)
            report['real_modal_triggers'].append({'id':id,'scene':case[0],'anchor':case[1],'target':target})
        for case in priority:
            report['priority'].append({'case':case,'target':modal(page,*case)})
        for path,anchor,num in [('genesis/37/index.html','gn-37-25',217),('genesis/41-46/index.html','gn-43-11',238)]:
            go(page,path)
            assert page.locator(f'#{anchor} a[data-note="{num}"]').count()==1
            report['notes_ladano'].append({'note':num,'target':modal(page,path,f'fn-{num}','materiales/ladano','ládano')})
            go(page,'apendices/materiales/ladano/index.html')
            a=page.locator(f'a[data-p6-backref="{anchor}"]').first
            assert a.count()
            reveal(a);a.click()
            page.wait_for_url(base+path+'#'+anchor)
            assert page.locator('#'+anchor).count()==1
            report['returns_ladano'].append(anchor)
        for row in load(E/'hom06a-relaciones.json')['filas']:
            i,t=row['origen'],row['destino']
            go(page,'apendices/'+i+'/index.html')
            a=page.locator(f'a[href="../../../apendices/{t}/index.html"]').first
            assert a.count(),(i,t)
            reveal(a);a.click()
            target=base+'apendices/'+t+'/index.html'
            canonical=base+'apendices/'+source[t].get('canonical',t)+'/index.html'
            page.wait_for_url(lambda u:u in (target,canonical))
            assert page.locator('h1').count()>=1,(i,t,page.url)
            report['relations'].append({'origin':i,'destination':t,'actual':page.url.removeprefix(base)})
        go(page,'apendices/tribus/amorreo/index.html')
        page.wait_for_url(base+'apendices/tribus/amorreos/index.html')
        report['amorreo_redirect']=True
        assert not report['js_errors'],report['js_errors']
        browser.close()
finally:
    server.shutdown()
    (OUT/'functional.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:len(v) if isinstance(v,list) else v for k,v in report.items()},ensure_ascii=False,indent=2))
