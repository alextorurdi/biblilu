import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
const base='55e927d1037f1be7ce9a945cff46cfb7e5417c4a'
const cache=new Map()
function leer(p){
 if(!cache.has(p))cache.set(p,execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:8*1024*1024}))
 return cache.get(p)
}

function candidato01a(leer){
 const cambios={}
 function sustituir(p,buscar,nuevo){
  const s=cambios[p]??leer(p)
  if(s.split(buscar).length!==2)throw Error(p+' origen ambiguo')
  cambios[p]=s.replace(buscar,nuevo)
 }
 const a='docs/genesis/20/index.html',b='docs/genesis/25/index.html'
 const z='<a class="entry-link term onomastico" data-entry="onomastico/zohar" data-inicio="102" data-ref="23:8" href="../../apendices/onomastico/zohar/index.html">Zohar</a>'
 sustituir(a,z,z.replaceAll('onomastico/zohar','onomastico/zohar-heteo'))
 const frase='fueron los asurim, letusim y leumim.'
 sustituir(b,frase,frase.replace(/asurim|letusim|leumim/g,n=>'<a class="term p6-entity onomastico" data-entry="onomastico/'+n+'" href="../../apendices/onomastico/'+n+'/index.html">'+n+'</a>'))
 for(const p of [a,b])if(leer(p).replace(/<[^>]*>/g,'')!==cambios[p].replace(/<[^>]*>/g,''))throw Error('Texto BES')
 const ficha='docs/apendices/onomastico/zohar/index.html'
 const cab='<h2>Menciones bíblicas</h2><p>'
 sustituir(ficha,cab+'<a href="../../../genesis/20/index.html#gn-23-8">Gn 23:8</a> · ',cab)
 if(!cambios[ficha].includes('#gn-23-8')||!cambios[ficha].includes('#gn-46-10'))throw Error('Desambiguación')
 for(const p of ['data/entries.json','data/registro_maestro.json','docs/assets/entries.json']){
  const datos=JSON.parse(leer(p)),lista=datos.entidades||datos
  const get=k=>Array.isArray(lista)?lista.find(x=>x.id==='onomastico/'+k):lista['onomastico/'+k]
  const refs=k=>get(k).menciones_registradas||get(k).mentions
  for(const [k,r] of [['zohar-heteo','Gn 23:8'],['asurim','Gn 25:3'],['letusim','Gn 25:3'],['leumim','Gn 25:3']])if(refs(k).filter(v=>v===r).length!==1)throw Error(k)
  if(refs('zohar').join('|')!=='Gn 23:8|Gn 46:10')throw Error(p)
  refs('zohar').shift()
  cambios[p]=JSON.stringify(datos,null,2)+(leer(p).endsWith('\n')?'\n':'')
 }
 return cambios
}

function revisar(leer) {
 const json=p=>JSON.parse(leer(p)),g='docs/assets/genealogias/'
 const reg=json('data/registro_maestro.json').entidades.filter(x=>x.categoria==='onomastico')
 const cat=json('data/entries.json').filter(x=>x.category==='onomastico')
 const enlaces=json(g+'enlaces.json'),fam=json(g+'familiares.json')
 const d=JSON.parse(leer(g+'visor.html').match(/<script[^>]*id="data"[^>]*>(.*?)<\/script>/s)[1])
 function ok(v,id){if(!v)throw Error(id)}
 const mapa=new Map(reg.map(x=>[x.id.slice(11),x]))
 const personas=new Map(d.nodes.map(x=>[x.id,x]))
 ok(mapa.size===325&&reg.length===325&&cat.length===325&&new Set(cat.map(x=>x.id)).size===325,'catálogo')
 ok(personas.size===326&&d.nodes.length===326&&d.families.length===141,'visor')
 for(const f of d.families)for(const k of [...f.parents,...f.children])ok(personas.has(k),f.id)
 const grupos={},variantes={},sinFicha=[],sinPersona=[],remisiones=[]
 for(const x of reg){
  const k=x.id.slice(11),p=enlaces.entry_to_person[k],nombre=x.nombre.split(' (')[0]
  ok(mapa.has(x.ficha_principal.slice(11))&&cat.some(a=>a.id===x.id),k)
  if(x.es_remision){remisiones.push([k,x.ficha_principal]);continue}
  ;(grupos[nombre]??=[]).push(k)
  for(const n of new Set([nombre,...x.variantes_aprobadas]))(variantes[n]??=[]).push(k)
  if(!p)sinPersona.push(k)
 }
 for(const [k,p] of Object.entries(enlaces.entry_to_person))ok(personas.has(p)&&mapa.get(k)?.ficha_principal==='onomastico/'+enlaces.person_to_entry[p],k)
 for(const n of d.nodes){
  const k=enlaces.person_to_entry[n.id]
  if(k)ok(n.kind==='person'&&enlaces.entry_to_person[k]===n.id,n.id)
  else {
   ok(n.kind!=='person',n.id)
   sinFicha.push({id:n.id,nombre:n.name,tipo:n.kind,ref:n.ref,coincideCon:sinPersona.includes(n.id)?n.id:null})
  }
 }
 const repetidos=Object.entries(grupos).filter(([,v])=>v.length>1)
 const homonimos=repetidos.map(([nombre,ids])=>({nombre,claveFamiliar:fam[nombre]||null,fichas:ids.map(k=>{
  const r=mapa.get(k),p=enlaces.entry_to_person[k]
  return {id:k,nombre:r.nombre,persona:p||null,familias:p?d.families.filter(f=>f.children.includes(p)).map(f=>[f.id,f.parents,f.ref]):[],menciones:r.menciones_registradas}
 })}))
 const cuerpos=cat.map(x=>x.body.normalize('NFC').replace(/\s+/g,' ').trim())
 const resumen={principales:reg.length-remisiones.length,remisiones:remisiones.length,cuerposDistintos:new Set(cuerpos).size,grupos:repetidos.length,fichas:repetidos.flatMap(([,a])=>a).length,pares:repetidos.reduce((s,[,a])=>s+a.length*(a.length-1)/2,0),personas:d.nodes.length-sinFicha.length,familias:d.families.length,sinPersona:sinPersona.length,sinFicha:sinFicha.length}
 return {resumen,remisiones,homonimos,conflictosDeVariante:Object.entries(variantes).filter(([k,a])=>a.length>1&&a.length!==(grupos[k]||[]).length),sinPersona,sinFicha}
}

export { candidato01a }
const cambios=candidato01a(leer)
for(const [p,s] of Object.entries(cambios))if(p.endsWith('.json'))assert.equal(s,leer(p).replace(/(\s*"Gn 23:8",)(?=\s*"Gn 46:10")/,''))
const resultado=revisar(p=>cambios[p]??leer(p))
assert.deepEqual(resultado,JSON.parse(readFileSync(new URL('./ron01b.json',import.meta.url),'utf8')))
console.log(resultado.resumen)
