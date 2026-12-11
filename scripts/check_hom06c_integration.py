#!/usr/bin/env python3
"""Verify HOM dispatch, manifest, and historical mutation guards."""
import hashlib, json, os, subprocess, sys
from pathlib import Path
import stage_genesis_hom as hom
R=Path(__file__).resolve().parents[1]
def run(*args):
    return subprocess.run(args,cwd=R,text=True,capture_output=True)
def require(ok,detail):
    if not ok: raise RuntimeError(str(detail))
m,original,expected=hom.load()
hom.compare(hom.inventory(R/'docs'),expected)
protected=[
 'apply_rm06.py','apply_ro06.py','apply_rt06.py',
 'renumber_genesis_pa09a.py','stage_genesis_ro.py',
 'build_bibliography.py','apply_rt05_bibliography.py']
results=[]
for name in protected:
    p=run(sys.executable,'scripts/'+name)
    require(p.returncode!=0 and 'HOM: procedimiento histórico bloqueado' in p.stdout+p.stderr,(name,p.returncode,p.stdout,p.stderr))
    results.append(name)
for cmd in [[sys.executable,'scripts/build.py','--invalid'],['node','scripts/build_registry.mjs','--invalid']]:
    p=run(*cmd)
    require(p.returncode!=0 and 'HOM:' in p.stdout+p.stderr,(cmd,p.stdout,p.stderr))
registry=run('node','scripts/build_registry.mjs','--check')
require(registry.returncode==0 and 'HOM REGISTRY OK' in registry.stdout,(registry.stdout,registry.stderr))
hom.compare(hom.inventory(R/'docs'),expected)
hom.load()
report={'manifest':True,'original_files':len(original),'candidate_files':len(expected),'protected':results,'invalid_arguments_rejected':2,'registry_dispatch':True,'metadata_files':len(m['metadatos']),'docs_unchanged':True}
out=R/'build/hom06c-control';out.mkdir(parents=True,exist_ok=True)
(out/'integration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
