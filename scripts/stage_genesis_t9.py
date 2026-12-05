#!/usr/bin/env python3
"""Current BES release integrity check and reproducible reconstruction from certified T8."""
import hashlib,json,re,subprocess,sys,tempfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/'editorial/t9-genesis-bes2026/release-manifest.json'
from renumber_genesis_pa09a import OVERLAY,apply as apply_pa09a,audit as audit_pa09a,NEW
from unify_genesis_notes_pa09b import OVERLAY as VISUAL,apply as apply_pa09b
from remove_genesis_note_prefixes_pa09c import OVERLAY as PREFIXES,apply as apply_pa09c
from fix_genesis_note_margins_pa09d import OVERLAY as MARGINS,apply as apply_pa09d
from restore_genesis_float_nav_pa09e import OVERLAY as NAVIGATION,apply as apply_pa09e,check as check_pa09e
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inv(root):return {p.relative_to(root).as_posix():sha(p) for p in sorted(root.rglob('*')) if p.is_file()}
def run(*cmd,cwd=ROOT):subprocess.run(cmd,cwd=cwd,check=True)
def regenerate(check=False):
    m=json.loads(M.read_text(encoding='utf-8'))
    assert m['publicacion_autorizada'] and m['traduccion']=='BES 2026' and m['archivos']==932
    for p,d in m['sha256_metadatos'].items():assert sha(ROOT/p)==d,p
    expected=dict(m['sha256_sitio'])
    correction=None
    if OVERLAY.is_file():
        correction=json.loads(OVERLAY.read_text(encoding='utf-8'))
        assert correction['base_manifiesto_sha256']==sha(M)
        expected.update(correction['sha256_sitio_modificado'])
    visual=None
    if VISUAL.is_file():
        visual=json.loads(VISUAL.read_text(encoding='utf-8'))
        assert correction and visual['base_pa09a_sha256']==sha(OVERLAY)
        expected.update(visual['sha256_sitio_modificado'])
    prefixes=None
    if PREFIXES.is_file():
        prefixes=json.loads(PREFIXES.read_text(encoding='utf-8'))
        assert visual and prefixes['base_pa09b_sha256']==sha(VISUAL)
        expected.update(prefixes['sha256_sitio_modificado'])
    margins=None
    if MARGINS.is_file():
        margins=json.loads(MARGINS.read_text(encoding='utf-8'))
        assert prefixes and margins['base_pa09c_sha256']==sha(PREFIXES)
        expected.update(margins['sha256_sitio_modificado'])
    navigation=None
    if NAVIGATION.is_file():
        navigation=json.loads(NAVIGATION.read_text(encoding='utf-8'))
        assert margins and navigation['base_pa09d_sha256']==sha(MARGINS)
        expected.update(navigation['sha256_sitio_modificado'])
    if check:
        assert inv(ROOT/'docs')==expected,'docs/ no coincide con el manifiesto vigente'
        if correction:audit_pa09a(ROOT/'docs',NEW)
        if navigation:assert check_pa09e(ROOT/'docs')==navigation['escenas']
    else:
        # Keep the immutable T8 source and historical P9 base. Never run the old P9
        # generator against the new live data or regenerate from mixed-version docs.
        with tempfile.TemporaryDirectory(prefix='biblilu-t9-') as td:
            work=Path(td)/'source'
            run('git','worktree','add','--detach',str(work),m['commit_certificado_T8'])
            try:
                for cmd in [[sys.executable,'scripts/build_t8_fichas.py'],['node','scripts/build_t5_visores.mjs'],['node','scripts/build_t5_candidato.mjs'],['node','scripts/build_t6_candidato.mjs'],['node','scripts/build_t7_candidato.mjs'],[sys.executable,'scripts/build_t8_escenas.py']]:run(*cmd,cwd=work)
                site=work/'build/t8-site'
                for rel in m['noindex_retirados']:
                    p=site/rel.removeprefix('docs/');s=p.read_text(encoding='utf-8')
                    new,n=re.subn(r'<meta\b(?=[^>]*\bname="robots")(?=[^>]*\bcontent="noindex,nofollow")[^>]*/?>','',s);assert n==1,rel
                    p.write_text(new,encoding='utf-8')
                assert inv(site)==m['sha256_sitio'],'Reconstrucción no coincide con T9'
                if correction:
                    hashes,report=apply_pa09a(site)
                    assert hashes==correction['sha256_sitio_modificado'] and report==correction['escenas']
                if visual:
                    hashes,report=apply_pa09b(site)
                    assert hashes==visual['sha256_sitio_modificado'] and report==visual['escenas']
                if prefixes:
                    hashes,report=apply_pa09c(site)
                    assert hashes==prefixes['sha256_sitio_modificado'] and report==prefixes['indicadores_retirados']
                if margins:
                    hashes=apply_pa09d(site)
                    assert hashes==margins['sha256_sitio_modificado']
                if navigation:
                    hashes,report,restored=apply_pa09e(site)
                    assert hashes==navigation['sha256_sitio_modificado'] and report==navigation['escenas'] and restored==navigation['restauradas']
                assert inv(site)==expected,'Reconstrucción no coincide con edición vigente'
                shutil.copytree(site,ROOT/'docs',dirs_exist_ok=True)
                assert inv(ROOT/'docs')==expected
            finally:run('git','worktree','remove','--force',str(work))
    print('MANIFIESTO VIGENTE: 932 archivos y fuentes editoriales íntegros; BES 2026.' + (' PA-09a: notas 1–260.' if correction else ''))
if __name__=='__main__':regenerate(check='--check' in sys.argv)
