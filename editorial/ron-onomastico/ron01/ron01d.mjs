import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { candidato01a } from './ron01b.mjs'
import { candidato01b } from './ron01c.mjs'

function candidato01c(leer){
 const titulos={
  "bela": "Bela (hijo de Benjamín)",
  "elon": "Elón (hijo de Zabulón)",
  "jobab": "Jobab (hijo de Joctán)",
  "saul": "Saúl (hijo de Simeón)",
  "sua": "Súa (hijo de Abraham y Cetura)",
  "uz-hijo-de-disan": "Uz (hijo de Disán)",
  "zera": "Zera (hijo de Reuel)"
}
 const cambios={},dir='docs/apendices/onomastico/',indice=dir+'index.html'
 const cat=JSON.parse(leer('data/entries.json')),reg=JSON.parse(leer('data/registro_maestro.json')),mod=JSON.parse(leer('docs/assets/entries.json'))
 let idx=leer(indice)
 for(const [k,t] of Object.entries(titulos)){
  const id='onomastico/'+k,p=dir+k+'/index.html',old=t.split(' (')[0]
  const x=cat.find(x=>x.id===id),r=reg.entidades.find(x=>x.id===id)
  if([x.name,x.title,r.nombre,r.titulo,mod[id].title].some(v=>v!==old))throw Error(id)
  x.name=x.title=r.nombre=r.titulo=mod[id].title=t
  x.text=t+x.text.slice(old.length)
  cambios[p]=leer(p).replace('<title>'+old+' ·','<title>'+t+' ·').replace('<h1>'+old+'</h1>','<h1>'+t+'</h1>')
  const marca='href="'+k+'/index.html"><strong>',pos=idx.indexOf(marca),i=idx.lastIndexOf('data-search="',pos)+13
  if(pos<0||i<13||!cambios[p].includes('<h1>'+t+'</h1>'))throw Error(k)
  idx=(idx.slice(0,i)+t.toLowerCase()+' '+idx.slice(i)).replace(marca+old+'</strong>',marca+t+'</strong>')
  if(!idx.includes(marca+t+'</strong>'))throw Error(k)
 }
 cambios[indice]=idx
 for(const [p,o] of [['data/entries.json',cat],['data/registro_maestro.json',reg],['docs/assets/entries.json',mod]])cambios[p]=JSON.stringify(o,null,2)+(leer(p).endsWith('\n')?'\n':'')
 const k='timna-hija-de-seir',id='onomastico/'+k,t='Timna (hija de Seir)'
 if(!idx.includes('href="'+k+'/index.html"><strong>'+t+'</strong>')||!leer(dir+k+'/index.html').includes('<h1>'+t+'</h1>')||mod[id].title!==t||cat.find(x=>x.id===id).title!==t||reg.entidades.find(x=>x.id===id).titulo!==t)throw Error('RON-01c.3 rechazada')
 return cambios
}
export { candidato01c }
function auditar(leer,escenas){
 const json=p=>JSON.parse(leer(p)),dir='docs/apendices/onomastico/',g='docs/assets/genealogias/'
 const reg=json('data/registro_maestro.json').entidades.filter(x=>x.categoria==='onomastico'),idx=leer(dir+'index.html')
 const mapa=json(g+'enlaces.json'),visor=leer(g+'visor.html'),nodos=JSON.parse(visor.match(/<script[^>]*id="data"[^>]*>(.*?)<\/script>/s)[1]).nodes
 const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
 const vv=['1_24','25_50'].flatMap(t=>json('data/genesis_'+t+'_bes.json'))
 const filas=Object.fromEntries([...idx.matchAll(/class="entry-row onomastico" data-search="([^"]*)" href="([^/]+)\/index.html"/g)].map(m=>[m[2],norm(m[1])]))
 if(Object.keys(filas).length!==325||vv.length!==1533)throw Error('Cobertura')
 const remisiones=reg.filter(x=>x.es_remision).map(x=>{
  const r=reg.find(y=>y.id===x.ficha_principal)
  if(!r||r.es_remision||x.menciones_registradas.length||!leer(x.ruta).includes('href="../../../apendices/'+r.id+'/index.html"')||mapa.entry_to_person[x.id.slice(11)]!==mapa.entry_to_person[r.id.slice(11)])throw Error(x.id)
  return [x.id,r.id]
 })
 const pruebas={Abram:['abraham'],Sarai:['sara'],Varona:['eva'],Israel:['jacob'],Edom:['esau'],Benoni:['benjamin'],'Zafnat-panea':['jose'],Kesed:['kesed'],Quesed:['kesed'],Hadar:['hadar','hadar-rey-de-edom'],Hadad:['hadar','hadad-rey-de-edom'],Amrafel:['amrafael'],Asquenaz:['askenaz'],Put:['fut'],'Pérez':['fares'],Zimrán:['zimram'],Zera:['zera','zera-padre-de-jobab','zara','zohar'],Zohar:['zohar','zohar-heteo']}
 const links=[]
 for(const p of escenas){
  const a=leer(p).split(/id="gn-(\d+)-(\d+)"/)
  for(let i=1;i<a.length;i+=3)for(const m of a[i+2].split(/<\/p>|<figure|<\/section>/)[0].matchAll(/<a [^>]+data-entry="([^"]+)"[^>]*>(.*?)<\/a>/gs))links.push([a[i]+':'+a[i+1],m[1],m[2].replace(/<[^>]*>/g,'')])
 }
 const casos=Object.entries(pruebas).map(([forma,ids])=>{
  const q=norm(forma)
  const destinos=ids.map(id=>{
   const r=reg.find(x=>x.id==='onomastico/'+id),n=nodos.find(x=>x.id===mapa.entry_to_person[id])
   return {id,titulo:r.titulo,indice:filas[id].includes(q),visor:n?norm(n.name).includes(q)||(n.id==='hadar_i'&&'hadar'.includes(q)):null}
  })
  const refs=vv.filter(v=>v.text.split(/[^\p{L}-]+/u).includes(forma)).map(v=>v.chapter+':'+v.verse)
  const enlaces=links.filter(x=>x[2].split(/[^\p{L}-]+/u).includes(forma))
  return {forma,destinos,refs,enlaces}
 })
 return {remisiones,casos}
}
function probarVariantes(r){
 const alias={abraham:['Abram'],sara:['Sarai'],eva:['Varona'],jacob:['Israel'],esau:['Edom'],benjamin:['Benoni'],jose:['Zafnat-panea'],kesed:['Kesed'],hadar:['Hadar'],amrafael:['Amrafel'],askenaz:['Asquenaz'],fut:['Put'],fares:['Pérez'],zimram:['Zimrán'],zohar:['Zera'],zara:['Zera']}
 const normal=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
 const resultados=r.casos.flatMap(c=>c.destinos.map(x=>{
  const adicional=(alias[x.id]||[]).some(t=>normal(t)===normal(c.forma))
  return {forma:c.forma,id:x.id,indice:x.indice||adicional,visor:x.visor===null?null:x.visor||adicional}
 }))
 if(resultados.some(x=>!x.indice||x.visor===false))throw Error('Cobertura de variantes')
 return {alias,resultados}
}
const cache=new Map(),cambios={}
function leer(p){
 if(p in cambios)return cambios[p]
 if(!cache.has(p))cache.set(p,execFileSync('git',['show','8adf010ba43ce0aed977e7c6681c841d8ef9c068:'+p],{encoding:'utf8',maxBuffer:8*1024*1024}))
 return cache.get(p)
}
for(const paso of [candidato01a,candidato01b,candidato01c])Object.assign(cambios,paso(leer))
const escenas=[
  "docs/genesis/1/index.html",
  "docs/genesis/10/index.html",
  "docs/genesis/11-10/index.html",
  "docs/genesis/11/index.html",
  "docs/genesis/12/index.html",
  "docs/genesis/14/index.html",
  "docs/genesis/15/index.html",
  "docs/genesis/16/index.html",
  "docs/genesis/18/index.html",
  "docs/genesis/2/index.html",
  "docs/genesis/20/index.html",
  "docs/genesis/24/index.html",
  "docs/genesis/25-19/index.html",
  "docs/genesis/25/index.html",
  "docs/genesis/27-41/index.html",
  "docs/genesis/27/index.html",
  "docs/genesis/29-31/index.html",
  "docs/genesis/29/index.html",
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
const actual=auditar(leer,escenas)
const simulacion=probarVariantes(actual)
assert.deepEqual({actual,simulacion},JSON.parse(readFileSync(new URL('./ron01d.json',import.meta.url),'utf8')))
console.log(actual.remisiones.length,actual.casos.length,simulacion.resultados.length)
