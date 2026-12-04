#!/usr/bin/env python3
"""Entrada P8 del generador oficial: archivo permanente + capa verificada + cartografía."""
import argparse, shutil, tempfile, json
from pathlib import Path
from integrar_genesis_p8 import build, inventory
from armonizar_cartografia_p8 import apply

ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'editorial/p8-genesis-25-50'

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--genesis-p8-preview',required=True,type=Path,metavar='SALIDA')
    args=parser.parse_args()
    output=args.genesis_p8_preview.resolve()
    docs=(ROOT/'docs').resolve()
    if output==docs or docs in output.parents or output.exists():
        raise ValueError('La salida debe ser nueva, fuera de docs/.')
    parts=sorted((PACKAGE/'base-p6').glob('base-p6.zip.part-*'))
    if not parts: raise FileNotFoundError('Archivo permanente P6 ausente')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        tmp=Path(tmp)
        base=tmp/'base-p6.zip'
        with base.open('wb') as out:
            for part in parts:
                with part.open('rb') as src: shutil.copyfileobj(src,out)
        site=tmp/'site'
        build(base,PACKAGE,site)
        apply(site)
        original=json.loads((PACKAGE/'manifest.json').read_text(encoding='utf-8'))['final']
        final=inventory(site)
        assert set(final)==set(original),'No añadir ni eliminar archivos en armonización'
        changed=sorted(k for k in final if final[k]!=original[k])
        assert len(changed)==14,(len(changed),changed)
        site.rename(output)
    print(f'Generador oficial: {len(final)} archivos; {len(changed)} cambios cartográficos; sin publicación.')
if __name__=='__main__': main()
