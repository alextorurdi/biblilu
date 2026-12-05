#!/usr/bin/env python3
"""T9: validate the certified T8 content, prepare production and synchronize metadata."""
import json,re,hashlib,subprocess,sys,shutil
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'build/t8-site'
OUT=ROOT/'build/t8-reports'
T9=ROOT/'editorial/t9-genesis-bes2026'
BASE='a9ea8c9d0c54f37b19d7d91df71c9bfc48a2e6d0'
CERT='3df5212f280aad901405d0c31025f6e7dee7e8b8'
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,v,sort=False):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=sort)+'\n',encoding='utf-8')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inv(root):return {p.relative_to(root).as_posix():{'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(root.rglob('*')) if p.is_file()}
def soup(p):return BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
def cert_manifest():
    x=inv(SITE);b=inv(ROOT/'docs')
    added=sorted(x.keys()-b.keys());removed=sorted(b.keys()-x.keys());modified=sorted(k for k in x.keys()&b.keys() if x[k]!=b[k])
    return {'fase':'T8','lote':'T8-04','estado':'candidato_no_publicado','base_main':BASE,'commit_candidato':CERT,'commit_control_previo':'87d50950fe0b78170f8deadb7e2dcb5ea553ea76','reproducible':True,'archivos':x,'cambios_vs_docs':{'altas':added,'modificados':modified,'bajas':removed},'totales':{'archivos':len(x),'bytes':sum(v['bytes'] for v in x.values()),'altas':len(added),'modificados':len(modified),'bajas':len(removed)},'reservas':['Mantener noindex mientras sea candidato.','T9 requiere autorización expresa y validación de la versión preparada para producción.','Preservar fuentes y scripts para regeneración posterior; el ZIP no sustituye el repositorio.'],'publicacion':False}
def prepare():
    assert git('rev-parse','refs/remotes/origin/main')==BASE
    assert not git('diff','--name-only',BASE,'HEAD','--','docs/','editorial/approved-pages/')
    auth=read(T9/'autorizacion.json');assert auth['estado']=='autorizada_preparacion'
    m=cert_manifest()
    digest=hashlib.sha256((json.dumps(m,ensure_ascii=False,indent=2,sort_keys=True)+'\n').encode()).hexdigest()
    assert digest=='88a5887a86b9a198ed9c4c8e4cd6fd73f845152cc5869716268c33f835ea6966',digest
    assert m['totales']['archivos']==932
    rows=read(ROOT/'editorial/inventario-genesis.json')['escenas']
    removed=[]
    for row in rows[:15]:
        p=SITE/row['ruta'].removeprefix('docs/');s=p.read_text(encoding='utf-8')
        new,n=re.subn(r'<meta\b(?=[^>]*\bname="robots")(?=[^>]*\bcontent="noindex,nofollow")[^>]*/?>','',s)
        assert n==1,row['ruta'];p.write_text(new,encoding='utf-8');removed.append(row['ruta'])
    after=inv(SITE)
    assert set(after)==set(m['archivos'])
    assert {k for k in after if after[k]!=m['archivos'][k]}=={p.removeprefix('docs/') for p in removed}
    save(OUT/'preparacion-t9.json',{'candidato_sha256':digest,'archivos_certificados':len(after),'noindex_retirados':removed,'sha256_produccion':{k:v['sha256'] for k,v in after.items()}})
    print('T9 PREPARACION: 932 huellas certificadas; 15 marcas noindex retiradas.')
def stage():
    assert git('rev-parse','refs/remotes/origin/main')==BASE
    static=read(OUT/'auditoria-estatica.json');browser=read(OUT/'auditoria-navegador.json');prep=read(OUT/'preparacion-t9.json')
    assert not static['errors'] and not static['new_link_issues'] and not browser['errors'] and not browser['warnings']
    assert static['checks']['verses']==659 and static['checks']['pa08_sections']==4
    for v in browser['viewports'].values():assert v['scenes']==15 and v['regression_scenes']==19 and not v['http_errors'] and not v['js_errors']
    assert {k:v['sha256'] for k,v in inv(SITE).items()}==prep['sha256_produccion']
    inventory=read(ROOT/'editorial/inventario-genesis.json')
    registry=read(OUT/'registro-maestro-candidato.json');catalog=read(SITE/'assets/entries.json')
    maps=read(SITE/'assets/mapas/catalogo.json')
    registry['estado']='consolidado_T9';registry['totales']['mapas']=len(maps)
    oldbib=read(ROOT/'data/bibliography_apa7.json');bib_by_id={e['id']:e for e in oldbib['entries']};bib=[]
    for a in soup(SITE/'bibliografia/index.html').select('.bib-item'):
        id=a['id'];p=a.select_one('.bib-reference');links=[x['href'] for x in p.select('a[href]')]
        # Preserve existing APA metadata; capture exact approved reference markup.
        copy=BeautifulSoup(str(p),'html.parser')
        for em in copy.select('em'):em.replace_with('*'+em.get_text()+'*')
        e=dict(bib_by_id.get(id,{}));e.update({'id':id,'apa':copy.get_text().strip(),'categories':a['data-categories'].split('|'),'legacy_aliases':[int(x['id'][4:]) for x in a.select('[id^="ref-"]')],'enlaces_fuente':links,'fuente_editorial':e.get('fuente_editorial','PA-08b')})
        if id in bib_by_id and id!='bib-day-2012-giants':e['apa']=bib_by_id[id]['apa']
        if id not in bib_by_id:e.update({'legacy':None,'citation_label':'Ter Haar Romeny y De Hoop, 2026'})
        bib.append(e)
    assert len(bib)==223 and len({e['id'] for e in bib})==223
    assert set(bib_by_id)<={e['id'] for e in bib}
    oldbib.update({'entries':bib,'total':len(bib),'estado':'indice_consolidado_T9'})
    # Preserve the old permanent catalogue schema; update matching rows and add newly approved ones.
    oldentries=read(ROOT/'data/entries.json');regby={x['id']:x for x in registry['entidades']};oldby={x['id']:x for x in oldentries}
    for id,x in catalog.items():
        old=oldby.get(id)
        if old is None:
            r=regby.get(id,{});old={'id':id,'category':id.split('/')[0],'name':r.get('nombre',x['title'])};oldentries.append(old)
        old.update({'title':x['title'],'body':x['body'],'text':old['name']+'. '+x['body'],'mentions':x.get('mentions',[])})
    notes=[];refs=[]
    for row in inventory['escenas']:
        rel=row['ruta'].removeprefix('docs/');p=SITE/rel;d=soup(p);s=p.read_text(encoding='utf-8')
        ids=[t['id'] for t in d.select('[id^="gn-"]') if re.fullmatch(r'gn-\d+-\d+',t['id'])]
        ns=[int(t['id'][3:]) for t in d.select('li[id^="fn-"]') if re.fullmatch(r'fn-\d+',t['id'])]
        refs.extend(ids);notes.extend(ns)
        assert 'BES' in d.select_one('.subtitle').get_text(),rel
        row.update({'traduccion':'BES 2026','notas':len(ns),'primera_nota':min(ns) if ns else None,'ultima_nota':max(ns) if ns else None,'estado':'preparado_publicacion_T9','mapas':[x['id'] for x in maps if str(x['scene'])==p.parent.name]})
        if row['numero']<=15:
            target=ROOT/row['fuente_editorial'];target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
            row['fuente_igual_a_salida']=True
            assets=sorted(set(t['src'].split('../../assets/',1)[1].split('?',1)[0] for t in d.select('img[src^="../../assets/"]')))
            from urllib.parse import unquote
            assets=[unquote(x) for x in assets]
            trees=[x for x in assets if x.startswith('genealogias/')]
            mapassets={x['asset'] for x in maps if str(x['scene'])==p.parent.name}
            row['arboles']=trees;row['ilustraciones']=[x for x in assets if x not in trees and x not in mapassets]
        else:assert sha(p)==sha(ROOT/row['ruta'])
    assert len(refs)==len(set(refs))==1533
    assert len(notes)==len(set(notes))==260,(len(notes),len(set(notes)))
    assert {int(x.split('-')[1]) for x in refs}==set(range(1,51))
    inventory['texto']['traducciones']={'1–50':'BES 2026'}
    inventory['estado']='preparado_publicacion_T9'
    inventory['resumen'].update({'notas':260,'mapas_catalogados':len(maps),'registros_maestros':len(registry['entidades']),'fichas_principales':577,'remisiones':21,'entidades_con_menciones':sum(bool(x['menciones_registradas']) for x in registry['entidades']),'entidades_en_genealogias':sum(bool(x.get('genealogias')) for x in registry['entidades']),'entidades_con_mapas':sum(bool(x['mapas']) for x in registry['entidades']),'referencias_bibliograficas':223,'archivos_web':932})
    save(ROOT/'data/registro_maestro.json',registry);save(ROOT/'data/bibliography_apa7.json',oldbib);save(ROOT/'data/entries.json',oldentries);save(ROOT/'editorial/inventario-genesis.json',inventory)
    # Copy certified production bytes only; no files deleted.
    shutil.copytree(SITE,ROOT/'docs',dirs_exist_ok=True)
    metadata=['data/registro_maestro.json','data/bibliography_apa7.json','data/entries.json','editorial/inventario-genesis.json']+[r['fuente_editorial'] for r in inventory['escenas'][:15]]
    manifest={'version':1,'libro':'Génesis','traduccion':'BES 2026','estado':'candidato_produccion_T9','base_main':BASE,'commit_certificado_T8':CERT,'manifest_T8_sha256':prep['candidato_sha256'],'archivos':932,'sha256_sitio':prep['sha256_produccion'],'sha256_metadatos':{p:sha(ROOT/p) for p in metadata},'totales':{'escenas':34,'capitulos':50,'versiculos':1533,'notas':260,'mapas':26,'bibliografia':223,'fichas':598,'modales':597},'noindex_retirados':prep['noindex_retirados'],'regresion_25_50':19,'controles':{'estaticos':0,'navegador':0,'capturas':38},'publicacion_autorizada':True}
    save(T9/'release-manifest.json',manifest,True)
    print('T9 PRODUCCION',json.dumps({k:v for k,v in manifest.items() if not k.startswith('sha256_')},ensure_ascii=False))
if __name__=='__main__':
    {'prepare':prepare,'stage':stage}[sys.argv[1]]()
