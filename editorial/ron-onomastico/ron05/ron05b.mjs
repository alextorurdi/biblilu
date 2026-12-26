// Entrada y salida en memoria. Las claves de paginas son rutas relativas a docs/.
const cambios=[
  [
    "genesis/25-19/index.html#gn-26-3",
    "onomastico/abraham",
    "Abraham"
  ],
  [
    "genesis/25-19/index.html#gn-26-5",
    "onomastico/abraham",
    "Abraham"
  ],
  [
    "genesis/25-19/index.html#gn-26-24",
    "onomastico/abraham",
    "Abraham"
  ],
  [
    "genesis/27-41/index.html#gn-28-13",
    "onomastico/abraham",
    "Abraham"
  ],
  [
    "genesis/35/index.html#gn-35-12",
    "onomastico/abraham",
    "Abraham"
  ],
  [
    "genesis/27-41/index.html#gn-28-13",
    "onomastico/isaac",
    "Isaac"
  ],
  [
    "genesis/35/index.html#gn-35-12",
    "onomastico/isaac",
    "Isaac"
  ],
  [
    "genesis/20/index.html#gn-23-8",
    "onomastico/zohar-heteo",
    "Zohar"
  ],
  [
    "genesis/30-25/index.html#gn-31-24",
    "onomastico/jacob",
    "Jacob"
  ],
  [
    "genesis/30-25/index.html#gn-31-29",
    "onomastico/jacob",
    "Jacob"
  ],
  [
    "genesis/45-4/index.html#gn-46-4",
    "onomastico/jose",
    "José"
  ],
  [
    "genesis/35/index.html#gn-35-1",
    "onomastico/esau",
    "Esaú"
  ]
]
export function prepararEscenas(paginas, css) {
  const salida={...paginas}
  const texto=h=>h.replace(/<[^>]*>/g,'')
  let enlaces=0
  for(const [e,id,nombre] of cambios){
    const [p,v]=e.split('#'), h=salida[p], pos=h.indexOf('id="'+v+'"'), inicio=pos+v.length+5
    if(pos<0) throw Error(e)
    const fin=h.indexOf('</p>',inicio)
    if(fin<0) throw Error(p)
    const tramo=h.slice(inicio,fin).split('id="gn-')[0]
    if(tramo.includes('data-entry="'+id+'"')) throw Error('Ya aplicado '+e)
    let nuevo
    if(id==='onomastico/zohar-heteo'){
      nuevo=tramo.replace('data-entry="onomastico/zohar"','data-entry="'+id+'"')
        .replace('/onomastico/zohar/index.html','/'+id+'/index.html')
    }else{
      const partes=tramo.split(nombre)
      if(partes.length!==(v==='gn-26-24'?3:2) || !tramo.includes('class="divine"')) throw Error(e)
      nuevo=partes.join('<a class="term p6-entity onomastico" data-entry="'+id+'" href="../../apendices/'+id+'/index.html">'+nombre+'</a>')
      enlaces+=partes.length-1
    }
    if(!nuevo.includes('data-entry="'+id+'"') || !nuevo.includes('/'+id+'/index.html') || texto(tramo)!==texto(nuevo)) throw Error(e)
    salida[p]=h.slice(0,inicio)+nuevo+h.slice(inicio+tramo.length)
  }
  if(enlaces!==12) throw Error('Enlaces en palabras divinas')
  return {paginas:salida,css:css+'\n.divine .term.onomastico,.speech .divine .term.onomastico{color:inherit}\n'}
}
