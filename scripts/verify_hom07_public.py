#!/usr/bin/env python3
"""Verify a certified edition locally, then check its published resources."""
import argparse, concurrent.futures, hashlib, json, time
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request,urlopen
R=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--preflight',action='store_true')
args=parser.parse_args()
from control_edicion import verify, R5, DI_CB, DI_LINK, DI_IM, DI_FF, DI_UM, EDICIONES
version, inventory = verify()
edition = EDICIONES[version]
paths = {k:v for k,v in inventory.items() if k != '.nojekyll'}
sentinels = ['assets/app.js','assets/style.css','assets/tentacion.webp',
             'apendices/objetos/yugo/index.html','apendices/onomastico/cain/index.html',
             'apendices/mapas/index.html','genesis/27/index.html']
if version == DI_UM:
    sentinels.extend(['apendices/medidas/index.html', 'assets/equivalencias.js', 'assets/entries.json',
                      'apendices/medidas/codo/index.html', 'apendices/medidas/abib/index.html'])
if version in (DI_FF, DI_UM):
    sentinels.extend(['assets/fauna.js', *[f'assets/lamina-{i:02}.webp' for i in range(1,14)]])
if version in (DI_IM, DI_FF, DI_UM):
    sentinels.extend(['apendices/instrumentos/index.html', 'assets/musica.js',
                      *[f'assets/musica-{i}.webp' for i in range(9)]])
if version in (DI_LINK, DI_IM, DI_FF, DI_UM):
    sentinels.extend(['index.html', 'apendices/index.html'])
if version in (DI_CB, DI_LINK, DI_IM, DI_FF, DI_UM):
    sentinels.extend(['assets/despensa.js', *[f'assets/despensa-{i}.webp' for i in range(6)]])
if version in (R5, DI_CB, DI_LINK, DI_IM, DI_FF, DI_UM):
    sentinels.extend(['apendices/animales/index.html', 'apendices/alimentos/index.html',
                      'apendices/extraordinarios/index.html', 'assets/animales/abeja.webp'])
if args.preflight:
    print(edition, 'PREFLIGHT OK', len(paths))
    raise SystemExit(0)
base='https://alextorurdi.github.io/biblilu/'
def probe(p):
    try:
        req=Request(base+quote(p,safe='/')+'?hom='+paths[p][:16],headers={'User-Agent':'BIBLILU-HOM-verification','Cache-Control':'no-cache','Accept-Encoding':'identity'})
        with urlopen(req,timeout=25) as f:
            digest=hashlib.sha256(f.read()).hexdigest()
            return {'path':p,'status':f.status,'sha256':digest,'expected':paths[p],'ok':f.status==200 and digest==paths[p]}
    except Exception as e:return {'path':p,'ok':False,'error':str(e)}
def batch(items):
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:return list(pool.map(probe,items))
for i in range(24):
    rows=batch(sentinels)
    if all(r['ok'] for r in rows):break
    print('HOM propagation',i+1,sum(r['ok'] for r in rows),len(rows),flush=True)
    time.sleep(15)
else:raise RuntimeError('HOM public sentinels do not match')
rows=batch(sorted(paths))
bad=[r['path'] for r in rows if not r['ok']]
if bad:
    time.sleep(10)
    retry={r['path']:r for r in batch(bad)}
    rows=[retry.get(r['path'],r) for r in rows]
bad=[r for r in rows if not r['ok']]
out=R/'build/hom07-public';out.mkdir(parents=True,exist_ok=True)
report={'candidate':version,'edition':edition,'total':len(rows),'matches':len(rows)-len(bad),'errors':bad,'results':rows}
(out/'http.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('HOM PUBLIC HTTP',len(rows)-len(bad),'/',len(rows),flush=True)
assert not bad,bad[:10]
from playwright.sync_api import sync_playwright
browser_report=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width in (320,390,1440):
        page=browser.new_page(viewport={'width':width,'height':900})
        page.set_default_timeout(20000)
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
        for p in ['genesis/index.html','apendices/materiales/index.html','apendices/materiales/ladano/index.html','genesis/37/index.html','genesis/41-46/index.html']:
            r=page.goto(base+p+'?hom='+paths[p][:16],wait_until='domcontentloaded')
            assert r and r.ok,p
            assert page.locator('nav[aria-label="Principal"] a').count()==4,p
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),p
            if 'ladano/index.html' in p:
                ims=page.locator('figure[data-hom] img')
                assert ims.count()==2
                for im in ims.all():
                    im.scroll_into_view_if_needed();im.evaluate('(i)=>i.decode()')
            if p.startswith('genesis/') and p!='genesis/index.html':
                n=217 if '/37/' in p else 238
                if (R/'editorial/rl-lugares/rl07/autorizacion.json').exists():
                    notes=json.loads((R/'editorial/rl-lugares/rl05/notas.json').read_text())
                    n=next(x['despues'] for x in notes['equivalencias'] if x['antes']==n)
                page.locator(f'a[data-note="{n}"]').first.click()
                nd=page.locator('#note-dialog');nd.wait_for(state='visible')
                nd.locator('a[data-entry="materiales/ladano"]').click()
                d=page.locator('#entry-dialog');d.wait_for(state='visible')
                assert d.locator('#dialog-title').evaluate('(n)=>n.firstChild.textContent')=='Ládano'
                d.locator('.close').click();nd.locator('.close').click()
        assert not errors,errors
        browser_report.append({'width':width,'pages':5,'notes':2,'js_errors':errors})
        page.close()
    browser.close()
(out/'browser.json').write_text(json.dumps(browser_report,indent=2)+'\n')
print('HOM PUBLIC BROWSER OK',flush=True)
