import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { candidato01a } from './ron01b.mjs'
const cache=new Map()
function leer(p){
 if(!cache.has(p))cache.set(p,execFileSync('git',['show','386731a7384f785dcbd9582875336cc0b2b3abf0:'+p],{encoding:'utf8',maxBuffer:8*1024*1024}))
 return cache.get(p)
}
function candidato01b(leer){
 const cambios={},visor='docs/assets/genealogias/visor.html',g=JSON.parse(leer('docs/assets/genealogias/enlaces.json'))
 const ruta=k=>'docs/apendices/onomastico/'+k+'/index.html'
 const colectivos=['quitim','dodanim','ludim','anamim','lehabim','naftuhim','patrusim','casluhim','caftorim']
 for(const [k,n,slug] of [['efron','Zohar','zohar-heteo'],['jobab-rey-de-edom','Zera','zera-padre-de-jobab']]){
  const p=ruta(k)
  cambios[p]=leer(p).replace(/(<h2>Relaciones familiares<\/h2><p>)(.*?)(<\/p>)/s,(_,a,t,b)=>a+t.replace(n,'<a href="../'+slug+'/index.html">'+n+'</a>')+b)
  if(!cambios[p].includes('href="../'+slug+'/index.html"')||!leer(ruta(slug)).includes('<h1>'))throw Error(k)
 }
 for(const k of colectivos){
  const p=ruta(k),hojas=g.person_to_sheets[k]
  if(g.person_to_entry[k]||!hojas.includes('general')||hojas.length!==2)throw Error(k)
  const links=hojas.map(l=>'<a class="genealogy-person-link" href="../../../apendices/genealogias/index.html#persona='+k+'&amp;lamina='+l+'">'+(l==='general'?'Árbol general':'Lámina '+l)+' ↗</a>').join('')
  const bloque='<div class="genealogy-person-links"><strong>Árboles genealógicos</strong><p>El árbol representa este nombre como un grupo dentro de la genealogía de '+(hojas.includes('03')?'Javán':'Mizraim')+'.</p>'+links+'</div>'
  cambios[p]=leer(p).replace(/<h2>Relaciones familiares<\/h2><p>.*?<\/p>/s,t=>t+bloque)
  if(!cambios[p].includes(bloque))throw Error(p)
 }
 const html=leer(visor)
 const nuevo=html.replace('Massa, Hadar, Tema','Massa, Hadad, Tema')
  .replaceAll('Hadar · Gn 25:12–16','Hadad (hijo de Ismael) · Gn 25:12–16')
  .replaceAll('>Hadar</text>','>Hadad</text>')
  .replace('"id":"hadar_i","name":"Hadar"','"id":"hadar_i","name":"Hadad (hijo de Ismael)"')
  .replace('normalize(n.name).includes(q)',"normalize(n.name).includes(q)||(n.id==='hadar_i'&&'hadar'.includes(q))")
  .replace('const entrySlug=personToEntry[id];','const colectivo='+JSON.stringify(colectivos)+'.includes(id);\nconst entrySlug=personToEntry[id]||(colectivo?id:null);')
  .replace("a.textContent='Consultar ficha en el Onomástico ↗';","a.textContent=colectivo?'Consultar el nombre colectivo en el Onomástico ↗':'Consultar ficha en el Onomástico ↗';")
 if((nuevo.match(/>Hadad<\/text>/g)||[]).length!==2||!nuevo.includes('Hadar y Mehetabel')||!nuevo.includes("n.id==='hadar_i'")||!nuevo.includes('colectivo?id:null'))throw Error('Visor')
 cambios[visor]=nuevo
 return cambios
}
export { candidato01b }
function control(leer,escenas,reglas){
 const json=p=>JSON.parse(leer(p))
 const biblia=new Map(['1_24','25_50'].flatMap(t=>json('data/genesis_'+t+'_bes.json')).map(v=>[v.chapter+':'+v.verse,v.text]))
 const tabla=json('data/registro_maestro.json').entidades.filter(x=>x.categoria==='onomastico')
 const nodos=json('docs/assets/genealogias/enlaces.json').entry_to_person
 const fichas=reglas.split('\n').map(l=>{
  const [id,...rangos]=l.split(' '),x=tabla.find(x=>x.id==='onomastico/'+id)
  const refs=rangos.flatMap(s=>{const [c,v]=s.split(':');return v.split(',').map(n=>c+':'+n)})
  return {id,nombre:x.nombre,persona:nodos[id]||null,refs,apariciones:[]}
 })
 const porId=new Map(fichas.map(f=>[f.id,f]))
 const vistos=new Set()
 for(const path of escenas){
  const trozos=leer(path).split(/id="gn-(\d+)-(\d+)"/)
  for(let i=1;i<trozos.length;i+=3){
   const ref=trozos[i]+':'+trozos[i+1]
   if(!biblia.has(ref)||vistos.has(ref))throw Error(ref)
   vistos.add(ref)
   const texto=trozos[i+2].split(/<\/p>|<figure|<\/section>/)[0]
   for(const m of texto.matchAll(/<a [^>]+data-entry="onomastico\/([^"]+)"[^>]*>(.*?)<\/a>/gs)){
    const f=porId.get(m[1]);if(!f)continue
    const literal=m[2].replace(/<[^>]*>/g,'')
    if(!m[0].includes('href="../../apendices/onomastico/'+f.id+'/index.html"')||!biblia.get(ref).includes(literal))throw Error(ref+' '+f.id)
    f.apariciones.push({ref,literal,orden:m.index})
   }
  }
 }
 if(vistos.size!==1533)throw Error('Cobertura')
 const errores=[]
 for(const f of fichas){
  const a=[...new Set(f.apariciones.map(x=>x.ref))]
  if(a.sort().join()!==[...f.refs].sort().join())errores.push([f.id,a])
  for(const r of f.refs)if(!tabla.find(x=>x.id==='onomastico/'+f.id).menciones_registradas.some(v=>v==='Gn '+r||v==='Génesis '+r))errores.push([f.id,r])
 }
 if(porId.get('seba-i').apariciones[0].orden>=porId.get('seba-ii').apariciones[0].orden)throw Error('Orden Seba')
 const resumen=lista=>({fichas:lista.length,pares:lista.flatMap(x=>x.refs).length,versiculos:new Set(lista.flatMap(x=>x.refs)).size,enlaces:lista.flatMap(x=>x.apariciones).length})
 return {nucleo:resumen(fichas.slice(0,51)),ampliado:resumen(fichas),errores,fichas}
}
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
const reglas=`ada 4:19,20,23
ada-mujer-de-esau 36:2,4,10,12,16
ana-hijo-de-seir 36:20,29
ana-hijo-de-zibeon 36:2,14,18,24,25
aram-i 10:22,23
aram-ii 22:21
basemat-hija-de-elon 26:34
basemat-hija-de-ismael 36:3,4,10,13,17
bela 46:21
bela-rey-de-edom 36:32,33
dedan 10:7
dedan-hijo-de-jocsan 25:3
dison-hijo-de-ana 36:25
dison-hijo-de-seir 36:21,26,30
elon 46:14
elon-padre-de-basemat 26:34 36:2
enoc-i 4:17,18
enoc-ii 5:18,19,21,22,23,24
hadad-rey-de-edom 36:35,36
hadar 25:15
hanoc-hijo-de-madian 25:4
hanoc-hijo-de-ruben 46:9
havila-i 10:7
havila-ii 10:29
heber 10:21,24,25 11:14,15,16,17
heber-hijo-de-beria 46:17
hezron-hijo-de-fares 46:12
hezron-hijo-de-ruben 46:9
jobab 10:29
jobab-rey-de-edom 36:33,34
lamec-i 4:18,19,23,24
lamec-ii 5:25,26,28,30,31
nacor-i 11:22,23,24,25
nacor-ii 11:26,27,29 22:20,23,24 24:15,24,47 29:5 31:53
saul 46:10
saul-rey-de-edom 36:37,38
seba-hijo-de-jocsan 25:3
seba-i 10:7
seba-ii 10:7
seba-iii 10:28
sua 25:2
sua-suegro-de-juda 38:2,12
timna-concubina-de-elifaz 36:12
timna-hija-de-seir 36:22
uz-hijo-de-disan 36:28
uz-i 10:23
uz-ii 22:21
zera 36:13,17
zera-padre-de-jobab 36:33
zohar 46:10
zohar-heteo 23:8 25:9
hadar-rey-de-edom 36:39
zara 38:30 46:12
fares 38:29 46:12
aholibama-mujer-de-esau 36:2,5,14,18,25,41
judit-hija-de-beeri 26:34
mahalat-hija-de-ismael 28:9`
const cambios={...candidato01a(leer),...candidato01b(leer)}
const visor=cambios['docs/assets/genealogias/visor.html']
for(const m of visor.matchAll(/<script([^>]*)>(.*?)<\/script>/gs)){
 if(m[1].includes('application/json'))JSON.parse(m[2])
 else new Function(m[2])
}
const resultado=control(p=>cambios[p]??leer(p),escenas,reglas)
assert.deepEqual(resultado.errores,[])
assert.deepEqual(resultado,JSON.parse(readFileSync(new URL('./ron01c.json',import.meta.url),'utf8')))
console.log(resultado.nucleo,resultado.ampliado)
