#!/usr/bin/env python3
"""Independent RUM regression against the published HOM tree."""
import json, hashlib, subprocess, sys
from pathlib import Path
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]; O=R/'build/rum06b/site'; D=R/'docs'
E=R/'editorial/rum-medidas'
subprocess.run([sys.executable,str(R/'scripts/build_rum06c.py')],check=True)
A=json.loads((E/'rum06-candidato-editorial.json').read_text())
C=json.loads((E/'rum05c-matriz.json').read_text())
def load(p):return BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require(ok,detail):
    if not ok:raise RuntimeError(str(detail))
base={p.relative_to(D).as_posix():sha(p) for p in D.rglob('*') if p.is_file()}
new={p.relative_to(O).as_posix():sha(p) for p in O.rglob('*') if p.is_file()}
delta={k for k in base if base[k]!=new.get(k)}
require(len(base)==996 and len(new)==1004 and len(delta)==16,'inventory')
protected={}
for cat in ['tribus','materiales','animales','instrumentos','onomastico','lugares','objetos']:
    paths=[k for k in base if k.startswith('apendices/'+cat+'/') and k!='apendices/objetos/aretes/index.html']
    require(all(base[k]==new[k] for k in paths),cat)
    protected[cat]=len(paths)
old=load(D/'apendices/objetos/aretes/index.html');h=load(O/'apendices/objetos/aretes/index.html')
a=h.select_one('a[href="../../../apendices/medidas/beka/index.html"]')
require(a is not None,'Beka reciprocal')
a.parent.decompose()
require(str(h)==str(old),'Aretes unexpected change')
old=load(D/'bibliografia/index.html');h=load(O/'bibliografia/index.html')
olditems={t['id']:t for t in old.select('article.bib-item')}
newitems={t['id']:t for t in h.select('article.bib-item')}
require(len(olditems)==334 and len(newitems)==338 and olditems.keys()<=newitems.keys(),'bib ids')
def uses(t):
    return sorted((a['href'],a.get_text()) for a in t.select('details.bib-uses a[href]') if not a['href'].startswith('../apendices/medidas/'))
for id,t in olditems.items():
    require(uses(t)==uses(newitems[id]),('external uses',id))
    require(str(t.select_one('.bib-reference'))==str(newitems[id].select_one('.bib-reference')),('reference',id))
for x in A['registros']:
    p=O/'apendices'/x['id']/'index.html';h=load(p)
    for id in x['bibliografia_proyectada']:
        require(newitems[id].select_one('a[href="../apendices/'+x['id']+'/index.html"]') is not None,(x['id'],id,'reverse bibliography'))
    for id in x['related_proyectadas']:
        q=load(O/'apendices'/id/'index.html')
        require(q.select_one('a[href="../../../apendices/'+x['id']+'/index.html"]') is not None,(x['id'],id,'reverse relation'))
    for a in h.select('article a[href]'):
        href=a['href']
        if href.startswith(('http:','https:','mailto:','#')):continue
        path,_,frag=href.partition('#');target=(p.parent/path).resolve()
        require(target.is_file(),(x['id'],href))
        if frag and target.suffix=='.html':require(load(target).find(id=frag) is not None,(x['id'],href))
report={'fase':'RUM-06d.1','archivos_base':len(base),'archivos_candidato':len(new),'modificados':len(delta),'protegidos_por_categoria':protected,'bibliografia_historica_preservada':334,'relaciones_reciprocas':12,'publicacion':False}
(R/'build/rum06b/regression-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False))
