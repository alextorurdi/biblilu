#!/usr/bin/env python3
"""Synchronize approved HOM references and relations, without changing mentions."""
import json, re
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
def read(p): return json.loads((ROOT/p).read_text(encoding='utf-8'))
def save(p,data): (ROOT/p).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
base='editorial/hom-menciones/'
source=read('data/entries.json')
master=read('data/registro_maestro.json')
modal=read('docs/assets/entries.json')
S={x['id']:x for x in source}
M={x['id']:x for x in master['entidades']}
assert len(S)==len(source)==len(M)==599
assert set(S)==set(M)
before={i:(x.get('mentions',[]),M[i].get('menciones_registradas',[])) for i,x in S.items()}
report={'references':[],'relations':[],'missing_returns':[]}
def page(i):return ROOT/'docs/apendices'/i/'index.html'
def parse(i):return BeautifulSoup(page(i).read_text(encoding='utf-8'),'html.parser')
def section(s,name):
    h=next((x for x in s.select('h2') if x.get_text(strip=True)==name),None)
    if not h:return []
    out=[]
    for n in h.next_siblings:
        if getattr(n,'name',None) in ('h2','nav'):break
        if getattr(n,'name',None):out.append(n)
    return out
for file in ['hom02b2-cotejo.json','hom03b2-cotejo-r2.json','hom04b2-cotejo.json','hom05b2-cotejo.json']:
    for row in read(base+file)['filas']:
        i=row['id'];assert i in S
        expected=set(row['retornos_propuestos'])
        soup=parse(i);nodes=section(soup,'Referencias')
        refs='\n'.join(n.get_text() for n in nodes).strip()
        links=list(dict.fromkeys(a['href'].removeprefix('../../../') for n in nodes for a in n.select('a[href]') if a['href'].startswith('../../../genesis/')))
        missing=expected-set(links)
        if missing:report['missing_returns'].append({'id':i,'missing':sorted(missing)})
        # Preserve the approved matrix as the semantic return inventory; HTML may repeat a destination.
        if missing:continue
        if S[i].get('references')!=refs or S[i].get('reference_links')!=links or M[i].get('referencias_biblicas')!=refs or M[i].get('enlaces_referencias')!=links:
            S[i]['references']=refs;S[i]['reference_links']=links
            M[i]['referencias_biblicas']=refs;M[i]['enlaces_referencias']=links
            report['references'].append({'id':i,'approved_returns':len(expected),'html_unique':len(links)})
# Relations are directed, not automatically reciprocal.
for row in read(base+'hom06a-relaciones.json')['filas']:
    i,t=row['origen'],row['destino']
    assert i in S and t in S and page(i).is_file() and page(t).is_file()
    for entry,key in [(S[i],'related'),(M[i],'relaciones_fichas')]:
        values=entry.setdefault(key,[])
        if t not in values:values.append(t)
    report['relations'].append({'origin':i,'destination':t})
assert before=={i:(x.get('mentions',[]),M[i].get('menciones_registradas',[])) for i,x in S.items()}
report['modal_mentions_mismatches']=[i for i,x in modal.items() if i in S and x.get('mentions',[])!=S[i].get('mentions',[])]
report['counts']={'source':len(S),'master':len(M),'modal':len(modal),'relations':len(report['relations']),'references_changed':len(report['references'])}
out=ROOT/'build/hom06b3';out.mkdir(parents=True,exist_ok=True)
(out/'registry-control.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False,indent=2))
# Do not register incomplete candidates.
assert not report['missing_returns'],report['missing_returns']
assert not report['modal_mentions_mismatches'],report['modal_mentions_mismatches']
save('data/entries.json',source)
save('data/registro_maestro.json',master)
