"""Montaje de revisión P6 lote 01, sobre salida aislada del constructor."""
import argparse,html,json,re,sys
from pathlib import Path
from io import BytesIO
from PIL import Image,ImageOps
import build_genesis_p5_galeria as gallery
ROOT=Path(__file__).resolve().parents[1]
def esc(x):return html.escape(str(x),quote=True)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--review',type=Path,required=True);a=ap.parse_args()
    out=a.review/'biblilu-p5-review';assets=out/'assets/p6-lote01';assets.mkdir()
    files=[('funeral','Figures Isaac and Ishmael Bury Abraham.jpg','Isaac e Ismael sepultan a Abraham'),('guiso','Figures Esau Sells His Birthright for Pottage of Lentils.jpg','Esaú vende su derecho de hijo mayor'),('bendicion','Figures Isaac Blesses Jacob.jpg','Isaac bendice a Jacob')]
    meta={}
    for key,name,title in files:
        r=gallery.verify({'id':key,'proveedor':'commons','archivo':'File:'+name})
        img=ImageOps.exif_transpose(Image.open(BytesIO(gallery.fetch(r['url_revision'])))).convert('RGB')
        img.thumbnail((1000,1200));img.save(assets/(key+'.webp'),quality=92)
        meta[key]={**r,'tema':title,'archivo':key+'.webp','estado':'candidato_artistico_no_aprobado'}
    (assets/'atribuciones.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
    # Reutilizar las láminas exactas del visor aprobado sin reescribir filiaciones.
    viewer=(out/'assets/genealogias/visor.html').read_text()
    for n in ('09','10'):
        svg=re.search(r'<template id="t-'+n+r'">([\s\S]*?)</template>',viewer)[1]
        (assets/('arbol-'+n+'.svg')).write_text(svg)
    # Mapas esquemáticos: puntos y rótulos de referencia, no rutas reconstruidas.
    places={r['id']:r for r in json.loads((ROOT/'editorial/p5-genesis-25-50/lugares.json').read_text())['registros']}
    def svgmap(key,title,bounds,labels,foot):
        w,h=720,820; x0,y0,x1,y1=bounds
        def xy(lon,lat):return (40+(lon-x0)/(x1-x0)*640,100+(y1-lat)/(y1-y0)*600)
        # Usar relieve histórico georreferenciado, recortado a coordenadas del atlas.
        img=Image.open(out/'assets/atlas/relieve.webp').convert('RGB')
        W,H=img.size
        crop=img.crop(((x0-24)/32*W,(44-y1)/23*H,(x1-24)/32*W,(44-y0)/23*H))
        crop.resize((640,600)).save(assets/(key+'-base.webp'),quality=90)
        p=['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="820" viewBox="0 0 720 820"><rect width="720" height="820" rx="12" fill="#f7f5ef"/><text x="32" y="48" font-family="Georgia" font-size="29" font-weight="bold" fill="#293d32">'+esc(title)+'</text><image href="'+key+'-base.webp" x="40" y="100" width="640" height="600" preserveAspectRatio="none"/>']
        for lon,lat,name,kind,dx,dy in labels:
            x,y=xy(lon,lat);color='#9b511b' if kind=='point' else '#285d4a'
            if kind=='point':p.append(f'<circle cx="{x}" cy="{y}" r="6" stroke="white" stroke-width="2" fill="{color}"/>')
            elif kind=='hyp':p.append(f'<circle cx="{x}" cy="{y}" r="7" stroke="{color}" stroke-width="2" stroke-dasharray="3 2" fill="white"/>')
            p.append(f'<text x="{x+dx}" y="{y+dy}" fill="{color}" font-size="17" font-family="Arial" font-weight="bold" paint-order="stroke" stroke="white" stroke-width="3">{esc(name)}</text>')
        for i,line in enumerate(foot):p.append(f'<text x="32" y="{735+i*22}" font-family="Arial" font-size="15" fill="#41524a">{esc(line)}</text>')
        p.append('</svg>');(assets/(key+'.svg')).write_text(''.join(p))
    svgmap('descendencias','Descendencias de Abraham',(27,24,43,36),[(35.1,31.53,'Canaán', 'region',-65,-15),(38.2,30,'Ismaelitas','region',0,-10),(35.5,28.75,'Madianitas','region',-10,20),(31.3,30.1,'Egipto','region',-20,0),(39,33,'Región oriental','region',-30,0)],['Rótulos regionales, no fronteras ni rutas precisas.','Havila y Sur: límites textuales de identificación discutida.','Base: relieve histórico del Atlas BIBLILU.'])
    p=places['lugares/rehobot-pozo']['coordenadas'];q=places['lugares/seba-pozo']['coordenadas']
    svgmap('isaac-mapa','Isaac · Gerar y Beerseba',(34.2,30.8,35.3,31.8),[(34.61,31.38,'Gerar (región)','region',-125,-20),(*p,'Rehobot (?)','hyp',-125,24),(*q,'Beerseba / Seba','point',15,-8)],['Gerar: rótulo regional, no coordenada arqueológica exacta.','Rehobot: hipótesis; Seba comparte referencia con Beerseba.','Esec y Sitna no se ubican. No se traza un itinerario seguro.'])
    # Incorporar el fondo en el SVG para que se muestre también vía img.
    import base64
    for key in ('descendencias','isaac-mapa'):
        p=assets/(key+'.svg');s=p.read_text();s=s.replace('href="'+key+'-base.webp"','href="data:image/webp;base64,'+base64.b64encode((assets/(key+'-base.webp')).read_bytes()).decode()+'"');p.write_text(s)
    plans={
      '25':{'lateral':[('25:1','funeral'),('25:11','descendencias')],'mobile':[('25:10','funeral'),('25:18','descendencias')],'both':[('25:4','arbol-09'),('25:17','arbol-10')]},
      '25-19':{'lateral':[('25:19','guiso'),('26:17','isaac-mapa')],'mobile':[('25:34','guiso'),('26:17','isaac-mapa')],'both':[]},
      '27':{'lateral':[('27:1','bendicion')],'mobile':[('27:29','bendicion')],'both':[]}}
    titles={'descendencias':'Descendencias de Abraham · referencias regionales','isaac-mapa':'Gerar y Beerseba · orientación geográfica','arbol-09':'Árbol 09 · Abraham, Sara, Agar y Cetura','arbol-10':'Árbol 10 · Ismael, hijos e hijas mencionados'}
    def figure(k,cls,extra=''):
        isart=k in meta
        title=meta[k]['tema'] if isart else titles[k]
        src='../../assets/p6-lote01/'+k+('.webp' if isart else '.svg')
        link='../../assets/genealogias/visor.html#lamina='+k[-2:] if k.startswith('arbol-') else '../../../p5-cartografia/index.html' if not isart else src
        credit=(' · '+esc(meta[k]['autor'])+' · <a href="'+esc(meta[k]['fuente'])+'">'+esc(meta[k]['licencia'])+'</a> · propuesta artística' if isart else '')
        return '<figure class="'+cls+'" '+extra+'><a href="'+link+'"><img src="'+src+'" alt="'+esc(title)+'"></a><figcaption>'+esc(title)+credit+'</figcaption></figure>'
    for route,p in plans.items():
        page=out/'genesis'/route/'index.html';s=page.read_text()
        # Notas vinculadas sin renumerar la serie histórica todavía.
        s=s.replace('class="reading-layout"','class="reading-layout p6-layout"')
        s=s.replace('</head>','<link rel="stylesheet" href="../../assets/p6-lote01/review.css"><script src="../../assets/p6-lote01/review.js" defer></script></head>',1)
        cuts={}
        for cls,key in [('p6-mobile','mobile'),('p6-common','both')]:
            for ref,k in p[key]:cuts.setdefault('gn-'+ref.replace(':','-'),[]).append(figure(k,cls,'data-cut="'+ref+'"'))
        # Insertar después del párrafo que termina en el ancla acordada.
        def paragraph(m):
            text=m[0];refs=re.findall(r'class="verse-inline" id="([^"]+)"',text)
            for anchor in refs[:-1]:
                assert anchor not in cuts,'Corte no al final del párrafo: '+anchor
            return text+''.join(cuts.pop(refs[-1],[])) if refs else text
        s=re.sub(r'<p class="prose-paragraph[^"]*"[^>]*>[\s\S]*?</p>',paragraph,s)
        assert not cuts,cuts
        panels=''.join(figure(k,'p6-side-panel','data-start="gn-'+ref.replace(':','-')+'"'+(' hidden' if i else '')) for i,(ref,k) in enumerate(p['lateral']))
        s=re.sub(r'<aside class="reading-art">[\s\S]*?</aside>','<aside class="reading-art p6-side">'+panels+'</aside>',s,count=1)
        page.write_text(s)
    (assets/'review.css').write_text(''' .p6-layout{align-items:start}.p6-layout .p6-side{position:sticky;top:90px;align-self:start;min-width:0;width:100%;max-height:calc(100vh - 110px)}.p6-layout figure{margin:1.4rem 0}.p6-layout figure img{display:block;width:100%;height:auto;object-fit:contain}.p6-layout .p6-side-panel img{max-height:calc(100vh - 210px);object-fit:contain;width:100%;height:auto}.p6-layout .p6-side-panel{margin:0;width:100%}.p6-layout figcaption{font-size:.8rem;line-height:1.5;color:#54645a}.p6-layout .p6-mobile{display:none}.p6-layout .p6-common{display:block}.p6-side-panel[hidden]{display:none!important}@media(max-width:900px){.p6-layout .p6-side{display:none!important}.p6-layout .p6-mobile{display:block}.p6-layout{display:block}}''')
    (assets/'review.js').write_text('''(()=>{const p=[...document.querySelectorAll(".p6-side-panel")];if(!p.length)return;function sync(){let i=0;for(let j=0;j<p.length;j++){const t=document.getElementById(p[j].dataset.start);if(t&&t.getBoundingClientRect().top<=innerHeight*.35)i=j;}p.forEach((x,j)=>x.hidden=i!==j)}addEventListener("scroll",sync,{passive:true});addEventListener("resize",sync);sync()})();''')
    print('MONTAJE OK: 3 propuestas de arte, 2 mapas, 2 árboles, 5 cortes móviles, 2 comunes, 5 paneles laterales')
    print('ATRIBUCIONES',json.dumps({k:{x:r.get(x) for x in ('titulo','autor','licencia','fuente')} for k,r in meta.items()},ensure_ascii=False))
if __name__=='__main__':main()
