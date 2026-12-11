#!/usr/bin/env python3
"""HOM isolated CI: restoration, repeatability and refusal of divergent inputs."""
import json, subprocess, sys, tempfile, shutil
from pathlib import Path
import stage_genesis_hom as hom
R=Path(__file__).resolve().parents[1]
def run(*args, expected_error=None):
    p=subprocess.run(args,cwd=R,text=True,capture_output=True)
    if expected_error is None:
        if p.returncode: raise RuntimeError(p.stdout+p.stderr)
    elif not p.returncode or expected_error not in p.stdout+p.stderr:
        raise RuntimeError((args,p.returncode,p.stdout,p.stderr))
    return p
def build(*args,**kw): return run(sys.executable,'scripts/build.py',*args,**kw)
def registry(*args,**kw): return run('node','scripts/build_registry.mjs',*args,**kw)
m,_,expected=hom.load()
hom.compare(hom.inventory(R/'docs'),expected)
assert not (R/'build/hom06c-site').exists(), 'requires fresh checkout'
with tempfile.TemporaryDirectory(prefix='hom-restore-',dir=R) as td:
    saved=Path(td)/'docs'
    (R/'docs').rename(saved)
    try:
        build('--check',expected_error='docs missing in check mode')
        build()
        hom.compare(hom.inventory(R/'docs'),expected)
        hom.compare(hom.inventory(saved),expected)
        first=json.loads((R/'build/hom06c-control/reconstruccion.json').read_text())
        build('--check')
        second=json.loads((R/'build/hom06c-control/reconstruccion.json').read_text())
        assert first==second and first['sha256_patch']==m['sha256_patch']
    finally:
        if (R/'docs').exists(): shutil.rmtree(R/'docs')
        saved.rename(R/'docs')
registry()
registry('--check')
def corrupt(p,invoke,err):
    old=p.read_bytes()
    try:
        p.write_bytes(old+b'\nHOM negative fixture\n')
        invoke(expected_error=err)
        assert p.read_bytes()==old+b'\nHOM negative fixture\n'
    finally: p.write_bytes(old)
corrupt(R/'docs/index.html',lambda **kw:build('--check',**kw),'changed')
corrupt(R/'data/entries.json',lambda **kw:registry('--check',**kw),'metadata differs')
corrupt(R/'build/hom06c-registry/registro_maestro.json',registry,'registry output divergent')
manifest=hom.M
with tempfile.TemporaryDirectory(prefix='hom-manifest-',dir=R) as td:
    saved=Path(td)/'manifest.json'
    manifest.rename(saved)
    try:
        build('--check',expected_error='HOM: manifiesto consolidado ausente')
        registry('--check',expected_error='HOM: falta manifiesto')
        manifest.symlink_to(saved)
        build('--check',expected_error='invalid manifest path')
        registry('--check',expected_error='invalid manifest path')
    finally:
        if manifest.is_symlink():manifest.unlink()
        saved.rename(manifest)
hom.compare(hom.inventory(R/'docs'),expected)
hom.load()
report={'restoration_from_missing_docs':True,'independent_reconstruction':True,'repeat_identical':True,'registry_output_verified':True,'negative_cases':8,'sha256_patch':m['sha256_patch'],'files':len(expected)}
(R/'build/hom06c-control/repeatability.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
