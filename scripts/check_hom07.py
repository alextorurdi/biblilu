#!/usr/bin/env python3
"""HOM-07a: verify catalog parity and candidate identity before publication."""
import json, hashlib, subprocess
from collections import Counter
from pathlib import Path
import stage_genesis_hom as hom
R=Path(__file__).resolve().parents[1]
def load(p):return json.loads((R/p).read_text(encoding='utf-8'))
m,base,expected=hom.load()
hom.compare(hom.inventory(R/'docs'),expected)
assert m['publicacion_autorizada'] is False
assert len(base)==992 and len(expected)==996
assert hashlib.sha256(hom.git('-c','core.quotePath=true','diff','--binary','--full-index','--no-ext-diff','--no-renames',m['base_publica'],m['candidato'],'--','docs')).hexdigest()==m['sha256_patch']
a=load('data/entries.json')
b=load('data/registro_maestro.json')['entidades']
c=load('docs/assets/entries.json')
A={x['id']:x for x in a}; B={x['id']:x for x in b}
assert len(A)==len(a)==len(B)==len(b)==599 and A.keys()==B.keys()
assert len(c)==598 and A.keys()-c.keys()=={'tribus/amorreo'} and not c.keys()-A.keys()
assert A['tribus/amorreo']['canonical']=='tribus/amorreos'
cats={'tribus':47,'materiales':28,'objetos':36,'animales':46}
ids=[k for k in A if k.split('/')[0] in cats]
assert Counter(k.split('/')[0] for k in ids)==cats
mentions=returns=0
for k in ids:
    x,y=A[k],B[k]
    mm=x.get('mentions',[]); rr=x.get('reference_links',[])
    assert mm==y.get('menciones_registradas',[]),(k,'mentions')
    assert rr==y.get('enlaces_referencias',[]),(k,'returns')
    assert len(set(mm))==len(mm) and len(set(rr))==len(rr),(k,'duplicates')
    if k in c:assert mm==c[k].get('mentions',[]),(k,'modal')
    mentions+=len(mm);returns+=len(rr)
assert (len(ids),mentions,returns)==(157,708,892)
assert len(load('editorial/hom-menciones/hom06a-relaciones.json')['filas'])==27
report={'candidate':m['candidato'],'sha256_patch':m['sha256_patch'],'docs':len(expected),'source':len(A),'master':len(B),'modal':len(c),'hom_records':len(ids),'mentions':mentions,'returns':returns,'categories':cats,'publication_authorized':False}
out=R/'build/hom07';out.mkdir(parents=True,exist_ok=True)
(out/'candidate.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
