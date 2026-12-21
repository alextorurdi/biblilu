import { readFileSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'
function parse(corpus,lexico){
 const lex={},vs={}
 for(const m of lexico.matchAll(/<entry id="H(\d+)">([\s\S]*?)<\/entry>/g)){
 const w=m[2].match(/<w [^>]*xlit="([^"]*)"[^>]*>([^<]*)<\/w>/)
 if(w)lex[m[1]]=[w[2],w[1],m[2].match(/<usage>(.*?)<\/usage>/)?.[1].replace(/<[^>]+>/g,'').slice(0,23)]
 }
 for(const v of corpus.matchAll(/<verse osisID="Gen\.(\d+)\.(\d+)">([\s\S]*?)<\/verse>/g)){
 const r=v[1]+':'+v[2];vs[r]=[]
 for(const w of v[3].matchAll(/<w lemma="([^"]+)"[^>]*morph="([^"]+)"[^>]*>([^<]*)<\/w>/g)){
 const h=w[1].match(/\d+/)?.[0]
 if(h)vs[r].push([h,w[3].split('/').at(-1).replace(/[\u0591-\u05af\u05bd\u05bf\u05c0\u05c4\u05c5]/g,'').normalize('NFC'),w[2]])
 }
 }
 return {lex,vs}
}
function comprobar(datos,cat,corpus,lexico){
 const {lex,vs}=parse(corpus,lexico)
 const {fichas,alternativos}=datos
 const norm=t=>t.normalize('NFD').replace(/\p{M}/gu,'').replace(/[ʾʿ\s-]/gu,'').replaceAll('ə','e').toLowerCase()
 const ok=(v,k)=>{if(!v)throw Error(k)}
 ok(Object.keys(vs).length===1533&&Object.keys(lex).length===8674,'Fuentes')
 ok(fichas.length===325&&cat.length===325&&new Set(fichas.map(x=>x.id)).size===325,'Cobertura')
 const grupos=new Map(),clave=new Map()
 for(const x of [...fichas,...alternativos]){
  const h=x.codigo.slice(1),t=x.transliteracion
  ok(cat.some(y=>y.id===x.id)&&lex[h][0].normalize('NFC')===x.lema,x.id)
  const formas=vs[x.referencia].filter(v=>v[0]===h).map(v=>v[1])
  ok(formas.length&&JSON.stringify(formas)===JSON.stringify(x.testimonio),x.id)
  ok(x.forma===x.lema||formas.includes(x.forma),x.id)
  ok(t&&t===t.normalize('NFC')&&t===t.toLowerCase()&&norm(t),x.id)
  if(!x.tipo)continue
  if(!grupos.has(t))grupos.set(t,[])
  grupos.get(t).push(x.id)
  if(!clave.has(norm(t)))clave.set(norm(t),[])
  clave.get(norm(t)).push(x.id)
 }
 ok(fichas.find(x=>x.id==='onomastico/timna-hija-de-seir').nombre==='Timna (hija de Seir)','Timna')
 ok(vs['36:26'].some(x=>x[0]==='1789'),'Gn 36:26')
 const col=m=>Object.fromEntries([...m].filter(([,v])=>v.length>1))
 return {fichas:fichas.length,alternativos:alternativos.length,referencias:new Set(fichas.map(x=>x.referencia)).size,lemas:new Set(fichas.map(x=>x.codigo)).size,formas:grupos.size,conHebreoPrevio:fichas.filter(x=>x.hebreoPrevio.length).length,coincidencias:col(grupos),busquedaSimplificada:col(clave)}
}
const leer=p=>JSON.parse(readFileSync(new URL(p,import.meta.url),'utf8'))
const datos=leer('ron01f.json')
async function fuente(k,ruta){
 const f=datos.fuentes[k]
 let b
 if(ruta)b=readFileSync(ruta)
 else {
  const r=await fetch('https://raw.githubusercontent.com/'+f.repo+'/'+f.commit+'/'+f.path)
  if(!r.ok)throw Error('HTTP '+r.status+' '+k)
  b=Buffer.from(await r.arrayBuffer())
 }
 assert.equal(createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex'),f.blob)
 return b.toString('utf8')
}
const cat=JSON.parse(execFileSync('git',['show',datos.base+':data/entries.json'],{maxBuffer:8000000,encoding:'utf8'})).filter(x=>x.category==='onomastico')
const [corpus,lexico]=await Promise.all([fuente('corpus',process.argv[2]),fuente('lexico',process.argv[3])])
const control=comprobar(datos,cat,corpus,lexico)
assert.deepEqual(control,leer('ron01f-control.json'))
console.log(control.fichas,control.formas,control.referencias)
