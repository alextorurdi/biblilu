// Desde la raíz del repositorio: node editorial/rl-lugares/rl06/integrar.mjs
import { readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { fileURLToPath } from 'node:url'

function integrar(leer) {
  const base = 'editorial/rl-lugares/rl05/'
  const matriz = nombre => leer(base + nombre + '.json')
  const c = matriz('candidato-aprobado')
  const {fuentes} = matriz('referencias')
  const {fichas} = matriz('menciones')
  const {retornos} = matriz('navegacion')
  const exigir = (ok, dato) => { if (!ok) throw Error(dato) }
  const igual = (a,b) => JSON.stringify(a) === JSON.stringify(b)
  const cambios = Object.values(c.bibliografia)
  const aplicados = new Set(), textos = new Set(), unidades = new Set()
  const resultado = {}
  for (const [id, origen] of Object.entries(fuentes)) {
    const d = leer(origen.expediente)
    const r = (d.registros || [d]).find(x => x.id_ficha === id)
    exigir(r && r.matriz_trazabilidad.length === origen.unidades, id)
    const bibliografia = {}
    for (const clave of Object.keys(origen.usos)) {
      const original = (d.fuentes || r.bibliografia)[clave]
      exigir(original, id + ' ' + clave)
      const lista = cambios.filter(b => b.expediente === origen.expediente && b.clave === clave)
      exigir(lista.length <= 1, 'Duplicado ' + clave)
      const b = lista[0]
      if (b) {
        exigir(b.sha === origen.sha && igual(original,b.original), b.codigo)
        aplicados.add(b.codigo)
      }
      bibliografia[clave] = b ? b.candidato : original
    }
    const secciones = r.secciones.map(s => ({
      ...s, parrafos: s.parrafos.map(original => {
        const matches = r.matriz_trazabilidad.filter(m => m.texto === original)
        exigir(matches.length === 1, id + ' párrafo ambiguo')
        const m = matches[0]
        exigir(!unidades.has(m.id), m.id)
        unidades.add(m.id)
        const t = c.textos[m.id]
        if (t) {
          exigir(t.expediente === origen.expediente && t.sha === origen.sha && t.original === original && t.candidato, m.id)
          textos.add(m.id)
        }
        return {id:m.id, texto:t ? t.candidato : original, fuentes:m.fuentes,
          apoyos:t?.apoyos_adicionales || (t?.apoyo_adicional ? [t.apoyo_adicional] : [])}
      })
    }))
    const menciones = fichas[id].filter(m => ['E','R'].includes(m.clase)).map(m => m.ref)
    const enlaces = (retornos[id] || []).filter(m => m.propuesta === 'computable').map(m => m.ref)
    exigir(igual([...menciones].sort(),enlaces.sort()), id + ' retornos')
    if (r.nivel === 'remision_breve') exigir(fuentes[r.principal], id + ' sin destino')
    resultado[id] = {titulo:r.titulo, nivel:r.nivel, principal:r.principal || id,
      transliteracion:r.transliteracion, forma_original:r.forma_original, secciones,
      bibliografia, localizador:c.localizadores[id], menciones,
      contextuales:(retornos[id] || []).filter(m => m.propuesta === 'contextual').map(m => m.ref)}
  }
  exigir(aplicados.size === cambios.length, 'Fuentes sin aplicar ' + cambios.filter(b => !aplicados.has(b.codigo)).map(b => b.codigo))
  exigir(textos.size === Object.keys(c.textos).length, 'Textos sin aplicar')
  const suma = clave => Object.values(resultado).reduce((n,r) => n + r[clave].length,0)
  const control = {fichas:Object.keys(resultado).length, unidades:unidades.size, textos:textos.size,
    fuentes:aplicados.size, menciones:suma('menciones'), contextuales:suma('contextuales')}
  exigir(igual(control,{fichas:106,unidades:893,textos:32,fuentes:35,menciones:387,contextuales:2}), JSON.stringify(control))
  return {control, fichas:resultado}
}

const raiz = new URL('../../../', import.meta.url)
const cache = new Map()
function leer(path) {
  if (!cache.has(path)) {
    const bytes = Buffer.from(readFileSync(fileURLToPath(new URL(path, raiz)), 'utf8').replace(/\r\n/g, '\n'))
    const sha = createHash('sha1').update('blob ' + bytes.length + '\0').update(bytes).digest('hex')
    cache.set(path, {sha, datos:JSON.parse(bytes.toString('utf8'))})
  }
  return cache.get(path).datos
}
const base = 'editorial/rl-lugares/rl05/'
const c = leer(base + 'candidato-aprobado.json')
for (const nombre of c.matrices) {
  if (JSON.stringify(leer(base + nombre).control) !== JSON.stringify(c.control[nombre.slice(0,-5)])) throw Error(nombre)
}
for (const {expediente, sha} of Object.values(leer(base + 'referencias.json').fuentes)) {
  leer(expediente)
  if (cache.get(expediente).sha !== sha) throw Error('Revisar contenido o finales de línea de ' + expediente)
}
export const salida = integrar(leer)
if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) console.log(JSON.stringify(process.argv.includes('--completo') ? salida : salida.control, null, 2))
