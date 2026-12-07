#!/usr/bin/env python3
"""RO-05c independent candidate checks."""
import json,threading,functools,subprocess
from pathlib import Path
from urllib.parse import urlsplit,unquote
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs';DIR=DOCS/'apendices/objetos';OUT=ROOT/'build/ro05c-integrado-control'
OUT.mkdir(exist_ok=True,parents=True)
def soup(h):return BeautifulSoup(h,'html.parser')
def old(p):return soup(subprocess.check_output(['git','show','HEAD:'+p.relative_to(ROOT).as_posix()],cwd=ROOT,text=True))
data=json.loads((ROOT/'data/bibliography_apa7.json').read_text())
b=soup((DOCS/'bibliografia/index.html').read_text())
articles={a['id']:a for a in b.select('article.bib-item[id]')}
assert len(articles)==len(data['entries'])==data['total']==299
assert set(articles)=={e['id'] for e in data['entries']}
index=soup((DIR/'index.html').read_text());rows=index.select('.entry-row.objetos')
assert len(rows)==36 and len(index.select('.object-index-mark'))==36
refs=0;returns=0;imgs=0;targets=set();used=set();bad=[]
for row in rows:
    p=DIR/row['href'];s=soup(p.read_text());before=old(p)
    for selector in ['figure','h1','details.p6-backlinks','nav[aria-label="Principal"]']:
        assert [str(x) for x in s.select(selector)]==[str(x) for x in before.select(selector)],(p,selector)
    h2=[x.get_text(strip=True) for x in s.select('h2')]
    assert h2==[x.get_text(strip=True) for x in before.select('h2')],p
    header=next(x for x in s.select('h2') if x.get_text(strip=True)=='Bibliografía de apoyo')
    links=header.find_next_sibling('ul').select('a[href]');assert links,p
    support_ids={urlsplit(a['href']).fragment for a in links}
    assert len(support_ids)==len(links)
    for a in s.select('a[href]'):
        u=urlsplit(a['href'])
        if u.path.endswith('bibliografia/index.html') and u.fragment.startswith('bib-'):
            assert u.fragment in support_ids,(p,u.fragment)
    for a in links:
        k=urlsplit(a['href']).fragment
        assert k in articles,(p,k)
        used.add(k);refs+=1
        assert '../apendices/objetos/'+row['href'] in {x['href'] for x in articles[k].select('details.bib-uses a[href]')},(p,k)
    for a in s.select('a[href]'):
        u=urlsplit(a['href'])
        if u.scheme or u.netloc:continue
        dest=(p.parent/unquote(u.path)).resolve() if u.path else p
        if dest.is_dir():dest=dest/'index.html'
        targets.add((str(dest.relative_to(DOCS)),unquote(u.fragment)))
    returns+=len(s.select('details.p6-backlinks a[data-p6-backref]'))
    imgs+=len(s.select('figure img'))
assert (refs,returns,imgs)==(106,117,38),(refs,returns,imgs)
cache={}
for path,anchor in sorted(targets):
    p=DOCS/path
    if not p.is_file():bad.append((path,anchor,'missing'));continue
    if anchor and p.suffix=='.html':
        if path not in cache:cache[path]=soup(p.read_text())
        if not cache[path].find(id=anchor):bad.append((path,anchor,'missing anchor'))
assert not bad,bad
assert len(used)==48,len(used)
# Return reciprocity in both directions.
for k,art in articles.items():
    for a in art.select('details.bib-uses a[href]'):
        href=a['href']
        if not href.startswith('../apendices/objetos/'):continue
        p=(DOCS/'bibliografia'/href).resolve()
        s=soup(p.read_text()); h=next(x for x in s.select('h2') if x.get_text(strip=True)=='Bibliografía de apoyo')
        assert k in {urlsplit(x['href']).fragment for x in h.find_next_sibling('ul').select('a[href]')},(k,href)
for e in data['entries']:
    if e['id'].startswith('bib-korpel-'):
        assert set(e['enlaces_fuente'])<={a['href'] for a in articles[e['id']].select('.bib-reference a[href]')}

http=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(SimpleHTTPRequestHandler,directory=str(DOCS)))
threading.Thread(target=http.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{http.server_port}/'
results={}
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    for w in [320,390,1280]:
        p=browser.new_page(viewport={'width':w,'height':900})
        errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
        assert p.goto(base+'bibliografia/index.html').status==200
        assert p.locator('article.bib-item').count()==299
        p.locator('#bibliography-search').fill('Wilson-Wright')
        assert p.locator('#bib-wilson-wright-2023-out-of-egypt').is_visible()
        p.locator('#bibliography-search').fill('Korpel')
        assert p.locator('#bib-korpel-2011-tabbaat').is_visible() and p.locator('#bib-korpel-2021-hotam').is_visible()
        p.locator('#bibliography-search').fill('')
        for row in rows:
            assert p.goto(base+'apendices/objetos/'+row['href'],wait_until='domcontentloaded').status==200
            assert p.locator('nav[aria-label="Principal"] a').count()==4
            assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(w,row['href'])
        assert not errs,errs
        results[str(w)]={'fichas':36,'errores_js':0,'desbordamientos':0,'bibliografia':299}
        p.close()
    browser.close()
http.shutdown()
report={'fichas':36,'catalogo':299,'fuentes_distintas':len(used),'enlaces_apoyo':refs,'retornos_p6':returns,'imagenes_preservadas':imgs,'destinos':len(targets),'incidencias':bad,'navegador':results}
(OUT/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('RO-05c CERTIFICACION',json.dumps(report,ensure_ascii=False),flush=True)
