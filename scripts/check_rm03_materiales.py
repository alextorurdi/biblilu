#!/usr/bin/env python3
"""RM-03: compare editorial preservation and test each page in Chromium."""
import collections, functools, json, shutil, subprocess, threading
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlsplit, unquote
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'
OUT=ROOT/'build/rm03-control'
OUT.mkdir(parents=True,exist_ok=True)
BASE='19340836babe7a82b098508a79d71920d96532ef'
def parse(s): return BeautifulSoup(s,'html.parser')
def old(p): return parse(subprocess.check_output(['git','show',f'{BASE}:{p.relative_to(ROOT)}'],cwd=ROOT,text=True))
def signature(a): return (a.get_text(),tuple(sorted((k,tuple(v) if isinstance(v,list) else v) for k,v in a.attrs.items())))
def refs(s): return [h for h in s.select('h2') if h.get_text(strip=True)=='Referencias']
def links(s): return {signature(a) for a in s.select('a[href]')}
def section_nodes(h):
    nodes=[]
    for n in h.next_siblings:
        if getattr(n,'name',None) in ('h2','nav'): break
        if getattr(n,'name',None): nodes.append(n)
    return nodes
directory=DOCS/'apendices/materiales'
index=parse((directory/'index.html').read_text(encoding='utf-8'))
pages=sorted((directory/a['href']).resolve() for a in index.select('a.entry-row.materiales[href]'))
assert len(pages)==len(set(pages))==27 and all(p.is_file() for p in pages)
legacy=sorted(set(directory.glob('*/index.html'))-set(pages))
for p in legacy:
    assert p.read_text(encoding='utf-8')==subprocess.check_output(['git','show',f'{BASE}:{p.relative_to(ROOT)}'],cwd=ROOT,text=True),(p,'legacy route modified')
print('RM-03 INVENTORY',json.dumps({'indexed':len(pages),'legacy_unchanged':[p.parent.name for p in legacy]}),flush=True)
bib=parse((DOCS/'bibliografia/index.html').read_text(encoding='utf-8'))
bibitems=bib.select('article.bib-item')
assert len(bibitems)==271 and len({a['id'] for a in bibitems})==271
old_bib=old(DOCS/'bibliografia/index.html')
assert {a['id'] for a in old_bib.select('article.bib-item')} <= {a['id'] for a in bibitems}
reviewed={'arena','asfalto','bedelio','brea','bronce','gofer','hierro','ladrillo','onice','oro','piedra','plata'}
bib_edges=set()
all_targets=set(); missing=[]; target_cache={}; missing_sim=[]; no_bib=[]; p6_count=0; related_count=0
for p in pages:
    s=parse(p.read_text(encoding='utf-8')); b=old(p)
    slug=p.parent.name
    assert len(s.select('h1 .material-title-secondary'))==1,slug
    assert len(refs(s))==1,slug
    assert len(s.select('header nav a'))==4,slug
    assert [signature(a) for a in s.select('header nav a')]==[signature(a) for a in b.select('header nav a')],slug
    assert links(b)<=links(s),(slug,'links lost')
    assert [signature(a) for a in s.select('a[data-p6-backref]')]==[signature(a) for a in b.select('a[data-p6-backref]')],slug
    assert [str(i) for i in s.select('img')]==[str(i) for i in b.select('img')],slug
    assert {i['id'] for i in s.select('[id]')}=={i['id'] for i in b.select('[id]')},slug
    assert not s.select('.backlinks, nav.material-related'),slug
    headings=[h.get_text(strip=True) for h in s.select('h2')]
    assert not set(headings)&{'Menciones bíblicas','Referencias adicionales','Identificación y características'},slug
    for heading in ['Hechos bíblicos','Características y usos','Etimología','Referencias']:
        assert headings.count(heading)==1,(slug,heading)
    if 'Simbolismo' not in headings: missing_sim.append(slug)
    if 'Bibliografía de apoyo' not in headings: no_bib.append(slug)
    rnodes=section_nodes(refs(s)[0])
    assert rnodes and rnodes[0].name=='p',slug
    assert str(rnodes[0])==str(section_nodes(refs(b)[0])[0]),(slug,'primary reference changed')
    assert sum(len(n.select('a[data-p6-backref]')) for n in rnodes)==len(s.select('a[data-p6-backref]')),slug
    p6_count+=len(s.select('a[data-p6-backref]'))
    for h in s.select('h2'):
        if h.get_text(strip=True)=='Fichas relacionadas':
            related_count+=1
            assert h.find_next_sibling().name=='ul',slug
    if slug in reviewed:
        for a in s.select('main a[href*="bibliografia/index.html#"]'):
            bid=a['href'].split('#')[1]
            record=bib.find(id=bid)
            assert record and record.select_one(f'a[href="../apendices/materiales/{slug}/index.html"]'),(slug,bid)
            bib_edges.add((slug,bid))
    for a in s.select('main a[href]'):
        u=urlsplit(a['href'])
        if u.scheme or u.netloc: continue
        target=(p.parent/unquote(u.path)).resolve() if u.path else p
        if target.is_dir(): target=target/'index.html'
        anchor=unquote(u.fragment)
        all_targets.add((str(target.relative_to(ROOT)),anchor))
        if not target.is_file(): missing.append((slug,a['href'],'file'));continue
        if anchor and target.suffix=='.html':
            if target not in target_cache: target_cache[target]={i['id'] for i in parse(target.read_text(encoding='utf-8')).select('[id]')}
            if anchor not in target_cache[target]: missing.append((slug,a['href'],'anchor'))
assert not missing_sim,missing_sim
assert not no_bib,no_bib
assert len(bib_edges)==27,len(bib_edges)
static={'fichas':27,'bibliografia':len(bibitems),'relaciones_bib_revisadas':len(bib_edges),'destinos':len(all_targets),'incidencias_destinos':missing,'retornos_p6':p6_count,'fichas_relacionadas':related_count,'sin_simbolismo':missing_sim,'sin_bibliografia':no_bib}
print('RM-03 STATIC',json.dumps(static,ensure_ascii=False),flush=True)
(OUT/'static.json').write_text(json.dumps(static,ensure_ascii=False,indent=2))
assert not missing,missing
handler=functools.partial(SimpleHTTPRequestHandler,directory=str(DOCS))
server=ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
report={}
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    for w,h in [(1280,900),(390,844),(320,700)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        for p in pages:
            slug=p.parent.name
            r=page.goto(base+str(p.relative_to(DOCS)),wait_until='load')
            assert r.status==200,slug
            assert page.locator('h1 .material-title-secondary').count()==1
            assert page.locator('h1 .material-title-secondary').is_visible(),slug
            assert page.get_by_role('heading',name='Referencias',exact=True).count()==1
            assert page.get_by_role('heading',name='Simbolismo',exact=True).count()==1
            assert page.get_by_role('heading',name='Bibliografía de apoyo',exact=True).count()==1
            assert page.locator('header nav a').count()==4
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(w,slug,'overflow')
            for d in page.locator('details.p6-backlinks').all():
                d.locator('summary').click()
                assert d.locator('a[data-p6-backref]').first.is_visible(),slug
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(w,slug,'expanded overflow')
            if slug in ['agua','onice','oro','sangre','vino']:
                page.screenshot(path=str(OUT/f'{w}-{slug}.png'),full_page=True,animations='disabled')
        page.goto(base+'apendices/materiales/index.html')
        for q in ['kesep̄','keseph']:
            page.locator('#entry-search').fill(q)
            rows=page.locator('.entry-row.materiales').filter(visible=True)
            assert rows.count()==1 and rows.first.get_attribute('href')=='plata/index.html',q
        assert not errors,errors
        report[str(w)]={'fichas':27,'encabezados':27,'referencias':27,'desbordamientos':0,'errores_js':0}
        page.close()
    browser.close()
server.shutdown()
(OUT/'visual.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('RM-03 VISUAL',json.dumps(report,ensure_ascii=False),flush=True)
