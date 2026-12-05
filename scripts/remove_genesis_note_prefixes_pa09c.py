#!/usr/bin/env python3
"""PA-09c: retirar únicamente el indicador inicial de versículo de las notas P6."""
import json,re,hashlib
from renumber_genesis_pa09a import ROOT,HIST,OVERLAY as PREVIOUS,SCENES,NEW,audit
from unify_genesis_notes_pa09b import OVERLAY as VISUAL
OVERLAY=ROOT/'editorial/pa-09c-genesis/manifest.json'
PREFIX=re.compile(r'(<li\b[^>]*id="fn-(\d+)"[^>]*>\s*<b>\d+</b>\s*<div>)<span class="p6-note-ref">([^<]+)</span>(?=<span class="p6-note-text">)')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def apply(site):
    audit(site,NEW)
    changed={};removed=[]
    for i,rel in enumerate(SCENES):
        p=site/rel;before=p.read_bytes().decode('utf-8')
        if i<15:
            assert 'class="p6-note-ref"' not in before,rel
            continue
        def strip(m):
            assert re.fullmatch(r'Gn\s+[\d:,\s–\-;]+\.\s*',m[3]),(rel,m[3])
            removed.append({'ruta':rel,'nota':int(m[2]),'indicador':m[3]})
            return m[1]
        after=PREFIX.sub(strip,before)
        assert 'class="p6-note-ref"' not in after,rel
        assert re.findall(r'<span class="p6-note-text">[\s\S]*?</span>',before)==re.findall(r'<span class="p6-note-text">[\s\S]*?</span>',after),rel
        if after!=before:
            p.write_bytes(after.encode('utf-8'));changed[rel]=sha(p)
    assert [x['nota'] for x in removed]==list(range(150,261)),removed
    assert len(changed)==18,len(changed)
    audit(site,NEW)
    return changed,removed
def prepare():
    base=json.loads(HIST.read_text(encoding='utf-8'))
    prev=json.loads(PREVIOUS.read_text(encoding='utf-8'))
    visual=json.loads(VISUAL.read_text(encoding='utf-8'))
    expected=dict(base['sha256_sitio']);expected.update(prev['sha256_sitio_modificado']);expected.update(visual['sha256_sitio_modificado'])
    site=ROOT/'docs'
    assert all(sha(site/p)==d for p,d in expected.items()),'Base PA-09b no coincide'
    changes,removed=apply(site)
    assert all(sha(site/p)==changes.get(p,d) for p,d in expected.items())
    m={'decision':'PA-09c','fecha':'2026-12-05','estado':'candidato_validado','autorizacion':'Eliminar el indicador de versículo del comienzo de las notas de la segunda parte.','base_commit':'6b676e1cb2716cfe150a11f459ac76cfd6c12ef0','base_pa09b_sha256':sha(VISUAL),'notas':260,'indicadores_retirados':removed,'sha256_sitio_modificado':changes,'control':'Se retiran exclusivamente los prefijos p6-note-ref. Numeración, llamadas, texto y referencias internas preservados.'}
    OVERLAY.parent.mkdir(parents=True,exist_ok=True)
    OVERLAY.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('PA-09c ESTATICO',json.dumps({'indicadores':len(removed),'escenas_modificadas':len(changes),'notas':260,'llamadas':261},ensure_ascii=False))
if __name__=='__main__':prepare()
