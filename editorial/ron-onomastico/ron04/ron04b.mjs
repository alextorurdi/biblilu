export function prepararVisor(html, enlaces, catalogo, fichas) {
  // Genera un candidato en memoria sin escribir en docs.
  const exigir = (ok, clave) => { if (!ok) throw Error(clave) }
  const bloque = /(<script id="data" type="application\/json">)([\s\S]*?)(<\/script>)/
  const datos = JSON.parse(html.match(bloque)[2])
  const nodos = new Map(datos.nodes.map(n => [n.id,n]))
  const porRuta = new Map(catalogo.map(f=>[f.id,f]))
  const contextos=["quitim","dodanim","ludim","anamim","lehabim","naftuhim","patrusim","casluhim","caftorim"]
  for(const id of contextos) exigir(nodos.get(id).kind==='collective' && porRuta.has('onomastico/'+id),id)
  const rotulos = {hadar_i:'Hadad',zimram:'Zimrán',fares:'Pérez',zara:'Zera',zohar:'Zera'}
  for (const [id,n] of nodos) {
    const ficha = porRuta.get('onomastico/'+(enlaces.person_to_entry[id]||(contextos.includes(id)?id:'')))
    if (!ficha) continue
    n.alias = [...new Set([n.name, ficha.titulo, ...ficha.variantes, ...ficha.claves])]
    if (['zara','zohar','zera_r','hadar_i'].includes(id)) n.descriptor=ficha.titulo
    if (rotulos[id]) {
      const viejo = n.name
      n.name = rotulos[id]
      for (const lamina of enlaces.person_to_sheets[id]) {
        const inicio = html.indexOf('id="t-'+lamina+'"')
        const pos = html.indexOf('data-person="'+id+'"',inicio)
        const fin = html.indexOf('</g>',pos)
        exigir(inicio>=0 && pos>inicio && fin>pos && fin<html.indexOf('</template>',inicio),id)
        const parte = html.slice(pos,fin)
        exigir(parte.includes('>'+viejo+'</text>'),id+' rótulo')
        html=html.slice(0,pos)+parte.replaceAll(viejo,n.name)+html.slice(fin)
      }
    }
  }
  nodos.get('eve').alias.push('Varona')
  const grupos=['asurim','letusim','leumim']
  for (const id of grupos) Object.assign(nodos.get(id),{kind:'collective',sex:'U',note:'Grupo de descendientes de Dedán (Gn 25:3).'})
  const gad = datos.families.find(f=>f.parents.includes('gad'))
  exigir(gad.children.join(',')==='zifion,hagui,ezbon,suni,eri,arodi,areli','Gad')
  gad.children.splice(2,2,'suni','ezbon')
  // Reutilizar las siete posiciones y sus aristas. Permutar juntos el destino, el título y el rótulo.
  for (const lamina of ['16','general']) {
    const i=html.indexOf('id="t-'+lamina+'"'), j=html.indexOf('</template>',i)
    let svg=html.slice(i,j)
    const orden = gad.children.map(id=>{
      const pos=svg.indexOf('data-person="'+id+'"')
      exigir(pos>=0 && svg.includes('gad-&gt;'+id+'</title>'),lamina+' '+id)
      return [id,Number(svg.slice(pos).match(/<text [^>]*?x="([^"]+)"/)[1])]
    }).sort((a,b)=>a[1]-b[1])
    orden.forEach(([id],k)=>{
      const nombre=nodos.get(id).name
      svg=svg.replace('gad-&gt;'+id+'</title>','gad-&gt;__gad'+k+'__</title>')
        .replace('data-person="'+id+'"','data-person="__gad'+k+'__"')
        .replace('<title>'+nombre+' · Gn 46:16','<title>__rot'+k+'__ · Gn 46:16')
        .replace('>'+nombre+'</text>','>__rot'+k+'__</text>')
    })
    gad.children.forEach((id,k)=>{
      svg=svg.replaceAll('__gad'+k+'__',id).replaceAll('__rot'+k+'__',nodos.get(id).name)
    })
    html=html.slice(0,i)+svg+html.slice(j)
  }
  const cambiar=(a,b)=>{ exigir(html.includes(a),a);html=html.replace(a,()=>b) }
  cambiar('const entrySlug=personToEntry[id];','const contexto='+JSON.stringify(contextos)+'.includes(id);const entrySlug=personToEntry[id]||(contexto?id:null);')
  cambiar("a.textContent='Consultar ficha", "a.textContent=contexto?'Consultar ficha del colectivo ↗':'Consultar ficha")
  cambiar("if(n.note)text+=", "if(id==='sara')text+='<div>La filiación de Sara se deduce al combinar Gn 11:26–27 y 20:12.</div>';if(n.note)text+=")
  cambiar('normalize(n.name).includes(q)',String.raw`[n.name,...(n.alias||[])].some(s=>normalize(s).replace(/[\s-]/g,'').includes(q.replace(/[\s-]/g,'')))`)
  cambiar('const label=n.name.replace','const label=(n.descriptor||n.name).replace')
  cambiar('nodes[g.dataset.person].name','nodes[g.dataset.person].descriptor||nodes[g.dataset.person].name')
  cambiar(' personas encontradas',' resultados')
  cambiar("esc(n.name)+'</h3>","esc(n.descriptor||n.name)+'</h3>")
  cambiar("f.relation==='lineage'?'Linaje / jefatura asociado a: '","['asurim','letusim','leumim'].includes(id)?'Grupo descendiente de: ':f.relation==='lineage'?'Linaje / jefatura asociado a: '")
  cambiar("if(n.note)text+=", "if(id==='lotan-hijo-de-seir')text+='<div>Hermanos: Lotán y Timna · Gn 36:22</div>';if(n.note)text+=")
  html=html.replace(bloque,(_,a,b,c)=>a+JSON.stringify(datos)+c)
  const ficha=fichas.find(f=>f.id==='onomastico/aholibama-mujer-de-esau')
  exigir(enlaces.person_to_sheets.aholibama.includes('horeos'),'Aholibama')
  return {html, arbol:{[ficha.id]:[...new Set([...ficha.arbol.filter(t=>!t.endsWith('general')),'persona=aholibama&lamina=horeos',...ficha.arbol.filter(t=>t.endsWith('general'))])]}}
}
