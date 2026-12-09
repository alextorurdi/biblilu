#!/usr/bin/env python3
"""Independent RIM snapshot, semantic invariants and fail-closed tests."""
import json,re,sys,tempfile,subprocess,hashlib
from pathlib import Path
from collections import Counter
from urllib.parse import unquote,urlsplit
from bs4 import BeautifulSoup
from stage_genesis_rim import R, M, load, inventory, compare, blob, tree, git, run, require
D=R/'docs'; E=R/'editorial/rim-instrumentos'
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def soup(p): return BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
def main():
    m,original,expected=load()
    compare(inventory(D),expected)
    compare(inventory(R/'build/rim06c-site'),expected)
    src={x['id']:x for x in read(R/'data/entries.json')}
    master=read(R/'data/registro_maestro.json')
    reg={x['id']:x for x in master['entidades']}
    mod=read(D/'assets/entries.json')
    ov=read(R/'data/instrumentos_revision.json')
    ids={x for x in src if x.startswith('instrumentos/')}
    rows={x['id']:x for x in read(E/'rim06b5-propuestas.json')['filas']}
    bodies={x['id']:x['propuesta'] for x in read(E/'rim06b3-propuestas.json')['filas']}
    assert ids==set(rows)==set(bodies)==set(ov['titles'])==set(ov['revised'])==set(ov['related'])==set(ov['images'])
    assert len(ids)==3 and (len(src),len(reg),len(mod))==(598,598,597)
    assert set(src)==set(reg) and set(src)-set(mod)=={'tribus/amorreo'}
    assert master['cobertura_texto']['traducciones']=={'1–24':'BES 2026','25–50':'BES 2026'}
    assert ov['manifest_graphics']=='editorial/rim-instrumentos/rim04c-recursos.json'
    graphics=read(R/ov['manifest_graphics'])['recursos']
    bib=read(R/'data/bibliography_apa7.json')['entries']; bibids={x['id'] for x in bib}
    assert len(bib)==len(bibids)==330
    bibhtml=soup(D/'bibliografia/index.html')
    counts=Counter(); sources=set()
    for id in sorted(ids):
        s,r,v=src[id],reg[id],mod[id]; row=rows[id]
        assert (len(s),len(r),len(v))==(15,19,5)
        assert s['body']==bodies[id]['body'] and s['text']==bodies[id]['text']
        assert s['modal_body']==v['body']==bodies[id]['modal_body']
        assert s['instrument_modal']==v['instrument_modal']==row['modelo_modal']
        assert s['canonical']==s['instrument_modal']['canonical']==id
        assert s['title']==r['titulo']==v['title']==ov['titles'][id]
        assert s['mentions']==r['menciones_registradas']==v['mentions']==row['menciones']
        assert all(s[k]==val for k,val in row['propuesta_fuente'].items())
        assert all(r[k]==val for k,val in row['propuesta_maestro'].items())
        assert all(s[k]==val for k,val in ov['revised'][id].items())
        assert s['related']==r['relaciones_fichas']==ov['related'][id]
        assert set(s['bibliography'])<=bibids
        p=D/'apendices'/id/'index.html'; assert blob(p)==row['html_blob']
        doc=soup(p); figs=doc.select('figure'); assert len(figs)==2
        g=[x for x in graphics if x['ficha']==id.split('/')[-1]]; assert len(g)==2
        for item in g:
            path=R/item['archivo']; assert path.is_file()
            assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256_local']
            assert any((p.parent/unquote(f.img['src'])).resolve()==path.resolve() for f in figs)
        for bid in s['bibliography']:
            art=bibhtml.find(id=bid); assert art and art.find('a',href='../apendices/'+id+'/index.html')
            assert doc.find('a',href=lambda x:x and x.endswith('#'+bid))
        for link in s['reference_links']:
            path,anchor=link.split('#'); assert soup(D/path).find(id=anchor)
        counts.update(menciones=len(s['mentions']),referencias=len(s['reference_links']),asociaciones=len(s['bibliography']),relaciones=len(s['related']),figuras=len(figs),p6=len(doc.select('a[data-p6-backref]')))
        sources.update(s['bibliography'])
    assert counts=={'menciones':4,'referencias':4,'asociaciones':18,'relaciones':6,'figuras':6,'p6':2},counts
    assert len(sources)==11 and len(graphics)==6
    note=read(E/'rim06c-notas-activas.json')['notas']['Gn 31:27']
    raw=(R/note['ruta']).read_text(encoding='utf-8')
    assert blob(R/note['ruta'])==note['blob_escena']
    assert re.search(r'<li id="fn-192">[\s\S]*?</li>',raw).group()==note['html']
    doc=BeautifulSoup(raw,'html.parser'); n=doc.find(id=note['ancla'])
    assert n.select_one('.p6-note-text').get_text()==note['texto']
    assert [a['data-entry'] for a in n.select('a[data-entry]')]==note['enlaces']
    assert doc.find(id=note['marcador'])['href']=='#'+note['ancla']
    old=git('show',m['base_publica']+':'+note['ruta']).decode()
    pattern=r'<li id="fn-192">[\s\S]*?</li>'
    assert re.sub(pattern,'NOTE',old)==re.sub(pattern,'NOTE',raw)
    triggers=sum(len(soup(D/p).select('a[data-entry^="instrumentos/"]')) for p in ['genesis/4/index.html','genesis/30-25/index.html'])
    assert triggers==6
    for cat,num in [('instrumentos',3),('animales',46),('materiales',27),('objetos',36)]:
        rows_=soup(D/'apendices'/cat/'index.html').select('a.entry-row[data-search]')
        assert len(rows_)==num and len({a['href'] for a in rows_})==num
    assert (R/'assets/app.js').read_bytes()==(D/'assets/app.js').read_bytes()
    assert (R/'assets/style.css').read_bytes()!=(D/'assets/style.css').read_bytes()
    assert 'instrument-title-secondary' in (D/'assets/style.css').read_text()
    verse_ids=[]; htmls=list(D.rglob('*.html')); docs={p.resolve():soup(p) for p in htmls}
    anchors={p:{a['id'] for a in doc.select('[id]')} for p,doc in docs.items()}
    for p,doc in docs.items():
        if p.parent.parent==D/'genesis': verse_ids.extend(a['id'] for a in doc.select('.verse-inline[id^="gn-"]'))
    assert len(verse_ids)==len(set(verse_ids))==1533
    bes=read(R/'data/genesis_1_24_bes.json')+read(R/'data/genesis_25_50_bes.json')
    assert len(bes)==1533 and set(verse_ids)=={f'gn-{v["chapter"]}-{v["verse"]}' for v in bes}
    for path in ('data/genesis_1_24_bes.json','data/genesis_25_50_bes.json','data/genesis_1_24_bes_formato.json','data/genesis_25_50_bes_formato.json'):
        assert tree(m['base_publica'],path)[path][1]==blob(R/path)
    checked=0; broken=[]
    for p,doc in docs.items():
        for a in doc.select('a[href],img[src]'):
            h=a.get('href',a.get('src','')); u=urlsplit(h)
            if u.scheme or u.netloc or not h or u.path.startswith('/'): continue
            q=(p.parent/unquote(u.path)).resolve() if u.path else p
            if q.is_dir(): q=q/'index.html'
            if not q.exists() or (u.fragment and q in anchors and unquote(u.fragment) not in anchors[q] and '=' not in u.fragment):
                broken.append((str(p.relative_to(D)),h)); continue
            checked+=1
    assert not broken,broken[:40]
    result={'fichas':3,'controles':dict(counts),'fuentes':len(sources),'catalogo':330,'disparadores':triggers,'versiculos':len(verse_ids),'archivos':len(expected),'html':len(htmls),'destinos':checked,'incidencias':0}
    out=R/'build/rim06c-control'; (out/'estatico.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print('RIM STATIC',json.dumps(result,ensure_ascii=False),flush=True)

def negative():
    cases={}
    with tempfile.TemporaryDirectory(prefix='rim-negative-') as td:
        w=Path(td)/'work'
        run('git','worktree','add','--detach',str(w),'HEAD')
        try:
            manifest=w/'editorial/rim-instrumentos/rim06c-candidato.json'
            targets={'missing':manifest,'invalid':manifest,'modified':w/'docs/assets/app.js','extra':w/'docs/rim-extra-test.txt','metadata':w/'data/entries.json'}
            for name,p in targets.items():
                previous=p.read_bytes() if p.exists() else None
                if name=='missing': p.unlink()
                elif name=='invalid': p.write_text('{}')
                else: p.write_bytes((previous or b'')+b'\nRIM NEGATIVE TEST\n')
                before=p.read_bytes() if p.exists() else None
                for args in ([],['--check']):
                    proc=subprocess.run([sys.executable,'scripts/build.py',*args],cwd=w,capture_output=True)
                    assert proc.returncode!=0,(name,args,proc.stdout)
                    assert (p.read_bytes() if p.exists() else None)==before,(name,args,'overwritten')
                    assert not (w/'build/rim06c-site').exists(),(name,args,'wrote output')
                if previous is None: p.unlink()
                else: p.write_bytes(previous)
                cases[name]='rejected_preserved'
            run('git','diff','--exit-code',cwd=w)
        finally: run('git','worktree','remove','--force',str(w))
    (R/'build/rim06c-control/negativos.json').write_text(json.dumps(cases,indent=2)+'\n')
    print('RIM NEGATIVE',json.dumps(cases),flush=True)

if __name__=='__main__':
    main()
    if '--negative' in sys.argv: negative()
