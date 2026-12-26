// Sobre las fichas de RON-04d. Conservar el resto de la ficha y las rutas de lectura.
export function ajustarFuentes(fichas) {
  const hess = '[R. S. Hess, «Names in Genesis 1–11», The Bible and Interpretation (2010)](https://bibleinterp.arizona.edu/articles/hess357903)'
  const leFebvre = '[LeFebvre, «Adam Reigns in Eden», Bulletin of Ecclesial Theology 5.2 (2018), p. 46 y nota 85](https://www.pastortheologians.com/s/BET-Vol-52-Interior_180927.pdf#page=54)'
  const bdb = '[Brown, Driver y Briggs, entrada מִקְנֶה](https://biblehub.com/hebrew/4735.htm)'
  const net = '[NET Bible, nota textual a Ez 27:19](https://classic.net.bible.org/passage.php?passage=Eze+27%3A19&theme=false)'
  const ids = ['irad','mehujael','metusael','zila','matusalen']
  let actualizadas=0
  const salida=fichas.map(f=>{
    const slug=f.id.split('/')[1]
    if(slug==='javan'){
      if(!f.menciones.includes('Ez 27:19')) throw Error(f.id)
      actualizadas++
      return {...f,menciones:f.menciones.map(m=>m==='Ez 27:19'?m+' (lectura discutida)':m),fuentes:[...f.fuentes,net]}
    }
    if(!ids.includes(slug)&&slug!=='jabal') return f
    const fuentes=f.fuentes.slice()
    const i=fuentes.findIndex(s=>s.includes('#bib-hess-r-2007-8'))
    if(i===-1) throw Error(f.id)
    actualizadas++
    if(slug==='jabal'){
      if(!f.hechos.startsWith('Hess (2007)')) throw Error(f.id)
      fuentes.splice(i,1,leFebvre,bdb)
      return {...f,fuentes,hechos:'En Gn 4:20, el término hebreo *miqneh* suele entenderse como «ganado». LeFebvre propone para este pasaje el sentido más amplio de «posesiones».'}
    }
    fuentes[i]=hess
    const etimologia=f.etimologia.replace(/Hess([, (]+)2007/g,(_,sep)=>'Hess'+sep+'2010')
    if(slug!=='matusalen' && etimologia===f.etimologia) throw Error(f.id)
    return {...f,fuentes,etimologia}
  })
  if(actualizadas!==7) throw Error('Se esperaban siete fichas')
  const reemplazos={
  "https://classic.net.bible.org/passage.php?passage=Gen+5%3A29-31": "https://classic.net.bible.org/passage.php?passage=Gen+5%3A3-31",
  "https://www.biblegateway.com/resources/eastons-bible-dictionary/Ophir": "https://biblehub.com/topical/o/ophir.htm",
  "https://luna.dbs.org/bibles/SPAWTC/pdf/books/04-NUM.pdf#page=60": "https://ebible.org/study/content/texts/spabes/NU26.html",
  "https://www.biblegateway.com/passage/?search=%C3%89xodo+6%3A14-20&version=NVI": "https://www.biblegateway.com/passage/?search=%C3%89xodo+6&version=NVI"
}
  return salida.map(f=>!f.fuentes?f:{...f,fuentes:f.fuentes.map(s=>{
    for(const [antes,despues] of Object.entries(reemplazos)){
      if(!s.includes(antes)) continue
      if(f.id==='onomastico/maquir') s=s.replace('[Censo de','[BES 2026, censo de')
      s=s.replace(antes,despues)
    }
    return s
  })})
}

export function actualizarBibliografia(html,fichas) {
  const articulos=html.match(/<article class="bib-item"/g).length
  if(html.includes('id="bib-hess-r-2010-names"')) throw Error('Hess 2010 ya incorporado')
  const personas=fichas.filter(f=>f.fuentes?.some(s=>s.includes('hess357903')))
  if(personas.length!==5) throw Error('Hess 2010')
  const enlace=f=>'<li><a href="../apendices/'+f.id+'/index.html">'+f.titulo.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</a></li>'
  const nuevo='<article class="bib-item" data-categories="Estudios bíblicos" data-search="hess r s 2010 names in genesis 1–11 the bible and interpretation" id="bib-hess-r-2010-names"><p class="bib-reference">Hess, R. S. (2010, febrero). Names in Genesis 1–11. <em>The Bible and Interpretation</em>. <a class="bib-external" href="https://bibleinterp.arizona.edu/articles/hess357903" rel="noopener noreferrer" target="_blank">https://bibleinterp.arizona.edu/articles/hess357903</a></p><details class="bib-uses"><summary>Fichas relacionadas · 5</summary><ul>'+personas.sort((a,b)=>a.titulo.localeCompare(b.titulo,'es')).map(enlace).join('')+'</ul></details></article>'
  let cambios=0
  html=html.replace(/<article class="bib-item"[^>]*>[\s\S]*?<\/article>/g,s=>{
    if(s.includes('id="bib-hess-r-2007-8"')){
      const quitar=new Set([...personas.map(f=>f.id),'onomastico/jabal'])
      let n=0
      s=s.replace(/<li><a href="\.\.\/apendices\/(onomastico\/[^/]+)\/index.html">[^<]*<\/a><\/li>/g,(item,id)=>{
        if(!quitar.has(id)) return item
        n++
        return ''
      })
      if(n!==6) throw Error('Hess 2007')
      cambios++
      return s.replace('Fichas relacionadas · 10<','Fichas relacionadas · 4<')
    }
    if(s.includes('id="bib-hess-r-2009-44"')){cambios++;return s+nuevo}
    if(s.includes('id="bib-schipper-2019-egyptian-background"')){
      if(s.includes('/onomastico/asenat/')) throw Error('Asenat duplicada')
      cambios++
      return s.replace('Fichas relacionadas · 2</summary><ul>','Fichas relacionadas · 3</summary><ul>'+enlace(fichas.find(f=>f.id==='onomastico/asenat')))
    }
    return s
  })
  if(cambios!==3) throw Error('Bibliografía')
  return html.replace('<strong>'+articulos+'</strong> referencias','<strong>'+(articulos+1)+'</strong> referencias').replace('>'+articulos+' referencias</p>','>'+(articulos+1)+' referencias</p>')
}
