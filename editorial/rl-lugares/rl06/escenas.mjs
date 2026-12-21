// RL-06c. Verificar por defecto y aplicar a la base anterior con --escribir.
import { readFileSync, writeFileSync } from 'node:fs'
function escenas(original,nav,notas){
 const out={}, nuevo=notas.nueva, nums=new Map(notas.equivalencias.map(x=>[x.antes,x.despues]))
 const must=(v,m)=>{if(!v) throw Error(m)}
 const clean=s=>s.replace(/<sup class="fn-marker">.*?<\/sup>/gs,'').replace(/<[^>]+>/g,'')
 const numerar=(str,n)=>str.replace(/((?:fnref-|fn-|Nota |data-note="|value="|<b>|">))(\d+)(?=["<-])/g,(m,p,k)=>+k===n?p+nums.get(n):m)
 for(const [path,html] of Object.entries(original)){
   let s=html.replace(/<sup class="fn-marker">.*?<\/sup>/gs,m=>numerar(m,+m.match(/data-note="(\d+)"/)[1]))
     .replace(/<li id="fn-(\d+)"[^>]*><b>\d+<\/b>/g,(m,n)=>numerar(m,+n))
     .replace(/href="#fnref-(\d+)/g,(_,n)=>'href="#fnref-'+nums.get(+n))
   for(const a of nav.ajustes){
     const ref=a.ref.slice(3),tag='id="gn-'+ref.replace(':','-')+'"'
     const i=s.indexOf(tag)
     if(i<0)continue
     const j=s.indexOf('id="gn-',i+tag.length), end=j<0?s.indexOf('</article>',i):j
     let seg=s.slice(i,end<0?s.length:end),prior=seg
     const [offset,label,id]=a.despues
     if(a.antes){
       const [pos,old,k]=a.antes
       let found=0
       seg=seg.replace(/<a [^>]+>([^<>]+)<\/a>/g,(m,t)=>{
         if(t!==old||!m.includes('data-entry="'+k+'"')||m.includes('data-inicio=')&&!m.includes('data-inicio="'+pos+'"'))return m
         found++;return '@@RL@@'
       })
       must(found===1,a.ref+' previo '+found)
     }
     const find=a.antes?label.replace(a.antes[1],'@@RL@@'):label
     const at=seg.indexOf(find,seg.indexOf('</a>')+4)
     must(at>=0 && seg.lastIndexOf('<',at)<seg.lastIndexOf('>',at),a.ref+' '+find)
     const clase=(+ref.split(':')[0]<25?'entry-link term ':'term p6-entity ')+id.split('/')[0]
     const link='<a class="'+clase+'" data-entry="'+id+'" data-inicio="'+offset+'" data-ref="'+ref+'" href="../../apendices/'+id+'/index.html">'+label+'</a>'
     seg=seg.slice(0,at)+link+seg.slice(at+find.length)
     must(clean(seg)===clean(prior)&&!seg.includes('@@RL@@'),a.ref+' texto')
     s=s.slice(0,i)+seg+s.slice(i+prior.length)
   }
   if(s.includes('id="gn-10-11"')){
     const t=nuevo.texto.replace(nuevo.enlace,'<a class="entry-link term lugares" data-entry="'+nuevo.destino+'" href="../../apendices/'+nuevo.destino+'/index.html">'+nuevo.enlace+'</a>')
     s=s.replace('amplias calles,','amplias calles<sup class="fn-marker"><a aria-label="Nota 70" class="fn-link" data-note="70" href="#fn-70" id="fnref-70">70</a></sup>,')
        .replace('<li id="fn-71"','<li id="fn-70" value="70"><b>70</b><div>'+t+' <a aria-label="Volver al versículo" href="#fnref-70">↩</a></div></li><li id="fn-71"')
   }
   must(clean(html.split('class="genesis-notes notes"')[0])===clean(s.split('class="genesis-notes notes"')[0]),path)
   out[path]=s
 }
 return out
}
function validar(out,nav,notas){
const equal=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(JSON.stringify([a,b]).slice(0,200))}
let links=[],calls=[],ids=[]
for(const [path,s] of Object.entries(out)){
 const all=[...s.matchAll(/id="(fn(?:ref)?-[\d-]+)"/g)].map(m=>m[1])
 equal(all.length,new Set(all).size)
 for(let [,id] of s.matchAll(/href="#(fn(?:ref)?-[\d-]+)"/g))if(!all.includes(id))throw Error(path+id)
 for(let [,id,val,num] of s.matchAll(/<li id="fn-(\d+)"(?: value="(\d+)")?><b>(\d+)<\/b>/g)){equal(id,num);if(val)equal(val,num);ids.push(+id)}
 const text=s.split('class="genesis-notes notes"')[0]
 let ref
 for(const m of text.matchAll(/id="gn-(\d+)-(\d+)"|<a [^>]*data-entry="(lugares\/[^"]+)"[^>]*>(.*?)<\/a>|<sup class="fn-marker">(.+?)<\/sup>/gs)){
 if(m[1])ref='Gn '+m[1]+':'+m[2]
 else if(m[3])links.push([ref,m[3],m[4].replace(/<[^>]+>/g,"")])
 else {let a=m[5],n=+a.match(/data-note="(\d+)"/)[1];for(const k of ['href="#fn-'+n+'"','aria-label="Nota '+n+'"','>'+n+'</a>'])if(!a.includes(k))throw Error(a);calls.push([ref,n])}
 }
}
equal(ids.sort((a,b)=>a-b),Array.from({length:265},(_,i)=>i+1))
equal(calls.sort(),[...notas.equivalencias.flatMap(r=>r.llamadas.map(ref=>[ref,r.despues])),['Gn 10:11',70]].sort())
let expected=Object.entries(nav.retornos).flatMap(([k,rs])=>rs.flatMap(r=>r.entrada_texto.map(([,label])=>[r.ref,k,label])))
const diff=(a,b)=>{let copy=[...b];return a.filter(m=>{let i=copy.findIndex(x=>JSON.stringify(m)===JSON.stringify(x));if(i<0)return true;copy.splice(i,1);return false})}
equal(diff(links,expected),[]);equal(diff(expected,links),[])
return {notas:ids.length,llamadas:calls.length,enlaces:links.length}
}
const url=path=>new URL('../../../'+path,import.meta.url)
const leer=path=>readFileSync(url(path),'utf8').replace(/\r\n/g,'\n')
const rutas=new Set(Array.from(leer('docs/genesis/index.html').matchAll(/href="([\d-]+\/index.html)"/g),m=>'docs/genesis/'+m[1]))
if(rutas.size!==34)throw Error('Escenas')
const matriz=n=>JSON.parse(leer('editorial/rl-lugares/rl05/'+n+'.json'))
const nav=matriz('navegacion'), notas=matriz('notas')
const base=Object.fromEntries([...rutas].map(path=>[path,leer(path)]))
const hecho=base['docs/genesis/10/index.html'].includes('data-entry="lugares/rehoboot"')
const resultado=hecho?base:escenas(base,nav,notas)
const control=validar(resultado,nav,notas)
for(const [path,s] of Object.entries(resultado)){
 const ids=new Set(Array.from(s.matchAll(/id="(fnref-[\d-]+)"/g),m=>m[1]))
 for(const [,id] of s.matchAll(/href="#(fnref-[\d-]+)"/g)) if(!ids.delete(id))throw Error(path+' '+id)
 if(ids.size)throw Error(path+' sin retorno')
}
const diez=resultado['docs/genesis/10/index.html']
if(!diez.includes('amplias calles<sup class="fn-marker"><a aria-label="Nota 70"')||!diez.includes('data-entry="lugares/rehoboot"'))throw Error('Nota 70')
if(!hecho){
 if(!process.argv.includes('--escribir'))throw Error('Pendiente de integrar')
 for(const [path,s] of Object.entries(resultado))if(s!==base[path])writeFileSync(url(path),s)
}
console.log(JSON.stringify(control))
