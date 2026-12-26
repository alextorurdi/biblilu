import { readFileSync,writeFileSync,mkdirSync } from 'node:fs'
import { dirname,resolve } from 'node:path'
import { construir, comprobar } from './ron06a.mjs'
const leer=p=>readFileSync(p,'utf8')
const lote=construir(leer)
const stats=comprobar(leer,lote)
const copia=construir(leer).out
for(const [p,s] of Object.entries(lote.out))if(copia[p]!==s)throw Error('Generación no reproducible '+p)
console.log(stats)
if(process.argv.includes('--exportar')){
 const destino=resolve('editorial/ron-onomastico/ron06/candidato')
 for(const [p,s] of Object.entries(lote.out)){
   if(!/^(docs|data)\//.test(p)||p.includes('..'))throw Error(p)
   const ruta=resolve(destino,p)
   mkdirSync(dirname(ruta),{recursive:true})
   writeFileSync(ruta,s)
 }
}
