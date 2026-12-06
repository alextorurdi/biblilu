#!/usr/bin/env python3
"""RT-07: independent, reproducible candidate staging; never publish."""
import argparse,hashlib,json,subprocess,tempfile,shutil,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
M=R/'editorial/rt-tribus/rt07-candidato.json'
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
def inventory(root,prefix):
    return {prefix+'/'+p.relative_to(root).as_posix():blob(p) for p in root.rglob('*') if p.is_file()}
def compare(got,expected):
    assert got==expected,{'missing':sorted(set(expected)-set(got)),'extra':sorted(set(got)-set(expected)),'changed':sorted(k for k in set(got)&set(expected) if got[k]!=expected[k])}
def main(rebuild, restore=False, check_public=True):
    m=json.loads(M.read_text());base=m['base_publica'];candidate=m['candidato']
    run('git','merge-base','--is-ancestor',base,candidate)
    original=tree(base,'docs');expected=tree(candidate,'docs')
    changed={k for k in set(original)|set(expected) if original.get(k)!=expected.get(k)}
    assert len(original)==len(expected)==932
    assert set(original)==set(expected)
    assert changed and all(k.startswith(('docs/apendices/tribus/','docs/apendices/atlas-pueblos/','docs/assets/atlas/','docs/bibliografia/','docs/genesis/')) or k in ('docs/assets/app.js','docs/assets/entries.json') for k in changed),changed
    assert {k for k in changed if k.startswith('docs/genesis/')}=={'docs/genesis/'+n+'/index.html' for n in ('10','16','20','25','27-41','33-18','36','39','45-4')}
    if not restore and check_public:compare(inventory(R/'docs','docs'),expected)
    for p in m['metadatos']:
        assert blob(R/p)==tree(candidate,p)[p],p
    report={'base':base,'candidato':candidate,'archivos':len(expected),'archivos_modificados':sorted(changed),'escenas_intactas':False,'escenas_controladas_por_check_rt07':True,'metadatos_verificados':len(m['metadatos']),'reconstruccion':False}
    if rebuild:
        with tempfile.TemporaryDirectory(prefix='biblilu-rt07-') as td:
            work=Path(td)/'public-base';patch=Path(td)/'revision.patch'
            run('git','worktree','add','--detach',str(work),base)
            try:
                run(sys.executable,'scripts/build.py',cwd=work)
                compare(inventory(work/'docs','docs'),original)
                patch.write_bytes(git('diff','--binary','--full-index','--no-ext-diff',base,candidate,'--','docs'))
                run('git','apply','--check',str(patch),cwd=work)
                run('git','apply',str(patch),cwd=work)
                compare(inventory(work/'docs','docs'),expected)
                out=R/'build/rt07-site'
                if out.exists():shutil.rmtree(out)
                shutil.copytree(work/'docs',out)
                compare(inventory(out,'docs'),expected)
                if restore:
                    dest=R/'docs'
                    if dest.exists():shutil.rmtree(dest)
                    shutil.copytree(out,dest)
                    compare(inventory(dest,'docs'),expected)
                report['reconstruccion']=True
                report['sha256_patch']=hashlib.sha256(patch.read_bytes()).hexdigest()
            finally:run('git','worktree','remove','--force',str(work))
    out=R/'build/rt07-control';out.mkdir(parents=True,exist_ok=True)
    (out/'reconstruccion.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print('RT07 REBUILD',json.dumps(report,ensure_ascii=False))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--rebuild',action='store_true');a.add_argument('--check',action='store_true')
    main(a.parse_args().rebuild)
