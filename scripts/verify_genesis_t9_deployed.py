#!/usr/bin/env python3
"""Verify the real public T9 deployment against release manifest."""
import hashlib,json,os,time,concurrent.futures,shutil
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request,urlopen
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/t9-public'
OUT.mkdir(parents=True,exist_ok=True)
# RSV-07: verify the authorized edition against its immutable candidate, not RO counts.
def verify_rsv_public():
    import subprocess
    from bs4 import BeautifulSoup
    auth=json.loads((ROOT/'editorial/rsv-seres-vivos/rsv07-autorizacion.json').read_text())
    cert=json.loads((ROOT/'editorial/rsv-seres-vivos/rsv07bc-control-final.json').read_text())
    assert auth['publicacion_autorizada'] and cert['resultado']=='success'
    assert auth['head_autorizado']=='d10c0c1b22302f62a3bb70e8899bb0dc35b712c3'
    from stage_genesis_rsv import tree, inventory, compare
    expected=tree(auth['head_autorizado'],'docs')
    compare(inventory(ROOT/'docs'),expected)
    assert len(expected)==989
    local={p.relative_to(ROOT/'docs').as_posix():p for p in (ROOT/'docs').rglob('*') if p.is_file()}
    manifest={path:hashlib.sha256(p.read_bytes()).hexdigest() for path,p in local.items() if path!='.nojekyll'}
    base='https://alextorurdi.github.io/biblilu/'
    def fetch(path):
        try:
            req=Request(base+quote(path,safe='/')+'?rsv='+manifest[path][:16],headers={'User-Agent':'BIBLILU-RSV-verification','Cache-Control':'no-cache','Accept-Encoding':'identity'})
            with urlopen(req,timeout=30) as resp:
                digest=hashlib.sha256(resp.read()).hexdigest()
                return {'ruta':path,'status':resp.status,'sha256':digest,'coincide':resp.status==200 and digest==manifest[path]}
        except Exception as e:return {'ruta':path,'coincide':False,'error':str(e)}
    sentinels=['index.html','apendices/animales/index.html','apendices/animales/nefilim/index.html','apendices/animales/palomino/index.html','assets/entries.json','assets/app.js','assets/rsv04/animales/alamo/01.webp','genesis/1/index.html']
    for attempt in range(24):
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool: sample=list(pool.map(fetch,sentinels))
        if all(x['coincide'] for x in sample):break
        print('RSV Pages propagation',attempt+1,[x['ruta'] for x in sample if not x['coincide']],flush=True)
        time.sleep(15)
    else: raise RuntimeError('RSV public sentinel mismatch')
    paths=sorted(manifest)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool: rows=list(pool.map(fetch,paths))
    failed=[x for x in rows if not x['coincide']]
    if failed:
        time.sleep(10)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: retry={x['ruta']:x for x in pool.map(fetch,[x['ruta'] for x in failed])}
        rows=[retry.get(x['ruta'],x) for x in rows]
    failed=[x for x in rows if not x['coincide']]
    report={'url':base,'commit':os.getenv('GITHUB_SHA'),'candidato_autorizado':auth['head_autorizado'],'archivos':len(paths),'html':sum(p.endswith('.html') for p in paths),'coincidencias':len(rows)-len(failed),'errores':failed,'resultados':rows}
    (OUT/'rsv-http.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('RSV PUBLIC HTTP',json.dumps({k:v for k,v in report.items() if k!='resultados'},ensure_ascii=False),flush=True)
    assert not failed,failed[:10]
    # Exercise public UI on actual triggers; full byte parity transfers the certified static checks.
    browser_report={}
    with sync_playwright() as pw:
        chrome=shutil.which('google-chrome') or shutil.which('chromium')
        assert chrome
        browser=pw.chromium.launch(executable_path=chrome,headless=True,args=['--no-sandbox'])
        scenes=sorted((ROOT/'docs/genesis').glob('*/index.html'))
        scenes=[p for p in scenes if BeautifulSoup(p.read_bytes(),'html.parser').select_one('.verse-inline[id^="gn-"]')]
        assert len(scenes)==34
        pages=sorted((ROOT/'docs/apendices/animales').glob('*/index.html'))
        assert len(pages)==46
        for width in (390,1280):
            page=browser.new_page(viewport={'width':width,'height':900})
            errors=[];http=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('response',lambda r:http.append([r.url,r.status]) if r.url.startswith(base) and r.status>=400 else None)
            def visit(path):
                response=page.goto(base+path+'?rsv='+manifest[path][:16],wait_until='domcontentloaded',timeout=30000)
                assert response and response.status==200,path
                assert page.locator('nav[aria-label="Principal"] a').count()==4,path
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(width,path)
            visit('apendices/animales/index.html')
            count=0;images=0
            for p in pages:
                path=p.relative_to(ROOT/'docs').as_posix();visit(path)
                assert page.locator('h1').count()==1,path
                for im in page.locator('article figure img').all():
                    im.evaluate("(i)=>{i.loading='eager'}")
                    im.evaluate("(i)=>i.decode()")
                    assert im.evaluate("(i)=>i.complete&&i.naturalWidth>0"),path
                    images+=1
                count+=1
            triggers=0;verses=[];notes=[]
            for p in scenes:
                path=p.relative_to(ROOT/'docs').as_posix();visit(path)
                verses+=page.locator('.verse-inline[id^="gn-"]').evaluate_all('(a)=>a.map(x=>x.id)')
                notes+=page.locator('li[id^="fn-"]').evaluate_all('(a)=>a.map(x=>x.id)')
                t=page.locator('a[data-entry^="animales/"]:visible').first
                if t.count():
                    t.click();dlg=page.locator('#entry-dialog');dlg.wait_for(state='visible')
                    page.keyboard.press('Escape');dlg.wait_for(state='hidden')
                    assert t.evaluate('(a)=>document.activeElement===a'),path
                    triggers+=1
            assert len(verses)==len(set(verses))==1533 and len(notes)==len(set(notes))==262
            assert not errors and not http,(errors,http)
            browser_report[str(width)]={'fichas':count,'imagenes_decodificadas':images,'escenas':len(scenes),'versiculos':len(verses),'notas':len(notes),'modales_reales_por_escena':triggers,'errores_js':0,'errores_http':0}
            print('RSV PUBLIC BROWSER',width,json.dumps(browser_report[str(width)],ensure_ascii=False),flush=True)
            page.close()
        browser.close()
    (OUT/'rsv-browser.json').write_text(json.dumps(browser_report,ensure_ascii=False,indent=2)+'\n')
    print('RSV PUBLIC OK',flush=True)

# RIM-07d supersedes the earlier RSV snapshot when explicitly authorized.
def verify_rim_public():
    import subprocess
    from stage_genesis_rim import load, inventory, compare
    import check_rim06d as rim
    plan=json.loads((ROOT/'editorial/rim-instrumentos/rim07-plan.json').read_text())
    cert=json.loads((ROOT/'editorial/rim-instrumentos/rim07bc-certificacion.json').read_text())
    assert plan['publicacion_autorizada'] and cert['ejecucion']['resultado']=='success'
    m,_,expected=load()
    compare(inventory(ROOT/'docs'),expected)
    assert len(expected)==992 and m['candidato']==cert['candidato']
    patch=subprocess.check_output(['git','diff','--binary','--full-index','--no-ext-diff',m['base_publica'],m['candidato'],'--','docs'],cwd=ROOT)
    assert hashlib.sha256(patch).hexdigest()==cert['sha256_patch']==m['sha256_patch']
    local={p.relative_to(ROOT/'docs').as_posix():p for p in (ROOT/'docs').rglob('*') if p.is_file()}
    manifest={path:hashlib.sha256(p.read_bytes()).hexdigest() for path,p in local.items() if path!='.nojekyll'}
    base='https://alextorurdi.github.io/biblilu/'
    def fetch(path):
        try:
            req=Request(base+quote(path,safe='/')+'?rim='+manifest[path][:16],headers={'User-Agent':'BIBLILU-RIM-verification','Cache-Control':'no-cache','Accept-Encoding':'identity'})
            with urlopen(req,timeout=30) as resp:
                digest=hashlib.sha256(resp.read()).hexdigest()
                return {'ruta':path,'status':resp.status,'sha256':digest,'coincide':resp.status==200 and digest==manifest[path]}
        except Exception as e:return {'ruta':path,'coincide':False,'error':str(e)}
    sentinels=[p.removeprefix('docs/') for p in m['modificados']+m['nuevos']]
    for attempt in range(24):
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool: sample=list(pool.map(fetch,sentinels))
        if all(x['coincide'] for x in sample):break
        print('RIM Pages propagation',attempt+1,[x['ruta'] for x in sample if not x['coincide']],flush=True)
        time.sleep(15)
    else: raise RuntimeError('RIM public sentinel mismatch')
    paths=sorted(manifest)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool: rows=list(pool.map(fetch,paths))
    failed=[x for x in rows if not x['coincide']]
    if failed:
        time.sleep(10)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: retry={x['ruta']:x for x in pool.map(fetch,[x['ruta'] for x in failed])}
        rows=[retry.get(x['ruta'],x) for x in rows]
    failed=[x for x in rows if not x['coincide']]
    report={'url':base,'commit':os.getenv('GITHUB_SHA'),'candidato_autorizado':m['candidato'],'archivos':len(paths),'html':sum(p.endswith('.html') for p in paths),'coincidencias':len(rows)-len(failed),'errores':failed,'resultados':rows}
    (OUT/'rim-http.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('RIM PUBLIC HTTP',json.dumps({k:v for k,v in report.items() if k!='resultados'},ensure_ascii=False),flush=True)
    assert not failed,failed[:10]
    # Reuse the certified RIM browser assertions on the real public origin.
    rim.base=base
    rim.OUT=OUT/'rim-browser';rim.OUT.mkdir(parents=True,exist_ok=True)
    browser_report={}
    with sync_playwright() as pw:
        chrome=shutil.which('google-chrome') or shutil.which('chromium')
        assert chrome
        browser=pw.chromium.launch(executable_path=chrome,headless=True,args=['--no-sandbox'])
        for width in (390,1280):
            page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
            page.set_default_timeout(20000)
            errors=[];http=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('response',lambda r:http.append([r.url,r.status]) if r.url.startswith(base) and r.status>=400 else None)
            page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
            searches=rim.index_test(page,'instrumentos',width)
            figures=0
            for id,x in rim.models['instrumentos'].items():
                rim.go(page,'apendices/'+id+'/index.html')
                figures+=rim.rim_full_checks(page,id,x,width)
            triggers=rim.all_rim_triggers(page,width)
            assert not errors and not http,(errors,http)
            browser_report[str(width)]={'fichas':3,'figuras':figures,'busquedas':searches,'disparadores':triggers,'errores_js':0,'errores_http':0}
            print('RIM PUBLIC BROWSER',width,json.dumps(browser_report[str(width)],ensure_ascii=False),flush=True)
            page.close()
        browser.close()
    (OUT/'rim-browser.json').write_text(json.dumps(browser_report,ensure_ascii=False,indent=2)+'\n')
    print('RIM PUBLIC OK',flush=True)

rim_plan=ROOT/'editorial/rim-instrumentos/rim07-plan.json'
if rim_plan.is_file() and json.loads(rim_plan.read_text()).get('publicacion_autorizada'):
    verify_rim_public()
    raise SystemExit(0)

if (ROOT/'editorial/rsv-seres-vivos/rsv07-autorizacion.json').is_file():
    verify_rsv_public()
    raise SystemExit(0)

m=json.loads((ROOT/'editorial/t9-genesis-bes2026/release-manifest.json').read_text(encoding='utf-8'))
base='https://alextorurdi.github.io/biblilu/'
manifest=dict(m['sha256_sitio'])
from renumber_genesis_pa09a import OVERLAY,NEW
correction=json.loads(OVERLAY.read_text(encoding='utf-8')) if OVERLAY.is_file() else None
if correction:manifest.update(correction['sha256_sitio_modificado'])
from unify_genesis_notes_pa09b import OVERLAY as VISUAL
from check_genesis_notes_pa09b_visual import check_visual
visual=json.loads(VISUAL.read_text(encoding='utf-8')) if VISUAL.is_file() else None
if visual:manifest.update(visual['sha256_sitio_modificado'])
from remove_genesis_note_prefixes_pa09c import OVERLAY as PREFIXES
prefixes=json.loads(PREFIXES.read_text(encoding='utf-8')) if PREFIXES.is_file() else None
if prefixes:manifest.update(prefixes['sha256_sitio_modificado'])
from fix_genesis_note_margins_pa09d import OVERLAY as MARGINS
margins=json.loads(MARGINS.read_text(encoding='utf-8')) if MARGINS.is_file() else None
if margins:manifest.update(margins['sha256_sitio_modificado'])
from restore_genesis_float_nav_pa09e import OVERLAY as NAVIGATION
from check_genesis_float_nav_pa09e import check_navigation
navigation=json.loads(NAVIGATION.read_text(encoding='utf-8')) if NAVIGATION.is_file() else None
if navigation:manifest.update(navigation['sha256_sitio_modificado'])
# RT-07 extends the historical manifests using the independently verified local edition.
rt_manifest=ROOT/'editorial/rt-tribus/rt07-candidato.json'
rm_manifest=ROOT/'editorial/rm-materiales/rm07-candidato.json'
ro_manifest=ROOT/'editorial/ro-objetos/ro07-candidato.json'
if ro_manifest.is_file():
    ro=json.loads(ro_manifest.read_text())
    assert ro['publicacion_autorizada'] and ro['certificacion']['resultado']=='success'
    manifest={p.relative_to(ROOT/'docs').as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'docs').rglob('*') if p.is_file()}
    assert len(manifest)==953
elif rm_manifest.is_file():
    # The production workflow already verifies the independently rebuilt RM edition.
    rm=json.loads(rm_manifest.read_text())
    assert rm['publicacion_autorizada']
    manifest={p.relative_to(ROOT/'docs').as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'docs').rglob('*') if p.is_file()}
    assert len(manifest)==944
elif rt_manifest.is_file():
    from stage_genesis_rt import main as check_rt
    # NAV-01 is validated by build.py --check before this public verification.
    from normalize_navigation import normalize
    normalize(ROOT/'docs',check=True)
    check_rt(rebuild=False,check_public=False)
    manifest={p.relative_to(ROOT/'docs').as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'docs').rglob('*') if p.is_file()}
def fetch(path):
    try:
        req=Request(base+quote(path,safe='/')+'?t9='+manifest[path][:16],headers={'User-Agent':'BIBLILU-T9-verification','Cache-Control':'no-cache','Accept-Encoding':'identity'})
        with urlopen(req,timeout=30) as r:
            digest=hashlib.sha256(r.read()).hexdigest()
            return {'ruta':path,'status':r.status,'sha256':digest,'coincide':r.status==200 and digest==manifest[path]}
    except Exception as e:return {'ruta':path,'coincide':False,'error':str(e)}
sentinels=['index.html','genesis/index.html','genesis/1/index.html','genesis/24/index.html','genesis/25/index.html','genesis/50/index.html','assets/entries.json','bibliografia/index.html','apendices/objetos/brazalete/index.html','apendices/objetos/abrevadero/index.html']
if rt_manifest.is_file():sentinels+=['assets/app.js','apendices/tribus/index.html','apendices/atlas-pueblos/index.html','genesis/10/index.html','genesis/39/index.html']
if rm_manifest.is_file():sentinels+=['apendices/materiales/index.html','apendices/materiales/plata/index.html','apendices/materiales/sangre/index.html','assets/rm04-materiales/onice.png','genesis/27-41/index.html','genesis/37/index.html','genesis/47-27/index.html']
if ro_manifest.is_file():sentinels+=['apendices/objetos/index.html','apendices/objetos/majano/index.html','assets/ro04-objetos/altar.webp','genesis/20/index.html','genesis/30-25/index.html','genesis/32/index.html']
if visual:sentinels+=['assets/style.css','genesis/25-19/index.html']
for attempt in range(24):
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:r=list(pool.map(fetch,sentinels))
    if all(x['coincide'] for x in r):break
    print('T9 propagacion Pages',attempt+1,[x['ruta'] for x in r if not x['coincide']],flush=True)
    time.sleep(15)
else:raise RuntimeError('No se confirmó la versión pública esperada')
paths=sorted(k for k in manifest if k.endswith(('.html','.json','.js','.css','.svg','.geojson')))
images=sorted(k for k in manifest if k.endswith(('.webp','.png','.jpg','.jpeg')))
sample=images[::max(1,len(images)//32)]
if rm_manifest.is_file():
    paths=sorted(k for k in manifest if k!='.nojekyll')
    sample=images
    assert len(paths)==(952 if ro_manifest.is_file() else 943)
else:
    paths=sorted(set(paths+sample))
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:results=list(pool.map(fetch,paths))
failed=[x for x in results if not x['coincide']]
if failed:
    time.sleep(10)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:retry={r['ruta']:r for r in pool.map(fetch,[x['ruta'] for x in failed])}
    results=[retry.get(r['ruta'],r) for r in results]
failed=[x for x in results if not x['coincide']]
report={'url':base,'commit':os.getenv('GITHUB_SHA'),'paginas_html':sum(k.endswith('.html') for k in paths),'archivos_comprobados':len(paths),'imagenes_muestreadas':len(sample),'coincidencias':len(paths)-len(failed),'errores':failed,'resultados':results}
(OUT/'http.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('T9 HTTP PUBLICO',json.dumps({k:v for k,v in report.items() if k!='resultados'},ensure_ascii=False),flush=True)
assert not failed,failed[:10]
routes=['1','2','4','5','6','10','11','11-10','12','14','15','16','18','20','24','25','25-19','27','27-41','29','29-31','30-25','32','33-18','35','36','37','38','39','41-46','45-4','47-13','47-27','50']
extras=['index.html','genesis/index.html','apendices/index.html','bibliografia/index.html','apendices/objetos/brazalete/index.html','apendices/objetos/abrevadero/index.html','apendices/mapas/index.html','apendices/genealogias/index.html','articulos/index.html','sobre/index.html']
browser_report={}
with sync_playwright() as pw:
    chrome=shutil.which('google-chrome') or shutil.which('chromium')
    assert chrome
    browser=pw.chromium.launch(executable_path=chrome,headless=True,args=['--no-sandbox'])
    for w,h in [(1280,900),(390,844)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        errors=[];http=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('response',lambda r:http.append({'url':r.url,'status':r.status}) if r.url.startswith(base) and r.status>=400 else None)
        verses=[];notes=[];visual_rows=[];nav_rows=[]
        for path in ['genesis/'+r+'/index.html' for r in routes]+extras:
            r=page.goto(base+path+'?t9='+manifest[path][:16],wait_until='load',timeout=30000)
            assert r.status==200,path
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(w,path)
            if path.startswith('genesis/') and path!='genesis/index.html':
                assert 'BES' in page.locator('.subtitle').inner_text(),path
                assert not page.locator('meta[name=robots][content*=noindex]').count(),path
                verses+=page.locator('[id^="gn-"]').evaluate_all("(a)=>a.map(x=>x.id).filter(x=>/^gn-\\d+-\\d+$/.test(x))")
                notes+=page.locator('li[id^="fn-"]').evaluate_all("(a)=>a.map(x=>x.id).filter(x=>/^fn-\\d+$/.test(x))")
                if navigation:nav_rows.append(check_navigation(page,path))
                if visual:visual_rows.append(check_visual(page,path,OUT))
                if prefixes:assert page.locator('.p6-note-ref').count()==0,path
            ims=page.locator('img[src]').evaluate_all("""async nodes=>{for(const im of nodes)im.loading='eager';return Promise.all(nodes.map(async im=>{try{await im.decode()}catch{}return [im.getAttribute('src'),im.naturalWidth>0]}))}""")
            assert all(x[1] for x in ims),(path,[x for x in ims if not x[1]])
            if path in ('genesis/1/index.html','genesis/24/index.html','genesis/25/index.html','apendices/objetos/brazalete/index.html','apendices/objetos/abrevadero/index.html'):page.screenshot(path=str(OUT/(str(w)+'-'+path.replace('/','-')+'.png')),animations='disabled')
        assert len(verses)==len(set(verses))==1533,(w,len(verses))
        assert len(notes)==len(set(notes))==260,(w,len(notes))
        if visual:
            assert len(visual_rows)==34 and sum(x['notas'] for x in visual_rows)==260
            sigs=[x['estilo'] for x in visual_rows if x['notas']]
            assert len(sigs)==33 and all(x==sigs[0] for x in sigs),(w,sigs)
        if correction:
            assert notes==[f'fn-{n}' for n in NEW],(w,notes)
            # Check every call and destination in the actual rendered pages.
            calls=[]
            for route in routes:
                path='genesis/'+route+'/index.html'
                page.goto(base+path+'?pa09a='+manifest[path][:16],wait_until='load')
                links=page.locator('a.fn-link').evaluate_all('''nodes=>nodes.map(a=>[a.textContent.trim(),a.dataset.note,a.getAttribute('href'),!!document.getElementById(a.getAttribute('href').slice(1))])''')
                assert all(n==d and href=='#fn-'+n and ok for n,d,href,ok in links),(route,links)
                calls.extend(int(n) for n,d,href,ok in links)
                for marker in ([page.locator('a.fn-link').first,page.locator('a.fn-link').last] if links else []):
                    n=marker.get_attribute('data-note');marker.click()
                    d=page.locator('#note-dialog');d.wait_for(state='visible')
                    assert d.locator('#note-dialog-content > div').inner_html()==page.locator('#fn-'+n+' > div').inner_html(),(route,n)
                    d.locator('.close').click()
            assert len(calls)==261 and list(dict.fromkeys(calls))==NEW,(w,calls)
        page.goto(base+'genesis/24/index.html')
        assert page.locator('#chapter-select option').count()==34
        page.locator('.chapter-nav a[href="../25/index.html"]').click()
        assert 'De Abraham a Isaac'==page.locator('h1').inner_text()
        page.locator('.chapter-nav a[href="../24/index.html"]').click()
        assert 'BES' in page.locator('.subtitle').inner_text()
        for id in ['objetos/brazalete','objetos/abrevadero']:
            page.goto(base+'genesis/24/index.html')
            page.locator('a[data-entry="'+id+'"]:visible').first.click()
            d=page.locator('#entry-dialog');d.wait_for(state='visible')
            if ro_manifest.is_file():
                x=json.loads((ROOT/'editorial/ro-objetos/ro06-modelo-integrado.json').read_text())['model'][id]
                assert d.locator('.object-title-secondary').inner_text()==x['transliteration']
                assert d.locator('.dialog-text').all_inner_texts()==x['paragraphs']
            else:assert 'Características y usos' in d.inner_text() and 'Simbolismo' in d.inner_text(),id
            d.locator('.close').click()
        page.goto(base+'genesis/1/index.html')
        page.locator('sup.fn-marker a[data-note]').first.click()
        d=page.locator('#note-dialog');d.wait_for(state='visible')
        assert d.locator('#note-dialog-content > div').inner_html()==page.locator('#fn-1 > div').inner_html()
        page.goto(base+'apendices/mapas/index.html#mapa=ararat&lugar=lugares/montes-de-ararat')
        page.wait_for_function("document.querySelector('#map-select option') && document.querySelectorAll('#map-select option').length===26 && document.querySelector('#map-status').textContent.includes('Ararat')")
        if rm_manifest.is_file():
            model=json.loads((ROOT/'editorial/rm-materiales/rm06-modelo-integrado.json').read_text())['model']
            page.goto(base+'apendices/materiales/index.html?rm='+manifest['apendices/materiales/index.html'][:16],wait_until='domcontentloaded')
            assert page.locator('.entry-row.materiales').count()==27
            assert page.locator('.material-index-mark').count()==27
            for id,x in model.items():
                path='apendices/'+id+'/index.html'
                r=page.goto(base+path+'?rm='+manifest[path][:16],wait_until='domcontentloaded')
                assert r.status==200,id
                assert page.locator('h1 .material-title-secondary').inner_text()==x['transliteration'],id
                assert page.locator('nav[aria-label="Principal"] a').count()==4,id
                im=page.locator('figure.material-photo img')
                im.scroll_into_view_if_needed()
                page.wait_for_function("() => {let i=document.querySelector('figure.material-photo img');return i.complete && i.naturalWidth>0}")
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),id
            for scene,ref,id in [('27-41','28-14','materiales/polvo'),('37','37-25','materiales/perfume'),('47-27','49-25','materiales/agua')]:
                path='genesis/'+scene+'/index.html'
                page.goto(base+path+'?rm='+manifest[path][:16],wait_until='domcontentloaded')
                trigger=page.locator('#gn-'+ref+' a[data-entry="'+id+'"]')
                assert trigger.count()==1
                trigger.click()
                dlg=page.locator('#entry-dialog');dlg.wait_for(state='visible')
                x=model[id]
                assert dlg.locator('.material-title-secondary').inner_text()==x['transliteration']
                assert dlg.locator('.dialog-text').all_inner_texts()==x['paragraphs']
                page.keyboard.press('Escape');dlg.wait_for(state='hidden')
                assert trigger.evaluate('(a)=>document.activeElement===a')
            print('RM PUBLICO NAVEGADOR',w,'27 fichas, 27 imágenes, 3 nuevos enlaces y modales',flush=True)
        if ro_manifest.is_file():
            from bs4 import BeautifulSoup
            model=json.loads((ROOT/'editorial/ro-objetos/ro06-modelo-integrado.json').read_text())['model']
            # Find actual visible links using the same ordered fallback as RO-07.
            import re
            real={}; fallback={}
            for p in sorted((ROOT/'docs/genesis').glob('*/index.html')):
                soup=BeautifulSoup(p.read_text(),'html.parser')
                path=p.relative_to(ROOT/'docs').as_posix()
                for a in soup.select('a[data-entry^="objetos/"]'):
                    id=a['data-entry']
                    fallback.setdefault(id,[]).append(path)
                    if not a.find_parent(['details']) and not a.find_parent(id=re.compile(r'^fn-')):
                        real.setdefault(id,path)
            images_ro=0
            for id,x in model.items():
                paths_ro=list(dict.fromkeys(([real[id]] if id in real else [])+fallback.get(id,[])))
                for path in paths_ro:
                    page.goto(base+path+'?ro='+manifest[path][:16],wait_until='domcontentloaded')
                    t=page.locator('a[data-entry="'+id+'"]:visible').first
                    if t.count():break
                else:raise AssertionError(('sin disparador real',id))
                t.click();dlg=page.locator('#entry-dialog');dlg.wait_for(state='visible')
                assert dlg.locator('#dialog-title').evaluate('(n)=>n.firstChild.textContent')==x['name'],id
                assert dlg.locator('.object-title-secondary').inner_text()==x['transliteration'],id
                assert dlg.locator('.dialog-text').all_inner_texts()==x['paragraphs'],id
                assert dlg.locator('img,figure,.map-links,.genealogy-person-links').count()==0,id
                assert dlg.evaluate('(d)=>d.scrollWidth<=d.clientWidth+2'),id
                assert dlg.evaluate('(d)=>{let r=d.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1&&r.top>=-1&&r.bottom<=innerHeight+1}'),id
                dlg.locator('.close').click();dlg.wait_for(state='hidden')
                assert t.evaluate('(a)=>document.activeElement===a'),id
                t.click();dlg.wait_for(state='visible');page.keyboard.press('Escape');dlg.wait_for(state='hidden')
                assert t.evaluate('(a)=>document.activeElement===a'),id
                t.click();dlg.wait_for(state='visible');dlg.locator('a.button').click()
                page.wait_for_url('**/apendices/'+id+'/index.html')
                assert page.locator('h1 .object-title-secondary').inner_text()==x['transliteration'],id
                assert page.locator('nav[aria-label="Principal"] a').count()==4,id
                for im in page.locator('article figure img').all():
                    im.scroll_into_view_if_needed();im.evaluate("(i)=>{i.loading='eager'}");im.evaluate("(i)=>i.decode()")
                    assert im.evaluate("(i)=>i.complete&&i.naturalWidth>0"),id
                    images_ro+=1
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),id
            assert len(model)==36 and images_ro==38
            print('RO PUBLICO NAVEGADOR',w,'36 fichas/modales, 38 imágenes, disparadores reales, cierre y foco',flush=True)
        assert not errors and not http,(errors,http)
        browser_report[str(w)]={'escenas':34,'versiculos':1533,'notas':260,'paginas':44,'errores_js':0,'errores_http':0,**({'numeracion':'1–260','llamadas':261} if correction else {})}
        if visual:browser_report[str(w)].update({'formato_notas':'uniforme','escenas_con_notas':33,'numeros_automaticos':0,'estilo':sigs[0]})
        if prefixes:browser_report[str(w)].update({'indicadores_iniciales':0})
        if margins:browser_report[str(w)].update({'margenes_verificados':sum('margenes' in x for x in visual_rows),'margenes': [x['margenes'] for x in visual_rows if 'margenes' in x]})
        if navigation:
            assert len(nav_rows)==34 and sum(len(x['links']) for x in nav_rows)==100
            browser_report[str(w)].update({'barras_flotantes':34,'enlaces_navegacion':100})
        if rm_manifest.is_file():browser_report[str(w)].update({'materiales_fichas':27,'materiales_imagenes':27,'materiales_modales_nuevos':3})
        if ro_manifest.is_file():browser_report[str(w)].update({'objetos_fichas':36,'objetos_modales':36,'objetos_disparadores_reales':36,'objetos_imagenes':38})
        page.close()
    browser.close()
(OUT/'navegador.json').write_text(json.dumps(browser_report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('T9 NAVEGADOR PUBLICO',json.dumps(browser_report,ensure_ascii=False),flush=True)
