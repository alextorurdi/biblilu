#!/usr/bin/env python3
"""RIM-06d: six real instrument triggers and full RT/RM/RO/RSV regression."""
import argparse, functools, json, re, threading, subprocess, unicodedata
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import urljoin,urlsplit
from collections import Counter
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]; D=R/'docs'; E=R/'editorial/rsv-seres-vivos'
OUT=R/'build/rim06d';OUT.mkdir(parents=True,exist_ok=True)
BASE='dd65f0018e8c5acdde1c3a752192bdf93c5b03e3'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def old(path):return subprocess.check_output(['git','show',BASE+':'+path],cwd=R)
def soup(p):return BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
def norm(s):return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
data=read(D/'assets/entries.json')
models={'animales':read(E/'rsv06a-modelo.json')['modales'],
        'materiales':read(R/'editorial/rm-materiales/rm06-modelo-integrado.json')['model'],
        'objetos':read(R/'editorial/ro-objetos/ro06-modelo-integrado.json')['model'],
        'tribus':{k:v for k,v in read(R/'editorial/rt-tribus/rt06-modelo-integrado.json')['model'].items() if k in data}}
rim_rows=read(R/'editorial/rim-instrumentos/rim06b5-propuestas.json')['filas']
models={'instrumentos':{r['id']:r['modelo_modal'] for r in rim_rows},**models}
keys={'instrumentos':'instrument_modal','animales':'living_modal','materiales':'material_modal','objetos':'object_modal','tribus':'tribe_modal'}
secondary={'instrumentos':'instrument','animales':'living','materiales':'material','objetos':'object','tribus':'tribe'}
approved=read(E/'rsv05f-auditoria.json')
matrix=read(E/'rsv06b5b-matriz.json')['filas']
scene_paths=approved['escenas']
scenes={Path(x).parent.name:soup(R/x) for x in scene_paths}
triggers={}
for slug,s in scenes.items():
    for a in s.select('a[data-entry]'):
        id=a['data-entry']
        if a.find_parent('li',id=re.compile(r'^fn-\d+$')):continue
        if not a.find_parent(class_='verse-inline'):continue
        triggers.setdefault(id,slug)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(D)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
def go(page,path):
    url=path if path.startswith(base) else base+path
    previous=page.url
    response=page.goto(url,wait_until='domcontentloaded')
    # Playwright returns None for a valid same-document fragment navigation.
    assert (response is not None and response.ok) or (response is None and previous.split('#')[0]==url.split('#')[0] and page.url==url),(url,'navigation')
rim_triggers=[
    ('instrumentos/kinnor','4','gn-4-21',None),
    ('instrumentos/ugab','4','gn-4-21',None),
    ('instrumentos/kinnor','4','gn-4-21',35),
    ('instrumentos/ugab','4','gn-4-21',35),
    ('instrumentos/tof','30-25','gn-31-27',192),
    ('instrumentos/kinnor','30-25','gn-31-27',192),
]
def rim_trigger(page,id,slug,verse,note):
    go(page,'genesis/'+slug+'/index.html#'+verse)
    if note is not None:
        marker=page.locator(f'#{verse} a[data-note="{note}"]')
        assert marker.count()==1,(id,slug,verse,note)
        marker.click()
        nd=page.locator('#note-dialog');nd.wait_for(state='visible')
        a=nd.locator(f'a[data-entry="{id}"]')
    else:
        a=page.locator(f'#{verse} a[data-entry="{id}"]')
    assert a.count()==1 and a.is_visible(),(id,slug,verse,note)
    return a
def trigger(page,id):
    if id.startswith('instrumentos/'):
        return rim_trigger(page,*next(x for x in rim_triggers if x[0]==id)),True
    slug=triggers.get(id)
    go(page,'genesis/'+(slug or '1')+'/index.html')
    a=page.locator(f'.verse-inline a[data-entry="{id}"]:visible').first
    if slug:
        assert a.count(),(id,slug,'missing actual trigger')
        return a,True
    # Prefer actual note link if no direct verse link exists.
    pairs=[p for p in approved['entrantes_bes'] if 'animales/'+p[0]==id and p[3]=='nota']
    if pairs:
        _,slug,verse,_=pairs[0]
        go(page,'genesis/'+slug+'/index.html')
        for n in page.locator('#'+verse+' a[data-note]').all():
            n.click(); nd=page.locator('#note-dialog');nd.wait_for(state='visible')
            a=nd.locator(f'a[data-entry="{id}"]').first
            if a.count():return a,True
            page.keyboard.press('Escape');nd.wait_for(state='hidden')
        raise AssertionError((id,'missing actual note trigger'))
    page.evaluate("""id=>{const a=document.createElement('a');a.id='rsv06d-fixture';a.href=(document.body.dataset.base||'')+'apendices/'+id+'/index.html';a.dataset.entry=id;a.textContent='RSV06d fixture';document.querySelector('main').prepend(a)}""",id)
    return page.locator('#rsv06d-fixture'),False
def bounds(d,id):
    assert d.evaluate('(d)=>d.scrollWidth<=d.clientWidth+2'),(id,'dialog overflow')
    assert d.evaluate('(d)=>{let r=d.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1&&r.top>=-1&&r.bottom<=innerHeight+1}'),(id,'dialog bounds')
def nav(page):
    links=page.locator('nav[aria-label="Principal"] a')
    assert links.all_text_contents()==['Los libros','Apéndices','Bibliografía','Artículos'],page.url
    for a in links.all():
        assert a.is_visible() and a.evaluate('(a)=>{const r=a.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1}'),page.url
def clean_note(page):
    nd=page.locator('#note-dialog')
    if nd.count() and nd.is_visible():page.keyboard.press('Escape');nd.wait_for(state='hidden')
def open_modal(page,a):
    a.click();d=page.locator('#entry-dialog');d.wait_for(state='visible');return d
def validate_dialog(d,id,x,cat):
    title=d.locator('#dialog-title');assert title.evaluate('(n)=>n.firstChild.textContent')==x['name'],id
    sec=title.locator('.'+secondary[cat]+'-title-secondary')
    expected=x.get('transliteration') or ('('+x['qualifier']+')' if x.get('qualifier') else '')
    assert (sec.inner_text() if sec.count() else '')==expected,(id,expected)
    if expected:assert sec.evaluate('(n)=>getComputedStyle(n).display')=='block',id
    if cat=='instrumentos':assert sec.evaluate('(n)=>getComputedStyle(n).fontStyle')=='italic',id
    ps=x.get('paragraphs',[x.get('body')])
    ref=x.get('referral')
    want=ps+(['Ver '+ref['name']+' ↗'] if ref else [])
    assert d.locator('.dialog-text').all_inner_texts()==want,(id,'paragraphs')
    assert d.locator('a.button').count()==1
    assert d.locator('a.button').get_attribute('href').endswith('apendices/'+x['canonical']+'/index.html'),id
    assert d.locator('img,figure').count()==0,id
    if cat=='tribus':
        atlas=d.locator('.map-links a')
        assert atlas.count()==1 and atlas.inner_text()==x['atlas_label']
        assert atlas.get_attribute('href').endswith('#pueblo='+x['canonical'].replace('/','%2F'))
    else:assert d.locator('.map-links,.genealogy-person-links').count()==0,id
    if ref:assert d.locator('.dialog-text a').get_attribute('href').endswith('apendices/'+ref['canonical']+'/index.html'),id
    assert not re.search(r'###|\*\*|\[[^\]]+\]\(',d.locator('#dialog-content').inner_text()),id
    bounds(d,id)
    assert d.evaluate("(d)=>document.activeElement===d.querySelector('.close')"),(id,'focus on open')
def index_test(page,cat,w):
    go(page,'apendices/'+cat+'/index.html');nav(page)
    rows=page.locator('a.entry-row[data-search]')
    count=len(models[cat]);assert rows.count()==count,(cat,rows.count(),count)
    inp=page.locator('#entry-search')
    queries=['zzzxxyy', '']
    if cat=='animales':
        queries=['alamo','PICHON','arbustos','espino','conocimiento','nahas','serpiente','zzzxxyy','']
        wanted={'alamo':'alamo','PICHON':'palomino','arbustos':'zarzal','espino':'centaurea','conocimiento':'arbol-de-la-ciencia-del-bien-y-del-mal','nahas':'serpiente-natural'}
        assert page.locator('.living-index-mark').count()==45 and not page.locator('a[href="nefilim/index.html"] .living-index-mark').count()
    elif cat=='instrumentos':
        queries=['kinnor','arpa','tōf','tamborín','ugab','flauta','zzzxxyy','']
        wanted={'kinnor':'kinnor','arpa':'kinnor','tōf':'tof','tamborín':'tof','ugab':'ugab','flauta':'ugab'}
    else:
        queries=[next(iter(models[cat].values()))['name'],'zzzxxyy',''];wanted={}
    allrows=rows.evaluate_all("(a)=>a.map(x=>[x.dataset.search,x.getAttribute('href')])")
    for q in queries:
        inp.fill(q)
        exp=[href for text,href in allrows if norm(q) in norm(text)]
        got=rows.locator('visible=true') if False else page.locator('a.entry-row[data-search]:visible')
        assert got.evaluate_all("(a)=>a.map(x=>x.getAttribute('href'))")==exp,(cat,q)
        if q in wanted:assert wanted[q]+'/index.html' in exp,(q,exp)
    page.screenshot(path=str(OUT/f'{w}-{cat}-indice.png'))
    return len(queries)
def full_checks(page,id,x,w):
    assert page.url.endswith('/apendices/'+id+'/index.html'),(id,page.url)
    nav(page);h=page.locator('h1')
    assert h.evaluate('(n)=>n.firstChild.textContent').strip()==x['name'],id
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),(id,'page overflow')
    alias=bool(x.get('referral'));slug=id.split('/')[1]
    ims=page.locator('article img')
    assert ims.count()==(0 if alias or slug=='nefilim' else 2 if slug=='alamo' else 1),id
    for i in range(ims.count()):
        im=ims.nth(i);im.scroll_into_view_if_needed();im.evaluate("(i)=>{i.loading='eager'}");im.evaluate('(i)=>i.decode()')
        size=im.evaluate("""i=>{const r=i.getBoundingClientRect();return [i.naturalWidth,i.naturalHeight,r.width,r.height,r.left,r.right]}""")
        assert min(size[:4])>0 and size[4]>=-1 and size[5]<=w+1,(id,size)
        assert abs(size[2]/size[3]/(size[0]/size[1])-1)<.021,(id,'ratio',size)
        cap=im.locator('xpath=ancestor::figure').locator('figcaption')
        assert cap.is_visible() and cap.inner_text().strip() and cap.evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)>=12&&e.scrollWidth<=e.clientWidth+2'),id
        fig=im.locator('xpath=ancestor::figure')
        fig.screenshot(path=str(OUT/f'{w}-{slug}-fig{i+1}.png'))
        url=page.url;im.locator('xpath=parent::a').click()
        page.wait_for_url('**/*.webp');assert page.locator('img').first.evaluate('(i)=>i.naturalWidth>0')
        page.go_back(wait_until='domcontentloaded');assert page.url==url
    return ims.count()
def rim_full_checks(page,id,x,w):
    nav(page);h=page.locator('h1')
    assert h.evaluate('(n)=>n.firstChild.textContent').strip()==x['name'],id
    assert h.locator('.instrument-title-secondary').inner_text()==x['transliteration']
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),id
    figs=page.locator('figure[data-rim04]')
    assert figs.count()==2,id
    for fig in figs.all():
        im=fig.locator('img');im.scroll_into_view_if_needed()
        im.evaluate("(i)=>{i.loading='eager'}");im.evaluate('(i)=>i.decode()')
        size=im.evaluate("""i=>{const r=i.getBoundingClientRect();return [i.naturalWidth,i.naturalHeight,r.width,r.height,r.left,r.right]}""")
        assert min(size[:4])>0 and size[4]>=-1 and size[5]<=w+1,(id,size)
        assert abs(size[2]/size[3]/(size[0]/size[1])-1)<.021,(id,'ratio',size)
        cap=fig.locator('figcaption')
        assert cap.is_visible() and cap.inner_text().strip() and cap.evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)>=12&&e.scrollWidth<=e.clientWidth+2'),id
        fig.screenshot(path=str(OUT/f'{w}-{fig.get_attribute("data-rim04")}.png'))
        link=fig.locator('a.instrument-photo-view');url=urljoin(page.url,link.get_attribute('href'))
        assert link.get_attribute('target')=='_blank' and url==urljoin(page.url,im.get_attribute('src'))
        with page.expect_popup() as pop:link.click()
        popup=pop.value
        try:
            popup.wait_for_url(url,wait_until='domcontentloaded',timeout=20000)
            assert popup.url==url,(id,popup.url,url)
            if url.endswith('.svg'):assert popup.locator('svg').count()>=1
            else:
                pic=popup.locator('img').first;pic.wait_for()
                assert pic.evaluate('(i)=>i.decode().then(()=>i.naturalWidth>0)')
        finally:popup.close()
    page.screenshot(path=str(OUT/f'{w}-{id.split("/")[-1]}-ficha.png'),full_page=True)
    return figs.count()
def all_rim_triggers(page,w):
    stats=Counter()
    for id,slug,verse,note in rim_triggers:
        a=rim_trigger(page,id,slug,verse,note);d=open_modal(page,a)
        validate_dialog(d,id,models['instrumentos'][id],'instrumentos')
        page.screenshot(path=str(OUT/f'{w}-{slug}-{id.split("/")[-1]}-{note or "texto"}.png'))
        page.keyboard.press('Escape');d.wait_for(state='hidden')
        assert a.evaluate('(a)=>document.activeElement===a'),(id,note,'return focus')
        if note is not None:clean_note(page)
        stats['nota' if note is not None else 'texto']+=1
    assert stats=={'texto':2,'nota':4}
    return dict(stats)
def run_modals(browser,w):
    h={320:700,390:844,1280:900}[w]
    page=browser.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
    page.set_default_timeout(12000)
    errors=[];http=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda r:http.append([r.status,r.url]) if r.status>=400 and r.url.startswith(base) else None)
    # Restrict browser to candidate resources, do not probe external sources.
    page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
    result={}
    for cat,items in models.items():
        stats=Counter();fixtures=[]
        stats['busquedas']=index_test(page,cat,w)
        for id,x in items.items():
            a,real=trigger(page,id)
            if not real:fixtures.append(id)
            d=open_modal(page,a);validate_dialog(d,id,x,cat)
            if cat in ('instrumentos','animales') or id.split('/')[1] in ('piedra','altar','israelitas','levitas','agua','abrevadero'):
                page.screenshot(path=str(OUT/f'{w}-{id.replace("/","-")}-modal.png'))
            d.locator('.close').click();d.wait_for(state='hidden')
            assert a.evaluate('(a)=>document.activeElement===a'),(id,'button focus')
            d=open_modal(page,a);page.keyboard.press('Escape');d.wait_for(state='hidden')
            assert a.evaluate('(a)=>document.activeElement===a'),(id,'Escape focus')
            d=open_modal(page,a)
            if x.get('referral'):
                d.locator('.dialog-text a').click();page.wait_for_url('**/apendices/'+x['referral']['canonical']+'/index.html')
                stats['remisiones']+=1
                a,_=trigger(page,id);d=open_modal(page,a)
            d.locator('a.button').click();page.wait_for_url('**/apendices/'+x['canonical']+'/index.html')
            nav(page)
            if cat=='animales':stats['imagenes']+=full_checks(page,id,x,w)
            if cat=='instrumentos':stats['imagenes']+=rim_full_checks(page,id,x,w)
            stats.update({'modales':1,'reales':int(real),'foco_y_cierre':1,'fichas':1})
            clean_note(page)
        result[cat]={**stats,'fixtures':fixtures}
        print('RIM06D CAT',w,cat,json.dumps(result[cat],ensure_ascii=False),flush=True)
    # RT atlas, canonical redirect and related links; compare approved labels.
    for id in ['tribus/arvadeo','tribus/hebreos','tribus/levitas','tribus/zuzitas']:
        a,_=trigger(page,id);d=open_modal(page,a);d.locator('.map-links a').click()
        page.wait_for_function("(name)=>document.querySelector('#atlas-details h2')?.textContent===name",arg=models['tribus'][models['tribus'][id]['canonical']]['name'])
        if id=='tribus/levitas':assert 'Sin territorio compacto' in page.locator('#atlas-details').inner_text()
        if id=='tribus/zuzitas':assert 'Localización desconocida' in page.locator('#atlas-details').inner_text()
        page.locator('#atlas-details .atlas-detail-link').click()
        page.wait_for_url('**/apendices/'+models['tribus'][id]['canonical']+'/index.html')
    go(page,'apendices/tribus/amorreo/index.html');page.wait_for_url('**/apendices/tribus/amorreos/index.html')
    related=read(R/'editorial/rt-tribus/rt07-control-preliminar.json')['propuestas']['RT-07a.3']
    for id,dest in related.items():
        a,real=trigger(page,id);assert real,id
        d=open_modal(page,a);link=d.locator('.related-tribe-links a');link.wait_for(state='visible')
        assert link.get_attribute('href').endswith('apendices/'+dest+'/index.html')
        link.click();page.wait_for_url('**/apendices/'+dest+'/index.html')
    result['regresion_atlas']=4;result['regresion_relaciones_rt']=len(related)
    result['disparadores_RIM']=all_rim_triggers(page,w)
    result['errores_js']=errors;result['errores_http']=http
    (OUT/f'visual-{w}.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    assert not errors and not http,(errors,http)
    assert result['animales']['imagenes']==36 and result['animales']['remisiones']==10
    assert result['instrumentos']['imagenes']==6 and result['instrumentos']['reales']==3 and not result['instrumentos']['fixtures']
    page.close();print('RIM06D VISUAL OK',w,flush=True)
def reveal(a):
    assert a.count()
    if a.evaluate("(a)=>!!a.closest('details:not([open])')"):
        a.locator('xpath=ancestor::details').locator('summary').click()
def run_routes(browser):
    page=browser.new_page(viewport={'width':390,'height':844},reduced_motion='reduce')
    page.set_default_timeout(12000)
    errors=[];http=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda r:http.append([r.status,r.url]) if r.status>=400 and r.url.startswith(base) else None)
    page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
    counts=Counter()
    for f in rim_rows:
        id=f['id'];path='apendices/'+id+'/index.html'
        for target in f['propuesta_fuente']['reference_links']:
            go(page,path)
            a=page.locator(f'article a[href$="{target}"]').first;reveal(a)
            a.click();page.wait_for_url('**/'+target)
            anchor=urlsplit(page.url).fragment
            assert page.locator('#'+anchor).count()==1,(id,target)
            counts['retornos']+=1
        go(page,path)
        p6=page.locator('article a[data-p6-backref]')
        dests=p6.evaluate_all("(a)=>a.map(x=>[x.getAttribute('href'),x.dataset.p6Backref])")
        for href,anchor in dests:
            go(page,path);a=page.locator(f'article a[data-p6-backref="{anchor}"]').first;reveal(a)
            url=urljoin(page.url,href);a.click();page.wait_for_url(url)
            marker=page.locator(f'#{anchor} a[data-note="192"]');assert marker.count()==1
            marker.click();nd=page.locator('#note-dialog');nd.wait_for(state='visible')
            q=nd.locator(f'a[data-entry="{id}"]');d=open_modal(page,q)
            validate_dialog(d,id,models['instrumentos'][id],'instrumentos')
            page.keyboard.press('Escape');d.wait_for(state='hidden');clean_note(page)
            counts['p6']+=1
        for b in f['propuesta_fuente']['bibliography']:
            go(page,path);a=page.locator(f'article a[href$="#{b}"]').first;reveal(a)
            a.click();page.wait_for_url('**/bibliografia/index.html#'+b)
            ret=page.locator(f'#{b} a[href$="apendices/{id}/index.html"]').first;reveal(ret)
            ret.click();page.wait_for_url('**/'+path);counts['bibliografia']+=1
        for other in f['propuesta_fuente']['related']:
            go(page,path);a=page.locator(f'article a[href$="apendices/{other}/index.html"]').first;reveal(a)
            a.click();page.wait_for_url('**/apendices/'+other+'/index.html');counts['relaciones']+=1
    assert counts=={'retornos':4,'p6':2,'bibliografia':18,'relaciones':6},counts
    assert not errors and not http,(errors,http)
    (OUT/'rutas.json').write_text(json.dumps(dict(counts),ensure_ascii=False,indent=2)+'\n')
    print('RIM06D ROUTES OK',dict(counts),flush=True);page.close()

def static():
    from stage_genesis_rim import load,inventory,compare,tree
    m,original,expected=load();compare(inventory(D),expected)
    prev=json.loads(old('docs/assets/entries.json'))
    assert set(prev)==set(data)
    assert all(prev[k]==data[k] for k in data if not k.startswith('instrumentos/'))
    assert [len(models[k]) for k in keys]==[3,46,27,36,46]
    for cat in ('animales','materiales','objetos','tribus'):
        for id in models[cat]:
            assert prev[id][keys[cat]]==data[id][keys[cat]],id
        for p in (D/'apendices'/cat).rglob('index.html'):
            assert p.read_bytes()==old(str(p.relative_to(R))),p
    assert len(set(expected)-set(original))==3
    assert len([p for p in expected if p in original and original[p]!=expected[p]])==9
    print('RIM06D REGRESSION STATIC OK',len(data)-3,'unmodified modals; RT/RM/RO/RSV pages preserved',flush=True)

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--width',type=int,choices=[320,390,1280]);a.add_argument('--routes',action='store_true');a.add_argument('--static',action='store_true');args=a.parse_args()
    try:
        if args.static:static()
        else:
            with sync_playwright() as pw:
                browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
                if args.routes:run_routes(browser)
                else:run_modals(browser,args.width)
                browser.close()
    finally:server.shutdown()
