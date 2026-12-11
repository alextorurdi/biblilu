#!/usr/bin/env python3
"""RUM-07a: simulate authorized release in a disposable worktree only."""
import hashlib,json,subprocess,sys,tempfile,shutil
from pathlib import Path
R=Path(__file__).resolve().parents[1]
M='editorial/rum-medidas/rum06-reconstruction.json'
def run(*a,cwd=R):subprocess.run(a,cwd=cwd,check=True)
def output(*a,cwd=R):return subprocess.check_output(a,cwd=cwd,text=True).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def reject(*a,cwd):
    assert subprocess.run(a,cwd=cwd).returncode!=0,a
def inv(p):return {x.relative_to(p).as_posix():sha(x) for x in p.rglob('*') if x.is_file()}
m=json.loads((R/M).read_text());assert not m['release_ready']
base=m['base_publica']
assert output('git','rev-parse','refs/remotes/origin/main')==base,'main changed'
head=output('git','rev-parse','HEAD')
with tempfile.TemporaryDirectory(prefix='rum07a-') as td:
    w=Path(td)/'release'
    run('git','worktree','add','--detach',str(w),head)
    try:
        # This temporary manifest is never committed, and the branch remains unchanged.
        temp=dict(m,release_ready=True,publication_authorization='SIMULATION_ONLY_NOT_AUTHORIZED')
        (w/M).write_text(json.dumps(temp,indent=2)+'\n')
        before=inv(w/'docs'); before_data=inv(w/'data')
        assert len(before)==996
        reject(sys.executable,'scripts/build.py','--check',cwd=w)
        run(sys.executable,'scripts/build.py',cwd=w)
        run(sys.executable,'scripts/build.py','--check',cwd=w)
        run('node','scripts/build_registry.mjs','--check',cwd=w)
        after=inv(w/'docs');after_data=inv(w/'data')
        assert len(after)==1004
        assert hashlib.sha256((json.dumps(after,sort_keys=True,indent=2)+'\n').encode()).hexdigest()==m['inventory_sha256']
        changed=sorted(k for k in before if before[k]!=after[k])
        added=sorted(set(after)-set(before))
        assert len(changed)==16 and len(added)==8 and set(before)<=set(after)
        data_changes=sorted(k for k in before_data if before_data[k]!=after_data[k])
        assert data_changes==sorted(k.removeprefix('data/') for k in m['metadata_sha256'] if k.startswith('data/'))
        assert set(before_data)==set(after_data)
        paths=['docs/'+k for k in changed+added]+['data/'+k for k in data_changes]
        out=R/'build/rum07a';out.mkdir(parents=True,exist_ok=True)
        for k in paths:
            p=out/'delta'/k;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(w/k,p)
        # Reconstruct missing files and refuse unexpected edits.
        for k in ['docs/apendices/medidas/beka/index.html','data/registro_maestro.json']:(w/k).unlink()
        reject(sys.executable,'scripts/build.py','--check',cwd=w)
        run('node','scripts/build_registry.mjs',cwd=w)
        run(sys.executable,'scripts/build.py',cwd=w)
        run(sys.executable,'scripts/build.py','--check',cwd=w)
        p=w/'docs/index.html';original=p.read_bytes();p.write_bytes(original+b'\n')
        reject(sys.executable,'scripts/build.py',cwd=w);assert p.read_bytes()==original+b'\n'
        p.write_bytes(original)
        run(sys.executable,'scripts/build.py','--check',cwd=w)
        assert inv(w/'docs')==after and inv(w/'data')==after_data
        report={'fase':'RUM-07a','snapshot':head,'base_publica':base,'docs_modificados':changed,'docs_nuevos':added,'data_modificados':data_changes,'delta_sha256':{k:sha(out/'delta'/k) for k in paths},'inventario_sha256':m['inventory_sha256'],'simulacion':True,'publicacion':False}
        (out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
        print('RUM-07a SIMULATION OK',len(changed),len(added),len(data_changes),len(paths))
    finally:run('git','worktree','remove','--force',str(w))
