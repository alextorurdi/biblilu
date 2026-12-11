#!/usr/bin/env python3
"""Read-only inventory of Units and Measures at the certified HOM baseline."""
import json,re,hashlib
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]
def load(p): return json.loads((R/p).read_text(encoding='utf-8'))
def soup(p): return BeautifulSoup(p.read_bytes(),'html.parser')
def norm(s): return ' '.join(s.split())
A={x['id']:x for x in load('data/entries.json') if x['category']=='medidas'}
B={x['id']:x for x in load('data/registro_maestro.json')['entidades'] if x['id'].startswith('medidas/')}
C={k:v for k,v in load('docs/assets/entries.json').items() if k.startswith('medidas/')}
assert A.keys()==B.keys()==C.keys() and len(A)==7
index=soup(R/'docs/apendices/medidas/index.html')
assert len(index.select('a.entry-row'))==7
fichas=[]
for k,x in sorted(A.items()):
    y,z=B[k],C[k]
    p=R/'docs/apendices'/k/'index.html'; h=soup(p); a=h.select_one('article')
    assert a and h.select_one('h1'),k
    links=[]
    for l in h.select('main a[href]'):
        href=l['href']; u=urlsplit(href)
        if '/genesis/' not in u.path:continue
        target=(p.parent/unquote(u.path)).resolve()
        ok=target.is_file() and (not u.fragment or soup(target).find(id=unquote(u.fragment)) is not None)
        links.append({'label':norm(l.get_text(' ',strip=True)),'href':href,'p6':l.get('data-p6-backref'),'valid':ok})
    fichas.append({'id':k,'title':x['title'],'h1':norm(h.select_one('h1').get_text(' ',strip=True)),'sections':[norm(v.get_text(' ',strip=True)) for v in a.select('h2,h3')],'figures':len(a.select('figure')),'source_mentions':x.get('mentions',[]),'master_mentions':y.get('menciones_registradas',[]),'modal_mentions':z.get('mentions',[]),'parity':x.get('mentions',[])==y.get('menciones_registradas',[])==z.get('mentions',[]),'source_refs':x.get('reference_links',[]),'master_refs':y.get('enlaces_referencias',[]),'html_returns':links,'related_source':x.get('related',[]),'related_master':y.get('relaciones_fichas',[]),'modal_chars':len(z.get('body','')),'modal_markdown':len(re.findall(r'### ',z.get('body',''))),'modal_category':z.get('category'),'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
scenes=[]; incoming=[]; verse_count=0; note_count=0
for p in sorted((R/'docs/genesis').glob('*/index.html')):
    h=soup(p); verses=h.select('.verse-inline[id^="gn-"]')
    if not verses:continue
    notes=h.select('li[id^="fn-"]');verse_count+=len(verses);note_count+=len(notes)
    rows=[]
    for l in h.select('a[href]'):
        k=l.get('data-entry','')
        if not k.startswith('medidas/'):
            match=re.search(r'apendices/(medidas/[^/]+)/index\.html',l['href'])
            if not match:continue
            k=match[1]
        assert k in A,k
        parent=l.find_parent(id=re.compile(r'^(gn-|fn-)'))
        anchor=parent.get('id') if parent else None
        row={'id':k,'scene':p.relative_to(R).as_posix(),'anchor':anchor,'label':norm(l.get_text(' ',strip=True)),'href':l['href'],'type':'note' if anchor and anchor.startswith('fn-') else 'verse' if anchor and anchor.startswith('gn-') else 'other'}
        if row['type']=='note':row['verse_anchors']=[v.get('id') for v in verses if v.select_one('a[data-note="'+anchor[3:]+'"]')]
        rows.append(row)
    incoming.extend(rows);scenes.append({'path':p.relative_to(R).as_posix(),'verses':len(verses),'notes':len(notes),'incoming':len(rows)})
assert len(scenes)==34 and verse_count==1533 and note_count==264
report={'base':'9e05bdca76ad0253d2864b73eb9a35661e9bc7f7','records':fichas,'scenes':scenes,'incoming':incoming,'totals':{'fichas':len(fichas),'parity':sum(x['parity'] for x in fichas),'verses':verse_count,'notes':note_count,'incoming':len(incoming),'incoming_by_id':dict(Counter(x['id'] for x in incoming)),'returns':sum(len(x['html_returns']) for x in fichas),'unique_returns':sum(len(set(l['href'] for l in x['html_returns'])) for x in fichas),'p6_returns':sum(bool(l['p6']) for x in fichas for l in x['html_returns']),'invalid_returns':sum(not l['valid'] for x in fichas for l in x['html_returns']),'figures':sum(x['figures'] for x in fichas)}}
out=R/'build/rum00';out.mkdir(parents=True,exist_ok=True)
(out/'inventory.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
