import {readFileSync,writeFileSync} from 'node:fs'
function sincronizar(leer){
 const json=p=>JSON.parse(leer(p))
 const master=json('data/registro_maestro.json')
 const registros=json('data/entries.json').filter(e=>e.category==='lugares')
 const modales=json('docs/assets/entries.json')
 const atlas=json('editorial/rl-lugares/cartografia/rl04f/integracion.json')
 const mapas=json('docs/assets/mapas/catalogo.json')
 const otros=JSON.stringify(master.entidades.filter(e=>e.categoria!=='lugares'))
 const exigir=(ok,k)=>{if(!ok)throw Error(k)}
 master.entidades=master.entidades.filter(e=>e.id!=='lugares/tigris')
 const ids=new Set(master.entidades.map(e=>e.id))
 const locales=master.entidades.filter(e=>e.categoria==='lugares')
 exigir(ids.size===master.entidades.length&&locales.length===106&&registros.length===106,'Cobertura')
 for(const e of locales){
   const f=registros.find(x=>x.id===e.id),m=modales[e.id],a=atlas.registros.find(x=>x.id===e.id)
   exigir(f.title===a.titulo&&m.title===a.titulo&&JSON.stringify(f.mentions)===JSON.stringify(m.mentions),e.id)
   e.nombre=f.name;e.titulo=f.title;e.ficha_principal=a.principal;e.es_remision=a.id!==a.principal
   e.remisiones_entrantes=atlas.registros.filter(r=>r.principal===a.id&&r.id!==a.id).map(r=>r.id)
   e.variantes_aprobadas=f.variants||a.variantes
   e.menciones_registradas=f.mentions
   e.relaciones_fichas=[...new Set(Array.from(leer(e.ruta).matchAll(/href="\.\.\/\.\.\/\.\.\/apendices\/([^"#]+)\/index.html"/g),x=>x[1]))]
   exigir(e.relaciones_fichas.every(id=>ids.has(id)),e.id)
   e.mapas=mapas.flatMap(m=>m.labels.filter(q=>q.entries.includes(e.id)).map(q=>({mapa:m.id,escena:m.scene,rotulo:q.label})))
   e.fuentes=[...new Set([...e.fuentes,'data/entries.json','editorial/rl-lugares/cartografia/rl04f/integracion.json','editorial/rl-lugares/rl05/menciones.json'])]
 }
 for(const r of master.relaciones_cartograficas_contextuales)if(r.id==='lugares/encina-de-more')r.representacion='Entorno de Siquem sin punto propio en el atlas.'
 const total=master.totales
 total.rutas_registradas=master.entidades.length
 total.remisiones=master.entidades.filter(e=>e.es_remision).length
 total.fichas_principales=total.rutas_registradas-total.remisiones
 total.entradas_con_menciones=master.entidades.filter(e=>e.menciones_registradas.length).length
 total.por_categoria.lugares=locales.length
 exigir(Object.values(total.por_categoria).reduce((a,b)=>a+b,0)===total.rutas_registradas,'Totales')
 exigir(locales.flatMap(e=>e.menciones_registradas).length===387,'Menciones')
 exigir(JSON.stringify(master.entidades.filter(e=>e.categoria!=='lugares'))===otros,'Otros apéndices')
 return JSON.stringify(master,null,2)+'\n'
}
const ruta=p=>new URL('../../../'+p,import.meta.url)
const leer=p=>readFileSync(ruta(p),'utf8').replace(/\r\n/g,'\n')
const salida=sincronizar(leer), archivo='data/registro_maestro.json'
if(salida!==leer(archivo)){
 if(!process.argv.includes('--escribir'))throw Error('Registro sin sincronizar')
 writeFileSync(ruta(archivo),salida)
}
console.log(JSON.parse(salida).totales)
