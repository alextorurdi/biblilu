#!/usr/bin/env python3
"""Independent read-only HOM integration audit."""
import json,re,subprocess,collections
from pathlib import Path
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]
E=R/'editorial/hom-menciones'
def load(p):return json.loads((R/p).read_text(encoding='utf-8'))
def soup(s):return BeautifulSoup(s,'html.parser')
def old(p):return subprocess.check_output(['git','show','3e6be655db7f38e5a356d6b33b7c48571dc1c759:'+p],cwd=R).decode()
def current(p):return (R/p).read_text(encoding='utf-8')
def verses(h):
    out={}
    for v in h.select('.verse-inline[id^=gn-]'):
        for a in v.select('a[data-note]'):a.decompose()
        out[v['id']]=v.get_text()
    return out
def notes(h):return {int(n['id'][3:]):n for n in h.select('li[id^=fn-]')}
def category(a):
    href=a.get('href','')
    m=re.search(r'apendices/(tribus|materiales|objetos|animales)/[^/]+/index.html',href)
    return m.group(1) if m else None
report={'verse_differences':[],'note_duplicates':[],'note_links_broken':[],'relations_missing':[],'returns_missing':[],'return_targets_missing':[]}
allv={};alln={};basev={};counts=collections.Counter();basecounts=collections.Counter()
paths=load(E/'hom00-inventario.json')['escenas']
for p in paths:
    h=soup(current(p));b=soup(old(p))
    for k,v in verses(soup(current(p))).items():
        if k in allv:raise AssertionError(k)
        allv[k]=v
    basev.update(verses(soup(old(p))))
    for n,node in notes(h).items():
        if n in alln:report['note_duplicates'].append(n)
        alln[n]=node
    for doc,c in [(h,counts),(b,basecounts)]:
        for a in doc.select('.verse-inline a[href], li[id^=fn-] a[href]'):
            cat=category(a)
            if cat:c[cat]+=1
    ids={x['id'] for x in h.select('[id]')}
    for a in h.select('a[href^="#fn-"],a[href^="#fnref-"]'):
        if a['href'][1:] not in ids:report['note_links_broken'].append([p,a['href']])
report['verse_differences']=[k for k in set(allv)|set(basev) if allv.get(k)!=basev.get(k)]
report['verses']=len(allv);report['notes']=len(alln);report['note_numbers_complete']=set(alln)==set(range(1,265))
report['incoming_by_category']=dict(counts);report['incoming_total']=sum(counts.values());report['base_incoming']=dict(basecounts)
b192=next(notes(soup(old(p)))[192] for p in paths if 192 in notes(soup(old(p))))
report['note192_identical']=str(b192)==str(alln[192])
for row in load(E/'hom06a-relaciones.json')['filas']:
    i,t=row['origen'],row['destino'];h=soup(current('docs/apendices/'+i+'/index.html'))
    found=any(a.get('href')=='../../../apendices/'+t+'/index.html' for a in h.select('a[href]'))
    if not found:report['relations_missing'].append([i,t])
for fn in ['hom02b2-cotejo.json','hom03b2-cotejo-r2.json','hom04b2-cotejo.json','hom05b2-cotejo.json']:
    for row in load(E/fn)['filas']:
        i=row['id'];h=soup(current('docs/apendices/'+i+'/index.html'))
        links={a['href'].removeprefix('../../../') for a in h.select('a[href]')}
        for link in row['retornos_propuestos']:
            if link not in links:report['returns_missing'].append([i,link])
            if '#'+link.split('#')[1] not in ['#'+k for k in allv]:report['return_targets_missing'].append([i,link])
source=load('data/entries.json');modal=load('docs/assets/entries.json')
report['modal_absences']=[{'id':x['id'],'canonical':x.get('canonical')} for x in source if x['id'] not in modal]
out=R/'build/hom06b3';out.mkdir(parents=True,exist_ok=True)
(out/'final-control.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False,indent=2))
assert report['verses']==1533 and not report['verse_differences']
assert report['note_numbers_complete'] and not report['note_duplicates'] and not report['note_links_broken']
assert report['note192_identical']
assert not report['relations_missing'] and not report['returns_missing'] and not report['return_targets_missing']
assert report['incoming_total']==752
