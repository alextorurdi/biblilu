#!/usr/bin/env python3
"""Independent static checks against the approved RSV matrices and reconstructed site."""
import json, re, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import unquote,urlsplit
from collections import Counter
from bs4 import BeautifulSoup
from stage_genesis_rsv import R, load, inventory, compare, blob, require, git, run
E=R/'editorial/rsv-seres-vivos'; D=R/'docs'
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def soup(p): return BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
def main():
    m,original,expected=load()
    compare(inventory(D),expected)
    compare(inventory(R/'build/rsv06c-site'),expected)
    source={x['id']:x for x in read(R/'data/entries.json')}
    master=read(R/'data/registro_maestro.json')
    reg={x['id']:x for x in master['entidades']}
    mod=read(D/'assets/entries.json')
    model=read(E/'rsv06a-modelo.json')['modales']
    bodies={x['id']:x for x in read(E/'rsv06b3d-consolidado.json')['filas']}
    refs={x['id']:x for x in read(E/'rsv06b5b-matriz.json')['filas']}
    bib={x['id'] for x in read(R/'data/bibliography_apa7.json')['entries']}
    ids={x for x in source if x.startswith('animales/')}
    assert len(ids)==46 and ids==set(model)==set(bodies)==set(refs)
    assert (len(source),len(reg),len(mod))==(598,598,597)
    assert set(reg)==set(source) and set(source)-set(mod)=={'tribus/amorreo'}
    assert master['cobertura_texto']['traducciones']=={'1–24':'BES 2026','25–50':'BES 2026'}
    assert not any('conservan RVR60' in x for x in master['diagnostico']['incidencias'])
    counts=Counter(); sources=set(); rel=set()
    for id in sorted(ids):
        s,r,v=source[id],reg[id],mod[id]; l=s['living_modal']; f=refs[id]
        assert s['body']==bodies[id]['body'] and s['text']==s['name']+'. '+s['body']==bodies[id]['text']
        assert s['modal_body']==v['body'] and l==v['living_modal']==model[id]
        assert s['canonical']==l['canonical']==id and s['title']==v['title']==r['titulo']
        dest=(l['referral'] or {}).get('canonical',id)
        assert r['ficha_principal']==dest and r['es_remision']==(dest!=id)
        assert s['mentions']==r['menciones_registradas']==v['mentions']
        assert all(s[k]==val for k,val in f['propuesta_fuente'].items())
        assert all(r[k]==val for k,val in f['propuesta_maestro'].items())
        assert s['related']==r['relaciones_fichas'] and set(s['bibliography'])<=bib
        p=D/'apendices'/id/'index.html'; assert blob(p)==bodies[id]['sha_html']==f['sha_html']
        doc=soup(p); p6=doc.select('a[data-p6-backref]')
        assert len(p6)==len(f['evidencia']['p6']),id
        for other in s['related']:
            assert id in reg[other]['relaciones_fichas'],(id,other)
            rel.add((id,other));rel.add((other,id))
        counts.update({'menciones':len(s['mentions']),'referencias':len(s['reference_links']),'p6':len(p6),'asociaciones':len(s['bibliography']),'remisiones':int(dest!=id),'retornos':len(f['evidencia']['retornos_totales'])})
        sources.update(s['bibliography'])
    assert counts=={'menciones':206,'referencias':254,'p6':112,'asociaciones':112,'remisiones':10,'retornos':265},counts
    assert len(sources)==47 and len(rel)==60
    assert source['animales/burro']['reference_links']==[] and source['animales/burro']['bibliography']==[]
    assert 'bib-hess-r-1992-48' in source['animales/nefilim']['bibliography']
    for cat,num in [('animales',46),('materiales',27),('objetos',36)]:
        index=soup(D/'apendices'/cat/'index.html')
        rows=index.select('a.entry-row[data-search]')
        assert len(rows)==num and len({a['href'] for a in rows})==num
        assert all(a['data-search'].strip() for a in rows)
        if cat=='animales':
            assert {cat+'/'+a['href'].split('/')[0] for a in rows}==ids
            n=next(a for a in rows if a['href']=='nefilim/index.html')
            assert not n.select('.living-index-mark')
            assert not soup(D/'apendices/animales/nefilim/index.html').select('article img')
    assert (R/'assets/app.js').read_bytes()==(D/'assets/app.js').read_bytes()
    assert len(list((D/'assets/rsv04/animales').rglob('*.webp')))==36
    verse_ids=[]
    htmls=list(D.rglob('*.html')); docs={p.resolve():soup(p) for p in htmls}
    anchors={p:{a['id'] for a in doc.select('[id]')} for p,doc in docs.items()}
    for p,doc in docs.items():
        if p.parent.parent==D/'genesis':
            verse_ids.extend(a['id'] for a in doc.select('.verse-inline[id^="gn-"]'))
    assert len(verse_ids)==len(set(verse_ids))==1533,(len(verse_ids),len(set(verse_ids)))
    bes=read(R/'data/genesis_1_24_bes.json')+read(R/'data/genesis_25_50_bes.json')
    assert len(bes)==1533 and set(verse_ids)=={f'gn-{v["chapter"]}-{v["verse"]}' for v in bes}
    for f in ('genesis_1_24_bes.json','genesis_25_50_bes.json','genesis_1_24_bes_formato.json','genesis_25_50_bes_formato.json'):
        assert blob(R/'data'/f)==m['metadatos']['data/'+f]
        assert tree_base_blob(m['base_publica'],'data/'+f)==blob(R/'data'/f)
    # Check same anchor set as approved HTML for all files (byte equality above).
    # General href validation, ignoring external URLs and empty fragments.
    broken=[]; checked=0
    for p,doc in docs.items():
        for a in doc.select('a[href],img[src]'):
            h=a.get('href',a.get('src',''))
            u=urlsplit(h)
            if u.scheme or u.netloc or not h or u.path.startswith('/'): continue
            q=(p.parent/unquote(u.path)).resolve() if u.path else p
            if q.is_dir(): q=q/'index.html'
            if not q.exists(): broken.append((str(p.relative_to(D)),h)); continue
            if u.fragment and q in anchors and unquote(u.fragment) not in anchors[q]:
                # SVG and JS-driven fragments are not ordinary document IDs.
                if '=' not in u.fragment: broken.append((str(p.relative_to(D)),h));continue
            checked+=1
    assert not broken,broken[:40]
    result={'fichas':46,'controles':dict(counts),'fuentes':len(sources),'relaciones':len(rel),'versiculos':len(verse_ids),'archivos':len(expected),'html':len(htmls),'destinos':checked,'incidencias':0}
    out=R/'build/rsv06c-control';out.mkdir(exist_ok=True)
    (out/'estatico.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print('RSV STATIC',json.dumps(result,ensure_ascii=False),flush=True)

def tree_base_blob(commit,path):
    from stage_genesis_rsv import tree
    return tree(commit,path)[path][1]

def negative():
    # Separate checkout; each fault must fail before writing the candidate.
    with tempfile.TemporaryDirectory(prefix='rsv-negative-') as td:
        work=Path(td)/'work'
        run('git','worktree','add','--detach',str(work),'HEAD')
        try:
            m=work/'editorial/rsv-seres-vivos/rsv06c-candidato.json'
            p=work/'docs/apendices/animales/alamo/index.html'
            data=work/'data/registro_maestro.json'
            extra=work/'docs/rsv-untracked-test.txt'
            cases=[('manifest',m,b'{}'),('modified',p,p.read_bytes()+b'\n'),('extra',extra,b'preserve'),('metadata',data,data.read_bytes()+b'\n')]
            for label,target,mutated in cases:
                before=target.read_bytes() if target.exists() else None
                target.write_bytes(mutated)
                try:
                    for args in ([],['--check']):
                        proc=subprocess.run([sys.executable,'scripts/build.py',*args],cwd=work,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
                        assert proc.returncode!=0,(label,args)
                        assert target.read_bytes()==mutated,(label,'destructive')
                    print('RSV NEGATIVE OK',label,flush=True)
                finally:
                    if before is None: target.unlink()
                    else: target.write_bytes(before)
            compare(inventory(work/'docs'),inventory(D))
            run('git','diff','--exit-code',cwd=work)
        finally: run('git','worktree','remove','--force',str(work))

if __name__=='__main__':
    main()
    if '--negative' in sys.argv: negative()
