#!/usr/bin/env python3
"""RSV-02b–d: deterministic, conservative structural integration."""
import collections,json,re,subprocess
from pathlib import Path
from bs4 import BeautifulSoup,Tag,NavigableString
R=Path(__file__).resolve().parents[1];D=R/'docs';A=D/'apendices/animales';OUT=R/'build/rsv02'
BASE='0fa8a31e'
SUP={'Menciones bíblicas','Referencias adicionales','En la lectura disponible'}
MOVE=SUP|{'Fichas relacionadas','Fuentes citadas'}
def parse(s):return BeautifulSoup(s,'html.parser')
def tx(t):return t.get_text(' ',strip=True)
def blocks(s,title):
    return [h for h in s.select('main h2') if tx(h)==title]
def take(h):
    nodes=[]
    for n in list(h.next_siblings):
        if isinstance(n,Tag) and n.name=='h2':break
        nodes.append(n.extract())
    parent=h.parent;h.extract()
    return nodes,parent
def clean(parent,body):
    if parent is not body and parent.name in ('div','section') and not parent.find(True) and not tx(parent):
        parent.decompose()
def put(s,body,nodes,before=None):
    for n in nodes:
        if before is None:body.append(n)
        else:before.insert_before(n)
def sig(a):
    return (a.get('href'),a.get_text(strip=True),json.dumps(a.attrs,sort_keys=True,ensure_ascii=False))
def p6(s):return [str(x) for x in s.select('details.p6-backlinks')]
def hrefs(s):return {x['href'] for x in s.select('a[href],link[href]')}
def bib(s):return collections.Counter(sig(x) for x in s.select('main a[href*="bibliografia/index.html#bib-"]'))
def figures(s):return [str(x) for x in s.select('figure')]
def protected(s):
    # Compare everything outside the approved sections (including general References).
    for h in list(s.select('main h2')):
        if tx(h) in MOVE:
            nodes,parent=take(h)
            clean(parent,s.select_one('.entry-body.animales'))
    for x in s.select('details.p6-backlinks'):x.decompose()
    # Sources merge is the only allowed modification to the existing support list.
    for h in blocks(s,'Bibliografía de apoyo'):
        nodes,parent=take(h)
        clean(parent,s.select_one('.entry-body.animales'))
    # supplemental reference paragraphs inserted immediately after original general paragraph
    for p in s.select('[data-rsv02-supplement]'):p.decompose()
    # alias reference heading created only for Carnero and Vaca
    for h in s.select('h2[data-rsv02-alias]'):h.decompose()
    return str(s)
report={'fichas':0,'remisiones':0,'menciones':0,'adicionales':0,'lectura':0,'bloques_p6':0,'retornos_p6':0,'fuentes':0,'relacionadas':0,'duplicados_enlaces':0,'duplicados_texto':0,'modificadas':[]}
details=[]
for p in sorted(A.glob('*/index.html')):
    path=p.relative_to(R).as_posix()
    raw=subprocess.check_output(['git','show',BASE+':'+path],cwd=R)
    assert p.read_bytes()==raw,path
    old=parse(raw);s=parse(raw);body=s.select_one('.entry-body.animales')
    alias=not body.find('h2') and tx(body).startswith('Ver ')
    report['remisiones' if alias else 'fichas']+=1
    original_refs=blocks(s,'Referencias')
    assert len(original_refs)==(0 if alias else 1),path
    general=original_refs[0].find_next_sibling() if original_refs else None
    if general:assert general.name=='p',path
    general_html=str(general) if general else None
    # Keep general paragraph unchanged. Preserve exact link-text/attribute pairs, including ranges.
    seen={sig(a) for a in general.select('a[href]')} if general else set()
    p6nodes=s.select('details.p6-backlinks')
    report['bloques_p6']+=len(p6nodes)
    report['retornos_p6']+=len(s.select('[data-p6-backref]'))
    # For deduplication, ordinary supplementary links may be represented by an identical P6 link
    # with the same destination and wording plus its P6 attribute.
    represented={(a['href'],a.get_text(strip=True)) for d in p6nodes for a in d.select('a[data-p6-backref]')}
    linkedlabels={a.get_text(strip=True) for d in p6nodes for a in d.select('a[data-p6-backref]')}
    if general:linkedlabels.update(a.get_text(strip=True) for a in general.select('a[href]'))
    additions=[]
    for title,key in [('Menciones bíblicas','menciones'),('En la lectura disponible','lectura')]:
        for h in blocks(s,title):
            report[key]+=1;nodes,parent=take(h);clean(parent,body)
            tmp=parse('<div></div>').div
            for n in nodes:tmp.append(n)
            # All the legacy mention blocks consist only of anchors and separators.
            assert all(t.name in ('a','p') for t in tmp.find_all(True)),(path,title,str(tmp))
            plain=tmp.get_text(' ',strip=True)
            residue=plain
            for a in tmp.select('a[href]'):residue=residue.replace(tx(a),'',1)
            assert not residue.strip(' ·;,.\n\t'),(path,title,residue)
            kept=[]
            for a in list(tmp.select('a[href]')):
                key2=(a['href'],a.get_text(strip=True));linkedlabels.add(key2[1])
                if sig(a) in seen or (set(a.attrs)=={'href'} and key2 in represented):
                    report['duplicados_enlaces']+=1
                    continue
                seen.add(sig(a));kept.append(a.extract())
            if kept:
                para=s.new_tag('p',attrs={'data-rsv02-supplement':'menciones'})
                for i,a in enumerate(kept):
                    if i:para.append(' · ')
                    para.append(a)
                additions.append(para)
    for h in blocks(s,'Referencias adicionales'):
        report['adicionales']+=1;nodes,parent=take(h);clean(parent,body)
        for n in nodes:
            if isinstance(n,NavigableString) and not n.strip():continue
            assert isinstance(n,Tag) and n.name=='p' and not n.find(True),(path,str(n))
            # Exact explicit references only; never expand or collapse abbreviated ranges.
            parts=[x.strip() for x in tx(n).split(';')]
            kept=[]
            for v in parts:
                if v.rstrip('.') in linkedlabels:
                    report['duplicados_texto']+=1
                else:kept.append(v)
            if kept:
                para=s.new_tag('p',attrs={'data-rsv02-supplement':'adicionales'})
                para.string='; '.join(kept);additions.append(para)
    # Move all P6 blocks intact, immediately following general/supplemental references.
    for d in p6nodes:d.extract()
    if alias and (additions or p6nodes):
        h=s.new_tag('h2',attrs={'data-rsv02-alias':'true'});h.string='Referencias';body.append(h)
    before=next((x for x in body.find_all('h2',recursive=False) if tx(x) in ('Fuentes citadas','Bibliografía de apoyo','Fichas relacionadas')),None)
    put(s,body,additions+p6nodes,before)
    # Merge existing cited-source list into existing support list, no changes to citations.
    for h in blocks(s,'Fuentes citadas'):
        report['fuentes']+=1
        nodes,parent=take(h);clean(parent,body)
        support=blocks(s,'Bibliografía de apoyo')
        assert len(support)==1,path
        ul=support[0].find_next_sibling();assert ul.name=='ul'
        for n in nodes:
            if isinstance(n,NavigableString) and not n.strip():continue
            assert isinstance(n,Tag) and n.name=='ul',path
            for li in list(n.find_all('li',recursive=False)):ul.append(li.extract())
    # Move existing related heading and list to the end of the entry body.
    for h in blocks(s,'Fichas relacionadas'):
        report['relacionadas']+=1
        nodes,parent=take(h);clean(parent,body)
        body.append(h)
        put(s,body,nodes)
    assert not any(blocks(s,t) for t in SUP|{'Fuentes citadas'}),path
    assert len(blocks(s,'Referencias'))==(1 if not alias or p6nodes else 0),path
    assert p6(old)==p6(s),path
    assert hrefs(old)==hrefs(s),path
    assert bib(old)==bib(s),path
    assert figures(old)==figures(s),path
    if general_html:assert str(blocks(s,'Referencias')[0].find_next_sibling())==general_html,path
    assert protected(parse(str(old)))==protected(parse(str(s))),path
    # Preserve bytes for pages without changes.
    if str(old)!=str(s):
        p.write_text(str(s),encoding='utf-8')
        report['modificadas'].append(path)
    details.append({'ruta':path,'referencias':len(blocks(s,'Referencias')),'retornos':len(s.select('[data-p6-backref]')),'remision':alias})
assert {k:report[k] for k in ('fichas','remisiones','menciones','adicionales','lectura','bloques_p6','retornos_p6','fuentes','relacionadas')}=={'fichas':36,'remisiones':10,'menciones':21,'adicionales':10,'lectura':1,'bloques_p6':20,'retornos_p6':99,'fuentes':2,'relacionadas':8},report
OUT.mkdir(parents=True,exist_ok=True)
(OUT/'estructura.json').write_text(json.dumps({'resumen':report,'fichas':details},ensure_ascii=False,indent=2)+'\n')
print('RSV02 STRUCTURE',json.dumps(report,ensure_ascii=False),flush=True)
