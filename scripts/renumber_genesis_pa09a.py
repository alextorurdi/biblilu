#!/usr/bin/env python3
"""PA-09a: renumeración editorial reproducible de Génesis, sin cambiar el texto."""
# Historical mutation is only permitted in a pre-HOM checkout.
from pathlib import Path as _HomPath
_hom_editorial = _HomPath(__file__).resolve().parents[1] / 'editorial/hom-menciones'
if any(p.exists() or p.is_symlink() for p in (_hom_editorial/'hom06c-plan.json', _hom_editorial/'hom06c-candidato.json')):
    raise SystemExit('HOM: procedimiento histórico bloqueado; usar un snapshot anterior aislado.')

import hashlib,json,re
from pathlib import Path
from urllib.parse import urlsplit,unquote
ROOT=Path(__file__).resolve().parents[1]
HIST=ROOT/'editorial/t9-genesis-bes2026/release-manifest.json'
OVERLAY=ROOT/'editorial/pa-09a-genesis/manifest.json'
ROUTES='1 2 4 5 6 10 11 11-10 12 14 15 16 18 20 24 25 25-19 27 27-41 29 29-31 30-25 32 33-18 35 36 37 38 39 41-46 45-4 47-13 47-27 50'.split()
SCENES=[f'genesis/{r}/index.html' for r in ROUTES]
GAPS={26,89,101,132}
OLD=[n for n in range(1,265) if n not in GAPS]
NEW=list(range(1,261))
MAPPING=dict(zip(OLD,NEW))
MARKER=re.compile(r'<a\b(?=[^>]*\bclass="[^"]*\bfn-link\b[^"]*")([^>]*)>(\d+)</a>')
NOTE=re.compile(r'(<li\b(?=[^>]*\bid="fn-(\d+)")[^>]*>\s*<b>)(\d+)(</b>)')
ANCHOR=re.compile(r'(\b(?:id|href)="(?:[^"]*#)?fn(?:ref)?-)(\d+)(?=["-])')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def attrs(s):return dict(re.findall(r'([\w-]+)="([^"]*)"',s))
def translate(s,mapping):
    def marker(m):
        a,n=m.groups();old=int(n);new=str(mapping[old]);d=attrs(a)
        assert d['data-note']==n and d['href']==f'#fn-{n}' and re.fullmatch(r'fnref-'+n+r'(?:-\d+-\d+)?',d['id']),d
        a=re.sub(r'(\bdata-note=")'+n+r'(")',lambda x:x[1]+new+x[2],a)
        a=re.sub(r'(\baria-label="Nota )'+n+r'(")',lambda x:x[1]+new+x[2],a)
        return '<a'+a+'>'+new+'</a>'
    def note(m):
        head,n,label,end=m.groups();assert n==label,(n,label)
        new=str(mapping[int(n)])
        head=re.sub(r'(\bvalue=")'+n+r'(")',lambda x:x[1]+new+x[2],head)
        return head+new+end
    s=MARKER.sub(marker,s)
    s=NOTE.sub(note,s)
    return ANCHOR.sub(lambda m:m[1]+str(mapping[int(m[2])]),s)
def audit(site,expected):
    notes=[];refs=[];report=[]
    for rel in SCENES:
        s=(site/rel).read_bytes().decode('utf-8')
        ns=[int(x[2]) for x in NOTE.findall(s)]
        links=[(attrs(m[1]),int(m[2])) for m in MARKER.finditer(s)]
        ids=re.findall(r'\bid="([^"]+)"',s)
        assert len(ids)==len(set(ids)),rel
        local=set(ns)
        assert len(ns)==len(local),rel
        assert set(n for a,n in links)==local,rel
        for a,n in links:
            assert a['data-note']==str(n) and a['href']==f'#fn-{n}',(rel,a)
            assert a['id']==f'fnref-{n}' or re.fullmatch(r'fnref-'+str(n)+r'-\d+-\d+',a['id']),(rel,a)
            assert f'fn-{n}' in ids,(rel,n)
            if 'aria-label' in a:assert a['aria-label']==f'Nota {n}',(rel,a)
        for n in ns:
            match=re.search(r'<li\b(?=[^>]*\bid="fn-'+str(n)+r'")[^>]*>([\s\S]*?)</li>',s)
            assert match,(rel,n)
            backs=re.findall(r'href="#(fnref-[^"]+)"',match[1])
            assert backs and all(b in ids for b in backs),(rel,n,backs)
            val=attrs(match[0].split('>',1)[0]).get('value')
            assert val is None or val==str(n),(rel,n,val)
        notes+=ns;refs += [n for a,n in links]
        report.append({'ruta':rel,'notas':len(ns),'llamadas':len(links),'primera':ns[0] if ns else None,'ultima':ns[-1] if ns else None})
    assert notes==expected,(len(notes),notes)
    assert len(refs)==261 and list(dict.fromkeys(refs))==expected,(len(refs),refs)
    return report
def translate_external(s,mapping):
    # The bibliography exposes visible note numbers and deep links.
    def link(m):
        tag,label=m.groups()
        href=attrs(tag)['href'];frag=urlsplit(href).fragment
        number=re.fullmatch(r'fn(?:ref)?-(\d+)(?:-\d+-\d+)?',frag)
        assert number,href
        old=number[1];new=str(mapping[int(old)])
        tag=ANCHOR.sub(lambda x:x[1]+str(mapping[int(x[2])]),tag)
        label=re.sub(r'(\bnota\s+)'+old+r'\b',lambda x:x[1]+new,label,flags=re.I)
        return tag+label+'</a>'
    return re.sub(r'(<a\b(?=[^>]*href="[^"]+#fn(?:ref)?-\d+[^"]*")[^>]*>)([\s\S]*?)</a>',link,s)
def apply(site):
    audit(site,OLD)
    changed={}
    for rel in SCENES:
        p=site/rel;before=p.read_bytes().decode('utf-8')
        # Deleted notes retained invisible legacy anchors in T9. Their old IDs
        # now belong to real notes; namespace the historical anchors, reversibly.
        legacy=re.compile(r'(<span\b[^>]*class="legacy-note-anchor"[^>]*id=")(fn(?:ref)?-(?:26|89|101|132))(")')
        safe=legacy.sub(lambda m:m[1]+'legacy-'+m[2]+m[3],before)
        after=translate(safe,MAPPING)
        recovered=translate(after,{v:k for k,v in MAPPING.items()})
        recovered=re.sub(r'(<span\b[^>]*class="legacy-note-anchor"[^>]*id=")legacy-(fn(?:ref)?-(?:26|89|101|132))(")',r'\1\2\3',recovered)
        assert recovered==before,rel
        if before!=after:
            p.write_bytes(after.encode('utf-8'));changed[rel]=sha(p)
    for p in sorted(site.rglob('*.html')):
        rel=p.relative_to(site).as_posix()
        if rel in SCENES:continue
        before=p.read_bytes().decode('utf-8')
        after=translate_external(before,MAPPING)
        assert translate_external(after,{v:k for k,v in MAPPING.items()})==before,rel
        if after!=before:
            p.write_bytes(after.encode('utf-8'));changed[rel]=sha(p)
        for href in re.findall(r'href="([^"]*#fn(?:ref)?-\d+[^"]*)"',after):
            url=urlsplit(href)
            if url.scheme or url.netloc:continue
            dest=(p.parent/unquote(url.path)).resolve()
            assert dest.relative_to(site.resolve()).as_posix() in SCENES,(rel,href)
            assert f'id="{url.fragment}"' in dest.read_text(encoding='utf-8'),(rel,href)
    report=audit(site,NEW)
    return changed,report
def prepare():
    base=json.loads(HIST.read_text(encoding='utf-8'))
    site=ROOT/'docs'
    assert all(sha(site/p)==d for p,d in base['sha256_sitio'].items()),'Base T9 no coincide'
    changed,report=apply(site)
    assert len(set(changed)&set(SCENES))==31,len(changed)
    assert 'bibliografia/index.html' in changed
    assert all(sha(site/p)==changed.get(p,d) for p,d in base['sha256_sitio'].items())
    manifest={'decision':'PA-09a','fecha':'2026-12-05','estado':'candidato_validado','autorizacion':'Renumerar todas las notas de Génesis, realizar controles, publicar y verificar el despliegue.','base_commit':'f98160aef558ba33cbf5ceaf7f4020701968d991','base_manifiesto_sha256':sha(HIST),'notas':260,'llamadas':261,'notas_renumeradas':235,'saltos_eliminados':sorted(GAPS),'equivalencia':MAPPING,'sha256_sitio_modificado':changed,'escenas':report,'control':'Secuencia 1–260; 261 llamadas; anclas, retornos y reversibilidad exacta verificados.'}
    OVERLAY.parent.mkdir(parents=True,exist_ok=True)
    OVERLAY.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('PA-09a ESTATICO',json.dumps({'escenas':len(report),'notas':260,'llamadas':261,'archivos_modificados':len(changed),'reversibilidad':True},ensure_ascii=False))
if __name__=='__main__':prepare()
