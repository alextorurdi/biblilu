#!/usr/bin/env python3
"""RUM-06b: isolated metadata candidate, without touching production data."""
import json, copy, hashlib
from pathlib import Path
from collections import Counter
R=Path(__file__).resolve().parents[1]
E=R/'editorial/rum-medidas'
O=R/'build/rum06b'
O.mkdir(parents=True,exist_ok=True)
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def write(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def require(x,msg):
    if not x: raise RuntimeError(msg)
A=read(E/'rum06-candidato-editorial.json')
C=read(E/'rum05c-matriz.json')
records={x['id']:x for x in A['registros']}
require(len(records)==8,'eight records')
paths=['data/entries.json','data/registro_maestro.json','data/medidas_revision.json','docs/assets/entries.json','data/bibliography_apa7.json']
before={p:read(R/p) for p in paths}
d=copy.deepcopy(before)
cat=d[paths[0]]
master=d[paths[1]]
rev=d[paths[2]]
modal=d[paths[3]]
bib=read(E/'rum05a-bibliografia-candidata.json')
def by_id(seq): return {x['id']:x for x in seq}
catids=by_id(cat); mids=by_id(master['entidades'])
require((len(cat),len(mids),len(modal),len(before[paths[4]]['entries']))==(599,599,598,334),'base totals')
require(set(records)-set(catids)=={'medidas/beka'},'unexpected addition')
bibids=set(by_id(bib['entries']))
require(len(bibids)==len(bib['entries'])==338,'bibliography')
require(set(by_id(before[paths[4]]['entries']))<=bibids,'bibliography loss')
for id,x in records.items():
    refs=[y['href'].removeprefix('../../../') for y in C['retornos_canonicos'] if y['id']==id]
    require(len(refs)==len(x['mentions_proyectadas']),'return count '+id)
    require(set(x['bibliografia_proyectada'])<=bibids,'bibliography link '+id)
    fields=dict(name=x['name'],title=x['title'],category='medidas',body=x['body'],text=x['name']+'. '+x['body'],mentions=x['mentions_proyectadas'],related=x['related_proyectadas'],transliteration=x['transliteration'],modal_body=x['modal_intro'],references=x['refs_text'],reference_links=refs,bibliography=x['bibliografia_proyectada'])
    if id not in catids:
        catids[id]={'id':id};cat.append(catids[id])
    catids[id].update(fields)
    if id not in mids:
        mids[id]={'id':id,'categoria':'medidas','ficha_principal':id,'es_remision':False,'remisiones_entrantes':[],'variantes_aprobadas':[],'ruta':'docs/apendices/'+id+'/index.html','fuentes':[],'genealogias':None,'mapas':[],'atlas_pueblos':None}
        master['entidades'].append(mids[id])
    m=mids[id]
    m.update(nombre=x['name'],titulo=x['title'],transliteracion=x['transliteration'],menciones_registradas=x['mentions_proyectadas'],relaciones_fichas=x['related_proyectadas'],referencias_biblicas=x['refs_text'],enlaces_referencias=refs,bibliografia_apoyo=x['bibliografia_proyectada'])
    source='editorial/rum-medidas/rum06-candidato-editorial.json'
    if source not in m['fuentes']:m['fuentes'].append(source)
    modal[id]=dict(title=x['title'],category='Unidades y medidas',body=x['modal_intro'],mentions=x['mentions_proyectadas'])
    rev['titles'][id]=x['title']
    rev['revised'][id]=copy.deepcopy(fields)
    if id=='medidas/beka':rev['new_entries'].append(dict(id=id,**fields))
for x in A['relaciones_externas']:
    for target in x['add']:
        for obj,key in [(catids[x['id']],'related'),(mids[x['id']],'relaciones_fichas')]:
            if target not in obj[key]:obj[key].append(target)
master['entidades'].sort(key=lambda x:x['id'])
master['totales'].update(rutas_registradas=len(mids),fichas_principales=sum(not x['es_remision'] for x in mids.values()),remisiones=sum(x['es_remision'] for x in mids.values()),por_categoria=dict(Counter(x['categoria'] for x in mids.values())),entradas_con_menciones=sum(bool(x['menciones_registradas']) for x in mids.values()))
d[paths[4]]=bib
require((len(cat),len(mids),len(modal),len(bibids))==(600,600,599,338),'candidate totals')
require(sum(len(x['mentions_proyectadas']) for x in records.values())==18,'mentions')
require(sum(len(x['related_proyectadas']) for x in records.values())==12,'relations')
for id,x in records.items():
    for target in x['related_proyectadas']:
        require(target in mids and id in mids[target]['relaciones_fichas'],'reciprocity '+id+' '+target)
allowed=set(records)|{x['id'] for x in A['relaciones_externas']}
for old,new in [(by_id(before[paths[0]]),catids),(by_id(before[paths[1]]['entidades']),mids),(before[paths[3]],modal)]:
    require(all(new[id]==v for id,v in old.items() if id not in allowed),'unrelated mutation')
require(master['cobertura_texto']==before[paths[1]]['cobertura_texto'],'BES coverage')
for p,v in d.items():write(O/p,v)
report={'fase':'RUM-06b.1','totales':{'catalogo':len(cat),'maestro':len(mids),'modales':len(modal),'bibliografia':len(bibids)},'fichas':8,'menciones':18,'relaciones':12,'archivos':{p:hashlib.sha256((O/p).read_bytes()).hexdigest() for p in paths},'publicacion':False}
write(O/'report.json',report)
print(json.dumps(report,ensure_ascii=False))
