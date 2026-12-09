#!/usr/bin/env python3
"""RIM-04d: independent complete graphical audit, evidence captures."""
import functools,hashlib,io,json,re,subprocess,threading,xml.etree.ElementTree as ET
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from bs4 import BeautifulSoup
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]; D=R/'docs'; E=R/'editorial/rim-instrumentos/rim04d-evidencias'; O=R/'build/rim04d'
BASE='44b2e5368c60b8957a006a296a7001e0ba9fe7ea'
PUBLIC='dd65f0018e8c5acdde1c3a752192bdf93c5b03e3'
rec={x['id']:x for x in json.loads((R/'editorial/rim-instrumentos/rim04c-recursos.json').read_text())['recursos']}
expected={'kinnor':['K0','K1'],'tof':['T0','T1'],'ugab':['U0','U2']}
def git(*a):return subprocess.check_output(['git',*a],cwd=R)
def same(path,ref=BASE):return (R/path).read_bytes()==git('show',ref+':'+path)
assert set(rec)==set(sum(expected.values(),[]))
assert all(same(p) for p in ['docs/apendices/instrumentos/index.html','docs/assets/instrumentos.svg','docs/genesis/4/index.html','docs/genesis/30-25/index.html','data/genesis_1_24_bes.json','data/genesis_25_50_bes.json','data/bibliography_apa7.json','docs/bibliografia/index.html'])
for code,x in rec.items():
    p=R/x['archivo'];b=p.read_bytes()
    assert hashlib.sha256(b).hexdigest()==x['sha256_local'] and len(b)==x['bytes_local']
    if code in ['K0','T0','U0']:assert same(x['archivo'],PUBLIC)
    if p.suffix=='.svg':
        el=ET.fromstring(b)
        assert el.tag.endswith('svg') and el.get('viewBox')
        group=re.search(r'<g\b[\s\S]*?</g>',b.decode()).group()
        assert group in (D/'assets/instrumentos.svg').read_text()
    else:
        with Image.open(p) as im:
            im.load()
            assert list(im.size)==x['dimensiones_local']
            if code!='T0':
                assert im.format=='WEBP' and max(im.size)<=1600
                assert all(a<=b for a,b in zip(im.size,x['dimensiones_original']))
                assert x['licencia']=='CC0' and x['inventario'] in x['pie_aprobado']
assert rec['T0']['sha256_local']=='48249ad1a231188f0c86c850f87b5d8f342615aa4c9e909109d2507ca6f8bddf'
def strip(s):
    s=re.sub(r'<div class="p5-imagenes"[^>]*><figure\b[\s\S]*?</figure></div>','',s)
    return re.sub(r'<figure\b[\s\S]*?</figure>','',s)
for slug,codes in expected.items():
    p=D/'apendices/instrumentos'/slug/'index.html';s=p.read_text()
    assert strip(s)==strip(git('show',BASE+':'+str(p.relative_to(R))).decode())
    doc=BeautifulSoup(s,'html.parser');fs=doc.select('article figure')
    assert [f['data-rim04'] for f in fs]==codes
    assert doc.select_one('.entry-body').find(recursive=False)==fs[0]
    assert fs[1].find_previous_sibling('h2').get_text(strip=True)=='Características y usos'
    for f in fs:
        x=rec[f['data-rim04']]
        assert f.img['alt']==x['alt'] and f.a['href']==f.img['src']
        assert x['pie_aprobado'] in f.figcaption.get_text()
        assert (p.parent/f.img['src']).resolve()==(R/x['archivo']).resolve()
        assert f.a['aria-label'].startswith('Ampliar imagen:') and f.a['target']=='_blank'
        assert f.img['loading']=='lazy' and f.img['decoding']=='async'
        if x.get('licencia_url'):
            assert {x['licencia_url'],x['fuente']}<={a['href'] for a in f.figcaption.select('a[href]')}
        if x.get('dimensiones_local'):assert [int(f.img['width']),int(f.img['height'])]==x['dimensiones_local']
    assert len(doc.select('nav[aria-label="Principal"] a'))==4
diff=set(git('diff','--name-only',BASE,'--','docs','data').decode().splitlines())
assert diff=={f'docs/apendices/instrumentos/{s}/index.html' for s in expected}|{rec[c]['archivo'] for c in ['K1','T1','U2']}
print('RIM04D STATIC OK: 6 hashes, 3 originals, 2 SVG groups, 6 credits, 3 pages, index, matrix, scenes and BES preserved',flush=True)
E.mkdir(parents=True,exist_ok=True);O.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(D)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
report={}
def sheet(items,path,maxw,maxh,columns):
    tiles=[]
    for label,b in items:
        im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((maxw,maxh))
        tile=Image.new('RGB',(maxw+20,maxh+40),'white')
        ImageDraw.Draw(tile).text((10,8),label,fill='black')
        tile.paste(im,((tile.width-im.width)//2,30))
        tiles.append(tile)
    out=Image.new('RGB',(tiles[0].width*columns,tiles[0].height*((len(tiles)+columns-1)//columns)),'#eeeeee')
    for i,t in enumerate(tiles):out.paste(t,((i%columns)*t.width,(i//columns)*t.height))
    out.save(path,'WEBP',quality=82,method=6)
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    for w,h in [(320,700),(390,844),(1280,900)]:
        context=browser.new_context(viewport={'width':w,'height':h})
        page=context.new_page();errors=[];http=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        context.on('response',lambda r:http.append([r.url,r.status]) if r.url.startswith(url) and r.status>=400 else None)
        assert page.goto(url+'apendices/instrumentos/index.html').status==200
        assert page.locator('.instrument-index-mark').count()==3
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
        idx=page.screenshot(animations='disabled')
        full=[];figshots=[];details=[];zooms=0
        for slug,codes in expected.items():
            assert page.goto(url+'apendices/instrumentos/'+slug+'/index.html').status==200
            assert page.locator('article figure').count()==2
            assert page.locator('nav[aria-label="Principal"] a').count()==4
            for code in codes:
                f=page.locator('figure[data-rim04="'+code+'"]');im=f.locator('img')
                im.scroll_into_view_if_needed();im.evaluate('(i)=>i.decode()')
                a=f.locator('a.instrument-photo-view')
                geom=f.evaluate("""f=>{const i=f.querySelector('img'),c=f.querySelector('figcaption'),r=i.getBoundingClientRect(),q=c.getBoundingClientRect(),s=getComputedStyle(i);return {natural:[i.naturalWidth,i.naturalHeight],img:[r.width,r.height],caption:[q.width,q.height],inside:r.left>=-1&&r.right<=innerWidth+1&&q.left>=-1&&q.right<=innerWidth+1,captionBelow:q.top>=r.bottom-1,fit:s.objectFit,overflow:f.scrollWidth>f.clientWidth+2}}""")
                assert min(geom['natural'])>0 and min(geom['img'])>0 and min(geom['caption'])>0 and geom['inside'] and geom['captionBelow'] and not geom['overflow'] and geom['fit']=='contain',(code,w,geom)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(slug,w)
                figshots.append((code+' / '+slug,f.screenshot(animations='disabled')))
                a.focus();assert a.evaluate('(a)=>document.activeElement===a')
                with page.expect_popup() as pop:a.press('Enter')
                pp=pop.value;pp.wait_for_load_state('load')
                assert pp.url==url+rec[code]['archivo'].removeprefix('docs/')
                assert pp.locator('img').count() or pp.locator('svg').count()
                pp.close();zooms+=1
                details.append({'id':code,**geom})
            page.evaluate('window.scrollTo(0,0)')
            shot=page.screenshot(path=str(O/f'{w}-{slug}.png'),full_page=True,animations='disabled')
            full.append((slug,shot))
        assert not errors and not http,(errors,http)
        sheet(figshots+[('Indice',idx)],E/f'figuras-{w}.webp',380,650,2)
        sheet(full,E/f'paginas-{w}.webp',380,1350,3)
        report[str(w)]={'fichas':3,'figuras':6,'ampliaciones_teclado':zooms,'iconos':3,'nav_fichas':12,'errores_js':0,'errores_http_locales':0,'desbordamientos':0,'geometria':details}
        print('RIM04D BROWSER',w,json.dumps({k:v for k,v in report[str(w)].items() if k!='geometria'}),flush=True)
        context.close()
    browser.close()
server.shutdown()
(O/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
(E/'geometria.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RIM04D OK',flush=True)
