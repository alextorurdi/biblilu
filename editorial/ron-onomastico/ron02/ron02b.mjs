import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { candidato01a } from '../ron01/ron01b.mjs'
import { candidato01b } from '../ron01/ron01c.mjs'
import { candidato01c } from '../ron01/ron01d.mjs'
import { candidato01d } from '../ron01/ron01e.mjs'

function preparar(leer,catalogo,escenas){
 const salida={},dir='docs/apendices/onomastico/',idx=dir+'index.html',archivo='docs/assets/entries.json'
 const mod=JSON.parse(leer(archivo)),orden=new Map(),resumen=[],tareas=[]
 const err=(b,s)=>{if(!b)throw Error(s)}
 for(const p of escenas)for(const m of leer(p).matchAll(/id="(gn-(\d+)-(\d+))"/g)){
  err(!orden.has(m[1]),m[1]);orden.set(m[1],'../../../'+p.slice(5)+'#'+m[1])
 }
 err(orden.size===1533,'Anclas de Génesis')
 const esc=t=>t.replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;').replaceAll('>','&gt;')
 const plano=s=>s.replace(/<\/p>\s*<p[^>]*>/g,' ').replace(/<[^>]*>/g,'').replaceAll('&amp;','&').replaceAll('&quot;','"').trim()
 const urls=s=>[...s.matchAll(/href="([^"]+)"/g)].map(m=>m[1])
 const rxViejo=/<div class="backlinks">.*?<\/div>/s,rxP6=/<details class="p6-backlinks">.*?<\/details>/s
 function retornos(h,x){
  const viejo=h.match(rxViejo)?.[0]||'',p6=h.match(rxP6)?.[0]||''
  const relacionados=viejo.match(/<h2>Fichas relacionadas<\/h2>.*?(?=<\/div>)/s)?.[0]||''
  const fuente=viejo.replace(relacionados,'')
  const mapa=new Map(),otros=new Set(),titulos=new Set()
  function incluir(label,href='',titulo=''){
   label=plano(label).trim()
   if(!label)return
   const ref=label.match(/^(?:Gn|Génesis)\s+(\d+):(\d+)/)
   if(!ref){err(!href,x.id+' '+label);otros.add(label);return}
   const clave='gn-'+ref[1]+'-'+ref[2],destino=orden.get(clave)
   err(destino&&(!href||href===destino),x.id+' '+label+' '+href+' '+destino)
   if(!mapa.has(destino))mapa.set(destino,{url:destino,c:+ref[1],v:+ref[2],rotulos:new Set(),escena:''})
   const a=mapa.get(destino);a.rotulos.add(label.replace(/^Génesis /,'Gn '))
   if(titulo){err(!a.escena||a.escena===titulo,x.id+' títulos');a.escena=titulo;titulos.add(titulo)}
  }
  for(const s of fuente.replace(/<h2>.*?<\/h2>/gs,'').split(' · '))incluir(s,urls(s)[0])
  for(const p of p6.matchAll(/<p><strong>(.*?)<\/strong>(.*?)<\/p>/gs)){
   for(const a of p[2].matchAll(/<a [^>]*href="([^"]+)"[^>]*>(.*?)<\/a>/gs))incluir(a[2],a[1],p[1])
  }
  for(const etiqueta of x.menciones)incluir(etiqueta)
  const filas=[...mapa.values()].sort((a,b)=>a.c-b.c||a.v-b.v)
  const grupos=[]
  for(const a of filas){
   if(grupos.at(-1)?.titulo!==a.escena)grupos.push({titulo:a.escena,links:[]})
   const etiquetas=[...a.rotulos].sort((a,b)=>a.length-b.length)
   const extra=etiquetas.slice(1).map(l=>' ('+esc(l)+')').join('')
   grupos.at(-1).links.push('<a href="'+a.url+'">'+esc(etiquetas[0])+'</a>'+extra)
  }
  const apoyo=otros.size?'<p><strong>Otros libros</strong> · '+[...otros].map(esc).join(' · ')+'</p>':''
  const titulo=x.remision?'En la lectura disponible':'Menciones bíblicas'
  const html='<div class="backlinks"><h2>'+titulo+'</h2>'+grupos.map(g=>'<p>'+(g.titulo?'<strong>'+g.titulo+'</strong> · ':'')+g.links.join(' · ')+'</p>').join('')+apoyo+'</div>'
  const antes=urls(fuente+p6),despues=urls(html)
  err(despues.length===new Set(despues).size&&antes.every(a=>mapa.has(a)),x.id+' destinos')
  err([...p6.matchAll(/<strong>(.*?)<\/strong>/gs)].every(m=>titulos.has(m[1])),x.id+' títulos P6')
  err(filas.length>0,x.id+' sin retornos')
  return {html,relacionados,antes:antes.length,unicos:new Set(antes).size,despues:despues.length,titulos:[...titulos],otros:otros.size}
 }

 const rxTree=/<div class="genealogy-person-links">.*?<\/div>/s,rxBody=/<div class="entry-body onomastico">(.*?)<\/div>/s
 const indice=leer(idx),marca=indice.match(/<span class="entry-row-tail">.*?<\/svg><\/span><span>↗<\/span><\/span>/s)[0]
 const lista=[]
 const simplificar=t=>t.normalize('NFD').replace(/\p{M}/gu,'').replace(/[ʾʿ\s-]/gu,'').replaceAll('ə','e').toLowerCase()
 for(const x of catalogo){
  const k=x.id.slice(11),h=leer(x.ruta),arbol=h.match(rxTree)?.[0]||'',ret=retornos(h,x)
  const sin=h.replace(rxTree,''),original=sin.match(rxBody)[1]
  const partes=original.split(/<h2>(.*?)<\/h2>/s),secciones={'':partes[0]}
  for(let i=1;i<partes.length;i+=2)secciones[partes[i]]=(secciones[partes[i]]||'')+partes[i+1]
  const sacar=k=>{const t=secciones[k]||'';delete secciones[k];return t}
  // El encabezado heredado presentaba al personaje. La identificación colectiva se revisa en RON-03.
  const colectivo=x.identificacionPueblo?.trim()||''
  err(!colectivo||(!x.remision&&x.id.startsWith('onomastico/')),x.id+' identificación colectiva')
  const identificacion=colectivo?'<p>'+esc(colectivo)+'</p>':''
  let intro=sacar('')+sacar('Descripción')+sacar('Identificación')
  let familia=sacar('Relaciones familiares'),hechos=sacar('Hechos bíblicos'),etim=sacar('Etimología')
  const apoyo=sacar('Referencias'),fuentes=sacar('Fuentes citadas'),otras=sacar('Fichas relacionadas')
  err(!Object.keys(secciones).length,x.id+' apartado')
  if(['acan-hijo-de-ezer','dison-hijo-de-ana'].includes(k)){
   const t=x.cuerpo.split('### Etimología ')[1].split(' ### Referencias')[0]
   const citas=etim.match(/<a [^>]+>.*?<\/a>/gs)||[]
   etim='<p>'+esc(t).replace(/\*([^*]+)\*/g,'<em>$1</em>')+'</p>'
   for(const c of citas)etim=etim.replace(plano(c),()=>c)
  }
  if(k==='dison-hijo-de-seir')familia=familia.replace('</p>',' '+esc(x.cuerpo.slice(x.cuerpo.indexOf('En Gn 36:26'))).replace(/\*([^*]+)\*/g,'<em>$1</em>')+'</p>')
  if(k==='zohar-heteo')intro=intro.replace('Es distinto de Zohar, hijo de Simeón','Es distinto de Zera, hijo de Simeón, llamado Zohar en la RVR1960')
  err(!arbol||familia||x.remision,x.id+' árbol')
  const bloque=(l,t)=>t?'<h2>'+l+'</h2>'+t:''
  const principal=intro+bloque('Relaciones familiares',familia)+arbol+bloque('Hechos bíblicos',hechos)+bloque('Identificación',identificacion)+bloque('Etimología',etim)+bloque('Referencias',apoyo)+bloque('Bibliografía',fuentes)+bloque('Fichas relacionadas',otras)+ret.relacionados
  const sub='<span class="place-secondary" lang="he-Latn"><em>'+esc(x.transliteracion)+'</em></span>'
  const pagina=sin.replace(rxViejo,'').replace(rxP6,'').replace(rxBody,()=>'<div class="entry-body onomastico" data-ron="1">'+principal+'</div>').replace('</h1>',sub+'</h1>').replace('</article>',()=>ret.html+'</article>')
  const final=new Set(urls(pagina))
  err(urls(h).every(u=>final.has(u)),x.id+' '+urls(h).filter(u=>!final.has(u)))
  err(pagina.includes(sub)&&pagina.match(/class="backlinks"/g)?.length===1&&!pagina.includes('p6-backlinks'),x.id+' estructura')
  err(!arbol||principal.includes((familia||intro)+arbol),x.id+' posición')
  salida[x.ruta]=pagina
  const row=indice.split('href="'+k+'/index.html"><strong>')[0].split('data-search="').at(-1).split('"')[0]
  const claves=[x.nombre,x.transliteracion,...x.variantes,...x.alternativos.flatMap(a=>[a.nombre,a.transliteracion]),...x.claves]
  const buscar=row+' '+esc(claves.join(' '))
  const html='<a class="entry-row onomastico" data-search="'+buscar+'" href="'+k+'/index.html"><strong>'+esc(x.titulo)+sub+'</strong>'+(arbol?marca:'<span>↗</span>')+'</a>'
  lista.push({html,id:x.id,orden:simplificar(x.nombre),buscar})
  const m=mod[x.id]
  err(m.title===x.titulo&&JSON.stringify(m.mentions)===JSON.stringify(x.menciones),x.id+' modal')
  m.body=x.cuerpo
  m.onomastico_modal={subtitulo:x.transliteracion,inicio:plano(intro),familia:plano(familia),hechos:plano(hechos),...(colectivo?{identificacion:colectivo}:{}),etimologia:plano(etim),referencias:plano(apoyo),bibliografia:plano(fuentes.replaceAll('</li>','</li> ')),arbol:urls(arbol).map(u=>u.split('#')[1].replaceAll('&amp;','&')),remision:x.remision?x.principal:null}
  const pendientes=[]
  if(!x.remision){
   if(!plano(intro))pendientes.push('identificación inicial')
   if(!familia)pendientes.push('relaciones familiares')
   if(!etim)pendientes.push('etimología')
   if(pendientes.length)tareas.push({id:x.id,pendientes})
  }
  resumen.push({id:x.id,cronologia:x.titulo.slice(x.nombre.length).trim()||null,arbol:!!arbol,remision:x.remision,antes:ret.antes,unicos:ret.unicos,despues:ret.despues,titulos:ret.titulos,otros:ret.otros})
 }

 const index=indice.replace(/<div class="entry-list">.*?<\/div><\/section>/s,()=>'<div class="entry-list">'+lista.sort((a,b)=>a.orden.localeCompare(b.orden,'es')).map(a=>a.html).join('')+'</div></section>')
 err(index.split('class="entry-row onomastico"').length===326&&index.split('lang="he-Latn"').length===326&&index.split('class="entry-row-tail"').length===255,'Índice')
 salida[idx]=index
 salida[archivo]=JSON.stringify(mod,null,2)+'\n'
 function renderRon(m,base){
  const nodos=[]
  function crear(tipo,valor,clase){
   const el=document.createElement(tipo);el.textContent=valor
   if(clase)el.className=clase
   return el
  }
  function par(titulo,valor){
   if(!valor)return
   if(titulo)nodos.push(crear('h3',titulo))
   nodos.push(crear('p',valor,'dialog-text'))
  }
  if(m.remision){
   const a=crear('a',m.inicio);a.href=base+'apendices/'+m.remision+'/index.html';nodos.push(a)
  }else par('',m.inicio)
  par('Relaciones familiares',m.familia)
  if(m.arbol.length){
   const g=crear('div','','genealogy-person-links');g.append(crear('strong','Árboles genealógicos'))
   for(const f of m.arbol){
    const l=new URLSearchParams(f).get('lamina')
    const a=crear('a',l==='general'?'Árbol general ↗':'Lámina '+l+' ↗','genealogy-person-link')
    a.href=base+'apendices/genealogias/index.html#'+f;g.append(a)
   }
   nodos.push(g)
  }
  par('Hechos bíblicos',m.hechos)
  par('Identificación',m.identificacion)
  par('Etimología',m.etimologia)
  par('Referencias',m.referencias)
  par('Bibliografía',m.bibliografia)
  return nodos
 }
 const js='docs/assets/app.js'
 let app=leer(js)
 function cambiar(a,b){err(app.split(a).length===2,a);app=app.replace(a,()=>b)}
 cambiar('if(entry&&id){','if(entry&&id&&!entry.hasAttribute("data-ron")){')
 cambiar('const place=entry.place_modal;',`const ron=entry.onomastico_modal;
      if(ron){const sub=document.createElement('span');sub.className='place-secondary';sub.lang='he-Latn';sub.style.fontStyle='italic';sub.textContent=ron.subtitulo;title.append(sub);}
      const place=entry.place_modal;`)
 cambiar('content.append(cat,title,...texts,...referralLinks,full);','content.append(cat,title,...(ron?('+renderRon.toString()+')(ron,base):texts),...referralLinks,full);')
 cambiar("if(link.dataset.entry.startsWith('onomastico/')){","if(!ron&&link.dataset.entry.startsWith('onomastico/')){")
 cambiar('row.hidden=!normalize(row.dataset.search).includes(query);','row.hidden=!normalize(row.dataset.search).includes(query)&&!(row.classList.contains("onomastico")&&normalize(row.dataset.search).includes(('+simplificar.toString()+')(query)));')
 new Function(app)
 salida[js]=app
 const suma=k=>resumen.reduce((s,x)=>s+x[k],0)
 const falta=k=>tareas.filter(t=>t.pendientes.includes(k)).length
 const control={fichas:resumen.length,remisiones:resumen.filter(x=>x.remision).length,cronologias:resumen.filter(x=>x.cronologia).length,arboles:resumen.filter(x=>x.arbol).length,menciones:catalogo.reduce((s,x)=>s+x.menciones.length,0),antes:suma('antes'),unicos:suma('unicos'),despues:suma('despues'),ampliadas:resumen.filter(x=>x.despues>x.unicos).length,otros:suma('otros'),escenas:new Set(resumen.flatMap(x=>x.titulos)).size,sinInicio:falta('identificación inicial'),sinFamilia:falta('relaciones familiares'),sinEtimologia:falta('etimología'),porRevisar:tareas.length}
 const modelos=Object.fromEntries(catalogo.map(x=>[x.id,mod[x.id].onomastico_modal]))
 return {salida,modelos,informe:{control,pendientes:tareas,fichas:resumen}}
}
function controlar(salida,catalogo,modelos){
 const index=salida['docs/apendices/onomastico/index.html']
 const filas=[...index.matchAll(/<a class="entry-row onomastico" data-search="([^"]*)" href="([^"]+)">(.*?)<\/a>/gs)]
 const ids=new Set(),fallos=[]
 for(const x of catalogo){
  const h=salida[x.ruta],m=modelos[x.id],f=filas.filter(a=>a[2]===x.id.slice(11)+'/index.html')
  const arbol=h.indexOf('<div class="genealogy-person-links">')
  const pre=h.slice(0,arbol).split('<h2>').at(-1)
  const enlaces=[...h.split('<div class="backlinks">').at(-1).split('</div>')[0].matchAll(/#gn-(\d+)-(\d+)"/g)].map(a=>1000*Number(a[1])+Number(a[2]))
  const etiqueta='<h2>Identificación</h2>',pos=h.indexOf(etiqueta)
  const texto=x.identificacionPueblo?.trim()||''
  const ordenCorrecto=h.split(etiqueta).length===(texto?2:1)&&(m.identificacion||'')===texto&&
    (!texto||(!x.remision&&pos>h.indexOf('<h2>Hechos bíblicos</h2>')&&pos>arbol&&
      (!h.includes('<h2>Etimología</h2>')||pos<h.indexOf('<h2>Etimología</h2>'))))
  if(!ordenCorrecto||ids.has(x.id)||f.length!==1||!f[0][3].includes('<em>'+m.subtitulo+'</em>')||f[0][3].includes('entry-row-tail')!==!!m.arbol.length||
    !h.includes('<h1>'+x.titulo+'<span')||!h.includes('<em>'+m.subtitulo+'</em>')||
    (arbol>=0)!==!!m.arbol.length||arbol>=0&&!x.remision&&!pre.startsWith('Relaciones familiares</h2>')||
    x.remision&&!h.includes('href="../../../apendices/'+x.principal+'/index.html"')||
    /<h2>(Simbología|Historia y contexto cultural|Descripción|Introducción)<\/h2>/.test(h)||
    !enlaces.length||enlaces.some((n,i)=>i&&n<=enlaces[i-1]))fallos.push(x.id)
  ids.add(x.id)
 }
 if(fallos.length||ids.size!==325)throw Error('Control independiente '+fallos.slice(0,6))
 return ids.size
}
export { preparar, controlar }
const cache=new Map(),cambios={}
function leer(p){
 if(p in cambios)return cambios[p]
 if(!cache.has(p))cache.set(p,execFileSync('git',['show','8627e60017729f4d07130ab46cbd0bb4ec377411:'+p],{encoding:'utf8',maxBuffer:8*1024*1024}))
 return cache.get(p)
}
for(const paso of [candidato01a,candidato01b,candidato01c,candidato01d])Object.assign(cambios,paso(leer))
const catalogo=JSON.parse(leer('editorial/ron-onomastico/ron01/ron01g.json')).fichas
const escenas=[
  "docs/genesis/1/index.html",
  "docs/genesis/10/index.html",
  "docs/genesis/11-10/index.html",
  "docs/genesis/11/index.html",
  "docs/genesis/12/index.html",
  "docs/genesis/14/index.html",
  "docs/genesis/15/index.html",
  "docs/genesis/16/index.html",
  "docs/genesis/17/index.html",
  "docs/genesis/18/index.html",
  "docs/genesis/19/index.html",
  "docs/genesis/2/index.html",
  "docs/genesis/20/index.html",
  "docs/genesis/21/index.html",
  "docs/genesis/22/index.html",
  "docs/genesis/23/index.html",
  "docs/genesis/24/index.html",
  "docs/genesis/25-19/index.html",
  "docs/genesis/25/index.html",
  "docs/genesis/27-41/index.html",
  "docs/genesis/27/index.html",
  "docs/genesis/29-31/index.html",
  "docs/genesis/29/index.html",
  "docs/genesis/3/index.html",
  "docs/genesis/30-25/index.html",
  "docs/genesis/32/index.html",
  "docs/genesis/33-18/index.html",
  "docs/genesis/35/index.html",
  "docs/genesis/36/index.html",
  "docs/genesis/37/index.html",
  "docs/genesis/38/index.html",
  "docs/genesis/39/index.html",
  "docs/genesis/4/index.html",
  "docs/genesis/41-46/index.html",
  "docs/genesis/45-4/index.html",
  "docs/genesis/47-13/index.html",
  "docs/genesis/47-27/index.html",
  "docs/genesis/5/index.html",
  "docs/genesis/50/index.html",
  "docs/genesis/6/index.html"
]
const {salida,informe,modelos}=preparar(leer,catalogo,escenas)
const esperado=p=>JSON.parse(readFileSync(new URL(p,import.meta.url),'utf8'))
assert.deepEqual(informe,esperado('ron02b.json'))
assert.deepEqual(modelos,esperado('ron02b-modelos.json'))
assert.equal(controlar(salida,catalogo,modelos),325)
console.log(informe.control)
