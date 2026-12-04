#!/usr/bin/env python3
"""Generación de candidato P9 desde las fuentes protegidas y decisiones P8.
No escribe en docs/ ni despliega. Los datos originales y la revisión P8 quedan intactos.
"""
import argparse, html, json, re, subprocess, sys
from pathlib import Path
from integrar_genesis_p8 import inventory
import prepare_genesis_p2 as p2

ROOT=Path(__file__).resolve().parents[1]
P8=ROOT/'editorial/p8-genesis-25-50'

def replace(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new,1)

def write_json(p,data):
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def prepare(site,report):
    _,new,_,_=p2.structure()
    historical=json.loads(((ROOT/'editorial/p9-genesis-25-50/historico/inventario-genesis.json' if (ROOT/'editorial/p9-genesis-25-50/historico/inventario-genesis.json').is_file() else ROOT/'editorial/inventario-genesis.json')).read_text(encoding='utf-8'))['escenas']
    scenes=[{'numero':e['numero'],'titulo':e['escena'],'ruta':e['ruta'].split('/')[2]} for e in historical]+[{'numero':e['numero'],'titulo':e['titulo'],'ruta':e['ruta_p2']} for e in new]
    assert len(scenes)==34 and len({x['ruta'] for x in scenes})==34
    before=inventory(site)
    changes=[]
    for e in scenes:
        p=site/'genesis'/e['ruta']/'index.html';s=p.read_text(encoding='utf-8');original=s
        options=''.join('<option value="../'+r['ruta']+'/index.html"'+(' selected' if r['numero']==e['numero'] else '')+'>'+str(r['numero'])+' · '+html.escape(r['titulo'])+'</option>' for r in scenes)
        s,n=re.subn(r'(<select\b[^>]*id="chapter-select"[^>]*>)[\s\S]*?(</select>)',lambda m:m[1]+options+m[2],s)
        assert n==1,e
        if e['numero']>=16:
            s=re.sub(r'<meta\s+name="robots"\s+content="noindex,nofollow"\s*/?>','',s)
            s=re.sub(r' \[BORRADOR P6 LOTE \d+\](?=</title>)','',s)
            s=re.sub(r' · BORRADOR P6 LOTE \d+ NO PUBLICADO(?=</p>)','',s)
            s=replace(s,'<p>Borrador editorial. No publicado.</p>','<p>La Biblia en Español Sencillo 2026 (BES).</p><a href="../../sobre/index.html">Sobre el proyecto y créditos</a>')
            assert 'BORRADOR P6' not in s and 'noindex,nofollow' not in s,e
        if e['numero']==15:
            s=replace(s,'<span>La siguiente escena · Próximamente</span>','<a href="../25/index.html">De Abraham a Isaac →</a>')
            if 'class="scene-float-nav"' in s:
                s,n=re.subn(r'(<nav class="scene-float-nav"[^>]*>[\s\S]*?)(</nav>)',lambda m:m[1]+'<a href="../25/index.html" aria-label="Escena siguiente: De Abraham a Isaac"><span>De Abraham a Isaac</span><span aria-hidden="true">→</span></a>'+m[2],s)
                assert n==1
        if s!=original:p.write_text(s,encoding='utf-8')
    p=site/'index.html';s=p.read_text(encoding='utf-8')
    s=replace(s,'PRIMERA ENTREGA &nbsp; / &nbsp; GÉNESIS 1–23','GÉNESIS &nbsp; / &nbsp; 50 CAPÍTULOS')
    s=replace(s,'Capítulos 1–24 disponibles','Capítulos 1–50 disponibles')
    s=replace(s,'nuestros cinco apéndices','nuestros ocho apéndices')
    p.write_text(s,encoding='utf-8')
    p=site/'genesis/index.html';s=p.read_text(encoding='utf-8')
    s=replace(s,'34 escenas previstas · Génesis 1–24: RVR1960 · Génesis 25–50: BES 2026 · PREVISUALIZACIÓN P2','34 escenas · Génesis 1–24: RVR1960 · Génesis 25–50: BES 2026')
    s=re.sub(r'<meta\s+name="robots"\s+content="noindex,nofollow"\s*/?>','',s)
    p.write_text(s,encoding='utf-8')
    p=site/'sobre/index.html';s=p.read_text(encoding='utf-8')
    s=replace(s,'Esta entrega contiene Génesis 1–15. Los demás capítulos y libros se incorporarán progresivamente.','Esta entrega contiene los 50 capítulos de Génesis, organizados en 34 escenas. Los demás libros se incorporarán progresivamente.')
    s=replace(s,'Texto base: Reina-Valera 1960, según los documentos aportados por el editor. Se conserva su redacción. Las ilustraciones fueron creadas con ChatGPT para el proyecto BIBLILU.','Texto base: Reina-Valera 1960 para Génesis 1–24 y La Biblia en Español Sencillo 2026 (BES) para Génesis 25–50. Se conserva la redacción de cada traducción. La migración de las primeras quince escenas a BES corresponde a una etapa posterior. Las ilustraciones propias se complementan con recursos documentales cuyos créditos figuran junto a las imágenes.')
    s=replace(s,'Renovado © Sociedades Bíblicas Unidas, 1988.</p>','Renovado © Sociedades Bíblicas Unidas, 1988.</p><p>La Biblia en Español Sencillo 2026 (BES), traducida y editada por Irma Flores, AudioBiblia.org. <a href="https://ebible.org/spabes/GEN.htm">Edición de eBible</a> · <a href="https://ebible.org/spabes/copyright.htm">Declaración de dominio público de la traducción</a>.</p>')
    p.write_text(s,encoding='utf-8')
    # Los pies de páginas no bíblicas describen ahora ambas traducciones.
    scene_paths={site/'genesis'/e['ruta']/'index.html' for e in scenes}
    for p in site.rglob('*.html'):
        if p in scene_paths:continue
        s=p.read_text(encoding='utf-8')
        newtext=s.replace('<span>Español · RVR 1960</span>','<span>Español · RVR60 / BES 2026</span>').replace('Miniatura de revisión.','Imagen documental.')
        if newtext!=s:p.write_text(newtext,encoding='utf-8')
    # El sitio histórico contiene este marcador vacío; el artefacto P8 omitió el archivo oculto.
    marker=site/'.nojekyll'
    assert not marker.exists() or marker.read_bytes()==b''
    marker.write_bytes(b'')
    after=inventory(site)
    assert set(after)==set(before)|{'.nojekyll'}
    changed=sorted(k for k in after if after[k]!=before.get(k))
    assert all(k.endswith('.html') or k=='.nojekyll' for k in changed)
    # No se eliminan recursos, no se reescriben versículos. Cotejo posterior obligatorio.
    residual=[]
    for p in site.rglob('*.html'):
        s=p.read_text(encoding='utf-8')
        for pattern in [r'<meta[^>]*noindex[^>]*>',r'<title>[^<]*(?:BORRADOR|REVISIÓN|propuesta de revisión)[^<]*</title>',r'<(?:p|h1|h2|figcaption)[^>]*>[^<]*(?:BORRADOR P[2-8]|Borrador editorial|PREVISUALIZACIÓN P[2-8]|Miniatura de revisión|No publicado)[^<]*</(?:p|h1|h2|figcaption)>']:
            for m in re.finditer(pattern,s,re.I):residual.append([p.relative_to(site).as_posix(),m[0][:240]])
    write_json(report,{'estado':'candidato_no_publicado','archivos':len(after),'cambios_presentacion':changed,'marcas_revision_pendientes':residual,'sha256':after})
    print('P9 candidato:',len(after),'archivos;',len(changed),'ajustes de presentación;',len(residual),'marcas pendientes')
    for row in residual[:40]:print('P9 MARCA',row)
    assert not residual,residual[:40]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--genesis-p9-candidate',required=True,type=Path)
    parser.add_argument('--report',required=True,type=Path)
    a=parser.parse_args();site=a.genesis_p9_candidate.resolve()
    if site==ROOT or ROOT in site.parents:raise ValueError('Salida de candidato fuera del repositorio.')
    subprocess.run([sys.executable,str(ROOT/'scripts/build.py'),'--genesis-p8-preview',str(site)],check=True)
    prepare(site,a.report)
if __name__=='__main__':main()
