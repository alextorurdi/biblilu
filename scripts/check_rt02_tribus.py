#!/usr/bin/env python3
"""RT-02 closure: verify every indexed entry and prepare RT-03 inventory."""
import re,json,hashlib,functools,shutil,threading,subprocess
from pathlib import Path
from urllib.parse import urlsplit,unquote
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'docs'
BASE=SITE/'apendices/tribus'
OUT=ROOT/'build/rt02-control';OUT.mkdir(parents=True,exist_ok=True)
ORDER=['Hechos bíblicos','Identificación','Cultura','Etimología','Referencias','Bibliografía de apoyo','Fichas relacionadas','Artículos relacionados']
ROW=re.compile(r'<a class="entry-row tribus"[^>]*href="([^"]+)"[^>]*><strong>([\s\S]*?)</strong>')
ANCHOR=re.compile(r'<a\b[^>]*href="([^"]+)"[^>]*>')
REFLINK=re.compile(r'<a\b[^>]*href="([^"]*#gn-\d+-\d+)"[^>]*>')
rows=ROW.findall((BASE/'index.html').read_text(encoding='utf-8'))
assert len(rows)==len(set(x[0] for x in rows))==46
inventory=[];issues=[];verified=set()
for route,label in rows:
    p=BASE/route;s=p.read_text(encoding='utf-8')
    name=re.sub(r'<small[\s\S]*?</small>','',label).strip()
    t=re.search(r'<em>(.*?)</em>',label)
    alias=not bool(t)
    h=re.search(r'<h1>([\s\S]*?)</h1>',s)[1]
    assert h==(name+f'<span class="tribe-title-secondary">{t[1]}</span>' if t else name),(route,h)
    heads=re.findall(r'<h2[^>]*>([\s\S]*?)</h2>',s)
    assert all(x in ORDER for x in heads) and len(heads)==len(set(heads)),(route,heads)
    assert heads==sorted(heads,key=ORDER.index),(route,heads)
    assert not re.search(r'class="(?:p6-backlinks|backlinks)"',s),route
    if alias:
        assert not heads and name in ('Hebreos','Israel') and '/tribus/israelitas/index.html' in s,route
    else:
        assert 'Referencias' in heads and 'assets/atlas/atlas.css' in s,route
        ref=re.search(r'<h2>Referencias</h2>((?:<p>[\s\S]*?</p>)+)',s)
        assert ref,route
        links=REFLINK.findall(ref[1]);assert len(links)==len(set(links)),route
    old=subprocess.check_output(['git','show','48a0b5480fe36d775817e5957a9ab7b6c5ff307d:'+p.relative_to(ROOT).as_posix()]).decode()
    assert set(ANCHOR.findall(old))<=set(ANCHOR.findall(s)),(route,'lost link destinations')
    for href in set(ANCHOR.findall(s)):
        u=urlsplit(href)
        if u.scheme or u.netloc:continue
        dest=(p.parent/unquote(u.path)).resolve() if u.path else p
        if dest.is_dir():dest=dest/'index.html'
        key=(str(dest),u.fragment)
        if key in verified:continue
        verified.add(key)
        if not dest.is_file():issues.append({'ruta':route,'href':href,'tipo':'archivo ausente'})
        elif u.fragment and dest.suffix=='.html':
            content=dest.read_text(encoding='utf-8')
            if not re.search(r'\bid=["\']'+re.escape(unquote(u.fragment))+r'["\']',content) and '=' not in u.fragment:
                issues.append({'ruta':route,'href':href,'tipo':'ancla ausente'})
    inventory.append({'ruta':route,'nombre':name,'remision':alias,'apartados':heads,'faltantes':[] if alias else [x for x in ORDER[:5] if x not in heads],'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
assert sum(x['remision'] for x in inventory)==2
assert sum('Referencias' in x['apartados'] for x in inventory)==44
# Preserve any pre-existing broken link as an RT-05 finding, not a new structural regression.
for x in issues:
    old=subprocess.check_output(['git','show','48a0b5480fe36d775817e5957a9ab7b6c5ff307d:docs/apendices/tribus/'+x['ruta']]).decode()
    assert x['href'] in ANCHOR.findall(old),x
handler=functools.partial(SimpleHTTPRequestHandler,directory=str(SITE))
server=ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/apendices/tribus/'
visual={}
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
    for w,h in [(1280,900),(390,844),(320,700)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        checked=0;signatures=[]
        for x in inventory:
            r=page.goto(base+x['ruta'],wait_until='load');assert r.status==200,x
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(w,x['ruta'])
            title=page.locator('article.entry h1')
            assert title.count()==1 and title.is_visible(),x
            assert page.locator('main h2').all_inner_texts()==x['apartados'],(w,x)
            if not x['remision']:
                secondary=title.locator('.tribe-title-secondary')
                assert secondary.count()==1 and secondary.is_visible(),x
                style=secondary.evaluate("""s=>{let c=getComputedStyle(s),r=s.getBoundingClientRect();return {display:c.display,font:c.fontFamily,style:c.fontStyle,size:c.fontSize,color:c.color,left:r.left,right:r.right}}""")
                assert style['display']=='block' and style['style']=='italic' and style['left']>=-1 and style['right']<=w+1,(w,x['ruta'],style)
                signatures.append(tuple(style[k] for k in ('display','font','style','size','color')))
                ref=page.get_by_role('heading',name='Referencias',exact=True)
                assert ref.count()==1 and ref.is_visible(),x
                checked+=1
            if x['ruta'] in ('caldeos/index.html','edomitas/index.html','araceo/index.html','amalecitas/index.html','ceneos/index.html','israel/index.html'):
                page.screenshot(path=str(OUT/f"{w}-{x['ruta'].split('/')[0]}.png"),full_page=False,animations='disabled')
        assert len(set(signatures))==1,(w,set(signatures))
        assert not errors,errors
        visual[str(w)]={'entradas':46,'encabezados_uniformes':checked,'referencias_unicas':checked,'desbordamientos':0,'errores_js':0}
        page.close()
    browser.close()
server.shutdown()
report={'fase':'RT-02','fichas':inventory,'visual':visual,'destinos_revisados':len(verified),'incidencias_previas_RT05':issues}
(OUT/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('RT-02 CONTROL',json.dumps({'visual':visual,'destinos_revisados':len(verified),'incidencias_previas_RT05':issues,'faltantes':[{ 'nombre':x['nombre'],'apartados':x['faltantes']} for x in inventory if x['faltantes']]},ensure_ascii=False),flush=True)
