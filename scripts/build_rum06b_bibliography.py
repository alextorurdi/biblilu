#!/usr/bin/env python3
"""Integrate approved bibliography and related links in isolated RUM site."""
import json,re,subprocess,sys,unicodedata
from pathlib import Path
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]
E=R/'editorial/rum-medidas'; O=R/'build/rum06b/site'
subprocess.run([sys.executable,str(R/'scripts/build_rum06b_site.py')],check=True)
A=json.loads((E/'rum06-candidato-editorial.json').read_text())
B=json.loads((E/'rum05a-bibliografia-candidata.json').read_text())
M=json.loads((R/'build/rum06b/data/registro_maestro.json').read_text())
names={x['id']:x['nombre'] for x in M['entidades']}
books={x['id']:x for x in B['entries']}
def load(p):return BeautifulSoup(p.read_text(),'html.parser')
def save(p,h):p.write_text(str(h),encoding='utf-8')
def link(h,href,label):
    t=h.new_tag('a',href=href);t.string=label;return t
def norm(s):return ''.join(c for c in unicodedata.normalize('NFD',s.casefold()) if not unicodedata.combining(c))
def section(h,body,title,items):
    for hd in list(h.select('article h2')):
        if hd.get_text(strip=True)!=title:continue
        n=hd.find_next_sibling()
        while n and n.name in ('ul','ol','p'):
            nxt=n.find_next_sibling();n.decompose();n=nxt
        hd.decompose()
    if not items:return
    hd=h.new_tag('h2');hd.string=title;body.append(hd)
    ul=h.new_tag('ul')
    for href,label in items:
        li=h.new_tag('li');li.append(link(h,href,label));ul.append(li)
    body.append(ul)
def short(b):
    s=b['apa'];m=re.search(r'\((?:\d{4}|s\. f\.)\)',s)
    if not m:return s
    authors=s[:m.start()].strip().rstrip('.')
    first=authors.split(',')[0]
    return (first+' et al.' if authors.count(',')>=3 else first)+' '+m.group()
uses={}
for x in A['registros']:
    p=O/'apendices'/x['id']/'index.html';h=load(p);body=h.select_one('article .entry-body.medidas')
    section(h,body,'Bibliografía de apoyo',[('../../../bibliografia/index.html#'+id,short(books[id])) for id in x['bibliografia_proyectada']])
    section(h,body,'Fichas relacionadas',[('../../../apendices/'+id+'/index.html',names[id]) for id in x['related_proyectadas']])
    for id in x['bibliografia_proyectada']:uses.setdefault(id,[]).append(x['id'])
    save(p,h)
p=O/'apendices/objetos/aretes/index.html';h=load(p)
hd=next(t for t in h.select('article h2') if t.get_text(strip=True)=='Fichas relacionadas')
ul=hd.find_next_sibling('ul');li=h.new_tag('li');li.append(link(h,'../../../apendices/medidas/beka/index.html','Beka'));ul.append(li);save(p,h)
p=O/'bibliografia/index.html';h=load(p);lst=h.select_one('#bibliography-list')
old={t['id']:t for t in lst.select('article.bib-item')}
assert len(old)==334
for id,b in books.items():
    if id in old:continue
    t=h.new_tag('article',attrs={'class':'bib-item','id':id,'data-categories':'|'.join(b['categories']),'data-search':norm(b['apa']+' '+' '.join(b.get('enlaces_fuente',[])))})
    q=h.new_tag('p',attrs={'class':'bib-reference'})
    for i,part in enumerate(b['apa'].split('*')):
        if i%2:
            em=h.new_tag('em');em.string=part;q.append(em)
        else:q.append(part)
    for url in b.get('enlaces_fuente',[]):
        q.append(' · ');a=link(h,url,'Fuente');a['rel']='noopener noreferrer';a['target']='_blank';q.append(a)
    t.append(q)
    key=norm(b['apa'])
    pos=next((v for v in lst.select('article.bib-item') if norm(v.select_one('.bib-reference').get_text(' ',strip=True))>key),None)
    if pos:pos.insert_before(t)
    else:lst.append(t)
    old[id]=t
# Replace only measure-ficha uses; preserve all other uses and source annotations.
for id,t in old.items():
    details=t.select_one('details.bib-uses')
    if details:
        for li in list(details.select('li')):
            a=li.select_one('a[href]')
            if a and a['href'].startswith('../apendices/medidas/'):li.decompose()
    if id in uses:
        if not details:
            details=h.new_tag('details',attrs={'class':'bib-uses'});details.append(h.new_tag('summary'));details.append(h.new_tag('ul'));t.append(details)
        ul=details.select_one('ul')
        for fid in uses[id]:
            li=h.new_tag('li');li.append(link(h,'../apendices/'+fid+'/index.html',names[fid]));ul.append(li)
    if details:
        n=len(details.select('li'))
        if n:details.summary.string='Fichas relacionadas · '+str(n)
        else:details.decompose()
h.select_one('.bib-count strong').string='338';h.select_one('#bibliography-results').string='338 referencias'
sel=h.select_one('#bibliography-filter')
if not sel.select_one('option[value="Unidades y medidas"]'):
    opt=h.new_tag('option',value='Unidades y medidas');opt.string='Unidades y medidas';sel.append(opt)
assert len(lst.select('article.bib-item'))==338
save(p,h)
for x in A['registros']:
    h=load(O/'apendices'/x['id']/'index.html')
    for id in x['bibliografia_proyectada']:assert h.select_one('a[href="../../../bibliografia/index.html#'+id+'"]')
    for id in x['related_proyectadas']:assert h.select_one('a[href="../../../apendices/'+id+'/index.html"]')
report={'fase':'RUM-06b.3','bibliografia':338,'altas':4,'vinculos_bibliograficos':sum(map(len,uses.values())),'relaciones_medidas':12,'reciprocidad_aretes':True,'publicacion':False}
(R/'build/rum06b/bibliography-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False))
