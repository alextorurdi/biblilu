#!/usr/bin/env python3
"""RUM-02: isolated structural transformation, with exact content controls."""
import json,re,shutil,hashlib,subprocess,sys
from collections import Counter
from pathlib import Path
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]
P=R/'editorial/rum-medidas/rum02-propuestas.json'
M=json.loads(P.read_text())
assert len(M['aprobacion']['ids'])==5
subprocess.run([sys.executable,str(R/'scripts/build_rum01.py')],check=True)
B=R/'build/rum01/site'; O=R/'build/rum02/site'
if O.exists(): shutil.rmtree(O)
shutil.copytree(B,O)
C=R/'build/rum02/catalog'; C.mkdir(parents=True,exist_ok=True)
source=json.loads((R/'data/entries.json').read_text())
baseline=json.loads((R/'data/entries.json').read_text())
model=json.loads((R/'editorial/rum-medidas/rum01-propuestas.json').read_text())
originals={f['id']:f.get('original') or f.get('original_pendiente') for f in model['filas']}
old_titles=('Equivalencias y usos','Magnitud y equivalencias')
new_title='Características, equivalencias y usos'
flat={'diezmo','kibra','qesita','quinto'}
order=['Hechos bíblicos',new_title,'Simbolismo','Etimología','Referencias','Bibliografía de apoyo','Fichas relacionadas','Menciones bíblicas']
def norm(s): return ' '.join(s.split())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sig(n):return (n.name,norm(n.get_text(' ',strip=True)))
def links(n):return Counter((a['href'],norm(a.get_text(' ',strip=True)),a.get('data-p6-backref','')) for a in n.select('a[href]'))
def content(n):return Counter(sig(t) for t in n.select('p,li,table') if not t.find_parent(['li','table']))
def canonical(s):
    for h in old_titles:s=s.replace('### '+h,'### '+new_title)
    return norm(s)
rows=[]
for f in M['filas']:
    k=f['id']; rel=f'apendices/medidas/{k}/index.html'; p=O/rel
    before=BeautifulSoup(p.read_text(),'html.parser'); h=BeautifulSoup(p.read_text(),'html.parser')
    a=h.select_one('article'); body=a.select_one('div.entry-body.medidas'); assert body
    prev=before.select_one('main')
    b_links=links(prev); b_content=content(prev)
    b_lists=Counter(str(t) for t in prev.select('ul,ol,table'))
    x=next(x for x in source if x['id']=='medidas/'+k); y=next(z for z in baseline if z['id']==x['id'])
    assert x['text']==x['name']+'. '+x['body'],k
    # Reconstitute the four flattened academic bodies from approved HTML.
    # Bibliography and related entries remain separate until RUM-05.
    if k in flat:
        chunks=[]
        for t in body.find_all(recursive=False):
            if t.name=='h2':
                title=t.get_text(strip=True)
                if title in ('Bibliografía de apoyo','Fichas relacionadas'):break
                chunks.append('### '+title)
            elif t.name=='p':chunks.append(t.get_text(' ',strip=True))
            elif t.name in ('ul','ol','table'):
                raise AssertionError((k,'unexpected non-paragraph academic block'))
        x['body']='\n\n'.join(chunks)
        assert norm(x['body'])==norm(y['body']),(k,'flattened body mismatch',norm(x['body']),norm(y['body']))
    for old in old_titles:x['body']=x['body'].replace('### '+old,'### '+new_title)
    assert canonical(x['body'])==canonical(y['body']),(k,'source text changed')
    x['text']=x['name']+'. '+x['body']
    # Heading presentation and provisional originals.
    title=a.h1
    title.clear(); title.append(x['name'])
    if originals[k]:
        span=h.new_tag('span',attrs={'class':'measure-title-secondary'})
        em=h.new_tag('em');em.string=originals[k];span.append(em);title.append(span)
    for t in a.select('h2'):
        if t.get_text(strip=True) in old_titles:t.string=new_title
    # Merge a separate related section into entry-body without rewriting its links.
    for sec in a.select(':scope > section.entry-body'):
        for t in list(sec.contents):body.append(t.extract())
        sec.decompose()
    # Move P6 disclosure directly after its References paragraph and before bibliography.
    refs=next(t for t in body.select('h2') if t.get_text(strip=True)=='Referencias')
    after=refs.find_next_sibling();assert after and after.name=='p',k
    details=h.select_one('main details.p6-backlinks')
    if details:after.insert_after(details.extract())
    # Legacy mentions remain in their original container until HOM reconciliation.
    headings=[t.get_text(strip=True) for t in a.select('h2')]
    assert headings==sorted(headings,key=order.index) and len(set(headings))==len(headings), (k,headings)
    assert all(t.find_next_sibling() is not None for t in a.select('h2')),k
    assert links(h.select_one('main'))==b_links,(k,'links changed')
    assert content(h.select_one('main'))==b_content,(k,'paragraphs changed')
    assert Counter(str(t) for t in h.select('main ul,main ol,main table'))==b_lists,(k,'lists/table changed')
    assert h.select_one('main').select('details.p6-backlinks')==a.select('details.p6-backlinks')
    assert all(x.get(v)==y.get(v) for v in ('mentions','related','id','category','name','title')),k
    p.write_text(str(h))
    rows.append({'id':k,'headings':headings,'title':originals[k],'links':sum(b_links.values()),'returns':sum(v for (href,_,__),v in b_links.items() if '/genesis/' in href),'p6':len(h.select('a[data-p6-backref]')),'source_restructured':k in flat,'lists':len(h.select('main ul,main ol')),'tables':len(h.select('main table'))})
for x,y in zip(source,baseline):
    if x['category']!='medidas':assert x==y
(C/'entries.json').write_text(json.dumps(source,ensure_ascii=False,indent=2)+'\n')
# Generic modal bodies track the normalized source pending the specific modal in RUM-06.
mp=O/'assets/entries.json'; modal=json.loads(mp.read_text()); oldmodal=json.loads((B/'assets/entries.json').read_text())
for x in source:
    if x['category']=='medidas':
        k=x['id'];assert canonical(modal[k]['body'])==canonical(x['body']),k
        modal[k]['body']=x['body']
for k,v in modal.items():
    expected=dict(oldmodal[k])
    if k.startswith('medidas/'):expected['body']=v['body']
    assert expected==v,k
mp.write_text(json.dumps(modal,ensure_ascii=False,indent=2)+'\n')
changed=sorted(p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file() and sha(p)!=sha(B/p.relative_to(O)))
assert set(changed)=={'assets/entries.json'}|{f'apendices/medidas/{f["id"]}/index.html' for f in M['filas']},changed
assert len(list(p for p in O.rglob('*') if p.is_file()))==996
assert sum(r['returns'] for r in rows)==27
assert sum(r['p6'] for r in rows)==8
report={'rows':rows,'changed':changed,'files':996,'preserved_returns':27,'p6':8,'flattened_restored':4,'publicacion':False}
(R/'build/rum02/static.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RUM-02 STATIC OK',json.dumps(report,ensure_ascii=False))
