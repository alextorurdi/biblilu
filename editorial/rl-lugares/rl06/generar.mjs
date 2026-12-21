// Solo lectura por defecto. Con --escribir regenera la rama de revisión.
import { readFileSync, writeFileSync } from 'node:fs'
import { salida } from './integrar.mjs'

function generar(leer, fichas) {
  const salida = {}
  const json = ruta => JSON.parse(leer(ruta))
  const esc = s => String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
  const limpio = s => s.replace(/\[\[[^|]+\|([^\]]+)\]\]/g,'$1').replaceAll('**','')
  const registros = json('editorial/rl-lugares/rl02c-candidato-consolidado.json').registros
  const rel = json('editorial/rl-lugares/rl05/relaciones.json')
  const mod = json('docs/assets/entries.json')
  const datos = json('data/entries.json').filter(x=>x.id!=='lugares/tigris')
  const mapas = json('docs/assets/mapas/catalogo.json')
  for(const mapa of mapas) for(const l of mapa.labels) if(l.entries?.includes('lugares/tigris'))
    l.entries = [...new Set(l.entries.map(x=>x==='lugares/tigris'?'lugares/hidekel':x))]
  const dir = 'docs/apendices/lugares/'
  const indice = leer(dir+'index.html')
  const icono = indice.match(/<span class="entry-row-tail">.*?<\/svg><\/span><span>↗<\/span><\/span>/s)[0]
  const filas = []
  const antigua = 'lugares/tigris'
  delete mod[antigua]
  const link = (id,t) => '<a href="../../../apendices/'+esc(id)+'/index.html">'+esc(t)+'</a>'
  const anclas=new Map()
  const escenas=new Set(Array.from(leer('docs/genesis/index.html').matchAll(/href="([\d-]+\/index.html)"/g),m=>m[1]))
  for(const ruta of escenas) for(const [,id] of leer('docs/genesis/'+ruta).matchAll(/id="gn-(\d+-\d+)"/g)) {
    if(anclas.has(id)) throw Error('Ancla duplicada '+id)
    anclas.set(id,ruta)
  }
  const cita = (ref,c,v) => {
    const id=c+'-'+v
    if(!anclas.has(id)) throw Error('Sin destino '+id)
    return '<a href="../../../genesis/'+anclas.get(id)+'#gn-'+id+'">'+ref+'</a>'
  }
  const formato = t => esc(t).replace(/\*\*(.+?)\*\*/g,'<strong>$1</strong>').replace(/\[\[(lugares\/[\w-]+)\|([^\]]+)\]\]/g,(_,id,n)=>link(id,n)).replace(/\b(?:Gn|Génesis) (\d+):(\d+)/g,cita)
  const refs = (titulo,lista) => lista.length ? '<div class="backlinks"><h2>'+titulo+'</h2><p>'+lista.map(formato).join(' · ')+'</p></div>' : ''
  for(const z of registros) {
    const id=z.id, r=fichas[id], nombre=r.titulo, egipto=id==='lugares/egipto'
    const path='docs/apendices/'+id+'/index.html', html=leer(path)
    const sub=[z.subtitulo_historico,r.transliteracion].filter(Boolean).join(' · ')
    const busqueda=[z.indice.data_search,nombre,sub,r.forma_original,...z.variantes].filter(Boolean).join(' ')
    const secundario=sub?'<span class="place-secondary">'+esc(sub)+'</span>':''
    filas.push('<a class="entry-row lugares" data-search="'+esc(busqueda)+'" href="'+esc(z.indice.ruta)+'"><strong>'+esc(nombre)+secundario+'</strong>'+(z.indice.icono_mapa?icono:'<span>↗</span>')+'</a>')
    const secciones=r.secciones.map(s=>({heading:['Introducción','Descripción inicial'].includes(s.titulo)?'':s.titulo==='Simbolismo'&&!egipto?'Simbología':s.titulo,paragraphs:s.parrafos.map(p=>p.texto)}))
    const body=secciones.map(s=>[s.heading,...s.paragraphs.map(limpio)].filter(Boolean).join('\n')).join('\n\n')
    const entry=datos.find(d=>d.id===id)
    const modelo={subtitle:sub,paragraphs:secciones[0].paragraphs.map(limpio)}
    if(r.nivel==='remision_breve') modelo.referral={canonical:r.principal,name:fichas[r.principal].titulo}
    if(!egipto) Object.assign(entry,{name:nombre,title:nombre,text:nombre+'. '+body,body,transliteration:r.transliteracion,variants:z.variantes})
    entry.mentions=r.menciones
    mod[id]={title:nombre,category:'Lugares',body:egipto?mod[id].body:body,mentions:r.menciones,place_modal:modelo}
    let mapa=''
    const asociados=[...new Set(z.mapas.asociaciones.map(a=>a.mapa))]
    if(asociados.length) mapa='<div class="map-links"><strong>En los mapas</strong>'+asociados.map(k=>{
      const m=mapas.find(x=>x.id===k)
      const contexto=id==='lugares/rehobot-pozo'&&k==='p6-17-3'
      return '<a href="../../../apendices/mapas/index.html#mapa='+esc(k)+'&amp;'+(contexto?'contexto='+encodeURIComponent(id):'lugar='+id)+'">'+esc(m.title)+(contexto?' (contexto)':'')+' ↗</a>'
    }).join('')+'</div>'
    if(id==='lugares/encina-de-more') mapa=html.match(/<div class="map-links">.*?<\/div>/s)[0]
    let contenido=''
    for(const s of secciones) {
      if(s.heading) contenido+='<h2>'+esc(s.heading)+'</h2>'
      contenido+=s.paragraphs.map(p=>'<p>'+formato(p)+'</p>').join('')
      if(s.heading==='Ubicación e identificación'){contenido+=mapa;mapa=''}
    }
    contenido+=mapa
    const fuentes=new Map()
    const usadas=new Set(r.secciones.flatMap(s=>s.parrafos.flatMap(p=>p.fuentes)))
    const incluir = b => {
      if(b?.autor && /^https?:\/\/[^\s]+$/.test(b.url) && !/pendiente/i.test(b.autor))
        fuentes.set(b.url,b.autor)
    }
    for(const k of usadas) {
      if(k===r.localizador?.clave) incluir({autor:'Brown, Driver y Briggs. Léxico hebreo, entrada H'+r.localizador.entrada+'.',url:r.localizador.url})
      else incluir(r.bibliografia[k])
    }
    for(const s of r.secciones) for(const p of s.parrafos) for(const b of p.apoyos) incluir(b)
    if(fuentes.size) contenido+='<details class="place-sources"><summary>Fuentes de consulta</summary><ul>'+[...fuentes].map(([url,t])=>'<li><a href="'+esc(url)+'">'+esc(t)+'</a></li>').join('')+'</ul></details>'
    const destinos=new Map()
    const agregar=(k,nota='')=>{
      if(k===id||destinos.has(k)||k===r.principal&&modelo.referral)return
      const t=fichas[k]?.titulo||mod[k]?.title
      if(!t) throw Error(k)
      destinos.set(k,link(k,t)+nota)
    }
    for(const a of rel.internas.filter(x=>x.origen===id)){
      if(a.criterio.startsWith('revisar_persona'))continue
      agregar(a.destino,a.criterio.startsWith('solo_hipótesis')?' (identificación propuesta)':a.criterio==='distinguir_homónimos'?' (lugar distinto)':'')
    }
    for(const [a,b] of rel.externas) if(a===id)agregar(b)
    for(const a of rel.heredadas) if(a.origen===id&&a.criterio==='conservar')agregar(a.destino)
    for(const a of rel.resoluciones)if(a.origen===id&&a.estado==='ruta_verificada')agregar(a.destino)
    if(destinos.size) contenido+='<h2>Fichas relacionadas</h2><ul>'+[...destinos.values()].map(l=>'<li>'+l+'</li>').join('')+'</ul>'
    const retorno=refs('Menciones bíblicas',r.menciones)+refs('Referencias de contexto',r.contextuales)
    let pagina=html.replace(/<title>.*?<\/title>/s,'<title>'+esc(nombre)+' · BIBLILU</title>').replace(/<details class="p6-backlinks">.*?<\/details>/gs,'')
    if(egipto) pagina=pagina.replace(/<div class="backlinks">.*?<\/article>/s,retorno+'</article>')
    else pagina=pagina.replace(/<h1.*?<\/article>/s,'<h1>'+esc(nombre)+secundario+'</h1><div class="entry-body lugares">'+contenido+'</div>'+retorno+'</article>')
    if(id==='lugares/hidekel'&&!pagina.includes('articulos/rios-del-eden/')) pagina=pagina.replace('</main>','<section class="section related-articles"><h2>Artículos relacionados</h2><ul><li><a href="../../../articulos/rios-del-eden/index.html">Ríos del Edén</a></li></ul></section></main>')
    salida[path]=pagina
  }
  salida[dir+'tigris/index.html']='<!doctype html><html lang="es"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=../hidekel/index.html"><link rel="canonical" href="../hidekel/index.html"><title>Tigris · BIBLILU</title></head><body><a href="../hidekel/index.html">Ir a Tigris (Hidekel)</a></body></html>'
  salida[dir+'index.html']=indice.replace(/107 (entradas|ENTRADAS)/g,'106 $1').replace(/<div class="entry-list">.*?<\/div><\/section>/s,'<div class="entry-list">'+filas.join('')+'</div></section>')
  for(const [path,obj] of [['data/entries.json',datos],['docs/assets/entries.json',mod],['docs/assets/mapas/catalogo.json',mapas]]) salida[path]=JSON.stringify(obj,null,2)+'\n'
  const js='docs/assets/app.js', css='docs/assets/style.css'
  const app=leer(js)
  if(!app.includes('const place=entry.place_modal')) {
    salida[js]=app.replace('const entry=(await entriesPromise)[link.dataset.entry]',"const entry=(await entriesPromise)[link.dataset.entry==='lugares/tigris'?'lugares/hidekel':link.dataset.entry]")
      .replace('const paragraphs=instrument?', "const place=entry.place_modal;\n      if(place?.subtitle){const sub=document.createElement('span');sub.className='place-secondary';sub.textContent=place.subtitle;title.append(sub);}\n      const paragraphs=place?place.paragraphs:instrument?")
      .replace('const referralLinks=[];if(living?.referral)', 'const referralLinks=[];const referral=place?.referral||living?.referral;if(referral)')
      .replaceAll('living.referral.','referral.')
      .replace('const matches=maps.filter(m=>m.labels.some(l=>l.entries.includes(link.dataset.entry)));', "const placeId=link.dataset.entry==='lugares/tigris'?'lugares/hidekel':link.dataset.entry;const matches=maps.filter(m=>m.labels.some(l=>l.entries.includes(placeId))||(placeId==='lugares/encina-de-more'&&m.id==='viaje-1'));")
      .replace("for(const m of matches){const a=document.createElement('a');a.href=base+'apendices/mapas/index.html#mapa='+m.id+'&lugar='+encodeURIComponent(link.dataset.entry);a.textContent=m.title+' ↗';group.append(a)}", "for(const m of matches){const context=placeId==='lugares/encina-de-more'||(placeId==='lugares/rehobot-pozo'&&m.id==='p6-17-3');const a=document.createElement('a');a.href=base+'apendices/mapas/index.html#mapa='+m.id+(context?'&contexto=':'&lugar=')+encodeURIComponent(placeId);a.textContent=m.title+(context?' (contexto)':'')+' ↗';group.append(a)}")
  } else salida[js]=app
  const estilos=leer(css)
  salida[css]=estilos.includes('.place-secondary')?estilos:estilos+'\n.place-secondary{display:block;color:var(--muted);font:italic 400 .62em/1.45 Georgia,serif;overflow-wrap:anywhere;margin-top:.18em}\n.entry-row.lugares .place-secondary{display:inline-block;margin:0 0 0 .45em;font-size:.86em}\n.entry-row.lugares strong,.entry-body.lugares,.place-sources a{overflow-wrap:anywhere}\n.place-sources{margin:1.75rem 0;border-block:1px solid var(--line);padding:.9rem 0;font-size:.92em}\n.place-sources summary{cursor:pointer;font-weight:600}\n.place-sources li+li{margin-top:.6em}\n'
  return salida
}

const ruta = path => new URL('../../../'+path,import.meta.url)
const leer = path => readFileSync(ruta(path),'utf8').replace(/\r\n/g,'\n')
const archivos = generar(leer,salida.fichas)
const segunda = generar(path=>archivos[path]??leer(path),salida.fichas)
const indice = archivos['docs/apendices/lugares/index.html']
const modales = JSON.parse(archivos['docs/assets/entries.json'])
const catalogo = JSON.parse(archivos['data/entries.json']).filter(d=>d.category==='lugares')
if(catalogo.length!==106 || Object.keys(modales).filter(k=>k.startsWith('lugares/')).length!==106 || indice.match(/entry-row lugares/g).length!==106)throw Error('Cobertura')
for(const d of catalogo){
  const m=modales[d.id], pagina=archivos['docs/apendices/'+d.id+'/index.html']
  if(!pagina||!m?.place_modal||m.title!==d.title||JSON.stringify(m.mentions)!==JSON.stringify(d.mentions)) throw Error(d.id)
  if(d.id!=='lugares/egipto'&&m.body!==d.body)throw Error('Cuerpo '+d.id)
}
const cambios = []
for(const [path,html] of Object.entries(archivos)){
  if(html!==segunda[path])throw Error('Salida inestable '+path)
  if(html!==leer(path))cambios.push(path)
}
if(process.argv.includes('--escribir'))for(const path of cambios)writeFileSync(ruta(path),archivos[path])
else if(cambios.length)throw Error('Diferencias '+cambios.join(', '))
console.log(JSON.stringify({archivos:Object.keys(archivos).length,cambios:cambios.length}))
