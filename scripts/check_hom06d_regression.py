#!/usr/bin/env python3
"""HOM-06d.4: independent regression against the last published RIM snapshot."""
import functools,json,subprocess,threading,unicodedata
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import stage_genesis_hom as hom
R=Path(__file__).resolve().parents[1]
D=R/'docs'; E=R/'editorial/hom-menciones'; OUT=R/'build/hom06d'
OUT.mkdir(parents=True,exist_ok=True)
m,base,expected=hom.load()
hom.compare(hom.inventory(D),expected)
def old(p):return hom.git('show',m['base_publica']+':'+p)
def read(p):return (R/p).read_bytes()
def soup(b):return BeautifulSoup(b,'html.parser')
def norm(t):return ''.join(c for c in unicodedata.normalize('NFD',t.lower()) if not unicodedata.combining(c))
cats={'tribus':'tribe_modal','materiales':'material_modal','objetos':'object_modal','animales':'living_modal','instrumentos':'instrument_modal'}
a=json.loads(old('docs/assets/entries.json')); b=json.loads(read('docs/assets/entries.json'))
assert len(a)==597 and len(b)==598
assert set(b)-set(a)=={'materiales/ladano'} and not set(a)-set(b)
fields={}
for k,x in a.items():
    diff={f for f in set(x)|set(b[k]) if x.get(f)!=b[k].get(f)}
    if diff:
        fields[k]=sorted(diff)
        assert k.split('/')[0] in cats and k.split('/')[0]!='instrumentos',(k,diff)
        assert diff==({'title','body','material_modal'} if k=='materiales/mirra' else {'mentions'}),(k,diff)
assert len(fields)==49
delta={p for p in base.keys()&expected.keys() if base[p]!=expected[p]}
assert len(delta)==64 and len(base.keys()-expected.keys())==0
assert all(base[p]==expected[p] for p in base if p.startswith(('docs/apendices/instrumentos/','docs/assets/rim','docs/apendices/atlas-pueblos/'))), 'RIM or atlas regression'
p='docs/genesis/index.html'
fix="<style>/* HOM-06d: ajuste del índice en pantallas estrechas. */@media(max-width:360px){.book-hero{grid-template-columns:1fr}.chapter-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}</style>".encode('utf-8')
assert read(p).count(fix)==1 and read(p).replace(fix,b'')==old(p)
# All existing illustrations, captions, and headings of changed fichas must survive.
# Mirra's approved textual change and Ládano's new page are the only semantic exception here.
def signature(h,selector):
    return [str(x) for x in h.select(selector)]
checked_fichas=[]
for p in sorted(delta):
    if not p.startswith('docs/apendices/') or p.count('/')!=4 or not p.endswith('index.html'):continue
    x,y=soup(old(p)),soup(read(p))
    for selector in ('article figure','article img','article h1'):
        before_sig,after_sig=signature(x,selector),signature(y,selector)
        if p=='docs/apendices/materiales/mirra/index.html' and selector=='article h1':
            assert len(before_sig)==len(after_sig)==1 and 'mōr/lōṭ' in before_sig[0]
            assert before_sig[0].replace('mōr/lōṭ','mōr')==after_sig[0],(p,selector)
        else:
            assert before_sig==after_sig,(p,selector)
    checked_fichas.append(p)
index_rows={}
for cat in cats:
    p=f'docs/apendices/{cat}/index.html'
    x,y=soup(old(p)),soup(read(p))
    def rows(h):
        return {r['href']:(r.get('data-search'),r.get_text(' ',strip=True),str(r.select_one('.entry-row-tail'))) for r in h.select('a.entry-row[data-search]')}
    before,after=rows(x),rows(y)
    assert before.keys()<=after.keys(),cat
    assert set(after)-set(before)==({'ladano/index.html'} if cat=='materiales' else set()),cat
    for k in before:
        if cat=='materiales' and k=='mirra/index.html':
            t,label,tail=before[k]
            assert 'mōr/lōṭ' in t and 'mōr/lōṭ' in label
            assert after[k]==(t.replace('mōr/lōṭ','mōr'),label.replace('mōr/lōṭ','mōr'),tail),(cat,k)
        else:
            assert before[k]==after[k],(cat,k,before[k],after[k])
    index_rows[cat]=len(after)
scenes=json.loads((E/'hom00-inventario.json').read_text())['escenas']
real=set()
for p in scenes:
    h=soup(read(p))
    for el in h.select('.verse-inline[id^=gn-],li[id^=fn-]'):
        real.update(a['data-entry'] for a in el.select('a[data-entry]'))
models={k:v for k,v in b.items() if k.split('/')[0] in cats}
fixtures=sorted(k for k in models if k not in real and k.split('/')[0]!='instrumentos')
report={'preserved_files':len(base)-len(delta),'changed_files':len(delta),'modal_fields_changed':fields,'protected_fichas':checked_fichas,'index_rows':index_rows,'fixture_only_ids':fixtures,'browser':[]}
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(D)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
def go(page,p):
    r=page.goto(url+p,wait_until='domcontentloaded')
    assert r and r.ok,(p,r)
def modal(page,a,k):
    a.click()
    d=page.locator('#entry-dialog');d.wait_for(state='visible')
    model=models[k][cats[k.split('/')[0]]]
    assert d.locator('#dialog-title').evaluate('(n)=>n.firstChild.textContent')==model['name'],k
    assert d.locator('a.button').get_attribute('href').endswith('apendices/'+model['canonical']+'/index.html'),k
    assert d.locator('img,figure').count()==0,k
    cat=k.split('/')[0]
    # RT stores the approved summary in entry.body, not in tribe_modal.
    expected_text=[models[k]['body']] if cat=='tribus' else model['paragraphs']
    if cat=='tribus':
        atlas=d.locator('.map-links a')
        assert atlas.count()==1 and atlas.inner_text()==model['atlas_label'],(k,'atlas label')
        assert atlas.get_attribute('href').endswith('#pueblo='+model['canonical'].replace('/','%2F')),(k,'atlas target')
    if model.get('referral'):expected_text=expected_text+['Ver '+model['referral']['name']+' ↗']
    actual=d.locator('.dialog-text').all_inner_texts()
    assert actual==expected_text,(k,'modal paragraphs',actual,expected_text)
    assert d.evaluate('(d)=>{let r=d.getBoundingClientRect();return d.scrollWidth<=d.clientWidth+2&&r.left>=-1&&r.right<=innerWidth+1&&r.top>=-1&&r.bottom<=innerHeight+1}'),k
    assert d.evaluate('(d)=>document.activeElement===d.querySelector(".close")'),k
    page.keyboard.press('Escape');d.wait_for(state='hidden')
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for w,h in [(390,844),(1440,900)]:
            page=browser.new_page(viewport={'width':w,'height':h})
            page.set_default_timeout(12000)
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
            searches=0
            queries={'tribus':['heteo','amorreo'],'materiales':['ládano','ladano','mirra'],'objetos':['puerta'],'animales':['PICHON','arbustos','espino','conocimiento','nahas'],'instrumentos':['kinnor','arpa','tōf','tamborín','ugab','flauta']}
            for cat in cats:
                go(page,f'apendices/{cat}/index.html')
                rows=page.locator('a.entry-row[data-search]')
                assert rows.count()==index_rows[cat],cat
                entries=rows.evaluate_all('(a)=>a.map(x=>[x.dataset.search,x.getAttribute("href")])')
                for q in queries[cat]+['zzzxxyy','']:
                    page.locator('#entry-search').fill(q)
                    want=[href for t,href in entries if norm(q) in norm(t)]
                    got=page.locator('a.entry-row[data-search]:visible').evaluate_all('(a)=>a.map(x=>x.getAttribute("href"))')
                    assert got==want,(cat,q,got,want)
                    searches+=1
                if cat=='materiales':
                    page.locator('#entry-search').fill('ladano')
                    assert page.locator('a[href="ladano/index.html"]:visible').count()==1
                if cat=='animales':
                    assert page.locator('.living-index-mark').count()==45 and not page.locator('a[href="nefilim/index.html"] .living-index-mark').count()
            cases=[('kinnor','4','gn-4-21',None),('ugab','4','gn-4-21',None),('kinnor','4','gn-4-21',35),('ugab','4','gn-4-21',35),('tof','30-25','gn-31-27',192),('kinnor','30-25','gn-31-27',192)]
            for slug,scene,verse,note in cases:
                k='instrumentos/'+slug
                go(page,'genesis/'+scene+'/index.html')
                if note:
                    page.locator(f'#{verse} a[data-note="{note}"]').click()
                    nd=page.locator('#note-dialog');nd.wait_for(state='visible')
                    a=nd.locator(f'a[data-entry="{k}"]')
                else:a=page.locator(f'#{verse} a[data-entry="{k}"]')
                assert a.count()==1,k
                modal(page,a,k)
                if note:nd.locator('.close').click();nd.wait_for(state='hidden')
            # Explicitly distinguish synthetic coverage from actual scene occurrences.
            for k in fixtures:
                go(page,'genesis/1/index.html')
                page.evaluate("""k=>{let a=document.createElement('a');a.id='hom-fixture';a.href=(document.body.dataset.base||'')+'apendices/'+k+'/index.html';a.dataset.entry=k;a.textContent='HOM regression fixture';document.querySelector('main').prepend(a)}""",k)
                modal(page,page.locator('#hom-fixture'),k)
            assert not errors,errors
            report['browser'].append({'width':w,'index_searches':searches,'real_instrument_triggers':len(cases),'synthetic_modal_triggers':len(fixtures),'js_errors':errors})
            page.close()
        browser.close()
finally:
    server.shutdown()
    (OUT/'regression.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
