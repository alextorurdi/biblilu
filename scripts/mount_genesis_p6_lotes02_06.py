"""Montaje aislado de los lotes 02–06, a partir de decisiones registradas.
No selecciona arte nuevo ni reconstruye rutas históricas sin aprobación.
"""
import argparse, collections, html, json, re
from pathlib import Path
import prepare_genesis_p2 as p2

ROOT=Path(__file__).resolve().parents[1]
P6=ROOT/'editorial/p6-genesis-25-50'
def esc(v): return html.escape(str(v),quote=True)
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def ref(s):
    m=re.search(r'\d+:\d+',s or '')
    return m[0] if m else None
def anchor(r): return 'gn-'+r.replace(':','-')
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--review',type=Path,required=True)
    a=ap.parse_args()
    out=a.review/'biblilu-p5-review'
    assets=out/'assets/p6-montaje'
    assets.mkdir()
    viewer=(out/'assets/genealogias/visor.html').read_text(encoding='utf-8')
    _,scenes,_,_=p2.structure()
    routes={s['numero']:s['ruta_p2'] for s in scenes}
    reviews=[s for i in range(2,7) for s in read(P6/f'lote-{i:02}.json')['escenas']]
    assert [s['numero'] for s in reviews]==list(range(19,35))
    stats={'escenas':[],'pendientes':[],'recursos_montados':[]}
    def tree(sheet):
        target=assets/('arbol-'+sheet+'.svg')
        if not target.exists():
            m=re.search(r'<template id="t-'+re.escape(sheet)+r'">([\s\S]*?)</template>',viewer)
            assert m,sheet
            target.write_text(m[1].strip(),encoding='utf-8')
        return target.name
    def content(r,n):
        typ=r['tipo'];title=r.get('tema','Árbol '+r.get('lamina',''))
        sheet=r.get('lamina') or ('horeos' if n==26 and typ=='genealogia_nueva' else None)
        if sheet:
            img=tree(sheet)
            label='Seir y los horeos' if sheet=='horeos' else 'Árbol '+sheet
            return ('<a href="../../assets/genealogias/visor.html#lamina='+esc(sheet)+'"><img loading="lazy" src="../../assets/p6-montaje/'+esc(img)+'" alt="'+esc(label)+'"></a><figcaption>'+esc(label)+' · <a href="../../assets/genealogias/visor.html#lamina='+esc(sheet)+'">Visor genealógico</a></figcaption>','reutilizado')
        if n==19 and typ=='genealogia_nueva':
            # Esquema compacto de ascendencia común; no confundir a Mahalat con
            # Basemat, cuya identificación se comenta en Gn 36:3.
            relations=r['relaciones'];assert len(relations)==4
            nodes={'onomastico/abraham':(330,45,'Abraham'),'onomastico/isaac':(160,145,'Isaac'),'onomastico/ismael':(500,145,'Ismael'),'onomastico/esau':(160,250,'Esaú'),'onomastico/mahalat-hija-de-ismael':(500,250,'Mahalat')}
            svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 660 330" role="img" aria-labelledby="p6-tree-title p6-tree-desc"><title id="p6-tree-title">Esaú y Mahalat</title><desc id="p6-tree-desc">Abraham es padre de Isaac e Ismael; Isaac es padre de Esaú, e Ismael de Mahalat. Esaú y Mahalat se casan.</desc>']
            for parent,child,reftext in relations:
                x,y,_=nodes[parent];u,v,_=nodes[child]
                svg.append(f'<path d="M{x},{y+24} V{(y+v)/2} H{u} V{v-24}" fill="none" stroke="#66766d" stroke-width="2"><title>{esc(reftext)}</title></path>')
            svg.append('<path d="M245 250 H415" stroke="#95704e" stroke-width="2" stroke-dasharray="6 4"/><text x="330" y="239" font-size="16" text-anchor="middle" fill="#624b36">Matrimonio</text>')
            for eid,(x,y,label) in nodes.items():
                assert (out/'apendices'/eid/'index.html').is_file(),eid
                svg.append(f'<a href="../../apendices/{esc(eid)}/index.html" data-entry="{esc(eid)}"><rect x="{x-85}" y="{y-24}" width="170" height="48" rx="8" fill="#f3efe6" stroke="#66766d"/><text x="{x}" y="{y+7}" font-size="22" text-anchor="middle" fill="#27392e">{esc(label)}</text></a>')
            svg.append('</svg>')
            # SVG inline: conserva enlaces a fichas, sin inventar una lámina del visor.
            return (''.join(svg)+'<figcaption>Esaú y Mahalat: ascendencia común desde Abraham (Gn 25:12,19,25; 28:9). Línea discontinua: matrimonio. <a href="../../assets/genealogias/visor.html">Visor genealógico general</a></figcaption>','arbol_complementario_montado')
        if typ=='cronologia':
            assert len(r['pasos'])==6
            body='<figcaption><strong>'+esc(title)+'</strong></figcaption><ol class="p6-chronology">'
            for label,desc in r['pasos']:body+='<li><strong>'+esc(label)+'</strong><p>'+esc(desc)+'</p></li>'
            return body+'</ol>','montado'
        if typ=='grafico' and n==32:
            return ('<figcaption><strong>El quinto · Gn 47:24,26</strong></figcaption><div class="p6-fifths" role="img" aria-label="Una quinta parte para el faraón; cuatro quintas partes para los agricultores">'+ '<span class="p6-fifth-pharaoh"></span>'+'<span></span>'*4+'</div><p><strong>20 %</strong> para el faraón · <strong>80 %</strong> para semilla y sustento de los agricultores.</p>','propuesta_grafica_montada')
        if typ=='ilustracion_objeto' and n==22:
            img=out/'assets/p5-aprobadas/objetos/majano/53.png'
            assert img.is_file(),img
            return ('<a href="../../apendices/objetos/majano/index.html"><img loading="lazy" src="../../assets/p5-aprobadas/objetos/majano/53.png" alt="Dos tipos de majanos del Néguev"></a><figcaption>Dos tipos de majanos del Néguev, figura 39 de Avner (2023). Referencia comparativa, no identificación del majano de Galaad. <a href="https://doi.org/10.3390/rel14121472">Fuente</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></figcaption>','reutilizado_referencia')
        if typ=='mapa':
            link='../../../p5-cartografia/index.html'
            # La cartografía de Viaje ya contiene Siquem; no atribuir a Jacob el itinerario de Abram.
            extra='<p><a href="../../assets/mapa-viaje-1.svg">Mapa de referencia de Viaje: situación de Siquem (itinerario de Abram)</a></p>' if n==24 else ''
            return ('<div class="p6-art-pending">Mapa de detalle pendiente: '+esc(title)+'</div><figcaption><a href="'+link+'">Consultar cartografía común P5</a>'+extra+'</figcaption>','pendiente_mapa_detalle')
        label={'ilustracion_narrativa':'Ilustración','genealogia_nueva':'Árbol','lista_politica':'Lista política','lista_computos':'Lista de cómputos'}.get(typ,'Recurso')
        return '<div class="p6-art-pending">'+esc(label+' pendiente: '+title)+'</div>','pendiente_elaboracion'
    for scene in reviews:
        n=scene['numero'];route=routes[n]
        page=out/'genesis'/route/'index.html';s=page.read_text(encoding='utf-8')
        cuts=collections.defaultdict(list); panels=[]; planned=[]
        for i,r in enumerate(scene['recursos'],1):
            key=f'{n}-{i}'
            body,status=content(r,n)
            entry={'escena':n,'id':key,'tipo':r['tipo'],'tema':r.get('tema',r.get('lamina')),'estado':status}
            if status.startswith('pendiente'):stats['pendientes'].append(entry)
            else:stats['recursos_montados'].append(entry)
            def fig(cls,attr):
                return '<figure class="'+cls+'" data-resource="'+key+'" data-resource-status="'+status+'" '+attr+'>'+body+'</figure>'
            lateral=ref(r.get('escritorio'));mobile=ref(r.get('movil'));both=ref(r.get('ambos'))
            # No inventar el corte del árbol Esaú–Mahalat.
            if r.get('ambos') and not both:
                stats['pendientes'].append({**entry,'estado':'corte_sin_fijar'})
            if lateral:
                panels.append(fig('p6-side-panel','data-start="'+anchor(lateral)+'"'+(' hidden' if panels else '')))
            if mobile and not both:
                cuts[anchor(mobile)].append(fig('p6-mobile','data-cut="'+mobile+'"'))
            if both:
                cuts[anchor(both)].append(fig('p6-common','data-cut="'+both+'"'))
            planned.append({**entry,'lateral':lateral,'movil':mobile if not both else None,'ambos':both})
        # Cortes después del versículo, incluso cuando se sitúan en medio de un párrafo.
        # Mantener cada span de versículo intacto; separar solo envoltorios de párrafo.
        s=s.replace('class="reading-layout"','class="reading-layout p6-layout"',1)
        s=s.replace('</head>','<link rel="stylesheet" href="../../assets/p6-lote01/review.css"><link rel="stylesheet" href="../../assets/p6-montaje/montaje.css"><script src="../../assets/p6-lote01/review.js" defer></script><script src="../../assets/p6-montaje/montaje.js" defer></script></head>',1)
        original_refs=re.findall(r'<span class="verse-inline" id="([^"]+)"',s)
        def paragraph(m):
            opening,body=m.group(1),m.group(2)
            matches=list(re.finditer(r'<span class="verse-inline" id="([^"]+)"',body))
            if not matches:return m[0]
            result=[];start=0;head=opening
            for j,match in enumerate(matches):
                key=match[1]
                if key not in cuts:continue
                end=matches[j+1].start() if j+1<len(matches) else len(body)
                if j+1<len(matches) and body[:end].endswith(p2.DIALOGUE_BREAK):
                    end-=len(p2.DIALOGUE_BREAK)
                result.append(head+body[start:end]+'</p>'+''.join(cuts.pop(key)))
                start=end
                if j+1<len(matches):
                    nxt=matches[j+1][1].removeprefix('gn-').replace('-',':')
                    head=re.sub(r'data-start="[^"]+"','data-start="'+nxt+'"',opening)
            if start<len(body):result.append(head+body[start:]+'</p>')
            return ''.join(result) if result else m[0]
        s=re.sub(r'(<p class="prose-paragraph[^"]*"[^>]*>)([\s\S]*?)</p>',paragraph,s)
        assert not cuts,(n,cuts)
        assert original_refs==re.findall(r'<span class="verse-inline" id="([^"]+)"',s),n
        assert panels,n
        s=re.sub(r'<aside class="reading-art">[\s\S]*?</aside>','<aside class="reading-art p6-side">'+''.join(panels)+'</aside>',s,count=1)
        # No mostrar el mismo recurso final simultáneamente en panel y corte común.
        if n==34:s=s.replace('class="reading-layout p6-layout"','class="reading-layout p6-layout p6-coda"',1)
        page.write_text(s,encoding='utf-8')
        stats['escenas'].append({'numero':n,'ruta':route,'recursos':planned})
    (assets/'montaje.css').write_text('''.p6-layout .p6-chronology{list-style:decimal;margin:1rem 0 1rem 1.5rem;padding-left:1rem}.p6-chronology li{border-left:1px solid #b6b4a8;padding:0 0 .8rem 1rem}.p6-chronology li p{margin:.25rem 0}.p6-fifths{display:grid;grid-template-columns:repeat(5,1fr);gap:4px;min-height:42px}.p6-fifths span{background:#9cae8c;border:1px solid #526b4b}.p6-fifths .p6-fifth-pharaoh{background:#ad7040;border-color:#774d2c}.p6-coda.p6-final-visible .p6-side{visibility:hidden}.p6-layout figure figcaption p{margin:.3rem 0}.p6-layout .p6-side-panel{max-height:calc(100vh - 110px);overflow:auto}''',encoding='utf-8')
    (assets/'montaje.js').write_text('''(()=>{const l=document.querySelector(".p6-coda");if(!l)return;const f=l.querySelector(".p6-common[data-cut='50:26']");if(!f)return;function sync(){l.classList.toggle("p6-final-visible",f.getBoundingClientRect().top<=innerHeight*.8)}addEventListener("scroll",sync,{passive:true});addEventListener("resize",sync);sync()})();''',encoding='utf-8')
    (a.review/'control-p6-montaje-02-06.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
    print('MONTAJE P6',len(stats['escenas']),'escenas;',len(stats['recursos_montados']),'recursos reutilizados/elaborados;',len(stats['pendientes']),'registros pendientes')
if __name__=='__main__':main()
