#!/usr/bin/env python3
"""Integración cartográfica P8: catálogo común, sin modificar imágenes aprobadas."""
import argparse, html, json, re
from pathlib import Path
from urllib.parse import quote

def require_replace(s, old, new):
    if s.count(old)!=1: raise ValueError(f'Preimagen no única: {old[:100]}')
    return s.replace(old,new,1)

def apply(root):
    root=Path(root)
    assets=root/'assets'
    catalog=assets/'mapas/catalogo.json'
    maps=json.loads(catalog.read_text(encoding='utf-8'))
    manifest=json.loads((assets/'p6-final/manifest.json').read_text(encoding='utf-8'))
    assert len(maps)==15
    mapping={
      '17-3':('Isaac','25-19',[('Gerar','gerar'),('Rehobot (pozo)','rehobot-pozo'),('Beerseba','beerseba'),('Seba (pozo)','seba-pozo')]),
      '19-1':('Piedra','27-41',[('Beerseba','beerseba'),('Betel','bet-el'),('Harán','haran')]),
      '22-1':('Salario','30-25',[('Harán','haran'),('Galaad','galaad')]),
      '23-1':('Luchas','32',[('Mahanaim','mahanaim'),('Jaboc','jaboc'),('Peniel','peniel'),('Sucot de Jacob','sucot-jacob'),('Seir','seir')]),
      '24-2':('Horror','33-18',[('Siquem','siquem')]),
      '25-1':('Despedidas','35',[('Siquem','siquem'),('Betel','bet-el'),('Efrata / Belén','belen'),('Hebrón','hebron')]),
      '26-1':('Edom','36',[('Edom','edom'),('Seir','seir')]),
      '27-2':('Venta','37',[('Hebrón','hebron'),('Siquem','siquem'),('Dotán','dotan'),('Egipto','egipto')]),
      '30-7':('Hambre','41-46',[('Canaán','canaan'),('Egipto','egipto')]),
      '31-10':('Reencuentro','45-4',[('Canaán','canaan'),('Gosén','gosen')]),
    }
    assert set(mapping)=={k for k,v in manifest.items() if v['tipo']=='mapa'}
    # Resolver la escena desde el HTML real por el recurso, sin depender de slugs supuestos.
    scenes=list((root/'genesis').glob('*/index.html'))
    scene_text={p:p.read_text(encoding='utf-8') for p in scenes}
    new=[]
    for key,(title,_,places) in mapping.items():
        meta=manifest[key]
        asset=f'p6-final/{key}.webp'
        assert (assets/asset).is_file()
        matches=[p for p,s in scene_text.items() if f'data-resource="{key}"' in s and f'{key}.webp' in s]
        assert len(matches)==1,(key,matches)
        page=matches[0]
        labels=[]
        for i,(label,slug) in enumerate(places):
            entry='lugares/'+slug
            assert (root/'apendices'/entry/'index.html').is_file(),entry
            labels.append({'index':i,'label':label,'entries':[entry]})
        record={'id':'p6-'+key,'kind':'raster','asset':asset,'title':title+' · '+meta['tema'],'scene':page.parent.name,'width':meta['ancho'],'height':meta['alto'],'labels':labels}
        new.append(record)
        # Preservar el acceso al PNG original y añadir un acceso al visor desde el pie de figura.
        s=scene_text[page]
        pat=r'(<figure\b[^>]*\bdata-resource="'+re.escape(key)+r'"[^>]*>[\s\S]*?<figcaption>)([\s\S]*?)(</figcaption>)'
        target='../../apendices/mapas/index.html#mapa='+record['id']
        s,n=re.subn(pat,lambda m:m[1]+m[2]+' · <a href="'+target+'">Abrir en Mapas ↗</a>'+m[3],s)
        assert n>=1,key
        scene_text[page]=s
    maps.extend(new)
    catalog.write_text(json.dumps(maps,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for p,s in scene_text.items():
        if s!=p.read_text(encoding='utf-8'): p.write_text(s,encoding='utf-8')
    page=root/'apendices/mapas/index.html'
    s=page.read_text(encoding='utf-8')
    s=require_replace(s,'Explora los 15 mapas de las escenas.','Explora los 25 mapas de las escenas.')
    extra=''.join('<li><a href="#mapa='+m['id']+'">'+html.escape(m['title'])+'</a> · <a href="../../assets/'+m['asset']+'">Imagen</a></li>' for m in new)
    s=require_replace(s,'</ul></details><p><a href="../lugares/index.html">',extra+'</ul></details><p><a href="../cartografia-detalle/index.html">Consultar cartografía de lugares y pueblos →</a></p><p><a href="../lugares/index.html">')
    s=require_replace(s,'Los resaltados señalan los rótulos del mapa.','Los resaltados señalan los rótulos de los mapas vectoriales. Los mapas ilustrados de Génesis 25–50 ofrecen ampliación y enlaces a lugares relacionados, sin señalar puntos no georreferenciados.')
    page.write_text(s,encoding='utf-8')
    detail=root/'apendices/cartografia-detalle/index.html'
    s=detail.read_text(encoding='utf-8')
    s=require_replace(s,'<h1>Cartografía P5 · propuesta de revisión</h1>','<p><a href="../mapas/index.html">← Mapas de las escenas</a> · <a href="../atlas-pueblos/index.html">Atlas de Pueblos</a> · <a href="../lugares/index.html">Lugares</a></p><h1>Cartografía de lugares y pueblos</h1>')
    s=require_replace(s,'<title>BIBLILU · Propuesta cartográfica P5</title>','<title>Cartografía de lugares y pueblos · BIBLILU</title>')
    # Los levitas tienen ficha aunque no tengan territorio propio.
    s=require_replace(s,'<td>Levitas</td>','<td><a href="../../apendices/tribus/levitas/index.html">Levitas</a></td>')
    detail.write_text(s,encoding='utf-8')
    js=assets/'mapas/visor.js'
    s=js.read_text(encoding='utf-8')
    old="""   const response=await fetch(base+'assets/'+m.asset);if(!response.ok)throw Error();const xml=await response.text();if(token!==request)return;
   const parsed=new DOMParser().parseFromString(xml,'image/svg+xml');if(parsed.querySelector('parsererror'))throw Error();
   const shadow=canvas.shadowRoot||canvas.attachShadow({mode:'open'});shadow.replaceChildren();svg=document.importNode(parsed.documentElement,true);"""
    newjs="""   let element;
   if(m.kind==='raster'){
    const url=new URL(base+'assets/'+m.asset,document.baseURI).href;
    const probe=new Image();probe.src=url;await probe.decode();
    const ns='http://www.w3.org/2000/svg';
    element=document.createElementNS(ns,'svg');
    element.setAttribute('viewBox','0 0 '+probe.naturalWidth+' '+probe.naturalHeight);
    const im=document.createElementNS(ns,'image');
    im.setAttribute('href',url);im.setAttribute('width',probe.naturalWidth);im.setAttribute('height',probe.naturalHeight);element.append(im);
   }else{
    const response=await fetch(base+'assets/'+m.asset);if(!response.ok)throw Error();const xml=await response.text();
    const parsed=new DOMParser().parseFromString(xml,'image/svg+xml');if(parsed.querySelector('parsererror'))throw Error();element=document.importNode(parsed.documentElement,true);
   }
   if(token!==request)return;
   const shadow=canvas.shadowRoot||canvas.attachShadow({mode:'open'});shadow.replaceChildren();svg=element;"""
    s=require_replace(s,old,newjs)
    s=require_replace(s,"   if(label){\n    const t=", "   if(label&&m.kind!=='raster'){\n    const t=")
    s=require_replace(s,"   }else status.textContent=m.title+'. Arrastra para desplazar el mapa y utiliza los controles para ampliar.';", """   }else if(m.kind==='raster'){
    status.textContent=m.title+'. Mapa ilustrado: usa los controles para ampliar. No se asignan resaltados georreferenciados.';
    for(const l of (label?[label]:m.labels))for(const eid of l.entries){
     const a=document.createElement('a');a.href=base+'apendices/'+eid+'/index.html';a.textContent='Ficha: '+l.label+' ↗';caption.append(a);
    }
    const a=document.createElement('a');a.href=base+'assets/'+m.asset.replace(/\\.webp$/,'.png');a.textContent='Abrir imagen original ↗';caption.append(a);
   }else status.textContent=m.title+'. Arrastra para desplazar el mapa y utiliza los controles para ampliar.';""")
    js.write_text(s,encoding='utf-8')
    print('Cartografía: 15 mapas vectoriales + 10 ilustrados; fichas y escenas enlazadas; sin cambio de imágenes.')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('site');apply(ap.parse_args().site)
