#!/usr/bin/env python3
"""PA-09d: restore the reading margin to standalone note sections."""
import json,re,hashlib
from renumber_genesis_pa09a import ROOT,HIST,OVERLAY as PREVIOUS,SCENES,NEW,audit
from unify_genesis_notes_pa09b import OVERLAY as VISUAL
from remove_genesis_note_prefixes_pa09c import OVERLAY as PREFIXES
OVERLAY=ROOT/'editorial/pa-09d-genesis/manifest.json'
CSS='assets/style.css'
STYLE=r'''
/* PA-09d: standalone notes must respect the same horizontal reading margin.
   Notes inside a reading column already inherit its margin. */
.reader main > section.genesis-notes{width:90%}
@media(max-width:850px){.reader main > section.genesis-notes{width:88%}}
'''
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def apply(site):
    audit(site,NEW)
    changed={}
    for rel in SCENES:
        p=site/rel
        before=p.read_bytes().decode('utf-8')
        after,n=re.subn(r'(href="../../assets/style\.css)\?v=pa09b-20261205(")',r'\1?v=pa09d-20261205\2',before)
        assert n==1,rel
        p.write_bytes(after.encode('utf-8'));changed[rel]=sha(p)
    p=site/CSS
    before=p.read_bytes().decode('utf-8')
    assert 'PA-09d:' not in before
    p.write_bytes((before+STYLE).encode('utf-8'));changed[CSS]=sha(p)
    audit(site,NEW)
    return changed
def prepare():
    base=json.loads(HIST.read_text(encoding='utf-8'))
    expected=dict(base['sha256_sitio'])
    for p in (PREVIOUS,VISUAL,PREFIXES):
        expected.update(json.loads(p.read_text(encoding='utf-8'))['sha256_sitio_modificado'])
    site=ROOT/'docs'
    assert all(sha(site/p)==d for p,d in expected.items()),'Base PA-09c no coincide'
    changes=apply(site)
    assert len(changes)==35
    assert all(sha(site/p)==changes.get(p,d) for p,d in expected.items())
    m={'decision':'PA-09d','fecha':'2026-12-05','estado':'candidato_validado_estatico','autorizacion':'Corregir los márgenes de las notas de las primeras escenas, igualándolos al texto bíblico.','base_commit':'f7ef745436b2d0735f80b1b23f5c6aa3edbd7c97','base_pa09c_sha256':sha(PREFIXES),'notas':260,'sha256_sitio_modificado':changes,'control':'Margen horizontal restaurado en secciones independientes; los HTML cambian solo la versión de CSS. Contenidos, números y anclas intactos.'}
    OVERLAY.parent.mkdir(parents=True,exist_ok=True)
    OVERLAY.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('PA-09d ESTATICO',json.dumps({'escenas':34,'notas':260,'archivos_modificados':len(changes)},ensure_ascii=False))
if __name__=='__main__':prepare()
