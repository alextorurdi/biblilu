#!/usr/bin/env python3
"""RO-04a: graphical inventory and actual image decoding, without content changes."""
import json, hashlib, functools, threading
from pathlib import Path
from urllib.parse import urlsplit,unquote
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'
DIR=DOCS/'apendices/objetos'
OUT=ROOT/'build/ro04a-control'
OUT.mkdir(parents=True,exist_ok=True)
def soup(p):return BeautifulSoup(p.read_text(),'html.parser')
idx=soup(DIR/'index.html')
rows=idx.select('.entry-row.objetos')
assert len(rows)==36
report=[]
for row in rows:
    p=DIR/row['href']; doc=soup(p); images=[]
    for im in doc.select('img'):
        f=im.find_parent('figure'); cap=f.find('figcaption') if f else None
        src=im.get('src',''); u=urlsplit(src)
        item={'src':src,'alt':im.get('alt'),'caption':cap.get_text(' ',strip=True) if cap else None,'links':[a['href'] for a in f.select('a[href]')] if f else [],'class':f.get('class',[]) if f else [],'external':bool(u.scheme or u.netloc)}
        if not item['external']:
            q=(p.parent/unquote(u.path)).resolve()
            item.update(exists=q.is_file(),path=str(q.relative_to(DOCS)))
            if q.is_file():
                item.update(bytes=q.stat().st_size,sha256=hashlib.sha256(q.read_bytes()).hexdigest())
        images.append(item)
    report.append({'slug':row['href'].split('/')[0],'href':row['href'],'icon':bool(row.select('.object-index-mark')),'images':images})
assert sum(len(x['images']) for x in report)==35
assert sum(bool(x['images']) for x in report)==33
assert sum(x['icon'] for x in report)==7
(OUT/'inventory.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(SimpleHTTPRequestHandler,directory=str(DOCS)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/apendices/objetos/'
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1280,'height':900})
    for row in report:
        page.goto(base+row['href'],wait_until='domcontentloaded',timeout=30000)
        page.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')")
        for k,item in enumerate(row['images']):
            try:
                result=page.locator('img').nth(k).evaluate("""async i=>{let error=null;try{await Promise.race([i.decode(),new Promise((_,r)=>setTimeout(()=>r(new Error('decode timeout')),12000))])}catch(e){error=String(e)}return {loaded:i.complete&&i.naturalWidth>0&&i.naturalHeight>0,width:i.naturalWidth,height:i.naturalHeight,error}}""")
                item['browser']=result
            except Exception as e:item['browser']={'loaded':False,'error':str(e)}
        print('RO-04a',row['slug'],json.dumps([{'src':i['src'],'browser':i.get('browser')} for i in row['images']],ensure_ascii=False),flush=True)
    browser.close()
server.shutdown()
(OUT/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
imgs=[i for r in report for i in r['images']]
print('RO-04a SUMMARY',json.dumps({'fichas':len(report),'imagenes':len(imgs),'locales':sum(not i['external'] for i in imgs),'externas':sum(i['external'] for i in imgs),'locales_existentes':sum(i.get('exists',False) for i in imgs),'cargadas':sum(i['browser']['loaded'] for i in imgs),'fallos':[{'src':i['src'],'browser':i['browser']} for i in imgs if not i['browser']['loaded']]},ensure_ascii=False),flush=True)
