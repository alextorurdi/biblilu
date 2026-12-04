#!/usr/bin/env python3
"""Generar inventario y bibliografía normalizada del candidato P9.
Índices derivados, no una segunda versión manual de las fuentes.
"""
import argparse, html, json, re, subprocess, sys
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
P9=ROOT/'editorial/p9-genesis-25-50'
P8=ROOT/'editorial/p8-genesis-25-50'

def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def publication_verified():
    p=P9/'cierre-p9-20261204.json'
    return p.is_file() and read(p).get('estado')=='publicado_verificado' and read(p).get('publicado') is True

def bibliography(site,out):
    base=read(ROOT/'editorial/p4-genesis-25-50/bibliografia-consolidada.json')
    notes=read(ROOT/'editorial/p6-genesis-25-50/bibliografia-notas.json')
    original={e['id']:e for e in base['entries']+notes['entries']}
    assert len(original)==222
    text=(site/'bibliografia/index.html').read_text(encoding='utf-8')
    entries=[]
    for m in re.finditer(r'<article class="bib-item"([^>]*)>([\s\S]*?)</article>',text):
        id=re.search(r'\bid="([^"]+)"',m[1])[1]
        categories=html.unescape(re.search(r'data-categories="([^"]+)"',m[1])[1]).split('|')
        ref=re.search(r'<p class="bib-reference">([\s\S]*?)</p>',m[2])[1]
        links=[html.unescape(x) for x in re.findall(r'<a\b[^>]*href="([^"]+)"',ref)]
        legacy=[int(x) for x in re.findall(r'id="ref-(\d+)"',m[2])]
        apa=re.sub(r'<a\b[^>]*>([\s\S]*?)</a>',lambda x:x[1] if x[1].startswith('http') else '',ref)
        apa=html.unescape(re.sub(r'<[^>]+>','',apa.replace('<em>','*').replace('</em>','*'))).strip()
        source_id='bib-tiras-1988-33' if id=='bib-billigmeier-1977-troy-taruisa-etruscans' else id
        assert source_id in original,id
        e={'id':id,'apa':apa,'categories':categories,'legacy':original[source_id].get('legacy'),'legacy_aliases':legacy,'enlaces_fuente':links,'fuente_editorial':'P4/P6 + decisiones aprobadas P8'}
        if id!=source_id:e['alias_id']=[source_id]
        if id==source_id and 'citation_label' in original[id]:e['citation_label']=original[id]['citation_label']
        # La etiqueta de cita puede conservar año/sufijo en el APA generado; no inferir autores.
        if id.startswith('bib-jericke-2016-'):
            year=re.search(r'\((2016[a-g])\)',apa)[1]
            e['citation_label']='Jericke, '+year
        entries.append(e)
    assert len(entries)==len({e['id'] for e in entries})==222
    assert {e['id'] for e in entries}==(set(original)-{'bib-tiras-1988-33'})|{'bib-billigmeier-1977-troy-taruisa-etruscans'}
    assert sum(any('doi.org/' in u for u in e['enlaces_fuente']) for e in entries)==54
    write(out/'bibliography_apa7.json',{'version':2,'format':'APA 7','total':222,'deleted_legacy':base['deleted_legacy'],'estado':'indice_generado_p9_publicado' if publication_verified() else 'indice_generado_p9_no_publicado','entries':entries})
    return entries

def inventory(site,out,bib):
    historical=read(P9/'historico/inventario-genesis.json')
    index=(site/'genesis/index.html').read_text(encoding='utf-8').split('ÍNDICE TRADICIONAL')[0]
    matches=list(re.finditer(r'<a href="([0-9]+(?:-[0-9]+)?)/index\.html"><b>(\d+)</b><span>([^<]+)</span>',index))
    assert len(matches)==34
    registry=read(out/'registro_maestro.json')
    maps=read(site/'assets/mapas/catalogo.json')
    rows=[]
    for m in matches:
        route,n,title=m[1],int(m[2]),html.unescape(m[3])
        p=site/'genesis'/route/'index.html';s=p.read_text(encoding='utf-8')
        verses=[c+':'+v for c,v in re.findall(r'id="gn-(\d+)-(\d+)"',s)]
        notes=[int(x) for x in re.findall(r'id="fn-(\d+)"',s)]
        source=f'editorial/approved-pages/genesis/{route}/index.html' if n<=15 else f'editorial/p8-genesis-25-50/overlay/genesis/{route}/index.html'
        assert (ROOT/source).is_file(),source
        assets=sorted(set(re.findall(r'src="../../assets/([^"?]+\.(?:svg|png|jpe?g|webp))(?:\?[^"]*)?"',s,re.I)))
        assert all((site/'assets'/a).is_file() for a in assets)
        trees=[x for x in assets if x.startswith('genealogias/')]
        map_assets={x['asset'] for x in maps if str(x['scene'])==route}
        rows.append({'numero':n,'escena':title,'ruta':f'docs/genesis/{route}/index.html','inicio':verses[0],'final':verses[-1],'versiculos':len(verses),'notas':len(notes),'primera_nota':notes[0] if notes else None,'ultima_nota':notes[-1] if notes else None,'ilustraciones':[x for x in assets if x not in trees and x not in map_assets and x!='favicon.svg'],'arboles':trees,'mapas':[x['id'] for x in maps if str(x['scene'])==route],'fuente_editorial':source,'fuente_igual_a_salida':(ROOT/source).read_bytes()==p.read_bytes(),'traduccion':'RVR60' if n<=15 else 'BES 2026','estado':'publicado_verificado' if publication_verified() else 'implementado_candidato_no_publicado'})
    assert [r['numero'] for r in rows]==list(range(1,35))
    assert sum(r['versiculos'] for r in rows)==1533 and sum(r['notas'] for r in rows)==264
    for new,old in zip(rows[:15],historical['escenas']):
        for key in ('numero','escena','ruta','inicio','final','versiculos','notas','primera_nota','ultima_nota'):assert new[key]==old[key],(new['numero'],key)
    totals=registry['totales']
    result={'version_esquema':2,'libro':'Génesis','estado':'publicado_verificado' if publication_verified() else 'candidato_no_publicado','texto':{'capitulos':list(range(1,51)),'versiculos':1533,'capitulos_pendientes':[],'traducciones':{'1–24':'RVR60','25–50':'BES 2026'}},'resumen':{'escenas':34,'notas':264,'mapas_catalogados':25,'arboles_svg':totals['arboles_svg'],'registros_maestros':totals['rutas_registradas'],'fichas_principales':totals['fichas_principales'],'remisiones':totals['remisiones'],'entidades_con_menciones':totals['entradas_con_menciones'],'entidades_en_genealogias':sum(bool(e.get('genealogias',{})) for e in registry['entidades']),'entidades_con_mapas':sum(bool(e['mapas']) for e in registry['entidades']),'referencias_bibliograficas':len(bib),'articulos_proximamente':13,'archivos_web':sum(p.is_file() for p in site.rglob('*'))},'escenas':rows,'incidencias':[]}
    write(out/'inventario-genesis.json',result)
    print('P9 inventario',json.dumps(result['resumen'],ensure_ascii=False))

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('site',type=Path);a.add_argument('output',type=Path);args=a.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    subprocess.run([sys.executable,str(ROOT/'scripts/build_registry_p9.py'),str(args.site),str(args.output)],check=True)
    bib=bibliography(args.site,args.output)
    inventory(args.site,args.output,bib)
if __name__=='__main__':main()
