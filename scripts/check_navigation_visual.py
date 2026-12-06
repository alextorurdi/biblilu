#!/usr/bin/env python3
"""Check all HTML statically, plus representative menus in Chromium."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/nav01'
OUT.mkdir(parents=True,exist_ok=True)
PAGES=['index.html','genesis/index.html','genesis/1/index.html','genesis/25/index.html','apendices/index.html','apendices/animales/alamo/index.html','apendices/tribus/amorreos/index.html','apendices/atlas-pueblos/index.html','apendices/cartografia-detalle/index.html','bibliografia/index.html','articulos/index.html','articulos/nodrizas/index.html','sobre/index.html','assets/genealogias/visor.html','genesis/17/index.html','apendices/materiales/altar/index.html']
LABELS=['Los libros','Apéndices','Bibliografía','Artículos']
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT/'docs')))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
try:
 with sync_playwright() as p:
  browser=p.chromium.launch()
  for width in (1440,390):
   page=browser.new_page(viewport={'width':width,'height':900})
   for i,path in enumerate(PAGES):
    page.goto(base+path,wait_until='domcontentloaded')
    nav=page.locator('nav[aria-label="Principal"]')
    nav.wait_for(state='visible')
    links=nav.locator('a')
    assert links.all_text_contents()==LABELS,(width,path,links.all_text_contents())
    for link in links.all():
     assert link.is_visible(),(width,path)
     box=link.bounding_box()
     assert box and box['x']>=-1 and box['x']+box['width']<=width+1,(width,path,box)
     href=link.evaluate('(a)=>a.href')
     assert page.request.get(href.split('#')[0]).ok,(path,href)
    nav.screenshot(path=str(OUT/f'{width}-{i:02}.png'))
    print('PASS',width,path)
   page.close()
  browser.close()
finally: server.shutdown()
