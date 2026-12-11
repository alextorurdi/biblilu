#!/usr/bin/env python3
"""HOM: rebuild an immutable, approved content snapshot without overwriting divergent files."""
import argparse, hashlib, json, re, shutil, stat, subprocess, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parents[1]
M = R / 'editorial/hom-menciones/hom06c-candidato.json'

def require(ok, detail):
    if not ok: raise RuntimeError(str(detail))

def git(*args, cwd=R):
    return subprocess.check_output(['git', *args], cwd=cwd)

def run(*args, cwd=R):
    subprocess.run(args, cwd=cwd, check=True)

def blob(p):
    require(p.is_file() and not p.is_symlink(), ('not a regular file', str(p)))
    b = p.read_bytes()
    return hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest()

def tree(commit, prefix):
    out = {}
    for entry in git('ls-tree', '-r', '-z', commit, '--', prefix).split(b'\0'):
        if not entry: continue
        info, path = entry.split(b'\t', 1)
        mode, kind, h = info.decode().split()
        require(kind == 'blob' and mode in ('100644', '100755'), entry)
        out[path.decode()] = [mode, h]
    return out

def inventory(root):
    require(root.is_dir() and not root.is_symlink(), ('invalid directory', str(root)))
    out = {}
    for p in root.rglob('*'):
        require(not p.is_symlink(), ('symlink', str(p)))
        if p.is_dir(): continue
        require(p.is_file(), ('not regular', str(p)))
        mode = '100755' if p.stat().st_mode & stat.S_IXUSR else '100644'
        out['docs/' + p.relative_to(root).as_posix()] = [mode, blob(p)]
    return out

def compare(got, expected):
    require(got == expected, {'missing': sorted(expected.keys()-got.keys()),
        'extra': sorted(got.keys()-expected.keys()),
        'changed': sorted(k for k in got.keys()&expected.keys() if got[k]!=expected[k])})

def load():
    require(M.is_file() and not M.is_symlink(), 'invalid manifest path')
    require(not M.parent.is_symlink(), 'unsafe manifest directory')
    m = json.loads(M.read_text(encoding='utf-8'))
    require(m['fase'] in ('HOM-06c.2', 'HOM-06c.4', 'HOM-07'), 'invalid phase')
    for k in ('base_publica', 'candidato'):
        require(re.fullmatch('[0-9a-f]{40}', m[k]), ('invalid immutable commit', k))
    base, candidate = m['base_publica'], m['candidato']
    run('git', 'merge-base', '--is-ancestor', base, candidate)
    original, expected = tree(base, 'docs'), tree(candidate, 'docs')
    compare(expected, m['inventario_docs'])
    added, deleted = expected.keys()-original.keys(), original.keys()-expected.keys()
    modified = {k for k in expected.keys()&original.keys() if expected[k]!=original[k]}
    require((len(original),len(expected),len(modified),len(added),len(deleted)) ==
            (m['archivos_base'],m['archivos_candidato'],64,4,0), 'unexpected delta')
    require('docs/genesis/index.html' in modified and expected['docs/genesis/index.html'][1]=='92b6cedcefb030064cd042983b9fe2ed79566181', 'narrow-screen fix differs')
    require(added==set(m['nuevos']) and modified==set(m['modificados']) and deleted==set(m['eliminados']), 'delta differs')
    require(added == {'docs/apendices/materiales/ladano/index.html', 'docs/assets/rm04-materiales/ladano-principal-resina.jpg', 'docs/assets/rm04-materiales/ladano-complementaria-cistus-creticus.jpg', 'docs/assets/rm04-materiales/ladano-complementaria-cistus-creticus-web.jpg'}, 'unexpected new paths')
    for path, digest in m['metadatos'].items():
        require(path in tree(candidate,path) and tree(candidate,path)[path][1]==digest and blob(R/path)==digest, ('metadata differs',path))
    require({'data/entries.json','data/registro_maestro.json','data/bibliography_apa7.json','assets/app.js','assets/style.css','data/instrumentos_revision.json','data/materiales_revision.json','data/genesis_1_24_bes.json','data/genesis_25_50_bes.json'} <= m['metadatos'].keys(), 'missing metadata')
    return m, original, expected

def safe_output(path, source, expected):
    require(not path.is_symlink(), ('symlink output',str(path)))
    if path.exists():
        compare(inventory(path),expected)
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.hom-stage-',dir=path.parent) as td:
        staged=Path(td)/'docs'
        shutil.copytree(source,staged)
        compare(inventory(staged),expected)
        # Never replace an existing path, even if it appeared during reconstruction.
        require(not path.exists() and not path.is_symlink(), ('output appeared',str(path)))
        staged.rename(path)

def main(check=False, restore=False):
    m, original, expected=load()
    dest=R/'docs'
    if dest.exists() or dest.is_symlink():
        compare(inventory(dest),expected)
    else:
        require(not check, 'docs missing in check mode')
    build=R/'build'
    require(not build.is_symlink(), 'build symlink')
    build.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='biblilu-hom06c-') as td:
        work=Path(td)/'base'; patch=Path(td)/'revision.patch'
        run('git','worktree','add','--detach',str(work),m['base_publica'])
        try:
            run(sys.executable,'scripts/build.py',cwd=work)
            compare(inventory(work/'docs'),original)
            patch.write_bytes(git('-c','core.quotePath=true','diff','--binary','--full-index','--no-ext-diff','--no-renames',m['base_publica'],m['candidato'],'--','docs'))
            run('git','apply','--check',str(patch),cwd=work)
            run('git','apply',str(patch),cwd=work)
            compare(inventory(work/'docs'),expected)
            digest=hashlib.sha256(patch.read_bytes()).hexdigest()
            if 'sha256_patch' in m: require(digest==m['sha256_patch'],'patch hash mismatch')
            safe_output(build/'hom06c-site',work/'docs',expected)
            if restore:
                safe_output(dest,work/'docs',expected)
            report={'base':m['base_publica'],'candidato':m['candidato'],'archivos':len(expected),'modificados':len(m['modificados']),'nuevos':len(m['nuevos']),'eliminados':len(m['eliminados']),'sha256_patch':digest,'reconstruccion':True,'metadatos':len(m['metadatos'])}
        finally:
            run('git','worktree','remove','--force',str(work))
    out=build/'hom06c-control'
    require(not out.is_symlink(),'report directory symlink')
    out.mkdir(exist_ok=True)
    (out/'reconstruccion.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('HOM REBUILD',json.dumps(report,ensure_ascii=False),flush=True)

def registry(check=False):
    m, _, _=load()
    path='data/registro_maestro.json'
    b=git('show',m['candidato']+':'+path)
    require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==m['metadatos'][path],'registry snapshot mismatch')
    require((R/path).read_bytes()==b,'registry divergent')
    if not check:
        out=R/'build/hom06c-registry'
        require(not (R/'build').is_symlink() and not out.is_symlink(),'unsafe output')
        out.mkdir(parents=True,exist_ok=True)
        p=out/'registro_maestro.json'
        require(not p.is_symlink(),'unsafe registry output')
        if p.exists(): require(p.read_bytes()==b,'registry output divergent')
        else: p.write_bytes(b)
    print('HOM REGISTRY OK',flush=True)

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--check',action='store_true')
    a.add_argument('--registry',action='store_true')
    args=a.parse_args()
    if args.registry: registry(args.check)
    else: main(check=args.check,restore=not args.check)
