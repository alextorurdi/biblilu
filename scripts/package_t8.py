#!/usr/bin/env python3
"""T8-04: freeze a reproducible unpublished candidate and verify the release manifest."""
import hashlib,json,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'build/t8-site'
OUT=ROOT/'build/t8-reports'
PKG=ROOT/'build/t8-release'
BASE='a9ea8c9d0c54f37b19d7d91df71c9bfc48a2e6d0'
VERIFIED='87d50950fe0b78170f8deadb7e2dcb5ea553ea76'
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
def files(root):
    result={}
    for p in sorted(root.rglob('*')):
        assert not p.is_symlink(),p
        if p.is_file():result[p.relative_to(root).as_posix()]={'sha256':sha(p),'bytes':p.stat().st_size}
    return result
assert git('rev-parse','refs/remotes/origin/main')==BASE,'Producción cambió desde T0'
assert not git('diff','--name-only',BASE,'HEAD','--','docs/','editorial/approved-pages/'),'Cambios en fuentes publicadas'
allowed={'data/genesis_1_24_bes.json','data/genesis_1_24_bes_formato.json'}
assert set(git('diff','--name-only',BASE,'HEAD','--','data/').splitlines())<=allowed
changed=git('diff','--name-only',VERIFIED,'HEAD','--','scripts/','data/','docs/','editorial/approved-pages/').splitlines()
assert set(changed)<={'scripts/package_t8.py'},changed
assert not git('diff','--name-only','--','docs/','data/','editorial/approved-pages/')
static=load(OUT/'auditoria-estatica.json');browser=load(OUT/'auditoria-navegador.json')
assert not static['errors'] and not static['new_link_issues'] and not browser['errors'] and not browser['warnings']
assert static['checks']['pa08_cards']==2 and static['checks']['pa08_sections']==4
assert static['checks']['verses']==659 and static['checks']['entity_links']==1203 and static['checks']['notes']==149
for v in browser['viewports'].values():
    assert not v['http_errors'] and not v['js_errors']
    assert v['scenes']==15 and v['regression_scenes']==19 and v['verses']==659 and v['screenshots']==19
first=files(SITE)
# Build again using the same inputs to verify byte-level reproducibility.
for cmd in [[sys.executable,'scripts/build_t8_fichas.py'],['node','scripts/build_t5_visores.mjs'],['node','scripts/build_t5_candidato.mjs'],['node','scripts/build_t6_candidato.mjs'],['node','scripts/build_t7_candidato.mjs'],[sys.executable,'scripts/build_t8_escenas.py']]:
    subprocess.run(cmd,cwd=ROOT,check=True)
second=files(SITE)
assert first==second,{'different':sorted(k for k in first.keys()|second.keys() if first.get(k)!=second.get(k))[:50]}
baseline=files(ROOT/'docs')
added=sorted(second.keys()-baseline.keys());removed=sorted(baseline.keys()-second.keys());modified=sorted(k for k in second.keys()&baseline.keys() if second[k]!=baseline[k])
assert not removed,removed
manifest={'fase':'T8','lote':'T8-04','estado':'candidato_no_publicado','base_main':BASE,'commit_candidato':git('rev-parse','HEAD'),'commit_control_previo':VERIFIED,'reproducible':True,'archivos':second,'cambios_vs_docs':{'altas':added,'modificados':modified,'bajas':removed},'totales':{'archivos':len(second),'bytes':sum(x['bytes'] for x in second.values()),'altas':len(added),'modificados':len(modified),'bajas':len(removed)},'reservas':['Mantener noindex mientras sea candidato.','T9 requiere autorización expresa y validación de la versión preparada para producción.','Preservar fuentes y scripts para regeneración posterior; el ZIP no sustituye el repositorio.'],'publicacion':False}
PKG.mkdir(parents=True,exist_ok=True)
save(PKG/'manifest.json',manifest)
archive=PKG/'biblilu-bes2026-candidato.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name in sorted(second):
        i=zipfile.ZipInfo('site/'+name,date_time=(2026,12,5,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=0o100644<<16
        z.writestr(i,(SITE/name).read_bytes())
    i=zipfile.ZipInfo('manifest.json',date_time=(2026,12,5,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=0o100644<<16
    z.writestr(i,(PKG/'manifest.json').read_bytes())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert len(z.namelist())==len(second)+1
    for name,info in second.items():
        assert hashlib.sha256(z.read('site/'+name)).hexdigest()==info['sha256'],name
summary={'fase':'T8','lote':'T8-04','commit':manifest['commit_candidato'],'base_main':BASE,'reproducible':True,'totales':manifest['totales'],'zip_bytes':archive.stat().st_size,'zip_sha256':sha(archive),'manifest_sha256':sha(PKG/'manifest.json'),'errores_estaticos':0,'errores_navegador':0,'publicacion':False}
save(PKG/'consolidacion.json',summary)
print(json.dumps(summary,ensure_ascii=False))
