#!/usr/bin/env python3
"""Reconstruir la revisión P8 en una salida nueva, sin publicar."""
import argparse, hashlib, json, shutil, tempfile, zipfile
from pathlib import Path, PurePosixPath

def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def inventory(root):
    return {p.relative_to(root).as_posix():digest(p) for p in root.rglob('*') if p.is_file()}

def safe(s):
    p=PurePosixPath(s)
    if p.is_absolute() or '..' in p.parts or '\\' in s or not p.parts: raise ValueError(s)
    return p

def compare(actual, expected, label):
    if actual!=expected:
        diffs=sorted(k for k in actual.keys()|expected.keys() if actual.get(k)!=expected.get(k))
        raise ValueError(f'{label}: {len(diffs)} divergencias; primeras: {diffs[:10]}')

def build(base, package, output):
    base,package,output=map(lambda p:Path(p).resolve(),(base,package,output))
    if output.exists(): raise ValueError('La salida debe ser nueva; no se sobrescribe ningún sitio.')
    m=json.loads((package/'manifest.json').read_text())
    expected_base=m['base']; expected_final=m['final']; delta=m['delta']
    for key in expected_base.keys()|expected_final.keys()|delta.keys(): safe(key)
    compare(delta,{k:v for k,v in expected_final.items() if expected_base.get(k)!=v},'Manifiesto diferencial')
    if set(expected_base)-set(expected_final): raise ValueError('No se permiten eliminaciones en esta revisión')
    compare(inventory(package/'overlay'),delta,'Archivos del paquete')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        root=Path(tmp)/'site'; root.mkdir()
        if base.is_file():
            if digest(base)!=m['sha256_artefacto_base']: raise ValueError('SHA-256 del artefacto base incorrecto')
            prefix='biblilu-p5-review/'
            with zipfile.ZipFile(base) as z:
                for item in z.infolist():
                    if not item.filename.startswith(prefix) or item.is_dir(): continue
                    rel=item.filename[len(prefix):]; dest=root/safe(rel)
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    with z.open(item) as a,dest.open('wb') as b: shutil.copyfileobj(a,b)
        elif base.is_dir(): shutil.copytree(base,root,dirs_exist_ok=True)
        else: raise ValueError('No existe la base')
        compare(inventory(root),expected_base,'Base oficial P6')
        for rel in delta:
            dest=root/safe(rel); dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(package/'overlay'/rel,dest)
        compare(inventory(root),expected_final,'Sitio consolidado P8')
        root.rename(output)
    print(f'P8 reproducida: {len(expected_final)} archivos; {len(delta)} cambios; sin publicación.')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--base',required=True);ap.add_argument('--paquete',default='editorial/p8-genesis-25-50');ap.add_argument('--salida',required=True);args=ap.parse_args();build(args.base,args.paquete,args.salida)
