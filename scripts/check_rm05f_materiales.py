#!/usr/bin/env python3
"""RM-05: compare editorial preservation and test each page in Chromium."""
import collections, functools, json, shutil, subprocess, threading, hashlib
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlsplit, unquote
from bs4 import BeautifulSoup
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'
OUT=ROOT/'build/rm05f-control'
OUT.mkdir(parents=True,exist_ok=True)
BASE='cfb6ffbc8493b92ae7396dc7a7ac7bb2d999167b'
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
print('RM-05f INVENTORY',json.dumps({'indexed':len(pages),'legacy_unchanged':[p.parent.name for p in legacy]}),flush=True)
bib=parse((DOCS/'bibliografia/index.html').read_text(encoding='utf-8'))
bibitems=bib.select('article.bib-item')
assert len(bibitems)==271 and len({a['id'] for a in bibitems})==271
catalog=json.loads((ROOT/'data/bibliography_apa7.json').read_text(encoding='utf-8'))
assert len(catalog['entries'])==271 and {x['id'] for x in catalog['entries']}=={a['id'] for a in bibitems}
assert '27*(4), 557' in next(x['apa'] for x in catalog['entries'] if x['id']=='bib-erb-satullo-2019-iron')
assert '10.1093/oxfordhb/9780195376142.013.0039' in next(x['apa'] for x in catalog['entries'] if x['id']=='bib-muhly-2011-metals-metallurgy')
muthu=next(x for x in catalog['entries'] if x['id']=='bib-muthukumaran-2025-bdellium')
assert 'held in Berlin on 6th August 2022' in muthu['apa']
assert 'https://www.jstor.org/stable/jj.40478829.8' in muthu['enlaces_fuente']
assert bib.find(id=muthu['id']).select_one('a[href="https://www.jstor.org/stable/jj.40478829.8"]')
assert '10.2307/jj.40478829.8' in muthu['apa']
old_bib=old(DOCS/'bibliografia/index.html')
assert {a['id'] for a in old_bib.select('article.bib-item')} <= {a['id'] for a in bibitems}
reviewed={'arena','asfalto','bedelio','brea','bronce','gofer','hierro','ladrillo','onice','oro','piedra','plata'}
bib_edges=set()
manifest=json.loads((ROOT/'editorial/p5-genesis-25-50/imagenes.json').read_text())
p5={r['id']:r['imagenes_aprobadas'][0] for r in manifest['registros'] if r['id'].startswith('materiales/') and r.get('imagenes_aprobadas')}
assert len(p5)==15
assert len(index.select('.entry-row.materiales .material-index-mark[aria-label="Ficha ilustrada"]'))==27
old_index=old(directory/'index.html')
assert [(a['href'],a['data-search'],a.select_one('strong').get_text()) for a in index.select('.entry-row.materiales')]==[(a['href'],a['data-search'],a.select_one('strong').get_text()) for a in old_index.select('.entry-row.materiales')]
asset_report=[]
cache_path=ROOT/'editorial/rm-materiales/rm04-imagenes-locales.json'
cache={x['slug']:x for x in json.loads(cache_path.read_text())['records']} if cache_path.exists() else {}
if cache: assert len(cache)==12
all_targets=set(); missing=[]; target_cache={}; missing_sim=[]; no_bib=[]; p6_count=0; related_count=0
for p in pages:
    s=parse(p.read_text(encoding='utf-8')); b=old(p)
    slug=p.parent.name
    assert len(s.select('h1 .material-title-secondary'))==1,slug
    assert len(refs(s))==1,slug
    assert len(s.select('header nav a'))==4,slug
    assert [signature(a) for a in s.select('header nav a')]==[signature(a) for a in b.select('header nav a')],slug
    figures=s.select('figure.material-photo[data-rm04]')
    assert len(figures)==1,slug
    fig=figures[0]; img=fig.select_one('img'); caption=fig.select_one('figcaption')
    assert img and img.get('alt','').strip() and caption and caption.select_one('.material-image-type'),slug
    assert len(caption.select('a[href]'))==2 and fig.select_one('a.material-photo-view[aria-label][href]'),slug
    old_imgs=b.select('figure img')
    assert len(old_imgs)==1 and str(img)==str(old_imgs[0]),slug
    if slug=='onice': assert img.get('width')=='400' and img.get('height')=='193',slug
    if slug in cache:
        record=cache[slug]
        local=(p.parent/img['src']).resolve()
        assert local==ROOT/record['file'],slug
        assert hashlib.sha256(local.read_bytes()).hexdigest()==record['sha256'],slug
        assert fig.select_one('a.material-photo-view')['href']==record['source'],slug
        assert unquote(record['previous_src'].split('Special:FilePath/')[1]).replace('_',' ')==unquote(record['source'].split('/wiki/File:')[1]).replace('_',' '),slug
        assert caption.select('a[href]')[-1]['href']==record['license_url'],slug
        assert caption.select('a[href]')[-1].get_text()==record['license'],slug
        with Image.open(local) as im:
            assert im.format=='PNG' and list(im.size)==record['local_size'],slug
            assert max(im.size)<=1200,slug
            if slug=='onice': assert im.size==(400,193)
            im.verify()
        asset_report.append({'slug':slug,'kind':'Commons-local','sha256':record['sha256']})
    elif not urlsplit(img['src']).scheme:
        local=(p.parent/img['src']).resolve()
        expected=p5['materiales/'+slug]
        actual=hashlib.sha256(local.read_bytes()).hexdigest()
        assert actual==expected['sha256'],(slug,actual,expected['sha256'])
        assert fig.select_one('a.material-photo-view')['href']==expected['fuente'],slug
        with Image.open(local) as im:
            assert im.format=='PNG'
            im.verify()
        asset_report.append({'slug':slug,'kind':'P5','sha256':actual})
    else:
        assert img['src'].startswith('https://commons.wikimedia.org/wiki/Special:FilePath/'),slug
        assert unquote(img['src'].split('Special:FilePath/')[1]).replace('_',' ')==unquote(fig.select_one('a.material-photo-view')['href'].split('/wiki/File:')[1]).replace('_',' '),slug
        asset_report.append({'slug':slug,'kind':'Commons','url':img['src']})
    assert str(fig)==str(b.select_one('figure.material-photo')),slug
    def outside_refs(obj):
        clone=parse(str(obj))
        for node in section_nodes(refs(clone)[0]): node.decompose()
        return str(clone)
    assert outside_refs(s)==outside_refs(b),(slug,'outside references changed')
    def attrs_only(obj):
        return {tuple(sorted((k,tuple(v) if isinstance(v,list) else v) for k,v in a.attrs.items())) for a in obj.select('a[href]')}
    assert attrs_only(b)<=attrs_only(s),(slug,'old link attributes lost')
    old_back=[signature(a) for a in b.select('a[data-p6-backref]')]
    new_back=[signature(a) for a in s.select('a[data-p6-backref]')]
    assert set(old_back)<=set(new_back),slug
    expected_new={'agua':'gn-49-25','perfume':'gn-37-25','polvo':'gn-28-14'}
    assert len(new_back)-len(old_back)==int(slug in expected_new),slug
    if slug in expected_new:
        assert len(s.select(f'a[data-p6-backref="{expected_new[slug]}"]'))==1,slug
    for detail in s.select('details.p6-backlinks'):
        assert detail.summary.get_text(strip=True).endswith(f"({len(detail.select('a[data-p6-backref]'))})"),slug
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
    assert sum(n.name=='p' for n in rnodes)==1,(slug,'multiple reference paragraphs')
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
assert p6_count==55,p6_count
assert related_count==27,related_count
assert not missing_sim,missing_sim
assert not no_bib,no_bib
assert len(bib_edges)==27,len(bib_edges)
assert len(asset_report)==27 and sum(x['kind']=='P5' for x in asset_report)==15
if cache: assert sum(x['kind']=='Commons-local' for x in asset_report)==12
(OUT/'assets.json').write_text(json.dumps(asset_report,ensure_ascii=False,indent=2))
static={'fichas':27,'imagenes':27,'huellas_p5':15,'fuentes_commons':12,'copias_commons_locales':len(cache),'iconos':27,'bibliografia':len(bibitems),'relaciones_bib_revisadas':len(bib_edges),'destinos':len(all_targets),'incidencias_destinos':missing,'retornos_p6':p6_count,'fichas_relacionadas':related_count,'sin_simbolismo':missing_sim,'sin_bibliografia':no_bib}
print('RM-05f STATIC',json.dumps(static,ensure_ascii=False),flush=True)
(OUT/'static.json').write_text(json.dumps(static,ensure_ascii=False,indent=2))
assert not missing,missing
handler=functools.partial(SimpleHTTPRequestHandler,directory=str(DOCS))
server=ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
report={}
load_failures=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    for w,h in [(1280,900),(390,844),(320,700)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        for p in pages:
            slug=p.parent.name
            r=page.goto(base+str(p.relative_to(DOCS)),wait_until='domcontentloaded')
            assert r.status==200,slug
            assert page.locator('h1 .material-title-secondary').count()==1
            assert page.locator('h1 .material-title-secondary').is_visible(),slug
            assert page.get_by_role('heading',name='Referencias',exact=True).count()==1
            assert page.get_by_role('heading',name='Simbolismo',exact=True).count()==1
            assert page.get_by_role('heading',name='Bibliografía de apoyo',exact=True).count()==1
            assert page.locator('header nav a').count()==4
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(w,slug,'overflow')
            image=page.locator('figure.material-photo img')
            image.scroll_into_view_if_needed()
            try:
                page.wait_for_function("() => {let i=document.querySelector('figure.material-photo img');return i.complete && i.naturalWidth>0}",timeout=8000)
            except Exception:
                load_failures.append({'slug':slug,'viewport':w,'src':image.get_attribute('src')})
            assert image.is_visible(),slug
            rect=image.bounding_box()
            assert rect and rect['width']<=w+1,(w,slug,'image overflow')
            if slug=='onice': assert rect['width']<=400.5,(w,slug,'upscaled')
            for d in page.locator('details.p6-backlinks').all():
                d.locator('summary').click()
                assert d.locator('a[data-p6-backref]').first.is_visible(),slug
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(w,slug,'expanded overflow')
            if slug in ['agua','arena','gofer','piedra','plata','sangre','vino']:
                page.screenshot(path=str(OUT/f'{w}-{slug}.png'),full_page=True,animations='disabled')
        page.goto(base+'apendices/materiales/index.html')
        assert page.locator('.entry-row.materiales .material-index-mark').count()==27
        page.screenshot(path=str(OUT/f'{w}-indice.png'),full_page=True,animations='disabled')
        for q in ['aceite','onice','ḥôl','kesep̄','keseph']:
            page.locator('#entry-search').fill(q)
            rows=page.locator('.entry-row.materiales').filter(visible=True)
            assert rows.count()==1,q
            if q in ['kesep̄','keseph']: assert rows.first.get_attribute('href')=='plata/index.html',q
        for scene,ref,slug in [('27-41','28-14','polvo'),('37','37-25','perfume'),('47-27','49-25','agua')]:
            page.goto(base+f'genesis/{scene}/index.html',wait_until='domcontentloaded')
            link=page.locator(f'#gn-{ref} a[data-entry="materiales/{slug}"]')
            assert link.count()==1 and link.is_visible(),(w,ref)
            assert link.get_attribute('href')==f'../../apendices/materiales/{slug}/index.html'
        assert not errors,errors
        report[str(w)]={'fichas':27,'encabezados':27,'referencias':27,'desbordamientos':0,'errores_js':0,'imagenes_cargadas':27-sum(x['viewport']==w for x in load_failures),'iconos':27}
        page.close()
    browser.close()
server.shutdown()
(OUT/'visual.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('RM-05f VISUAL',json.dumps(report,ensure_ascii=False),flush=True)
(OUT/'load-failures.json').write_text(json.dumps(load_failures,ensure_ascii=False,indent=2))
print('RM-05f LOAD FAILURES',json.dumps(load_failures,ensure_ascii=False),flush=True)
assert not load_failures,load_failures
