#!/usr/bin/env python3
"""RM-05b-d: consolidate only approved reference blocks, preserving coverage and link attributes."""
import re, json, html
from pathlib import Path
from collections import defaultdict
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]
D=R/'docs'
E=R/'editorial/rm-materiales'
BOOKS='Gn|Ex|Lv|Nm|Dt|Jos|Jue|Rt|1 S|2 S|1 R|2 R|1 Cr|2 Cr|Esd|Neh|Est|Job|Sal|Pr|Ec|Cnt|Is|Jer|Lm|Ez|Dn|Os|Jl|Am|Abd|Jon|Mi|Nah|Hab|Sof|Hag|Zac|Mal|Mt|Mr|Lc|Jn|Hch|Ro|1 Co|2 Co|Gá|Ef|Fil|Col|1 Ts|2 Ts|1 Ti|2 Ti|Tit|Flm|Heb|Stg|1 P|2 P|1 Jn|2 Jn|3 Jn|Jud|Ap'.split('|')
RANK={x:i for i,x in enumerate(BOOKS)}
BOOK_RE=re.compile(r'^('+ '|'.join(map(re.escape,sorted(BOOKS,key=len,reverse=True)))+r')\s+')
SANGRE='Gn 4:10–11; 9:4–6; 37:22, 26, 31–33; 42:22; 49:11; Ex 7:14–25; 12:7, 13, 21–23; 24:6–8; Lv 16; 17:10–14; Nm 35:33; Dt 32:14; Is 1:15; Jl 2:30–31; Mt 16:17; 26:27–28; Lc 22:20; Jn 1:13; Ro 3:25; 5:9; 1 Co 5:7; 15:50; Gá 1:16; Ef 1:7; Col 1:20; Heb 9:11–14; 1 P 1:18–19; Ap 6:12.'
RESIDUAL='<p>Tribus</p><p>Fichas nuevas 089–105 · Borradores de Génesis · Pendientes de aprobación de su redacción.</p>'
def plain(s): return html.unescape(re.sub(r'<[^>]+>','',s))
def parse(s):
    """Return records (book, chapter, start verse or None, last chapter or verse)."""
    out=[];book=None
    for part in re.split(r'\s*[;·]\s*',s.strip().rstrip('.')):
        m=BOOK_RE.match(part)
        if m: book=m[1];part=part[m.end():]
        assert book,(s,part)
        ch=None
        for t in re.split(r',\s*',part):
            m=re.fullmatch(r'(\d+)(?::(\d+)(?:[-–](\d+))?|[-–](\d+))?',t.strip())
            assert m,(s,t)
            a,b,c,d=m.groups()
            if b is not None:
                ch=int(a);v=int(b);last=int(c or b);assert v<=last
                out.append((book,ch,v,last))
            elif ch is not None:
                v=int(a);last=int(d or a);assert v<=last
                out.append((book,ch,v,last))
            else:
                first=int(a);last=int(d or a);assert first<=last
                out.append((book,first,None,last))
    return out
def coverage(records):
    # Abstract exact coverage: whole chapters represented by a separate token.
    whole={(b,c) for b,ch,v,last in records if v is None for c in range(ch,last+1)}
    verses={(b,ch,k) for b,ch,v,last in records if v is not None and (b,ch) not in whole for k in range(v,last+1)}
    return whole,verses
def compact(records):
    whole,verses=coverage(records);result=[]
    for b in BOOKS:
        chs=sorted(c for book,c in whole if book==b)
        for c in chs:
            if result and result[-1][0]==b and result[-1][2] is None and result[-1][3]+1==c:
                prev=result.pop();result.append((b,prev[1],None,c))
            else:result.append((b,c,None,c))
        by=defaultdict(list)
        for book,ch,v in verses:
            if book==b:by[ch].append(v)
        for ch,vs in sorted(by.items()):
            # Merge only explicitly covered consecutive verses, never bridge a gap.
            for v in sorted(vs):
                if result and result[-1][:2]==(b,ch) and result[-1][2] is not None and result[-1][3]+1==v:
                    prev=result.pop();result.append((b,ch,prev[2],v))
                else:result.append((b,ch,v,v))
    result.sort(key=lambda r:(RANK[r[0]],r[1],r[2] or 0))
    assert coverage(result)==(whole,verses)
    return result
def anchor_openings(s):
    return set(re.findall(r'<a\b[^>]*>',s))
def build(slug,block):
    original=block
    if slug=='vino':
        assert block.count(RESIDUAL)==1
        block=block.replace(RESIDUAL,'')
    p6=re.findall(r'<details\b[\s\S]*?</details>',block)
    simple=re.sub(r'<details\b[\s\S]*?</details>','',block)
    ps=re.findall(r'<p>([\s\S]*?)</p>',simple)
    assert ps and ''.join('<p>'+p+'</p>' for p in ps)==simple,(slug,simple)
    if slug=='gofer':
        assert len(ps)==2 and 'única mención explícita' in ps[0] and 'contexto de construcción del arca' in ps[0]
        a=re.fullmatch(r'(<a\b[^>]*>)Gn 6:15-22</a>',ps[1]);assert a
        first=ps[0].replace('6:15-22 (contexto',a[1]+'6:15–22</a> (contexto')
        out='<p>'+first+'</p>'+''.join(p6)
        assert anchor_openings(original)<=anchor_openings(out)
        return out,{'records':2,'before_links':len(anchor_openings(simple)),'after_links':len(anchor_openings(out)),'qualifiers_preserved':True}
    old_records=[]
    for p in ps:old_records+=parse(plain(p))
    records=list(old_records)
    if slug=='piedra':records+=parse('Gn 29:2–10')
    if slug=='sangre':records+=parse(SANGRE)
    refs=compact(records)
    old_anchors=defaultdict(list)
    for opening in sorted(anchor_openings(simple)):
        m=re.search(r'href="[^"]*#gn-(\d+)-(\d+)"',opening)
        assert m,(slug,opening)
        old_anchors[('Gn',int(m[1]),int(m[2]))].append(opening)
    used=set()
    def link(k,label):
        opens=old_anchors.get(k,[])
        if not opens:return label
        used.update(opens)
        result=opens[0]+label+'</a>'
        # Rare case of different attributes for the same target: preserve each.
        if len(opens)>1:
            result+=' ('+', '.join(o+'acceso</a>' for o in opens[1:])+')'
        return result
    rendered=[];lastbook=None;lastch=None
    for b,ch,v,last in refs:
        whole=v is None
        if whole:
            label=str(ch)+(f'–{last}' if last!=ch else '')
        else:
            label=(str(ch)+':' if b!=lastbook or ch!=lastch else '')+str(v)+(f'–{last}' if last!=v else '')
        start=(b,ch,1 if whole else v)
        keys=[k for k in sorted(old_anchors) if k[0]==b and (ch<=k[1]<=last if whole else k[1]==ch and v<=k[2]<=last)]
        # Whole chapter range label is not falsely attached to a non-start verse.
        seg=link(start,label) if start in keys else label
        remaining=[k for k in keys if k!=start]
        if remaining:
            same=not whole
            tag=('v. ' if len(remaining)==1 else 'vv. ') if same else 'accesos: '
            seg+=' ('+tag+', '.join(link(k,str(k[2]) if same else f'{k[1]}:{k[2]}') for k in remaining)+')'
        if b!=lastbook:rendered.append(('' if not rendered else '; ')+b+' '+seg)
        elif not whole and lastch==ch:rendered.append(', '+seg)
        else:rendered.append('; '+seg)
        lastbook=b;lastch=None if whole else ch
    out='<p>'+''.join(rendered)+'.</p>'+''.join(p6)
    assert used==set().union(*old_anchors.values()),(slug,used,old_anchors)
    assert anchor_openings(original)<=anchor_openings(out),(slug,anchor_openings(original)-anchor_openings(out))
    assert re.findall(r'<details\b[\s\S]*?</details>',out)==p6
    whole,verses=coverage(refs)
    return out,{'records':len(refs),'whole_chapters':len(whole),'explicit_verses':len(verses),'before_links':len(anchor_openings(simple)),'after_links':len(anchor_openings(out)),'approved_coverage_added':slug in ('piedra','sangre')}
def main():
    directory=D/'apendices/materiales'
    idx=BeautifulSoup((directory/'index.html').read_text(),'html.parser')
    paths=[directory/a['href'] for a in idx.select('a.entry-row.materiales[href]')]
    assert len(paths)==len(set(paths))==27
    results=[];edits=[];p6total=0
    for p in paths:
        s=p.read_text(encoding='utf-8');slug=p.parent.name
        m=re.search(r'<h2>Referencias</h2>([\s\S]*?)(?=<h2>|</div></article>)',s)
        assert m,slug
        out,report=build(slug,m[1]);new=s[:m.start(1)]+out+s[m.end(1):]
        assert anchor_openings(s)<=anchor_openings(new),slug
        assert re.findall(r'<figure\b[\s\S]*?</figure>',s)==re.findall(r'<figure\b[\s\S]*?</figure>',new)
        assert re.findall(r'<details class="p6-backlinks">[\s\S]*?</details>',s)==re.findall(r'<details class="p6-backlinks">[\s\S]*?</details>',new)
        p6total+=len(re.findall(r'data-p6-backref=',out))
        report.update(slug=slug,changed=s!=new,before=plain(re.sub(r'<details\b[\s\S]*?</details>','',m[1])),after=plain(re.sub(r'<details\b[\s\S]*?</details>','',out)))
        results.append(report);edits.append((p,new))
        print('RM-05 REF',slug,report['before_links'],report['after_links'],flush=True)
    assert p6total==52,p6total
    for p,new in edits:p.write_text(new,encoding='utf-8')
    (E/'rm05bcd-integracion.json').write_text(json.dumps({'fichas':27,'retornos_p6':p6total,'cambios':sum(x['changed'] for x in results),'registros':results},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('RM-05 REFERENCES',json.dumps({'fichas':27,'cambios':sum(x['changed'] for x in results),'retornos_p6':p6total}),flush=True)
if __name__=='__main__':main()
