#!/usr/bin/env python3
"""RO-05f: repeatable static checks of the certified Objects candidate."""
import json,re
from pathlib import Path
from functools import lru_cache
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]; D=R/'docs'; O=D/'apendices/objetos'
SCENES='1 2 4 5 6 10 11 11-10 12 14 15 16 18 20 24 25 25-19 27 27-41 29 29-31 30-25 32 33-18 35 36 37 38 39 41-46 45-4 47-13 47-27 50'.split()
COUNTS=[31,25,24,26,32,22,24,22,29,32,32,20,18,24,21,16,27,33,38,18,34,24,20,67,34,35,46,22,35,43,55,32,20,31,29,43,36,30,23,23,57,38,34,34,28,34,31,22,33,26]
@lru_cache(None)
def soup(p):return BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
def target(p,href):
    u=urlsplit(href)
    if u.scheme or u.netloc:return None
    d=(p.parent/unquote(u.path)).resolve() if u.path else p
    if d.is_dir():d=d/'index.html'
    return d,unquote(u.fragment)
def check_link(p,href):
    t=target(p,href)
    if t is None:return
    d,a=t
    assert d.is_file(),(p,href,'missing file')
    if a and d.suffix=='.html':assert soup(d).find(id=a),(p,href,'missing anchor')
def related(p,s):
    h=next((x for x in s.select('h2') if x.get_text(strip=True)=='Fichas relacionadas'),None)
    if h is None:return []
    ul=h.find_next_sibling('ul');assert ul,p
    out=[]
    for a in ul.select('a[href]'):
        d,f=target(p,a['href'])
        assert not f and d.is_file() and d.name=='index.html', (p,a['href'])
        rel=d.relative_to(D/'apendices').as_posix()
        out.append(rel.removesuffix('/index.html'))
    assert len(out)==len(set(out)),p
    return out
def section(s,name):
    h=next(x for x in s.select('h2') if x.get_text(strip=True)==name)
    out=[]
    for e in h.next_siblings:
        if getattr(e,'name',None)=='h2':break
        if getattr(e,'name',None):out.extend(e.select('a[href]'))
    return out
files=sorted(O.glob('*/index.html'));assert len(files)==36
assert len(soup(O/'index.html').select('.entry-row.objetos'))==36
pairs=set();allids=[]
for slug in SCENES:
    p=D/'genesis'/slug/'index.html';s=soup(p)
    assert len(s.select('nav[aria-label="Principal"] a'))==4,p
    verses=s.find_all(id=re.compile(r'^gn-\d+-\d+$'))
    for v in verses:
        allids.append(v['id'])
        for a in v.select('a[data-entry^="objetos/"]'):
            obj=a['data-entry'].split('/',1)[1]
            assert target(p,a['href'])[0]==O/obj/'index.html'
            pairs.add((obj,slug,v['id']))
        for marker in v.select('a[id^="fnref-"]'):
            note=s.find(id=marker['id'].replace('fnref-','fn-',1));assert note,marker['id']
            for a in note.select('a[href]'):
                t=target(p,a['href'])
                if t is None:continue
                d,f=t
                if d.parent.parent==O and d.name=='index.html':
                    pairs.add((d.parent.name,slug,v['id']))
assert allids==[f'gn-{i}-{v}' for i,n in enumerate(COUNTS,1) for v in range(1,n+1)]
assert len(pairs)==202
late={x for x in pairs if int(x[2].split('-')[1])>=25}
assert len(late)==121
bp=D/'bibliografia/index.html';b=soup(bp);articles=b.select('article.bib-item[id]')
cat=json.loads((R/'data/bibliography_apa7.json').read_text(encoding='utf-8'))['entries']
assert len(articles)==len(cat)==299
assert len({a['id'] for a in articles})==299 and {a['id'] for a in articles}=={e['id'] for e in cat}
bibreturns=set()
for a in articles:
    links=[x['href'] for x in a.select('details.bib-uses a[href]')]
    assert len(links)==len(set(links)),a['id']
    for href in links:
        t=target(bp,href)
        if t and t[0].parent.parent==O:
            bibreturns.add((t[0].parent.name,a['id']))
back=set();p6=set();support=set();outgoing=set();images=0;citations=0;withrel=0;destinations=set()
for p in files:
    slug=p.parent.name;s=soup(p)
    assert len(s.select('nav[aria-label="Principal"] a'))==4,p
    images+=len(s.select('figure img'))
    for a in s.select('a[href],img[src]'):
        href=a.get('href',a.get('src'));check_link(p,href)
        t=target(p,href)
        if t:destinations.add((str(t[0].relative_to(R)),t[1]))
    for a in section(s,'Referencias'):
        t=target(p,a['href'])
        if t and t[0].parent.parent==D/'genesis' and re.fullmatch(r'gn-\d+-\d+',t[1]):
            k=(slug,t[0].parent.name,t[1]);back.add(k)
            if a.has_attr('data-p6-backref'):
                assert a['data-p6-backref']==t[1];p6.add(k)
    refs=section(s,'Bibliografía de apoyo')
    refs=[a for a in refs if urlsplit(a['href']).path.endswith('bibliografia/index.html')]
    ids=[urlsplit(a['href']).fragment for a in refs]
    assert len(ids)==len(set(ids)),p
    support.update((slug,k) for k in ids)
    allbib=[urlsplit(a['href']).fragment for a in s.select('a[href]') if urlsplit(a['href']).path.endswith('bibliografia/index.html') and urlsplit(a['href']).fragment.startswith('bib-')]
    assert set(allbib)==set(ids),p
    citations+=len(allbib)-len(ids)
    rel=related(p,s);withrel+=bool(rel)
    outgoing.update(('objetos/'+slug,t) for t in rel)
assert pairs<=back and p6==late
assert support==bibreturns and len(support)==106 and len({k for _,k in support})==48
assert (images,citations,withrel,len(outgoing))==(38,110,29,101)
internal={x for x in outgoing if x[1].startswith('objetos/')}
external=outgoing-internal
assert len(internal)==31 and len(external)==70
assert {x for x in internal if x[::-1] not in internal}=={('objetos/torre-de-babel','objetos/puerta')}
incoming=set();routes=redirects=0
for category in ['materiales','animales','tribus','medidas','instrumentos','lugares','onomastico']:
    for p in (D/'apendices'/category).glob('*/index.html'):
        routes+=1;s=soup(p)
        if s.find('meta',attrs={'http-equiv':re.compile('refresh',re.I)}):
            redirects+=1;continue
        a=s.find('article') or s
        for link in a.select('a[href]'):
            t=target(p,link['href'])
            if t and t[0].parent.parent==O and t[0].name=='index.html':
                assert t[0].is_file()
                incoming.add((category+'/'+p.parent.name,'objetos/'+t[0].parent.name))
assert (routes,redirects,len(incoming))==(573,12,40)
reciprocal={x for x in external if x[::-1] in incoming}
assert len(reciprocal)==37
assert {x for x in incoming if x[::-1] not in external}=={('materiales/asfalto','objetos/arca-de-noe'),('materiales/lino','objetos/velo'),('materiales/sangre','objetos/altar')}
report={'fichas':36,'escenas':34,'anclas':len(allids),'pares_biblicos':len(pairs),'retornos_p6':len(p6),'imagenes':images,'catalogo':len(cat),'fuentes_objetos':48,'apoyos':len(support),'citas':citations,'retornos_duplicados':0,'relaciones_salientes':len(outgoing),'entrantes':len(incoming),'reciprocas_externas':len(reciprocal),'destinos_internos':len(destinations),'rutas_externas_examinadas':routes,'redirecciones':redirects}
print(json.dumps(report,ensure_ascii=False,indent=2))
