import { consolidar } from '../ron04/ron04d.mjs'
import { prepararEscenas } from './ron05b.mjs'
import { ajustarFuentes, actualizarBibliografia } from './ron05d.mjs'

export function integrar(leer){
 const exigir=(ok,msg)=>{if(!ok)throw Error(msg)}
 const json=p=>JSON.parse(leer(p)), base='editorial/ron-onomastico/', j=p=>json(base+p)
 const a=j('ron03/consolidacion/indice.json').lotes.flatMap(x=>j('ron03/'+x.archivo).fichas)
 const v=consolidar(leer('docs/assets/genealogias/visor.html'),json('docs/assets/genealogias/enlaces.json'),j('ron01/ron01g.json').fichas,a)
 const originales=Object.fromEntries([...new Set(a.flatMap(f=>f.enlaces.map(e=>e.split('#')[0])))].map(p=>[p,leer('docs/'+p)]))
 const {paginas,css}=prepararEscenas(originales,leer('docs/assets/style.css'))
 const link=(slug,n)=>'<a class="term p6-entity onomastico" data-entry="onomastico/'+slug+'" href="../../apendices/onomastico/'+slug+'/index.html">'+n+'</a>'
 for(const [p,original,rx] of [
   ['35','Tu nombre es Jacob, pero ya no te llamarás Jacob. Tu nombre será Israel',/Jacob|Israel/g],
   ['45-4','¡Jacob, Jacob!',/Jacob/g],
   ['25','fueron los asurim, letusim y leumim.',/asurim|letusim|leumim/g]
 ]){
   const ruta='genesis/'+p+'/index.html',h=paginas[ruta]
   exigir(h.split(original).length===2,ruta)
   paginas[ruta]=h.replace(original,()=>original.replace(rx,n=>link(p==='25'?n:'jacob',n)))
 }
 const fichas=ajustarFuentes(v.fichas).map(f=>{
   if(!['onomastico/asurim','onomastico/letusim','onomastico/leumim'].includes(f.id))return f
   exigir(!f.enlaces.length&&f.menciones.join()==='Gn 25:3',f.id)
   return {...f,enlaces:['genesis/25/index.html#gn-25-3'],retornos:1}
 })
 const porId=new Map(fichas.map(f=>[f.id,f])),planes=j('ron05/ron05d.json').propuesta
 let altas=0,bajas=0,obras=0
 const anterior=actualizarBibliografia(leer('docs/bibliografia/index.html'),fichas)
 const bibliografia=anterior.replace(/<article class="bib-item"[^>]* id="([^"]+)"[^>]*>[\s\S]*?<\/article>/g,(art,k)=>{
   const plan=planes[k]
   if(!plan)return art
   obras++
   let pendientes=plan.add.slice()
   const result=art.replace(/<details class="bib-uses"><summary>(.*?)<\/summary><ul>(.*?)<\/ul><\/details>/gs,(bloque,titulo,lista)=>{
     if(!lista.includes('/onomastico/'))return bloque
     const items=lista.match(/<li>.*?<\/li>/gs)||[]
     exigir(items.join('')===lista,k)
     const quedan=items.filter(s=>{
       if(!plan.drop.some(id=>s.includes('/'+id+'/index.html')))return true
       bajas++
       return false
     })
     for(const id of pendientes){
       exigir(!art.includes('/'+id+'/index.html')&&porId.has(id),id)
       quedan.push('<li><a href="../apendices/'+id+'/index.html">'+porId.get(id).titulo+'</a></li>')
       altas++
     }
     if(pendientes.length)quedan.sort((a,b)=>a.replace(/<[^>]*>/g,'').localeCompare(b.replace(/<[^>]*>/g,''),'es'))
     pendientes=[]
     if(!quedan.length)return ''
     return '<details class="bib-uses"><summary>'+titulo.replace(/· \d+/,'· '+quedan.length)+'</summary><ul>'+quedan.join('')+'</ul></details>'
   })
   exigir(!pendientes.length&&plan.drop.every(id=>!result.includes('/'+id+'/index.html')),k)
   return result
 })
 exigir(altas===39&&bajas===53&&obras===18,'Sincronización bibliográfica')
 const anclas=new Set(),texto=h=>h.replace(/<[^>]*>/g,'')
 let enlaces=0,retornos=0
 for(const [p,h] of Object.entries(paginas)){
   exigir(texto(h)===texto(originales[p]),p)
   for(const z of h.matchAll(/id="(gn-\d+-\d+)"/g)){
     const e=p+'#'+z[1],s=h.slice(z.index+z[0].length).split('id="gn-')[0].split('</p>')[0]
     exigir(!anclas.has(e),e)
     anclas.add(e)
     for(const m of s.matchAll(/<a\b[^>]*data-entry="(onomastico\/[^"]+)"[^>]*>([\s\S]*?)<\/a>/g)){
       exigir(porId.get(m[1])?.enlaces.includes(e)&&m[0].includes('/'+m[1]+'/index.html')&&!m[2].includes('<a '),e)
       enlaces++
     }
     if(z[1]==='gn-36-40')exigir(s.includes('Timna, Alva')&&!s.includes('onomastico/timna'),e)
   }
 }
 for(const f of fichas){
   exigir(f.enlaces.length===f.retornos&&new Set(f.enlaces).size===f.retornos,f.id)
   for(const e of f.enlaces){exigir(anclas.has(e),e);retornos++}
 }
 exigir(enlaces===2021&&anclas.size===1533&&retornos===1984,'Recuento de Génesis')
 const articulos=new Map([...bibliografia.matchAll(/<article class="bib-item"[^>]* id="([^"]+)"[^>]*>([\s\S]*?)<\/article>/g)].map(m=>[m[1],m[2]]))
 exigir(articulos.size===339,'Obras')
 for(const [k,{add}] of Object.entries(planes))for(const id of add)exigir(articulos.get(k).split('/'+id+'/index.html').length===2,k+id)
 for(const f of fichas)for(const s of f.fuentes||[])for(const m of s.matchAll(/bibliografia\/index.html#([-\w]+)/g))exigir(articulos.get(m[1])?.includes('/'+f.id+'/index.html'),f.id)
 return {...v,fichas,paginas,css,bibliografia,control:{altas,bajas,obras,enlaces,retornos,versiculos:anclas.size}}
}
