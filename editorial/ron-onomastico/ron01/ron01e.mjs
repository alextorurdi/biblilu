import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { candidato01a } from './ron01b.mjs'
import { candidato01b } from './ron01c.mjs'
import { candidato01c } from './ron01d.mjs'
function candidato01d(leer){
 const o={},g='docs/assets/genealogias/',dir='docs/apendices/onomastico/',idx=dir+'index.html'
 const json=p=>JSON.parse(leer(p)),cat=json('data/entries.json'),reg=json('data/registro_maestro.json'),mod=json('docs/assets/entries.json'),nodos=json(g+'enlaces.json').entry_to_person
 const titulos={amrafael:'Amrafel',askenaz:'Asquenaz',fut:'Put',fares:'Pérez',zimram:'Zimrán',zara:'Zera (hijo de Judá)',zohar:'Zera (hijo de Simeón)','hezron-hijo-de-fares':'Hezrón (hijo de Pérez)'}
 const alias={abraham:['Abram'],sara:['Sarai'],eva:['Varona'],jacob:['Israel'],esau:['Edom'],benjamin:['Benoni'],jose:['Zafnat-panea'],kesed:['Kesed'],hadar:['Hadar'],amrafael:['Amrafael'],askenaz:['Askenaz'],fut:['Fut'],fares:['Fares'],zimram:['Zimram'],zohar:['Zohar','Zera'],zara:['Zara','Zera'],'hezron-hijo-de-fares':['Hezrón (hijo de Fares)']}
 let indice=leer(idx),visor=leer(g+'visor.html')
 const busqueda={}
 for(const [k,formas] of Object.entries(alias)){
  const id='onomastico/'+k,p=dir+k+'/index.html',x=cat.find(x=>x.id===id),r=reg.entidades.find(x=>x.id===id)
  const original=x.title,actual=titulos[k]||original
  const etiqueta='href="'+k+'/index.html"><strong>',pos=indice.indexOf(etiqueta),i=indice.lastIndexOf('data-search="',pos)+13
  if(pos<0||i<13)throw Error(k)
  indice=indice.slice(0,i)+[actual,...formas].join(' ').toLowerCase()+' '+indice.slice(i)
  r.variantes_aprobadas=[...new Set([...r.variantes_aprobadas,...formas])].filter(s=>s!==actual)
  if(nodos[k])busqueda[nodos[k]]=[...formas,actual]
  if(!titulos[k])continue
  if(!x.text.startsWith(original)||!indice.includes(etiqueta+original+'</strong>'))throw Error(k)
  x.text=actual+x.text.slice(original.length)
  x.name=x.title=r.nombre=r.titulo=mod[id].title=actual
  indice=indice.replace(etiqueta+original+'</strong>',etiqueta+actual+'</strong>')
  o[p]=leer(p).replace('<title>'+original+' ·','<title>'+actual+' ·').replace('<h1>'+original+'</h1>','<h1>'+actual+'</h1>')
  if(!o[p].includes('<h1>'+actual+'</h1>')||!o[p].includes('<title>'+actual+' ·'))throw Error(p)
 }
 const f=g+'familiares.json',familia=json(f)
 for(const [k,t] of Object.entries(titulos))familia[t]=k
 familia['Zera (hijo de Reuel)']='zera'
 familia['Zera (padre de Jobab)']='zera-padre-de-jobab'
 o[f]=JSON.stringify(familia,null,2)+'\n'
 o[idx]=indice
 const simeon=['jamin','jaquin','jemuel','ohad','simeon'],juda=['fares','juda','tamar']
 for(const x of cat.filter(x=>x.category==='onomastico')){
  const k=x.id.slice(11),p=dir+k+'/index.html'
  const revisar=t=>t.replace(/\b(?:Fut|Askenaz|Fares|Zimram|Zara|Zohar)\b/g,n=>({Fut:'Put',Askenaz:'Asquenaz',Fares:'Pérez',Zimram:'Zimrán',Zara:juda.includes(k)?'Zera':n,Zohar:simeon.includes(k)?'Zera':n})[n])
  const familia=t=>t.replace(/(Relaciones familiares(?:\.| ###) )(.+?)(?= (?:[A-ZÁÉÍÓÚ][^ .]* bíblicos|Etimología|Identificación|Variante textual|Referencias)\.|$)/s,(_,a,b)=>a+revisar(b))
  if(familia(x.body)===x.body)continue
  x.body=familia(x.body);x.text=familia(x.text);mod[x.id].body=familia(mod[x.id].body)
  o[p]=(o[p]??leer(p)).replace(/(<h2>Relaciones familiares<\/h2><p>)(.*?)(<\/p>)/s,(_,a,b,c)=>{
   let texto=revisar(b)
   if(simeon.includes(k)||juda.includes(k))texto=texto.replace(/\bZera\b/,'<a href="../'+(simeon.includes(k)?'zohar':'zara')+'/index.html">Zera</a>')
   return a+texto+c
  })
 }
 for(const [p,obj] of [['data/entries.json',cat],['data/registro_maestro.json',reg],['docs/assets/entries.json',mod]])o[p]=JSON.stringify(obj,null,2)+(leer(p).endsWith('\n')?'\n':'')
 visor=visor.replaceAll('Zimram','Zimrán').replaceAll('Fares','Pérez').replaceAll('Zara','Zera')
  .replace('Jaquín, Zohar</td>','Jaquín, Zera</td>').replaceAll('Zohar · Gn 46:10','Zera · Gn 46:10').replaceAll('>Zohar</text>','>Zera</text>')
  .replace('"id":"zohar","name":"Zohar"','"id":"zohar","name":"Zera (hijo de Simeón)"')
  .replace('"id":"zara","name":"Zera"','"id":"zara","name":"Zera (hijo de Judá)"')
  .replace('"id":"zera_r","name":"Zera"','"id":"zera_r","name":"Zera (hijo de Reuel)"')
  .replace('function search(all=false){','const variantesRON='+JSON.stringify(busqueda)+';\nfunction search(all=false){')
  .replace("normalize(n.name).includes(q)||(n.id==='hadar_i'&&'hadar'.includes(q))","[n.name,...(variantesRON[n.id]||[])].some(s=>normalize(s).includes(q))")
 if(!visor.includes('variantesRON[n.id]')||!visor.includes('Efrón y Zohar'))throw Error('visor')
 o[g+'visor.html']=visor
 return o
}
export { candidato01d }
function verificar(leer,escenas){
 const json=p=>JSON.parse(leer(p)),g='docs/assets/genealogias/',visor=leer(g+'visor.html')
 const reg=json('data/registro_maestro.json').entidades,cat=json('data/entries.json').filter(x=>x.category==='onomastico'),mod=json('docs/assets/entries.json')
 const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
 const nodos=JSON.parse(visor.match(/<script[^>]*id="data"[^>]*>(.*?)<\/script>/s)[1]).nodes,alias=JSON.parse(visor.match(/const variantesRON=(.*?);/)[1])
 const en=json(g+'enlaces.json'),indice=leer('docs/apendices/onomastico/index.html')
 const filas=Object.fromEntries([...indice.matchAll(/class="entry-row onomastico" data-search="([^"]*)" href="([^/]+)\/index.html"/g)].map(m=>[m[2],norm(m[1])]))
 if(cat.length!==325||Object.keys(filas).length!==325)throw Error('Cobertura')
 for(const x of cat){
  const r=reg.find(y=>y.id===x.id)
  if(x.title!==r.titulo||x.title!==mod[x.id].title||x.body!==mod[x.id].body)throw Error(x.id)
 }
 const pruebas=json('editorial/ron-onomastico/ron01/ron01d.json').actual.casos.flatMap(c=>c.destinos.map(x=>[c.forma,x.id]))
 pruebas.push(['Amrafael','amrafael'],['Askenaz','askenaz'],['Fut','fut'],['Fares','fares'],['Zimram','zimram'],['Zara','zara'],['Hezrón (hijo de Pérez)','hezron-hijo-de-fares'])
 const busquedas=pruebas.map(([q,k])=>{
  const n=nodos.find(x=>x.id===en.entry_to_person[k])
  const indice=filas[k].includes(norm(q)),arbol=n?[n.name,...(alias[n.id]||[])].some(s=>norm(s).includes(norm(q))):null
  if(!indice||arbol===false)throw Error(q+' '+k)
  return {q,k,indice,arbol}
 })
 const links=[]
 for(const p of escenas){
  const a=leer(p).split(/id="gn-(\d+)-(\d+)"/)
  for(let i=1;i<a.length;i+=3)for(const m of a[i+2].split(/<\/p>|<figure|<\/section>/)[0].matchAll(/<a [^>]+data-entry="([^"]+)"[^>]*>(.*?)<\/a>/gs)){
   if(!/^(onomastico|tribus|lugares)\//.test(m[1]))continue
   if(!m[0].includes('apendices/'+m[1]+'/index.html'))throw Error(m[1])
   links.push([a[i]+':'+a[i+1],m[1],m[2].replace(/<[^>]*>/g,'')])
  }
 }
 const cruces=leer('editorial/p3-reconciliacion-cruces-onomastico-lugares.md').split('\n').filter(l=>l.startsWith('| Gn ')).map(l=>{
  const [r,n,c,k]=l.split('|').slice(1,5).map(t=>t.trim().replaceAll('`',''))
  const hit=links.find(([ref,id,t])=>ref===r.slice(3)&&id===k&&t.includes(n))
  if(!hit)throw Error(r+' '+k)
  return hit
 })
 const polisemia={}
 for(const [ref,id,t] of links)(polisemia[t]??=[]).push([ref,id])
 for(const [t,f] of Object.entries(polisemia)){
  const cats=new Set(f.map(([,id])=>id.split('/')[0]))
  if(!cats.has('onomastico')||cats.size<2)delete polisemia[t]
 }
 const het=links.filter(x=>x[2].toLowerCase()==='hijos de het')
 if(het.length!==9||het.some(x=>x[1]!=='tribus/heteo')||cruces.length!==55)throw Error('HOM o P3')
 const compuestos=links.filter(([,id,t])=>id.startsWith('onomastico/')&&t.includes(' '))
 const contextos=links.filter(([r,id,t])=>['10:4','10:13','10:14','10:15','10:16','10:17','10:18','24:10','25:3','36:16','36:40','36:41','36:42','36:43'].includes(r)||r.startsWith('49:')||t.includes('Mamre')||t.includes('Seir')||t==='Ur de los caldeos')
 return {busquedas,cruces,polisemia,het,compuestos,contextos}
}
const cache=new Map(),cambios={}
function leer(p){
 if(p in cambios)return cambios[p]
 if(!cache.has(p))cache.set(p,execFileSync('git',['show','4c9ce0ba95bce3db0d0ca87a8d79705371f048a9:'+p],{encoding:'utf8',maxBuffer:8*1024*1024}))
 return cache.get(p)
}
for(const paso of [candidato01a,candidato01b,candidato01c,candidato01d])Object.assign(cambios,paso(leer))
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
const resultado=verificar(leer,escenas)
assert.deepEqual(resultado,JSON.parse(readFileSync(new URL('./ron01e.json',import.meta.url),'utf8')))
console.log(resultado.cruces.length,resultado.busquedas.length,resultado.compuestos.length)
