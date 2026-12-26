import { parentescos } from './parentescos.mjs'
import { sincronizarNotas } from './notas.mjs'
import { integrar } from '../ron05/ron05e.mjs'

export function construir(leer){
 const c=integrar(leer),out={}, json=p=>JSON.parse(leer(p))
 const master=json('data/registro_maestro.json'), entries=json('data/entries.json'), mod=json('docs/assets/entries.json')
 const registros=new Map(master.entidades.map(r=>[r.id,r])), datos=new Map(entries.map(r=>[r.id,r]))
 const origen=new Map(c.catalogo.map(x=>[x.id,x])), porId=new Map(c.fichas.map(f=>[f.id,f]))
 const dir='docs/apendices/onomastico/',idx=dir+'index.html',indice=leer(idx),plantilla=leer(dir+'adan/index.html')
 const marca=indice.match(/<span class="entry-row-tail">.*?<\/svg><\/span><span>↗<\/span><\/span>/s)[0]
 const esc=s=>s.replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;').replaceAll('>','&gt;')
 const plano=s=>s.replace(/\[([^\]]+)\]\([^)]+\)/g,'$1').replaceAll('*','')
 const formato=s=>esc(s).replace(/\[([^\]]+)\]\((https?:\/\/[^)]+|\.\.\/\.\.\/\.\.\/docs\/[^)]+)\)/g,(_,n,r)=>'<a href="'+r.replace('../../../docs/','../../../')+'">'+n+'</a>').replace(/\*([^*]+)\*/g,'<em>$1</em>')
 const sub=f=>'<span class="place-secondary" lang="he-Latn"><em>'+esc(f.subtitulo)+'</em></span>'
 const h2=s=>'<h2>'+s+'</h2>'
 const bloque=(titulo,s)=>s?(titulo?h2(titulo):'')+s.split(/\n\s*\n/).map(x=>'<p>'+formato(x)+'</p>').join(''):''
 const orden=e=>{const [ch,v]=e.split('#gn-')[1].split('-');return 1000*Number(ch)+Number(v)}
 const filas=[]
 for(const f of c.fichas){
   const id=f.id,k=id.split('/')[1],r=registros.get(id),d=datos.get(id),x=origen.get(id)
   if(!r||!d||!mod[id]||!x||!f.inicio||!f.subtitulo)throw Error(id)
   const intro=plano(f.inicio),ident=f.identificacionPueblo||f.identificacionPersonal
   const arbol=f.arbol.length?'<div class="genealogy-person-links"><strong>Árboles genealógicos</strong>'+f.arbol.map(t=>{
     const l=t.split('lamina=')[1]
     return '<a class="genealogy-person-link" href="../../genealogias/index.html#'+esc(t)+'">'+(l==='general'?'Árbol general':l==='horeos'?'Horeos':'Lámina '+l)+' ↗</a>'
   }).join('')+'</div>':''
   let familia=bloque('Relaciones familiares',f.familia)
   familia=parentescos(k,familia,porId)
   let html=f.remision?'<p><a href="../../../apendices/'+f.remision+'/index.html">'+esc(intro)+'</a></p>'+arbol:
     bloque('',f.inicio)+familia+arbol+bloque('Hechos bíblicos',f.hechos)+bloque('Identificación',ident)+bloque('Etimología',f.etimologia)+bloque('Referencias',f.referencias)+h2('Bibliografía')+'<ul>'+f.fuentes.map(s=>'<li>'+formato(s)+'</li>').join('')+'</ul>'
   const relacionados=new Map()
   for(const rid of r.relaciones_fichas){
     const otro=porId.get(rid)||registros.get(rid)
     relacionados.set(rid,otro.titulo||otro.nombre)
   }
   for(const s of f.relacionadas||[]){
     const m=s.match(/^\[(.*?)\]\(\.\.\/\.\.\/\.\.\/docs\/apendices\/(.*?)\/index.html\)$/)
     if(!m)throw Error(s)
     relacionados.set(m[2],m[1])
   }
   if(relacionados.size)html+=h2('Fichas relacionadas')+'<p>'+[...relacionados].map(([rid,t])=>'<a href="../../../apendices/'+rid+'/index.html">'+esc(t)+'</a>').join(' · ')+'</p>'
   const destinos=new Map(f.enlaces.slice().sort((a,b)=>orden(a)-orden(b)).map(e=>[e,[]])),externas=[],rangos=[]
   for(const m of f.menciones){
     const z=m.match(/^G(?:n|énesis) (\d+):(\d+)/)
     if(!z){externas.push(esc(m));continue}
     const e=f.enlaces.find(e=>e.endsWith('#gn-'+z[1]+'-'+z[2]))
     if(e)destinos.get(e).push(m.replace(/^Génesis /,'Gn ').replaceAll('-','–'))
     else rangos.push(esc(m))
   }
   const links=[...destinos].map(([e,l])=>{
     const nombres=[...new Set(l)]
     return '<a href="../../../'+e+'">'+esc(nombres.shift()||'Gn '+e.split('#gn-')[1].replace('-',':'))+'</a>'+(nombres.length?' ('+esc(nombres.join(', '))+')':'')
   })
   const fin='<div class="backlinks">'+h2(f.remision?'Lecturas':'Menciones bíblicas')+'<p>'+links.join(' · ')+'</p>'+(rangos.length?'<p>Pasajes de contexto · '+rangos.join(' · ')+'</p>':'')+(externas.length?'<p>'+externas.join(' · ')+'</p>':'')+'</div>'
   const pagina=plantilla.replace(/<title>.*?<\/title>/,()=>'<title>'+esc(f.titulo)+' · BIBLILU</title>').replace(/<h1>.*?<\/article>/s,()=>'<h1>'+esc(f.titulo)+sub(f)+'</h1><div class="entry-body onomastico" data-ron="1">'+html+'</div>'+fin+'</article>')
   out[dir+k+'/index.html']=pagina
   const buscar=[x.nombre,f.titulo,f.subtitulo,x.hebreo,...x.variantes,...x.claves,intro].join(' ')
   filas.push({titulo:f.titulo,html:'<a class="entry-row onomastico" data-search="'+esc(buscar)+'" href="'+k+'/index.html"><strong>'+esc(f.titulo)+sub(f)+'</strong>'+(arbol?marca:'<span>↗</span>')+'</a>'})
   const cuerpo=[f.inicio,f.familia,f.hechos,ident,f.etimologia,f.referencias].filter(Boolean).map(plano).join('\n\n')
   Object.assign(d,{name:x.nombre,title:f.titulo,text:x.nombre+'. '+cuerpo,body:cuerpo,mentions:f.menciones,ron:f})
   Object.assign(r,{titulo:f.titulo,nombre:x.nombre,variantes_aprobadas:x.variantes,menciones_registradas:f.menciones,relaciones_fichas:[...relacionados.keys()],genealogias:f.arbol.length?{persona_visor:f.arbol[0].split('&')[0].slice(8),laminas:f.arbol.map(t=>t.split('lamina=')[1])}:null})
   Object.assign(mod[id],{title:f.titulo,body:intro,mentions:f.menciones,onomastico_modal:{subtitulo:f.subtitulo,inicio:intro,arbol:f.arbol}})
 }
 out[idx]=indice.replace(/<div class="entry-list">.*?<\/div><\/section>/s,()=>'<div class="entry-list">'+filas.sort((a,b)=>a.titulo.localeCompare(b.titulo,'es')).map(x=>x.html).join('')+'</div></section>').replace('<label class="search-label"',()=>'<p class="source-note">'+esc(c.notaIndice)+'</p><label class="search-label"')
 const app=leer('docs/assets/app.js')
 .replace("filter(([name])=>name!=='Varona')","filter(([name])=>!['Varona','Zera','Zohar','Hadar'].includes(name))")
 .replace("if(link.dataset.entry.startsWith('onomastico/')){",`if(entry.onomastico_modal){
        const rutas=entry.onomastico_modal.arbol;
        if(rutas.length){
          const group=document.createElement('div');group.className='genealogy-person-links';
          const heading=document.createElement('strong');heading.textContent='Árboles genealógicos';group.append(heading);
          for(const ruta of rutas){
            const section=ruta.split('lamina=')[1],a=document.createElement('a');
            a.className='genealogy-person-link';a.href=base+'apendices/genealogias/index.html#'+ruta;
            a.textContent=(section==='general'?'Árbol general':section==='horeos'?'Horeos':'Lámina '+section)+' ↗';group.append(a)
          }
          content.append(group)
        }
      }else if(link.dataset.entry.startsWith('onomastico/')){`).replace('if(entry&&id){','if(entry&&id&&!document.querySelector(".entry-body[data-ron]")){').replace('const place=entry.place_modal;', "if(entry.onomastico_modal){const sub=document.createElement('span');sub.className='place-secondary';sub.lang='he-Latn';sub.textContent=entry.onomastico_modal.subtitulo;title.append(sub)}\n      const place=entry.place_modal;")
 if(!app.includes('entry.onomastico_modal')||!app.includes('.entry-body[data-ron]'))throw Error('app.js')
 out['docs/assets/app.js']=app
 out['docs/assets/style.css']=c.css+'\n.entry-row.onomastico .place-secondary{display:inline-block;margin:0 0 0 .45em;font-size:.86em}\n.entry-body[data-ron]{overflow-wrap:anywhere}\n'
 out['docs/assets/genealogias/visor.html']=c.html
 const notas=sincronizarNotas(c.bibliografia,c.paginas)
 if(notas.cambios!==92||sincronizarNotas(notas.salida,c.paginas).cambios!==0)throw Error('Cotejo de notas')
 out['docs/bibliografia/index.html']=notas.salida
 for(const [p,h] of Object.entries(c.paginas))if(leer('docs/'+p)!==h)out['docs/'+p]=h
 for(const [p,o] of [['data/entries.json',entries],['data/registro_maestro.json',master],['docs/assets/entries.json',mod]])out[p]=JSON.stringify(o,null,2)+'\n'
 return {out,c}
}

export function comprobar(leer,{out,c}){
 const eq=(ok,msg)=>{if(!ok)throw Error(msg)}
 const mods=JSON.parse(out['docs/assets/entries.json']),antes=JSON.parse(leer('docs/assets/entries.json'))
 const dir='docs/apendices/onomastico/',idx=out[dir+'index.html']
 let marcas=0,arboles=0,links=0,ids=0
 for(const f of c.fichas){
   const h=out['docs/apendices/'+f.id+'/index.html'],slug=f.id.split('/')[1]
   const m=mods[f.id],intro=f.inicio.replaceAll('*','')
   const fila=idx.split('href="'+slug+'/index.html"><strong>')
   eq(fila.length===2&&fila[1].split('</strong>')[0].includes(f.subtitulo),f.id)
   const marca=fila[1].split('</a>')[0].includes('genealogy-index-mark')
   eq(marca===!!f.arbol.length,f.id+' índice')
   if(marca)marcas++
   eq(m.body===intro&&m.title===f.titulo&&m.onomastico_modal.subtitulo===f.subtitulo,f.id+' modal')
   const cuerpo=h.split('data-ron="1">')[1].split('<div class="backlinks">')[0]
   eq(cuerpo.split('</p>')[0].replace(/<[^>]+>/g,'').replaceAll('&amp;','&').replaceAll('&quot;','"')===intro,f.id+' inicio')
   eq(!h.includes('](')&&!h.includes('../../../docs/')&&!h.includes('undefined')&&!h.includes('*'),f.id+' formato')
   const cabeceras=[...cuerpo.matchAll(/<h2>(.*?)<\/h2>/g)].map(m=>m[1])
   const orden=['Relaciones familiares','Hechos bíblicos','Identificación','Etimología','Referencias','Bibliografía','Fichas relacionadas']
   eq(cabeceras.every((x,i)=>orden.includes(x)&&(!i||orden.indexOf(x)>orden.indexOf(cabeceras[i-1]))),f.id+' orden')
   if(cabeceras.includes('Identificación'))ids++
   if(f.arbol.length){
     const antes=cuerpo.split('<div class="genealogy-person-links">')[0]
     eq(antes.endsWith('</p>')&&(f.remision||antes.split('<h2>').at(-1).startsWith('Relaciones familiares')),f.id+' árbol')
   }
   for(const t of f.arbol){eq(h.includes('index.html#'+t.replace('&','&amp;')+'"'),f.id);arboles++}
   for(const e of f.enlaces){eq(h.includes('href="../../../'+e+'"'),f.id);links++}
 }
 for(const [id,m] of Object.entries(antes))if(!id.startsWith('onomastico/'))eq(JSON.stringify(m)===JSON.stringify(mods[id]),id)
 eq(marcas===282&&arboles===589&&links===1984&&ids===121,'Control de cobertura')
 return {...c.control,fichas:c.fichas.length,marcas,arboles,identificaciones:ids,archivos:Object.keys(out).length}
}
