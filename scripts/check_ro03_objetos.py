#!/usr/bin/env python3
"""RO-03e: structural preservation and browser checks for Objects."""
import functools,json,shutil,threading,subprocess
from pathlib import Path
from urllib.parse import urlsplit,unquote
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'
DIR=DOCS/'apendices/objetos'
OUT=ROOT/'build/ro03-control'
OUT.mkdir(parents=True,exist_ok=True)
BASE='5dcab709d22cc3734f02f697c790dde5d36f4ae9'
def soup(s):return BeautifulSoup(s,'html.parser')
def old(p):return soup(subprocess.check_output(['git','show',BASE+':'+p.relative_to(ROOT).as_posix()],cwd=ROOT,text=True))
def hrefs(s):return {a['href'] for a in s.select('a[href]')}
index=soup((DIR/'index.html').read_text())
rows=index.select('.entry-row.objetos')
assert len(rows)==36 and len({a['href'] for a in rows})==36
assert len(index.select('.object-index-original em'))==36
assert len(index.select('.object-index-mark'))==7
oldrows={a['href']:a for a in old(DIR/'index.html').select('.entry-row.objetos')}
for a in rows:
    prev=oldrows[a['href']]['data-search']
    assert a['data-search']==(prev+' gal' if a['href']=='majano/index.html' else prev)
assert len(index.select('nav[aria-label="Principal"] a'))==4
required=['Hechos bíblicos','Características y usos','Simbolismo','Etimología','Referencias']
p6=0;blocks=0;related=0;targets=set();bad=[]
catalog=json.loads((ROOT/'data/bibliography_apa7.json').read_text())
bibliography=soup((DOCS/'bibliografia/index.html').read_text())
entries={a['id']:a for a in bibliography.select('article.bib-item[id]')}
assert len(entries)==len(bibliography.select('article.bib-item[id]'))==len(catalog['entries'])==catalog['total']==289
assert set(entries)=={e['id'] for e in catalog['entries']}
support_count=0; reciprocal_missing=[]

for row in rows:
    p=DIR/row['href']; s=soup(p.read_text()); before=old(p)
    assert len(s.select('h1 .object-title-secondary'))==1,p
    assert s.select_one('h1 .object-title-secondary').get_text(strip=True)==row.select_one('.object-index-original em').get_text(strip=True),p
    heads=[x.get_text(strip=True) for x in s.select('h2')]
    assert all(heads.count(x)==1 for x in required),p
    assert [heads.index(x) for x in required]==sorted(heads.index(x) for x in required),p
    assert not {'Menciones bíblicas','Referencias adicionales'}.intersection(heads),p
    assert hrefs(before)<=hrefs(s),p
    assert {x['id'] for x in before.select('[id]')}<={x['id'] for x in s.select('[id]')},p
    assert len(s.select('nav[aria-label="Principal"] a'))==4,p
    assert [str(x) for x in s.select('nav[aria-label="Principal"] a')]==[str(x) for x in before.select('nav[aria-label="Principal"] a')],p
    assert [str(x) for x in s.select('img')]==[str(x) for x in before.select('img')],p
    assert [str(x) for x in s.select('details.p6-backlinks')]==[str(x) for x in before.select('details.p6-backlinks')],p
    for d in s.select('details.p6-backlinks'):
        assert d.find_previous('h2').get_text(strip=True)=='Referencias',p
        blocks+=1;p6+=len(d.select('a[data-p6-backref]'))
    assert not s.select('nav.object-related'),p
    assert heads.count('Bibliografía de apoyo')==1,p
    assert heads.index('Bibliografía de apoyo')>heads.index('Referencias'),p
    bh=next(x for x in s.select('h2') if x.get_text(strip=True)=='Bibliografía de apoyo')
    refs=bh.find_next_sibling('ul').select('a[href]')
    assert refs,p
    for a in refs:
        key=urlsplit(a['href']).fragment
        assert key in entries,(p,key)
        support_count+=1
        back='../apendices/objetos/'+row['href']
        if back not in hrefs(entries[key]):reciprocal_missing.append([row['href'],key])
    body=s.select_one('.entry-body')
    t=body.get_text(' ',strip=True)
    assert 'Jehová' not in t,p
    assert not any(x in t for x in ['doi.org+1','Strong\'s Hebrew Lexicon (BBE)+2','biblehub.com+1','sahd-online.com+2','cambridge.org+2']),p
    assert not any(x.get_text(strip=True)=='cambridge.org' for x in body.select('p')),p
    assert not any(x.get_text(strip=True).endswith('..') for x in body.select('p')),p

    if 'Fichas relacionadas' in heads:
        related+=1
        assert heads.count('Fichas relacionadas')==1
        assert heads.index('Fichas relacionadas')>heads.index('Referencias')
        if 'Bibliografía de apoyo' in heads:assert heads.index('Fichas relacionadas')>heads.index('Bibliografía de apoyo')
        h=next(x for x in s.select('h2') if x.get_text(strip=True)=='Fichas relacionadas')
        assert h.find_next_sibling('ul').select('a[href]'),p
    for a in s.select('a[href]'):
        u=urlsplit(a['href'])
        if u.scheme or u.netloc:continue
        dest=(p.parent/unquote(u.path)).resolve() if u.path else p
        if dest.is_dir():dest=dest/'index.html'
        targets.add((str(dest.relative_to(DOCS)),unquote(u.fragment)))
assert (blocks,p6,related)==(29,117,23),(blocks,p6,related)
cache={}
for path,anchor in sorted(targets):
    p=DOCS/path
    if not p.is_file():bad.append([path,anchor,'missing']);continue
    if anchor and p.suffix=='.html':
        if path not in cache:cache[path]=soup(p.read_text())
        if not cache[path].find(id=anchor):bad.append([path,anchor,'missing anchor'])
report={'fichas':36,'encabezados':36,'referencias':36,'bloques_p6':blocks,'retornos_p6':p6,'fichas_relacionadas':related,'destinos':len(targets),'incidencias':bad,'navegador':{},'bibliografia':len(entries),'enlaces_apoyo':support_count,'retornos_bibliograficos_pendientes':reciprocal_missing}
(OUT/'estatico.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
assert not bad,bad
# Historical reciprocal gaps are recorded for RO-05, but new RO-03e links must be reciprocal.
assert not any(k in {'bib-avner-2023-prehistoric-cult-sites','bib-noonan-2019-loanwords'} for _,k in reciprocal_missing),reciprocal_missing
handler=functools.partial(SimpleHTTPRequestHandler,directory=str(DOCS))
server=ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/apendices/objetos/'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
    for w,h in [(1280,900),(390,844),(320,700)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        assert page.goto(base+'index.html').status==200
        assert page.locator('.object-index-original em').count()==36
        search=page.locator('#entry-search');search.fill('gal')
        assert page.locator('.entry-row[href="majano/index.html"]').is_visible()
        search.fill('')
        assert page.locator('.entry-row.objetos').filter(visible=True).count()==36
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
        page.screenshot(path=str(OUT/f'{w}-indice.png'),full_page=True,animations='disabled')
        for row in rows:
            slug=row['href'].split('/')[0]
            assert page.goto(base+row['href'],wait_until='load').status==200,slug
            assert page.locator('h1 .object-title-secondary').is_visible(),slug
            assert page.locator('nav[aria-label="Principal"] a').count()==4,slug
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(w,slug)
            assert page.locator('h2').filter(has_text='Características y usos').count()==1,slug
            for d in page.locator('details.p6-backlinks').all():
                d.locator('summary').click()
                assert d.locator('a[data-p6-backref]').first.is_visible(),slug
                d.locator('summary').click()
            if slug in ['majano','escalera-de-jacob','altar','pozo','brazalete','torre-de-babel','abrevadero','baston','tienda','arco-iris','espada-encendida']:
                page.screenshot(path=str(OUT/f'{w}-{slug}.png'),full_page=True,animations='disabled')
        assert not errors,errors
        report['navegador'][str(w)]={'fichas':36,'encabezados':36,'desbordamientos':0,'errores_js':0}
        page.close()
    browser.close()
server.shutdown()
(OUT/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('RO-03 CONTROL',json.dumps(report,ensure_ascii=False),flush=True)
