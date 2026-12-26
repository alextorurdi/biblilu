#!/usr/bin/env python3
"""Verify the authorized HOM snapshot; preflight does not contact the public site."""
import argparse, concurrent.futures, hashlib, json, time
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request,urlopen
import stage_genesis_hom as hom
R=Path(__file__).resolve().parents[1]
E=R/'editorial/hom-menciones'
parser=argparse.ArgumentParser()
parser.add_argument('--preflight',action='store_true')
args=parser.parse_args()
rum_manifest=R/'editorial/rum-medidas/rum06-reconstruction.json'
rum=json.loads(rum_manifest.read_text()) if rum_manifest.exists() else {}
if not args.preflight and rum.get('release_ready') is True:
    # HOM remains an immutable historical checkpoint; validate its snapshot
    # and compare the current site against only the authorized successor delta.
    m=json.loads(hom.M.read_text())
    auth=json.loads((E/'hom07-autorizacion.json').read_text())
    assert m['publicacion_autorizada'] is True and auth['publicacion_autorizada'] is True
    assert auth['candidato']==m['candidato'] and auth['sha256_patch']==m['sha256_patch']
    expected=hom.tree(m['candidato'],'docs')
    hom.compare(expected,m['inventario_docs'])
    assert hashlib.sha256(hom.git('-c','core.quotePath=true','diff','--binary','--full-index','--no-ext-diff','--no-renames',m['base_publica'],m['candidato'],'--','docs')).hexdigest()==m['sha256_patch']
    a=json.loads((R/'editorial/rum-medidas/rum07-autorizacion.json').read_text())
    assert a['publicacion_autorizada'] is True and a['authorization_text']==rum['publication_authorization']
    assert a['inventory_sha256']==rum['inventory_sha256'] and a['snapshot']==rum['snapshot']
    hom.compare(hom.tree(rum['base_publica'],'docs'),expected)
    # Reproducir primero el inventario histórico HOM → RUM desde su base exacta.
    rl_dir=R/'editorial/rl-lugares/rl07'
    rl_auth=json.loads((rl_dir/'autorizacion.json').read_text())
    rl=json.loads((rl_dir/'paquete.json').read_text())
    assert rl_auth['inventario']==hom.blob(rl_dir/'paquete.json')
    assert rl_auth['base']==rl['base']
    # El acta incorpora el inventario después de congelar el contenido.
    # Verificar los dos árboles completos y el paquete que consta en el acta.
    assert hom.git('rev-parse',rl_auth['revision']+':editorial/rl-lugares/rl07/paquete.json').decode().strip()==rl_auth['inventario']
    for folder in ('docs','data'):
        assert hom.git('rev-parse',rl_auth['revision']+':'+folder)==hom.git('rev-parse',rl['revision']+':'+folder)
    source=hom.tree(rl['revision'],'docs') | hom.tree(rl['revision'],'data')
    assert all(source[p][1]==h for p,h in rl['objetos'].items())
    assert len(rl['objetos'])==184
    from stage_rl07 import con_cabecera
    rl['objetos']=con_cabecera(rl['objetos'])
    current=hom.tree(rl['base'],'docs')
    def rum_digest(path):
        return hashlib.sha256(hom.git('show',rl['base']+':'+path)).hexdigest()
    changed={k for k in expected if expected[k]!=current.get(k)}
    added=set(current)-set(expected)
    allowed={'docs/'+p for p in ['index.html','apendices/index.html','assets/style.css','assets/entries.json','apendices/medidas/index.html','bibliografia/index.html','apendices/objetos/aretes/index.html','genesis/24/index.html','genesis/27-41/index.html']}
    allowed|={'docs/apendices/medidas/'+k+'/index.html' for k in ['codo','diezmo','kibra','qesita','quinto','sea','siclo']}
    assert changed==allowed and set(expected)<=set(current) and len(added)==8
    assert added=={'docs/apendices/medidas/beka/index.html'}|{'docs/assets/rum04-medidas/'+k for k in ['beka.svg','codo.svg','diezmo.svg','quinto.svg','sea.svg','siclo.svg','vara-met.webp']}
    for path,digest in m['metadatos'].items():
        assert hom.tree(m['candidato'],path)[path][1]==digest,path
        if path not in rum['metadata_sha256']:assert hom.blob(R/path)==digest,path
    for path,digest in rum['metadata_sha256'].items():assert rum_digest(path)==digest,path
    full={p.removeprefix('docs/'):rum_digest(p) for p in current}
    assert hashlib.sha256((json.dumps(full,sort_keys=True,indent=2)+'\n').encode()).hexdigest()==rum['inventory_sha256']
    # Verificar todos los archivos de la edición sucesora, sin excluir los modificados.
    # Reproducir el control RL en su revisión exacta y comprobar después toda la entrega RON.
    from stage_ron07 import BASE, RELEASE, verify_release
    verify_release()
    actual=hom.tree(BASE,'docs')
    delta={p:v[1] for p,v in actual.items() if current.get(p)!=v}
    assert set(current)<=set(actual)
    assert delta=={p:h for p,h in rl['objetos'].items() if p.startswith('docs/')}
    assert len(delta)==182 and len(actual)==1043
    assert {p for p in rl['objetos'] if p.startswith('data/')}=={'data/entries.json','data/registro_maestro.json'}
    for path in rum['metadata_sha256']:
        if path in rl['objetos']:assert hom.tree(BASE,path)[path][1]==rl['objetos'][path],path
        else:assert hom.tree(BASE,path)[path][1]==hom.tree(rl['base'],path)[path][1],path
    actual=hom.inventory(R/'docs')
    hom.compare(actual,hom.tree(RELEASE,'docs'))
    print('RON SUCCESSOR OK',len(actual),flush=True)
    paths={p.removeprefix('docs/'):hashlib.sha256((R/p).read_bytes()).hexdigest() for p in actual if p!='docs/.nojekyll'}
    print('RL SUCCESSOR OK',len(delta),len(paths),flush=True)
    sentinels=sorted({'apendices/mapas/index.html'} | set(paths)&{p.removeprefix('docs/') for p in m['modificados']+m['nuevos']})
    print('HOM SUCCESSOR REGRESSION OK',len(expected)-len(changed),'unchanged files; authorized RUM delta',len(changed),len(added),flush=True)
else:
    m,_,expected=hom.load()
    hom.compare(hom.inventory(R/'docs'),expected)
    assert hashlib.sha256(hom.git('-c','core.quotePath=true','diff','--binary','--full-index','--no-ext-diff','--no-renames',m['base_publica'],m['candidato'],'--','docs')).hexdigest()==m['sha256_patch']
    paths={p.removeprefix('docs/'):hashlib.sha256((R/p).read_bytes()).hexdigest() for p in expected if p!='docs/.nojekyll'}
    assert paths and len(expected)==996
    if args.preflight:
        assert not m['publicacion_autorizada']
        print('HOM PUBLIC PREFLIGHT OK',len(paths),'HTTP resources; no public requests')
        raise SystemExit(0)
    auth=json.loads((E/'hom07-autorizacion.json').read_text())
    assert m['publicacion_autorizada'] is True and auth['publicacion_autorizada'] is True
    assert auth['candidato']==m['candidato'] and auth['sha256_patch']==m['sha256_patch']
    assert not hom.git('diff',m['candidato'],'HEAD','--','docs')
    sentinels=[p.removeprefix('docs/') for p in m['modificados']+m['nuevos']]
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
report={'candidate':m['candidato'],'total':len(rows),'matches':len(rows)-len(bad),'errors':bad,'results':rows}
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
