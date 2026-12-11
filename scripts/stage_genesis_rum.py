#!/usr/bin/env python3
"""Reconstruct the certified RUM candidate in a detached worktree.
Never overwrite an existing divergent production tree.
"""
import argparse, hashlib, json, shutil, subprocess, sys, tempfile
from pathlib import Path
R=Path(__file__).resolve().parents[1]
M=R/'editorial/rum-medidas/rum06-reconstruction.json'
def run(*a,cwd=R):subprocess.run(a,cwd=cwd,check=True)
def require(ok,msg):
    if not ok:raise RuntimeError(str(msg))
def digest(p):
    require(p.is_file() and not p.is_symlink(),p)
    return hashlib.sha256(p.read_bytes()).hexdigest()
def inventory(root):
    require(root.is_dir() and not root.is_symlink(),root)
    out={}
    for p in root.rglob('*'):
        require(not p.is_symlink(),p)
        if p.is_file():out[p.relative_to(root).as_posix()]=digest(p)
    return out
def production(b,w,got,meta,report,check,registry):
    """Only enabled after explicit release approval in the manifest."""
    docs=R/'docs'; data=R/'data'
    require(not docs.is_symlink() and not data.is_symlink(),'unsafe production root')
    baseline=inventory(w/'docs')
    targets={}
    if not registry:
        for k,v in got.items():targets['docs/'+k]=(b/'site'/k,v,baseline.get(k))
        if docs.exists():
            require(set(inventory(docs))<=set(got),'unexpected production files')
    for k,v in meta.items():
        if not k.startswith('data/'):continue
        if registry and k!='data/registro_maestro.json':continue
        targets[k]=(b/k,v,digest(w/k) if (w/k).is_file() else None)
    # Preflight every target before changing any file; reject unknown content.
    pending=[]
    for k,(source,expected,old) in targets.items():
        dest=R/k
        require(not any(p.is_symlink() for p in [dest,*dest.parents] if p!=R.parent),'unsafe production path '+k)
        if dest.exists():
            current=digest(dest)
            if current==expected:continue
            require(not check and current==old,'production divergent '+k)
        else:require(not check,'production missing '+k)
        pending.append((source,dest))
    for source,dest in pending:
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,dest)
    for k,(_,expected,_) in targets.items():require(digest(R/k)==expected,'production verification '+k)
    if not registry:require(inventory(docs)==got,'production inventory')
    print('RUM PRODUCTION OK',len(targets),len(pending),'registry' if registry else 'site')

def main(check=False,registry=False):
    require(M.is_file() and not M.is_symlink(),'missing reconstruction manifest')
    m=json.loads(M.read_text())
    require(m['schema']==1 and m['snapshot']=='ee68b8ca25db23f6dc6bac984459e9479717108d','snapshot')
    with tempfile.TemporaryDirectory(prefix='rum-rebuild-') as td:
        w=Path(td)/'snapshot'
        run('git','worktree','add','--detach',str(w),m['snapshot'])
        try:
            run(sys.executable,'scripts/build_rum06c.py',cwd=w)
            b=w/'build/rum06b'
            report=json.loads((b/'integration-report.json').read_text())
            got=inventory(b/'site')
            require(got==report['inventario_sha256'],'inventory mismatch')
            require(len(got)==1004 and len(report['modificados'])==16 and len(report['nuevos'])==8,'delta')
            require((report['escenas'],report['versiculos'],report['notas'],report['entrantes'],report['retornos'])==(34,1533,264,23,18),'controls')
            meta=json.loads((b/'report.json').read_text())['archivos']
            require(meta==m['metadata_sha256'],'metadata mismatch')
            inventory_bytes=(json.dumps(got,sort_keys=True,indent=2)+'\n').encode('utf-8')
            require(hashlib.sha256(inventory_bytes).hexdigest()==m['inventory_sha256'],'certified inventory digest mismatch')
            if 'site_sha256' in m:
                require(got==m['site_sha256'],'certified site mismatch')
            else:
                require(bool(m.get('inventory_sha256')),'missing certified inventory')
            if m.get('release_ready'):
                require(m.get('publication_authorization'),'missing publication authorization')
                production(b,w,got,meta,report,check,registry)
                return
            out=R/'build/rum-reconstruction'
            require(not (R/'build').is_symlink() and not out.is_symlink(),'unsafe output')
            if not check:out.mkdir(parents=True,exist_ok=True)
            else:require(out.is_dir(),'candidate missing; reconstruct first')
            if registry:
                source=b/'data/registro_maestro.json'
                dest=out/'registro_maestro.json'
                if dest.exists():require(digest(dest)==digest(source),'registry divergent')
                elif not check:shutil.copyfile(source,dest)
                else:raise RuntimeError('registry missing')
            else:
                dest=out/'site'
                if dest.exists():require(inventory(dest)==got,'candidate divergent')
                elif not check:shutil.copytree(b/'site',dest)
                else:raise RuntimeError('site missing')
            ip=out/'inventory.json'
            if ip.exists() or ip.is_symlink():require(digest(ip)==m['inventory_sha256'],'local inventory divergent')
            elif not check:ip.write_bytes(inventory_bytes)
            else:raise RuntimeError('inventory missing')
            print('RUM RECONSTRUCTION OK',len(got),len(meta),'registry' if registry else 'site')
        finally:run('git','worktree','remove','--force',str(w))
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--check',action='store_true');a.add_argument('--registry',action='store_true')
    x=a.parse_args();main(x.check,x.registry)
