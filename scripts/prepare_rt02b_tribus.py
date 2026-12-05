#!/usr/bin/env python3
"""RT-02b: integrar menciones y enlaces en Referencias, sin reescribir los textos."""
import re,json,hashlib,html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'docs/apendices/tribus'
OUT=ROOT/'editorial/rt-tribus/rt02b-referencias.json'
A=re.compile(r'<a\b[^>]*href="([^"]+)"[^>]*>([\s\S]*?)</a>')
LINKED=re.compile(r'<a\b[^>]*href="([^"]*#gn-(\d+)-(\d+))"[^>]*>([\s\S]*?)</a>')
BLOCKS=[
 re.compile(r'<div class="backlinks"><h2>Menciones bíblicas</h2>[\s\S]*?</div>'),
 re.compile(r'<section class="entry-body"><h2>Referencias adicionales</h2>[\s\S]*?</section>'),
 re.compile(r'<h2>En la lectura disponible</h2>[\s\S]*?(?=<h2>|</div>)'),
 re.compile(r'<details class="p6-backlinks">[\s\S]*?</details>'),
]
REF=re.compile(r'<h2>Referencias</h2><p>([\s\S]*?)</p>')
def digest(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def process(path):
    before=path.read_bytes().decode('utf-8');s=before
    if path.parent.name=='edomitas':
        assert s.count('<h2>Origen y descendencia</h2>')==s.count('<h2>Presencia bíblica</h2>')==1
        s=s.replace('<h2>Origen y descendencia</h2>','<h2>Hechos bíblicos</h2>').replace('<h2>Presencia bíblica</h2>','')
    blocks=[]
    for pat in BLOCKS:
        blocks.extend(m[0] for m in pat.finditer(s))
        s=pat.sub('',s)
    # Every reference in the removed blocks is a Genesis verse. Prefer the
    # original P6 data attribute when the same link is present more than once.
    linked={};plain=set();occurrences=0
    for b in blocks:
        for m in LINKED.finditer(b):
            key=(int(m[2]),int(m[3]));occurrences+=1
            if key in linked:assert linked[key][0]==m[1],(path,key)
            if key not in linked or 'data-p6-backref=' in m[0]:
                linked[key]=(m[1],m[0])
        if 'Referencias adicionales' in b:
            content=re.search(r'<p>(.*?)</p>',b)[1]
            for token in content.strip().rstrip('.').split(';'):
                m=re.fullmatch(r'Gn\s+(\d+):(\d+)',token.strip())
                assert m,(path,token)
                key=tuple(map(int,m.groups()));plain.add(key);occurrences+=1
    assert plain<=linked.keys(),(path,plain-linked.keys())
    if blocks:
        ref=REF.search(s)
        if ref:
            # Keep the approved reference paragraph, replacing exact singleton
            # matches in its Genesis portion with original link destinations.
            # Broad ranges are deliberately not split or shortened here.
            original=ref[1]
            assert '<' not in original,(path,original)
            book=None;chapter=None;used=set()
            parts=re.split(r'(;\s*|,\s*)',original)
            for i,part in enumerate(parts):
                if i%2:continue
                raw=part
                prefix=re.match(r'((?:[123]\s+)?[A-Za-zÁÉÍÓÚáéíóú]+\s+)',raw)
                value=raw
                if prefix:
                    book=prefix[1].strip();chapter=None;value=raw[prefix.end():]
                cm=re.match(r'(\d+):',value)
                if cm:chapter=int(cm[1])
                elif i>0 and ';' in parts[i-1]:chapter=None
                m=re.fullmatch(r'(\d+):(\d+)(\.?)',value)
                short=re.fullmatch(r'(\d+)(\.?)',value) if chapter is not None and i>0 and ',' in parts[i-1] else None
                if book=='Gn' and (m or short):
                    key=(int(m[1]),int(m[2])) if m else (chapter,int(short[1]))
                    if key in linked:
                        label=raw.rstrip('.')
                        a=linked[key][1]
                        a=re.sub(r'>([\s\S]*?)</a>$',lambda _: '>'+label+'</a>',a,count=1)
                        parts[i]=a+('.' if raw.endswith('.') else '')
                        used.add(key)
            revised=''.join(parts)
            remaining=[linked[k][1] for k in sorted(linked) if k not in used]
            # Exact linked mentions not covered by an identical singleton
            # remain under the same References heading, not a second heading.
            new='<h2>Referencias</h2><p>'+revised+'</p>'
            if remaining:new+='<p>'+'; '.join(remaining)+'.</p>'
            s=REF.sub(lambda _:new,s,count=1)
        elif linked:
            insert='<h2>Referencias</h2><p>'+'; '.join(linked[k][1] for k in sorted(linked))+'.</p>'
            # Insert before complementary sections, otherwise at the end of the entry body.
            marker=re.search(r'<h2>(?:Bibliografía de apoyo|Fichas relacionadas)</h2>',s)
            if marker:s=s[:marker.start()]+insert+s[marker.start():]
            else:
                start=s.index('<div class="entry-body tribus">')
                # The only nested div in legacy bodies is map-links.
                depth=0;end=None
                for m in re.finditer(r'</?div\b[^>]*>',s[start:]):
                    depth+=(-1 if m[0].startswith('</') else 1)
                    if depth==0:end=start+m.start();break
                assert end is not None,path
                s=s[:end]+insert+s[end:]
    assert not re.search(r'<h2>(?:Menciones bíblicas|En la lectura disponible|Referencias adicionales)</h2>',s),path
    assert 'class="p6-backlinks"' not in s,path
    assert s.count('<h2>Referencias</h2>')<=1,path
    assert set(m[1] for m in A.finditer(before))==set(m[1] for m in A.finditer(s)),(path,'destinos')
    # The controversy text must remain untouched until the editor decides.
    c=re.compile(r'<h2>Controversia</h2><p>[\s\S]*?</p>')
    assert c.findall(before)==c.findall(s),path
    if blocks:
        assert all(href in s for href,a in linked.values()),path
        # No duplicated linked verse within the unified References section.
        section=re.search(r'<h2>Referencias</h2>((?:<p>[\s\S]*?</p>)+)',s)
        assert section,path
        refs=[(m[2],m[3]) for m in LINKED.finditer(section[1])]
        assert len(refs)==len(set(refs))==len(linked),(path,refs,linked)
    if s!=before:path.write_bytes(s.encode('utf-8'))
    return {'ruta':str(path.relative_to(BASE)),'modificada':s!=before,'bloques_integrados':len(blocks),'menciones_unicas':len(linked),'duplicados_eliminados':occurrences-len(linked),'sha256_anterior':digest(before),'sha256_candidato':digest(s),'apartados':re.findall(r'<h2[^>]*>([\s\S]*?)</h2>',s)}
def main():
    index=(BASE/'index.html').read_text(encoding='utf-8')
    routes=re.findall(r'<a class="entry-row tribus"[^>]*href="([^"]+)"',index)
    assert len(routes)==len(set(routes))==46,routes
    report=[process(BASE/r) for r in routes]
    assert len(report)==46
    assert sum('Referencias' in x['apartados'] for x in report)==44
    assert sum('Controversia' in x['apartados'] for x in report)==2
    m={'fase':'RT-02b','fichas':report,'criterio':'Se integran las menciones y referencias adicionales y retornos P6 en Referencias. Se conservan rangos y referencias no idénticas para RT-05; no se reescriben los apartados de Controversia.'}
    OUT.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('RT-02b ESTATICO',json.dumps({'fichas':46,'modificadas':sum(x['modificada'] for x in report),'con_referencias':44,'bloques_integrados':sum(x['bloques_integrados'] for x in report),'menciones_unicas':sum(x['menciones_unicas'] for x in report),'duplicados_eliminados':sum(x['duplicados_eliminados'] for x in report)},ensure_ascii=False))
if __name__=='__main__':main()
