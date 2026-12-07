#!/usr/bin/env python3
"""RM-06d: verify synchronized data, precise editorial edits, and preserved categories."""
import json,re,subprocess
from pathlib import Path
from bs4 import BeautifulSoup
from apply_rm06 import model,FIX,NEW
R=Path(__file__).resolve().parents[1];D=R/'docs';E=R/'editorial/rm-materiales'
BASE='4fe3efa6523def934532192a2351b574a9109e6d'
def read(p):return p.read_text(encoding='utf-8')
def load(p):return json.loads(read(p))
def old(p):return subprocess.check_output(['git','show',BASE+':'+p.relative_to(R).as_posix()],cwd=R,text=True)
def byid(x):return {e['id']:e for e in x}
m=model();assert m==load(E/'rm06-modelo-integrado.json')['model']
mp=D/'assets/entries.json';sp=R/'data/entries.json';rp=R/'data/registro_maestro.json'
modal=load(mp);source=byid(load(sp));registry=byid(load(rp)['entidades'])
oldmodal=json.loads(old(mp));oldsource=byid(json.loads(old(sp)));oldregistry=byid(json.loads(old(rp))['entidades'])
assert len(modal)==597 and len(source)==len(registry)==598
for a,b in [(modal,oldmodal),(source,oldsource),(registry,oldregistry)]:
    assert a.keys()==b.keys()
    assert all(a[k]==v for k,v in b.items() if not k.startswith('materiales/'))
    assert {k for k in a if k.startswith('materiales/')}==set(m)
real={};links=0
for p in (D/'genesis').glob('*/index.html'):
    s=read(p);assert s==old(p),p
    for id in re.findall(r'data-entry="(materiales/[^"]+)"',s):
        assert id in m,id
        real.setdefault(id,str(p.relative_to(D)));links+=1
# Count verse-only links separately (notes may contain other triggers).
verse_links=0
for p in (D/'genesis').glob('*/index.html'):
    soup=BeautifulSoup(read(p),'html.parser')
    verse_links+=len(soup.select('.verse-inline[id^="gn-"] a[data-entry^="materiales/"]'))
assert verse_links==156,verse_links
p6=0;related=0;refcount=0;words=[];doubles=[]
for id,x in m.items():
    p=D/'apendices'/id/'index.html';slug=id.split('/')[1];s=read(p);prior=old(p)
    if slug in FIX:assert prior.count(FIX[slug])==1 and s==prior.replace(FIX[slug],FIX[slug][:-1]),id
    else:assert s==prior,id
    y=modal[id];z=source[id];r=registry[id]
    assert y['title']==z['title']==r['titulo']==x['title']
    assert z['transliteration']==r['transliteracion']==x['transliteration']
    assert y['body']==z['modal_body']==x['body'] and z['body']==x['full_body']
    assert y['material_modal']=={k:x[k] for k in ('name','transliteration','canonical','paragraphs')}
    assert not re.search(r'###|\*\*|\[[^\]]+\]\(',y['body']),id
    assert z['references']==r['referencias_biblicas']==x['references']
    assert z['reference_links']==r['enlaces_referencias']==x['reference_links']
    assert z['related']==r['relaciones_fichas']==x['related']
    for cur,pre,key in [(y,oldmodal[id],'mentions'),(z,oldsource[id],'mentions'),(r,oldregistry[id],'menciones_registradas')]:
        expected=list(pre[key])
        if id in NEW and NEW[id] not in expected:expected.append(NEW[id])
        assert cur[key]==expected,(id,key)
    if id=='materiales/plata':
        assert x['transliteration']=='kesep̄' and 'keseph' in r['variantes_aprobadas']
    soup=BeautifulSoup(s,'html.parser')
    assert len(soup.select('figure.material-photo'))==1
    assert len(soup.select('header nav a'))==4
    p6+=len(soup.select('a[data-p6-backref]'))
    related+=len(x['related']);refcount+=len(x['reference_links'])
    for link in x['reference_links']:
        path,anchor=link.split('#')
        assert (D/path).is_file() and 'id="'+anchor+'"' in read(D/path),(id,link)
    words.append(len(x['body'].split()))
    if len(x['paragraphs'])==2:doubles.append(id)
assert p6==55
assert len(doubles)==5
assert read(D/'apendices/materiales/index.html')==old(D/'apendices/materiales/index.html')
for p in (D/'apendices/materiales').glob('*/index.html'):
    if 'materiales/'+p.parent.name not in m:assert read(p)==old(p)
for p in [D/'bibliografia/index.html',R/'data/bibliography_apa7.json']:
    assert read(p)==old(p)
assert len(load(R/'data/bibliography_apa7.json')['entries'])==271
assert read(R/'assets/app.js')==read(D/'assets/app.js')
out=R/'build/rm06-control';out.mkdir(parents=True,exist_ok=True)
report={'modales_materiales':27,'modales_totales':597,'fuente_y_registro':598,'otras_categorias_intactas':True,'intro_doble':doubles,'palabras_min':min(words),'palabras_max':max(words),'retornos_p6':p6,'enlaces_escenas':verse_links,'referencias_enlazadas':refcount,'relaciones':related,'bibliografia':271,'disparadores_reales':real,'sin_disparador_real':sorted(set(m)-set(real))}
(out/'static.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('RM06 STATIC',json.dumps(report,ensure_ascii=False),flush=True)
