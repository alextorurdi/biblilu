#!/usr/bin/env python3
"""RO-07: independent reproducible staging over the immutable RM public base."""
# Historical mutation is only permitted in a pre-HOM checkout.
from pathlib import Path as _HomPath
_hom_editorial = _HomPath(__file__).resolve().parents[1] / 'editorial/hom-menciones'
if any(p.exists() or p.is_symlink() for p in (_hom_editorial/'hom06c-plan.json', _hom_editorial/'hom06c-candidato.json')):
    raise SystemExit('HOM: procedimiento histórico bloqueado; usar un snapshot anterior aislado.')

import argparse,hashlib,json,subprocess,tempfile,shutil,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
M=R/'editorial/ro-objetos/ro07-candidato.json'
def git(*args,cwd=R):return subprocess.check_output(['git',*args],cwd=cwd)
def run(*args,cwd=R):subprocess.run(args,cwd=cwd,check=True)
def blob(p):
    b=p.read_bytes()
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def tree(commit,prefix):
    out={}
    for entry in git('ls-tree','-r','-z',commit,'--',prefix).split(b'\0'):
        if not entry:continue
        info,path=entry.split(b'\t',1);mode,kind,h=info.decode().split()
        assert kind=='blob' and mode in ('100644','100755'),entry
        out[path.decode()]=h
    return out
def inventory(root):
    return {'docs/'+p.relative_to(root).as_posix():blob(p) for p in root.rglob('*') if p.is_file()}
def compare(got,expected):
    assert got==expected,{'missing':sorted(set(expected)-set(got)),'extra':sorted(set(got)-set(expected)),'changed':sorted(k for k in set(got)&set(expected) if got[k]!=expected[k])}
def main(check=False,restore=False):
    m=json.loads(M.read_text());base=m['base_publica'];candidate=m['candidato']
    run('git','merge-base','--is-ancestor',base,candidate)
    original=tree(base,'docs');expected=tree(candidate,'docs')
    added=set(expected)-set(original);deleted=set(original)-set(expected)
    modified={k for k in set(original)&set(expected) if original[k]!=expected[k]}
    assert len(original)==944 and len(expected)==953 and not deleted,(len(original),len(expected),deleted)
    assert added==set(m['nuevos']) and modified==set(m['modificados']) and deleted==set(m['eliminados'])
    assert len(added)==9 and len(modified)==61
    assert len([p for p in modified if p.startswith('docs/apendices/objetos/')])==37
    for p in m['metadatos']:
        assert blob(R/p)==tree(candidate,p)[p],p
    for p in ['data/objetos_revision.json','data/materiales_revision.json','editorial/rm-materiales','editorial/rt-tribus','docs/apendices/tribus','docs/apendices/mapas','docs/apendices/atlas-pueblos','docs/apendices/genealogias']:
        assert tree(base,p)==tree(candidate,p),p
    if check:compare(inventory(R/'docs'),expected)
    with tempfile.TemporaryDirectory(prefix='biblilu-ro07-') as td:
        work=Path(td)/'public-base';patch=Path(td)/'revision.patch'
        run('git','worktree','add','--detach',str(work),base)
        try:
            run(sys.executable,'scripts/build.py',cwd=work)
            compare(inventory(work/'docs'),original)
            patch.write_bytes(git('diff','--binary','--full-index','--no-ext-diff',base,candidate,'--','docs'))
            run('git','apply','--check',str(patch),cwd=work)
            run('git','apply',str(patch),cwd=work)
            compare(inventory(work/'docs'),expected)
            out=R/'build/ro07-site'
            if out.exists():shutil.rmtree(out)
            shutil.copytree(work/'docs',out)
            compare(inventory(out),expected)
            if restore:
                dest=R/'docs'
                if dest.exists():shutil.rmtree(dest)
                shutil.copytree(out,dest)
                compare(inventory(dest),expected)
            digest=hashlib.sha256(patch.read_bytes()).hexdigest()
        finally:run('git','worktree','remove','--force',str(work))
    report={'base':base,'candidato':candidate,'archivos':len(expected),'nuevos':sorted(added),'modificados':sorted(modified),'eliminados':sorted(deleted),'metadatos':m['metadatos'],'reconstruccion':True,'sha256_patch':digest}
    out=R/'build/ro07-control';out.mkdir(parents=True,exist_ok=True)
    (out/'reconstruccion.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print('RM07 REBUILD',json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--check',action='store_true');args=a.parse_args();main(check=args.check,restore=not args.check)
