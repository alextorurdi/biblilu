import { prepararVisor } from './ron04b.mjs'

export function consolidar(html, enlaces, catalogo, fichas) {
  const notaIndice = 'Los años entre paréntesis se cuentan desde la creación de Adán (año 0), según la cronología reconstruida a partir de Génesis. En el caso de Enoc, hijo de Jared, el segundo año indica cuándo Dios se lo llevó (Gn 5:24).'
  const titulos = new Map()
  const revisadas = fichas.map(f=>{
    if (!/\d{3,}/.test(f.titulo)) return {...f}
    const titulo = ['onomastico/cam','onomastico/jafet','onomastico/abraham'].includes(f.id)
      ? f.titulo.split(' (')[0] : f.titulo.replace(/(\d)-(\d)/,'$1–$2')
    titulos.set(f.id,titulo)
    const r = {...f,titulo}
    if (f.id==='onomastico/abraham') {
      const i=f.familia.indexOf('El año de nacimiento indicado en el título')
      if(i<0) throw Error('Revisar el comentario familiar de Abraham')
      r.familia=f.familia.slice(0,i)+'Si Abram salió de Harán a los setenta y cinco años el mismo año en que murió Taré, su nacimiento se situaría hacia el año 2008 desde la creación de Adán (Gn 11:32, 12:4 y Hch 7:4).'
    }
    return r
  })
  if(titulos.size!==22) throw Error('Cronologías')
  const entradas=catalogo.map(f=>({...f,titulo:titulos.get(f.id)??f.titulo}))
  const v=prepararVisor(html,enlaces,entradas,revisadas)
  for(const f of revisadas){
    f.arbol=v.arbol[f.id]??f.arbol
    f.indicadorArbol=f.arbol.length>0
  }
  if(revisadas.filter(f=>f.arbol.some(t=>t.endsWith('=horeos'))).length!==29) throw Error('Horeos')
  // Aplicar la misma convención cromática que en los demás colectivos.
  let cambios=0
  v.html=v.html.replace(/data-person="(?:asurim|letusim|leumim)"[\s\S]*?<\/g>/g,s=>{
    cambios++
    return s.replaceAll('#b32626','#68736a')
  })
  if(cambios!==6) throw Error('Colectivos de Dedán')
  const foco="if(move)g.scrollIntoView"
  if(!v.html.includes(foco)) throw Error('Enfoque del visor')
  v.html=v.html.replace(foco,`if(move){
    const t=g.querySelector('text')
    const h=t && t.getBoundingClientRect().height
    if(h && h<18){scale=Math.min(4,scale*18/h);resize()}
  }
  if(move)g.scrollIntoView`)
  return {html:v.html,notaIndice,catalogo:entradas,fichas:revisadas}
}
