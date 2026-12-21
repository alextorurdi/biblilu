import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { candidato01a } from './ron01b.mjs'
import { candidato01b } from './ron01c.mjs'
import { candidato01c } from './ron01d.mjs'
import { candidato01d } from './ron01e.mjs'

function consolidar(leer,base,filologia){
 const json=p=>JSON.parse(leer(p)),catalogo=json('data/entries.json').filter(x=>x.category==='onomastico')
 const reg=json('data/registro_maestro.json').entidades.filter(x=>x.categoria==='onomastico'),mod=json('docs/assets/entries.json')
 const index=leer('docs/apendices/onomastico/index.html')
 const filas=[...index.matchAll(/class="entry-row onomastico" data-search="([^"]*)" href="([^/]+)\/index.html"><strong>(.*?)<\/strong>/gs)]
 const ids=catalogo.map(x=>x.id).sort()
 function ok(b,k){if(!b)throw Error(k)}
 ok(ids.length===325&&new Set(ids).size===325,'catálogo')
 for(const ar of [filologia.fichas,reg,filas.map(m=>({id:'onomastico/'+m[2]})),Object.keys(mod).filter(k=>k.startsWith('onomastico/')).map(id=>({id}))])ok(ar.map(x=>x.id).sort().join('|')===ids.join('|'),'identificadores '+ar.length)
 const sinMarcas=s=>s.normalize('NFD').replace(/\p{M}/gu,'').replace(/[ʾʿ\s-]/gu,'').replaceAll('ə','e').toLowerCase()
 const correcciones={
 'acan-hijo-de-ezer':'Del hebreo עָקָן (*ʿāqān*). Su etimología es incierta.',
 'dison-hijo-de-ana':'En Gn 36:25 se lee דִּשֹׁן, forma del nombre דִּישׁוֹן (*dīšōn*). Se ha relacionado con el término hebreo para «antílope» (Strong, 1890; Brown et al., 1906).'
 }
 const nota='En Gn 36:26, el texto hebreo presenta דִישָׁן (*dīšān*). La BES 2026 lee Disón. Esta ficha sigue la distribución genealógica de la BES y atribuye a Disón, hijo de Seir, los cuatro hijos enumerados en ese versículo.'
 const fichas=catalogo.map(x=>{
  const id=x.id,k=id.slice(11),r=reg.find(y=>y.id===id),f=filologia.fichas.find(y=>y.id===id),m=mod[id]
  ok(f.nombre===x.name&&x.name===r.nombre&&r.titulo===x.title&&m.title===x.title&&m.body===x.body,id)
  ok(JSON.stringify(m.mentions)===JSON.stringify(x.mentions)&&JSON.stringify(x.mentions)===JSON.stringify(r.menciones_registradas),id)
  const alt=filologia.alternativos.filter(a=>a.id===id)
  let cuerpo=x.body
  if(correcciones[k]){
   cuerpo=cuerpo.replace(/### Etimología .*?(?= ### Referencias)/s,'### Etimología '+correcciones[k])
   ok(cuerpo.includes(correcciones[k])&&!/עָכָן|turbación|דִּישָׁן|dîšān/.test(cuerpo),id)
  }
  if(k==='dison-hijo-de-seir')cuerpo+=' '+nota
  if(k==='zohar-heteo')cuerpo=cuerpo.replace('Es distinto de Zohar, hijo de Simeón','Es distinto de Zera, hijo de Simeón, llamado Zohar en la RVR1960')
  const claves=[x.name,...r.variantes_aprobadas,f.transliteracion,...alt.flatMap(a=>[a.nombre,a.transliteracion])]
  ok(r.ruta==='docs/apendices/'+id+'/index.html'&&claves.every(t=>sinMarcas(t)),id)
  return {id,nombre:x.name,titulo:x.title,ruta:r.ruta,principal:r.ficha_principal,remision:r.es_remision,variantes:r.variantes_aprobadas,hebreo:f.forma,transliteracion:f.transliteracion,referencia:f.referencia,codigo:f.codigo,alternativos:alt,claves:[...new Set(claves.map(sinMarcas))],cuerpo,menciones:x.mentions}
 })
 const get=k=>fichas.find(x=>x.id==='onomastico/'+k)
 ok(fichas.filter(x=>x.remision).length===3&&fichas.every(x=>fichas.some(t=>t.id===x.principal&&!t.remision)),'remisiones')
 ok(fichas.reduce((n,x)=>n+x.menciones.length,0)===2113,'menciones')
 ok(get('zohar').menciones.join()==='Gn 46:10'&&get('zohar-heteo').menciones.includes('Gn 23:8'),'Zohar')
 ok(get('timna-hija-de-seir').nombre==='Timna (hija de Seir)'&&get('timna-concubina-de-elifaz').nombre==='Timna (concubina de Elifaz)','Timna')
 for(const k of ['timna-hija-de-seir','timna-concubina-de-elifaz']){
  ok(!get(k).menciones.includes('Gn 36:40')&&!get(k).cuerpo.includes('36:40')&&leer(get(k).ruta)===base(get(k).ruta),k)
 }
 ok(leer('docs/genesis/36/index.html')===base('docs/genesis/36/index.html'),'jefaturas')
 for(const x of fichas)ok([x.transliteracion,...x.alternativos.map(a=>a.transliteracion)].every(t=>x.claves.includes(sinMarcas(t))&&t.normalize('NFC')===t),x.id)
 return {fichas}
}

function estructura(catalogo,leer){
 const idx=leer('docs/apendices/onomastico/index.html')
 const filas=[...idx.matchAll(/class="entry-row onomastico" data-search="([^"]*)" href="([^/]+)\/index.html"><strong>(.*?)<\/strong>/gs)]
 const matriz=catalogo.fichas.map(x=>{
  const h=leer(x.ruta),k=x.id.slice(11),a=h.split('<article')[1].split('</article>')[0]
  const secciones=[...a.matchAll(/<h2[^>]*>(.*?)<\/h2>/gs)].map(m=>m[1].replace(/<[^>]*>/g,''))
  const cab=a.match(/<h1[^>]*>(.*?)<\/h1>/s)?.[1]?.replace(/<[^>]*>/g,'').trim()
  const familia=a.indexOf('>Relaciones familiares</h2>'),arbol=a.indexOf('class="genealogy-person-links"')
  const posicion=arbol<0?'sin bloque':x.remision?'remisión':familia>=0&&arbol>familia&&!a.slice(familia,arbol).includes('<h2')?'tras familia':'revisar'
  const fila=filas.find(m=>m[2]===k)
  const anclas=s=>new Set([...s.matchAll(/href="[^"]*#(gn-\d+-\d+)"/g)].map(t=>t[1]))
  const p6=anclas(h.match(/class="p6-backlinks">.*?<\/details>/s)?.[0]||'')
  const anterior=anclas(a.match(/class="backlinks">.*?<\/div>/s)?.[0]||'')
  const comunes=[...anterior].filter(t=>p6.has(t))
  return {comunes,id:x.id,remision:x.remision,fecha:x.titulo!==x.nombre,h1: cab===x.titulo,indice:fila[3]===x.titulo,secciones,posicion,marca:fila[0].includes('genealogy-index-mark')||idx.split('href="'+k+'/index.html"><strong>')[1].split('</a>')[0].includes('genealogy-index-mark'),retornos:a.includes('class="backlinks"'),retornosP6:h.includes('class="p6-backlinks"'),etimologiaEnFuente:x.cuerpo.includes('Etimología')}
 })
 const n=f=>matriz.filter(f).length
 const secciones=Object.fromEntries([...new Set(matriz.flatMap(x=>x.secciones))].map(k=>[k,n(x=>x.secciones.includes(k))]))
 return {control:{total:matriz.length,h1:n(x=>x.h1),indice:n(x=>x.indice),conFecha:n(x=>x.fecha),sinFamiliaPrincipales:n(x=>!x.remision&&!x.secciones.includes('Relaciones familiares')),enlaces:n(x=>x.posicion!=='sin bloque'),trasFamilia:n(x=>x.posicion==='tras familia'),revisar:n(x=>x.posicion==='revisar'),marcas:n(x=>x.marca),sinMarcaConEnlace:n(x=>!x.marca&&x.posicion!=='sin bloque'),retornos:n(x=>x.retornos),retornosP6:n(x=>x.retornosP6),ambos:n(x=>x.retornos&&x.retornosP6),sinEtimologiaPrincipales:n(x=>!x.remision&&!x.etimologiaEnFuente),solapadas:n(x=>x.comunes.length>0),anclasRepetidas:matriz.reduce((s,x)=>s+x.comunes.length,0),secciones},matriz}
}

const cache=new Map(),cambios={}
function base(p){
 if(!cache.has(p))cache.set(p,execFileSync('git',['show','f5fa39fa316cd6c37e2df0f84062cc97bc710fdb:'+p],{encoding:'utf8',maxBuffer:8*1024*1024}))
 return cache.get(p)
}
const leer=p=>cambios[p]??base(p)
for(const paso of [candidato01a,candidato01b,candidato01c,candidato01d])Object.assign(cambios,paso(leer))
const esperado=p=>JSON.parse(readFileSync(new URL(p,import.meta.url),'utf8'))
const catalogo=consolidar(leer,base,JSON.parse(base('editorial/ron-onomastico/ron01/ron01f.json')))
assert.deepEqual(catalogo,esperado('ron01g.json'))
const informe=estructura(catalogo,leer)
assert.deepEqual(informe,esperado('../ron02/ron02a.json'))
console.log(informe.control)
