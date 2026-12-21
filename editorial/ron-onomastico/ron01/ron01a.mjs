import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
const base='324498f96d501d496434483ef412c3f367f8efef'
const leer=p=>execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:8*1024*1024})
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
function cotejar(leer,escenas){
 const ent=JSON.parse(leer('data/registro_maestro.json')).entidades,personas=ent.filter(x=>x.categoria==='onomastico')
 const vv=['1_24','25_50'].flatMap(t=>JSON.parse(leer('data/genesis_'+t+'_bes.json')))
 const nombres={},otros={},versos={},formas={},lemas={}
 const alias={Amrafel:'amrafael',Asquenaz:'askenaz',Put:'fut',Pérez:'fares',Zera:'zara',faraón:'faraon',asurim:'asurim',letusim:'letusim',leumim:'leumim'}
 const agregar=(o,k,x)=>{if(!(o[k]??=[]).includes(x))o[k].push(x)}
 for(const x of ent)for(const n of [x.nombre.split(' (')[0],...x.variantes_aprobadas])agregar(x.categoria==='onomastico'?nombres:otros,n,x.ficha_principal)
 for(const [a,id] of Object.entries(alias))agregar(nombres,a,'onomastico/'+id)
 agregar(nombres,'Zera','onomastico/zohar')
 for(const p of escenas){
  const trozos=leer(p).split(/id="gn-(\d+)-(\d+)"/)
  for(let i=1;i<trozos.length;i+=3){
   const ref=trozos[i]+':'+trozos[i+1]
   if(versos[ref])throw Error(ref)
   versos[ref]=[...trozos[i+2].split(/<\/p>|<figure|<\/section>/)[0].matchAll(/<a [^>]+data-entry="(onomastico\/[^"]+)"[^>]*>(.*?)<\/a>/gs)].map(m=>[m[2].replace(/<[^>]*>/g,''),m[1]])
  }
 }
 if(vv.length!==1533||Object.keys(versos).length!==1533||new Set(vv.map(x=>x.source_label)).size!==1533)throw Error('Cobertura')
 const matriz=vv.map(v=>{
  const ref=v.chapter+':'+v.verse,links=versos[ref],tokens=v.text.match(/\p{L}[\p{L}\p{M}]*(?:[-‑][\p{L}\p{M}]+)*/gu)
  if(!links||!v.text||v.source_label!==ref.replace(':','-'))throw Error(ref)
  const candidatos=[],resto=[]
  for(const t of tokens){
   if(nombres[t]){candidatos.push(t);agregar(lemas,t,ref)}
   else if(/^\p{Lu}/u.test(t)){resto.push(t);agregar(formas,t,ref)}
  }
  for(const [t,k] of links)if(!v.text.includes(t)||!personas.some(x=>x.id===k))throw Error(ref+' '+t+' '+k)
  const pendientes=candidatos.slice()
  for(const [t,k] of links){
   const i=pendientes.findIndex(n=>t.split(/[\s,]+/).includes(n)&&nombres[n].includes(k))
   if(i<0)throw Error(ref+' '+t)
   pendientes.splice(i,1)
  }
  const sinEnlacePersonal=pendientes.map(n=>{
   let grupo='geografía'
   if(n==='Het')grupo='hijos de Het'
   else if(['asurim','leumim','letusim'].includes(n))grupo='descendientes de Dedán'
   else if(['Abraham','Isaac','Jacob','Esaú','José'].includes(n)||ref==='35:10')grupo='discurso divino'
   else if(n==='Timna'||(n==='Edom'&&ref==='36:43'))grupo='jefaturas'
   else if(n==='Israel'||(v.chapter===49&&n!=='Sidón'&&n!=='Canaán'&&n!=='Mamre'))grupo='colectivo o bendición'
   return [n,grupo]
  })
  return {ref,links,sinEnlacePersonal}
 })
 const sinEnlace=personas.filter(x=>!matriz.some(v=>v.links.some(([,k])=>k===x.id))).map(x=>x.id)
 const grupos={},enlaces=matriz.flatMap(v=>v.links)
 for(const [,g] of matriz.flatMap(v=>v.sinEnlacePersonal))grupos[g]=(grupos[g]||0)+1
 const resumen={versiculos:vv.length,capitulos:new Set(vv.map(v=>v.chapter)).size,escenas:escenas.length,enlaces:enlaces.length,conDestino:new Set(enlaces.map(x=>x[1])).size,grupos}
 const exclusiones={}
 for(const [t,refs] of Object.entries(formas)){
  let tipo='léxico común o inicio de enunciado'
  if(otros[t]||['Ararat','More','Ur','Astarot','Karnaim','Quiriataim','En-mispat','Valle','Salado','El-Elohe-Israel'].includes(t))tipo='otra categoría o parte de topónimo'
  if(['Dios','Señor','Espíritu','Altísimo','Juez','Pastor','Roca','Poderoso','Rey'].includes(t))tipo='título o denominación contextual'
  if(['Alva','Jetet','Ela','Pinón','Mibzar','Magdiel','Iram'].includes(t))tipo='jefatura P3'
  exclusiones[t]={tipo,refs}
 }
 const porFicha=personas.map(x=>({id:x.id,principal:x.ficha_principal,referencias:matriz.filter(v=>v.links.some(l=>l[1]===x.id)).map(v=>v.ref)}))
 return {resumen,sinEnlace,porFicha,matriz,exclusiones}
}

const resultado=cotejar(leer,escenas)
assert.deepEqual(resultado,JSON.parse(readFileSync(new URL('./ron01a.json',import.meta.url),'utf8')))
console.log(resultado.resumen)
