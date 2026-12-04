#!/usr/bin/env python3
"""Materializar o comprobar la versión consolidada, sin publicar en GitHub."""
import argparse, json, shutil, subprocess, sys, tempfile
from pathlib import Path
from integrar_genesis_p8 import inventory
from build_metadata_p9 import publication_verified
ROOT=Path(__file__).resolve().parents[1]
P9=ROOT/'editorial/p9-genesis-25-50'
MANIFEST=P9/'release-manifest.json'
METADATA={'registro_maestro.json':ROOT/'data/registro_maestro.json','bibliography_apa7.json':ROOT/'data/bibliography_apa7.json','inventario-genesis.json':ROOT/'editorial/inventario-genesis.json'}

def read(p):return json.loads(p.read_text(encoding='utf-8'))
def run(*args):subprocess.run([sys.executable,*map(str,args)],check=True)
def candidate(work):
    site=work/'site';report=work/'manifest.json';data=work/'metadata'
    run(ROOT/'scripts/build.py','--genesis-p9-candidate',site,'--report',report)
    run(ROOT/'scripts/check_genesis_p8_preview.py',site,work/'control.json')
    run(ROOT/'scripts/build_metadata_p9.py',site,data)
    return site,data,report
def verify(site,data,report):
    m=read(report)
    assert not m['marcas_revision_pendientes']
    assert inventory(site)==m['sha256']
    assert set(p.name for p in data.iterdir() if p.is_file())==set(METADATA)
    assert read(data/'registro_maestro.json')['totales']['rutas_registradas']==593
    assert read(data/'bibliography_apa7.json')['total']==222
    return {'version':1,'libro':'Génesis','estado':'publicado_verificado' if publication_verified() else 'candidato_integrado_no_publicado','fuente':'editorial/p8-genesis-25-50/manifest.json y decisiones aprobadas P8, presentación P9','sha256_sitio':m['sha256'],'sha256_metadatos':inventory(data),'archivos':m['archivos']}
def materialize(site,data):
    docs=ROOT/'docs'
    old=inventory(docs)
    missing=sorted(set(old)-set(inventory(site)))
    assert not missing,('Rutas históricas que desaparecerían',missing)
    # No modificar fuentes protegidas. Sustituir solo archivos generados, después de validar.
    shutil.copytree(site,docs,dirs_exist_ok=True)
    assert inventory(docs)==inventory(site)
    for name,target in METADATA.items():shutil.copyfile(data/name,target)
def regenerate(check=False):
    if not MANIFEST.is_file():raise RuntimeError('No existe una versión consolidada aprobada para integrar.')
    with tempfile.TemporaryDirectory() as tmp:
        site,data,report=candidate(Path(tmp))
        manifest=verify(site,data,report)
        assert read(MANIFEST)==manifest,'Las fuentes cambiaron: revisar y aprobar nuevo manifiesto antes de regenerar.'
        if check:
            assert inventory(ROOT/'docs')==manifest['sha256_sitio'],'docs/ no coincide con versión consolidada'
            for name,target in METADATA.items():assert target.read_bytes()==(data/name).read_bytes(),name
        else:materialize(site,data)
        print('P9: generación reproducible y metadatos comprobados. No se ha ejecutado ningún despliegue.')
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--stage',action='store_true');a.add_argument('--check',action='store_true');a.add_argument('--site',type=Path);a.add_argument('--metadata',type=Path);a.add_argument('--report',type=Path);args=a.parse_args()
    if args.stage:
        branch=subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip()
        assert branch=='integracion-p9-genesis-20261204',branch
        assert args.site and args.metadata and args.report
        manifest=verify(args.site,args.metadata,args.report)
        if MANIFEST.exists():assert read(MANIFEST)==manifest,'Manifiesto ya existente: requiere reconciliación explícita'
        materialize(args.site,args.metadata)
        MANIFEST.write_text(json.dumps(manifest,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
        print('P9: docs/ y tres índices generados en rama de integración; sin publicación.')
    else:regenerate(args.check)
if __name__=='__main__':main()
