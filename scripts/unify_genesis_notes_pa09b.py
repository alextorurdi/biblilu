#!/usr/bin/env python3
"""PA-09b: formato único de las notas, sin modificación de textos ni números."""
import json,re,hashlib
from pathlib import Path
from renumber_genesis_pa09a import ROOT,HIST,OVERLAY as PREVIOUS,SCENES,NEW,audit
OVERLAY=ROOT/'editorial/pa-09b-genesis/manifest.json'
CSS='assets/style.css'
STYLE=r'''
/* PA-09b: formato común de las notas del editor de Génesis. */
.reader section.genesis-notes{box-sizing:border-box;max-width:1050px;width:100%;margin:42px auto 30px;padding:24px 0 0;border-top:1px solid var(--line);font:16px/1.65 Arial,Helvetica,sans-serif;color:var(--ink);overflow-wrap:anywhere}
.reader section.genesis-notes>h2{font:400 28px/1.2 Georgia,'Times New Roman',serif;margin:0 0 20px;letter-spacing:normal;color:var(--ink)}
.reader section.genesis-notes>p{font:13px/1.5 Arial,Helvetica,sans-serif;color:var(--muted);margin:0 0 16px}
.reader section.genesis-notes>ol{list-style:none;padding:0;margin:0;columns:1;counter-reset:none}
.reader section.genesis-notes>ol>li{display:block;list-style:none;padding:0;margin:0 0 18px;font:16px/1.65 Arial,Helvetica,sans-serif;break-inside:avoid;scroll-margin-top:35px;color:var(--ink)}
.reader section.genesis-notes>ol>li::marker{content:none}
.reader section.genesis-notes>ol>li>b{display:block;font:700 16px/1.65 Arial,Helvetica,sans-serif;color:var(--ink);margin:0 0 3px;padding:0}
.reader section.genesis-notes>ol>li>div{font:inherit;margin:0;padding:0;min-width:0}
.reader section.genesis-notes>ol>li:target{background:#e9f0e2}
.reader section.genesis-notes>ol>li a:not(.term):not(.entry-link){text-decoration:underline;text-underline-offset:2px}
.reader section.genesis-notes>ol>li a[aria-label="Volver al versículo"]{text-decoration:none}
@media(min-width:851px){.reader section.genesis-notes>ol>li{display:grid;grid-template-columns:3em minmax(0,1fr);gap:10px}.reader section.genesis-notes>ol>li>b{margin:0}}
@media(max-width:850px){.reader section.genesis-notes>h2{font-size:25px}}
@media print{.reader section.genesis-notes>ol{columns:1}.reader section.genesis-notes>ol>li{break-inside:avoid}}
'''
SECTION=re.compile(r'(<section\b[^>]*\bclass=")([^"]*\b(?:footnotes|editorial-notes)\b[^"]*)("[^>]*>)([\s\S]*?)(</section>)')
LINK=re.compile(r'(<link\b[^>]*\bhref="(?:\.\./){2}assets/style\.css)(?:\?[^"]*)?(")')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def note_sections(s):
    return [m for m in SECTION.finditer(s) if re.search(r'<li\b[^>]*id="fn-\d+"',m[4])]
def apply(site):
    audit(site,NEW)
    changed={};report=[]
    for rel in SCENES:
        p=site/rel;before=p.read_bytes().decode('utf-8')
        matches=note_sections(before)
        assert len(matches)<=1,rel
        count=0
        after=before
        if matches:
            m=matches[0]
            count=len(re.findall(r'<li\b[^>]*id="fn-\d+"',m[4]))
            assert re.search(r'<h2>Notas (?:del editor|explicativas)</h2>',m[4]),rel
            body=re.sub(r'<h2>Notas (?:del editor|explicativas)</h2>','<h2>Notas del editor</h2>',m[4],count=1)
            # Preserve the exact bytes of all note items and their links.
            assert re.findall(r'<li\b[^>]*id="fn-\d+"[\s\S]*?</li>',body)==re.findall(r'<li\b[^>]*id="fn-\d+"[\s\S]*?</li>',m[4]),rel
            tag=m[1]+'genesis-notes notes'+m[3]
            if 'role=' not in tag:tag=tag[:-1]+' role="doc-endnotes">'
            after=before[:m.start()]+tag+body+m[5]+before[m.end():]
        # Cache-busting for every scene, including the scene with no notes.
        after,n=LINK.subn(lambda m:m[1]+'?v=pa09b-20261205'+m[2],after)
        assert n==1,rel
        p.write_bytes(after.encode('utf-8'))
        if after!=before:changed[rel]=sha(p)
        report.append({'ruta':rel,'notas':count,'formato':'genesis-notes' if count else 'sin_notas'})
    p=site/CSS
    before=p.read_bytes().decode('utf-8')
    assert 'PA-09b:' not in before
    p.write_bytes((before+STYLE).encode('utf-8'));changed[CSS]=sha(p)
    assert sum(x['notas'] for x in report)==260,report
    assert sum(bool(x['notas']) for x in report)==33,report
    audit(site,NEW)
    return changed,report
def prepare():
    base=json.loads(HIST.read_text(encoding='utf-8'))
    prev=json.loads(PREVIOUS.read_text(encoding='utf-8'))
    expected=dict(base['sha256_sitio']);expected.update(prev['sha256_sitio_modificado'])
    site=ROOT/'docs'
    assert all(sha(site/p)==d for p,d in expected.items()),'Base PA-09a no coincide'
    changes,report=apply(site)
    assert len(changes)==35,len(changes)
    assert all(sha(site/p)==changes.get(p,d) for p,d in expected.items())
    m={'decision':'PA-09b','fecha':'2026-12-05','estado':'candidato_validado_estatico','autorizacion':'Unificar formato visual de las notas de las 34 escenas; controles visuales, publicación y verificación.','base_commit':'31777c15f5abfefc5c8754bb7f5e6f46a6f92ad9','base_pa09a_sha256':sha(PREVIOUS),'notas':260,'escenas':report,'sha256_sitio_modificado':changes,'control':'Contenido, secuencia 1–260, 261 llamadas y retornos preservados. Formato único y sin numeración automática.'}
    OVERLAY.parent.mkdir(parents=True,exist_ok=True)
    OVERLAY.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('PA-09b ESTATICO',json.dumps({'escenas':34,'con_notas':33,'notas':260,'archivos_modificados':len(changes)},ensure_ascii=False))
if __name__=='__main__':prepare()
