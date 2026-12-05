#!/usr/bin/env python3
"""T8-03: compare local link and resource integrity against unchanged baseline."""
import json,re,hashlib
from pathlib import Path
from urllib.parse import urlsplit,unquote,quote
from collections import Counter
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/t8-reports'
SITE=ROOT/'build/t8-site'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def read(p):return p.read_text(encoding='utf-8')
def soup(p):return BeautifulSoup(read(p),'html.parser')
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def audit(root):
    pages={str(p.relative_to(root)):soup(p) for p in root.rglob('*.html')}
    anchors={k:{x['id'] for x in d.select('[id]')}|{x['name'] for x in d.select('a[name]')} for k,d in pages.items()}
    files={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()}
    issues=[];counts=Counter()
    for path,d in pages.items():
        ids=[t['id'] for t in d.select('[id]')]
        for id,n in Counter(ids).items():
            if n>1:issues.append({'page':path,'kind':'duplicate_id','url':id})
        for t in d.select('a[href],img[src],script[src],link[href],iframe[src],source[src]'):
            attr='href' if t.has_attr('href') else 'src';u=t[attr]
            if not u or u.startswith(('javascript:','data:','mailto:','tel:')):continue
            try:v=urlsplit(u)
            except ValueError:continue
            if v.scheme or v.netloc:continue
            counts['local_links']+=1
            base=root/path
            p=(root/unquote(v.path.lstrip('/')) if v.path.startswith('/') else base.parent/unquote(v.path)).resolve() if v.path else base
            if p.is_dir():p=p/'index.html'
            try:dst=str(p.relative_to(root))
            except ValueError:dst='OUTSIDE'
            if dst not in files:issues.append({'page':path,'kind':'missing_file','url':u,'target':dst});continue
            f=unquote(v.fragment)
            # Map/genealogy viewers interpret parameters; literal anchors checked otherwise.
            if f and '=' not in f and dst in anchors:
                counts['fragment_links']+=1
                if f not in anchors[dst]:issues.append({'page':path,'kind':'missing_anchor','url':u,'target':dst+'#'+f})
    return pages,counts,issues
base,bc,bi=audit(ROOT/'docs')
pages,cc,ci=audit(SITE)
key=lambda x:(x['page'],x['kind'],x['url'],x.get('target',''))
old={key(x) for x in bi};new=[x for x in ci if key(x) not in old]
# Candidate entries, references, approved notes and cross-links.
reg=load(OUT/'registro-maestro-candidato.json');entries=load(SITE/'assets/entries.json')
patch=load(ROOT/'editorial/t7-genesis-1-24/parche-pa07.json')
con=load(ROOT/'editorial/t4-genesis-1-24/consolidacion-candidata.json')
expected=load(ROOT/'data/genesis_1_24_bes.json')
src={f"gn-{x['chapter']}-{x['verse']}":x['text'] for x in expected}
routes=[str((Path('genesis')/a['href'])) for a in pages['genesis/index.html'].select('.chapter-grid')[0].select('a[href]')]
verse_paths={t['id']:p for p in routes for t in pages[p].select('[id^="gn-"]')}
errors=[];tot=Counter();seen=set()
for p in routes[:15]:
    doc=pages[p]
    for v in doc.select('.verse-inline'):
        id=v['id'];clone=BeautifulSoup(str(v.select_one('.bes-text')),'html.parser')
        for x in clone.select('[data-source-char]'):x.replace_with(x['data-source-char'])
        if id in seen or clone.get_text()!=src.get(id):errors.append({'kind':'verse','page':p,'id':id})
        seen.add(id);tot['verses']+=1
    for a in doc.select('article.verses a.entry-link'):
        id=a['data-entry'];tot['entity_links']+=1
        if id not in entries:errors.append({'kind':'modal_missing','id':id,'page':p})
    for a in doc.select('sup.fn-marker a[data-note]'):
        n=a['data-note'];tot['notes']+=1
        li=doc.select_one('#fn-'+n)
        if not li or not li.select_one('a[href="#fnref-'+n+'"]') or not li.select_one('div'):errors.append({'kind':'note','id':n,'page':p})
    for f in doc.select('.t5-figure'):
        tot['figure_instances']+=1
        if not f.img or not f.img.get('alt'):errors.append({'kind':'image_alt','page':p,'asset':f.get('data-asset')})
for p in routes[15:]:
    if sha(SITE/p)!=sha(ROOT/'docs'/p):errors.append({'kind':'regression_html','page':p})
    else:tot['regression_html']+=1
for r in reg['entidades']:
    id=r['id'];p='apendices/'+id+'/index.html'
    if p not in pages:errors.append({'kind':'missing_entry','id':id})
    else:tot['entry_paths']+=1
# Exact verse backlinks: verify generated list matches approved modal entries for affected cards.
for id in {x['id'] for x in con['cambios']}:
    d=pages.get('apendices/'+id+'/index.html');e=entries.get(id)
    if not d or not e:continue
    for ref in e.get('mentions',[]):
        m=re.match(r'Gn\s+(\d+):(\d+)',ref)
        if not m:continue
        anchor='gn-'+m[1]+'-'+m[2]
        if anchor not in verse_paths:errors.append({'kind':'mention_unresolved','id':id,'ref':ref});continue
        tot['mentions_checked']+=1
        links=[a for a in d.select('.backlinks a') if a.get_text(strip=True)==ref]
        if not links:errors.append({'kind':'mention_missing','id':id,'ref':ref});continue
        if not any(a['href'].endswith('#'+anchor) for a in links):errors.append({'kind':'mention_wrong_anchor','id':id,'ref':ref})
for f in patch['fichas']:
    if entries[f['id']]['body']!=f['definitivo'] and f['definitivo'] not in entries[f['id']]['body']:errors.append({'kind':'approved_body','id':f['id']})
    else:tot['approved_bodies']+=1
for p in pages:
    if p.startswith('articulos/') and p.count('/')==2:
        if 'Próximamente' in pages[p].get_text():tot['article_placeholders']+=1
# Verify exact approved additions, not merely the headings.
for f in load(OUT/'integracion-pa08.json'):
    id=f['id'];d=pages['apendices/'+id+'/index.html'];body=d.select_one('.entry-body')
    if entries[id]['body']!=f['definitivo']:errors.append({'kind':'PA08_catalog','id':id})
    for heading in f['secciones']:
        hs=[h for h in body.select('h2') if h.get_text(strip=True)==heading]
        if len(hs)!=1:errors.append({'kind':'PA08_heading','id':id,'heading':heading});continue
        proposed=next(x for x in load(ROOT/'editorial/t8-genesis-1-24/propuestas-completar-objetos.json')['propuestas'] if x['ficha']==id)['secciones'][heading]
        got=[]
        for p in hs[0].next_siblings:
            if getattr(p,'name',None)=='h2':break
            if getattr(p,'name',None)=='p':got.append(p.get_text())
        if got!=proposed:errors.append({'kind':'PA08_text','id':id,'heading':heading,'got':got})
        else:tot['pa08_sections']+=1
    for a in body.select('a[href*="bibliografia/index.html#"]'):
        anchor=a['href'].split('#')[-1]
        bib=pages['bibliografia/index.html'].select_one('#'+anchor)
        if not bib or not bib.select_one('a[href="../apendices/'+id+'/index.html"]'):errors.append({'kind':'PA08_bib_return','id':id,'anchor':anchor})
    tot['pa08_cards']+=1
report={'fase':'T8','lote':'T8-03','baseline':{'pages':len(base),**bc,'issues':len(bi)},'candidate':{'pages':len(pages),**cc,'issues':len(ci)},'new_link_issues':new,'baseline_issues_remaining':len(ci)-len(new),'checks':dict(tot),'errors':errors,'publicacion':False}
write(OUT/'auditoria-estatica.json',report)
print(json.dumps({**report,'new_link_issues':new[:35],'errors':errors[:35],'new_link_issue_count':len(new),'error_count':len(errors)},ensure_ascii=False))
# Report all defects, including old ones, without preventing browser diagnostics.
write(OUT/'enlaces-baseline.json',bi)
write(OUT/'enlaces-candidato.json',ci)
