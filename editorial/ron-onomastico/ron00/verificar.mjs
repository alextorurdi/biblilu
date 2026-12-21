import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'

function inventario(leer,base){
 const json=p=>JSON.parse(leer(p)),dir='docs/apendices/onomastico/',g='docs/assets/genealogias/'
 const catalogo=json('data/entries.json').filter(x=>x.category==='onomastico')
 const reg=json('data/registro_maestro.json').entidades.filter(x=>x.categoria==='onomastico')
 const mod=json('docs/assets/entries.json'),e=json(g+'enlaces.json')
 const hojas=[...leer(g+'visor.html').split('<select id="sheet">')[1].split('</select>')[0].matchAll(/value="([^"]+)">([^<]+)/g)].map(m=>m.slice(1))
 const filas=[...leer(dir+'index.html').matchAll(/<a class="entry-row onomastico"[^>]+href="([^/]+)\/index.html"[^>]*>(.*?)<\/a>/gs)]
 const ids=catalogo.map(x=>x.id).sort(),igual=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
 for(const lista of [reg.map(x=>x.id),Object.keys(mod).filter(k=>k.startsWith('onomastico/')),filas.map(m=>'onomastico/'+m[1])]){
  if(new Set(ids).size!==325||!igual(ids,lista.sort()))throw Error('Cobertura')
 }
 const matriz=catalogo.map(x=>{
  const id=x.id,k=id.split('/')[1],r=reg.find(v=>v.id===id),m=mod[id],h=leer(dir+k+'/index.html')
  const secciones=[...h.matchAll(/<h2[^>]*>(.*?)<\/h2>/gs)].map(v=>v[1].replace(/<[^>]+>/g,'').trim())
  const persona=e.entry_to_person[k]||null,laminas=e.person_to_sheets[persona]||[]
  const marca=filas.find(v=>v[1]===k)[2].includes('genealogy-index-mark')
  const enlaces=[...h.matchAll(/genealogias\/index.html#persona=([^&"]+)&(?:amp;)?lamina=([^"]+)/g)].map(v=>v.slice(1))
  const pos=h.indexOf('class="genealogy-person-links"'),familia=h.indexOf('>Relaciones familiares</h2>')
  const lugar=pos<0?'sin bloque':familia>=0&&pos>familia&&!h.slice(familia,pos).includes('<h2')?'tras familia':r.es_remision?'remisión':'otro'
  const alertas=[]
  function comprobar(ok,n){if(!ok)alertas.push(n)}
  comprobar(r.ruta===dir+k+'/index.html','ruta')
  comprobar(r.titulo===x.title,'título maestro')
  comprobar(m.title===x.title,'título modal')
  comprobar(h.match(/<h1[^>]*>(.*?)<\/h1>/s)?.[1].replace(/<[^>]+>/g,'').trim()===x.title,'título HTML literal')
  comprobar(igual(r.menciones_registradas,x.mentions),'menciones maestro')
  comprobar(igual(m.mentions,x.mentions),'menciones modal')
  comprobar(m.body===x.body,'cuerpo modal literal')
  comprobar((r.genealogias?.persona_visor||null)===persona&&igual(r.genealogias?.laminas||[],laminas),'registro árbol')
  comprobar(!!persona===marca,'indicador')
  comprobar(igual(enlaces.map(v=>v.join('/')).sort(),laminas.map(l=>persona+'/'+l).sort()),'destinos árbol')
  comprobar(!persona||r.es_remision||lugar==='tras familia','posición árbol')
  comprobar(!r.es_remision||h.includes('/'+r.ficha_principal+'/index.html'),'destino remisión')
  return {id,nombre:x.name,principal:r.ficha_principal,remision:r.es_remision,menciones:x.mentions.length,fuentes:r.fuentes,secciones,persona,laminas,marca,enlaces,lugar,alertas}
 })
 const cuenta=f=>matriz.filter(f).length
 const refs=catalogo.flatMap(x=>x.mentions)
 const resumen={entradas:matriz.length,remisiones:cuenta(x=>x.remision),menciones:refs.length,conPrefijoGenesis:refs.filter(s=>/^(Gn|Génesis) /.test(s)).length,conPersona:cuenta(x=>x.persona),conMarca:cuenta(x=>x.marca),conEnlace:cuenta(x=>x.enlaces.length),trasFamilia:cuenta(x=>x.lugar==='tras familia'),conFamilia:cuenta(x=>x.secciones.includes('Relaciones familiares')),alertas:Object.fromEntries([...new Set(matriz.flatMap(x=>x.alertas))].map(a=>[a,cuenta(x=>x.alertas.includes(a))]))}
 return {base,resumen,hojas,matriz}
}

const base='324498f96d501d496434483ef412c3f367f8efef'
const leer=p=>execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:8*1024*1024})
const resultado=inventario(leer,base)
const visor=leer('docs/assets/genealogias/visor.html')
const i=visor.indexOf('<title id="titulo">Seir y los horeos</title>')
assert.ok(i>0)
const svg=visor.slice(visor.lastIndexOf('<svg',i),visor.indexOf('</svg>',i))
for(const x of resultado.matriz.filter(x=>x.alertas.includes('destinos árbol'))){
 assert.ok(svg.includes('data-person="'+x.persona+'"'))
 assert.deepEqual(x.laminas.filter(l=>!x.enlaces.some(([p,k])=>x.persona===p&&k===l)),['horeos'])
}
assert.deepEqual(resultado,JSON.parse(readFileSync(new URL('./matriz.json',import.meta.url),'utf8')))
console.log(resultado.resumen)
