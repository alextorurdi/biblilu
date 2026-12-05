#!/usr/bin/env python3
"""Current BES release integrity check and reproducible reconstruction from certified T8."""
import hashlib,json,re,subprocess,sys,tempfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/'editorial/t9-genesis-bes2026/release-manifest.json'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inv(root):return {p.relative_to(root).as_posix():sha(p) for p in sorted(root.rglob('*')) if p.is_file()}
def run(*cmd,cwd=ROOT):subprocess.run(cmd,cwd=cwd,check=True)
def regenerate(check=False):
    m=json.loads(M.read_text(encoding='utf-8'))
    assert m['publicacion_autorizada'] and m['traduccion']=='BES 2026' and m['archivos']==932
    for p,d in m['sha256_metadatos'].items():assert sha(ROOT/p)==d,p
    if check:
        assert inv(ROOT/'docs')==m['sha256_sitio'],'docs/ no coincide con el manifiesto T9'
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
                shutil.copytree(site,ROOT/'docs',dirs_exist_ok=True)
                assert inv(ROOT/'docs')==m['sha256_sitio']
            finally:run('git','worktree','remove','--force',str(work))
    print('T9 MANIFIESTO: 932 archivos y fuentes editoriales íntegros; BES 2026.')
if __name__=='__main__':regenerate(check='--check' in sys.argv)
