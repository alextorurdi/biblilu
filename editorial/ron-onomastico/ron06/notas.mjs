// Reconstruye cada regreso según la obra citada y la escena de procedencia.
export function sincronizarNotas(html,paginas){
 const anclas=new Map(),notas=new Map()
 for(const [,id,h] of html.matchAll(/<article class="bib-item"[^>]* id="([^"]+)"[^>]*>([\s\S]*?)<\/article>/g)){
   anclas.set(id,id)
   for(const [,alias] of h.matchAll(/id="(ref-\d+)"/g))anclas.set(alias,id)
 }
 for(const [ruta,pagina] of Object.entries(paginas)){
   for(const [,n,cuerpo] of pagina.matchAll(/<li [^>]*id="fn-(\d+)"[^>]*>([\s\S]*?)<\/li>/g)){
     for(const [,ref] of cuerpo.matchAll(/bibliografia\/index.html#([^"]+)/g)){
       if(!anclas.has(ref))throw Error('Obra ausente '+ref)
       const clave=anclas.get(ref)+' '+ruta
       if(!notas.has(clave))notas.set(clave,[])
       notas.get(clave).push(Number(n))
     }
   }
 }
 let revisados=0,cambios=0
 const salida=html.replace(/<article class="bib-item"[^>]* id="([^"]+)"[^>]*>[\s\S]*?<\/article>/g,(art,id)=>
   art.replace(/href="\.\.\/(genesis\/[^/]+\/index\.html)#fn-(\d+)">([^<]+?nota )(\d+)<\/a>/g,(original,ruta,n,rotulo,num)=>{
     const destino=notas.get(id+' '+ruta)?.shift()
     if(!destino||n!==num||![0,1].includes(destino-Number(n)))throw Error(id+' '+ruta+' '+n)
     revisados++
     if(destino!==Number(n))cambios++
     return 'href="../'+ruta+'#fn-'+destino+'">'+rotulo+destino+'</a>'
   }))
 if(revisados!==99||[...notas.values()].some(x=>x.length))throw Error('Citas sin retorno')
 return {salida,revisados,cambios}
}
