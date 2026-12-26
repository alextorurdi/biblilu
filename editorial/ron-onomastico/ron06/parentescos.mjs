// Los identificadores históricos no siempre coinciden con el nombre en BES.
// Resolver los homónimos en el texto aprobado antes del enriquecimiento del navegador.
export function parentescos(k,html,porId){
 const destinos={Pérez:'fares',Zimrán:'zimram',Asquenaz:'askenaz',Put:'fut',Amrafel:'amrafael'}
 if(['juda','sela','zara','hezron-hijo-de-fares','hamul','zohar'].includes(k))destinos.Zera='zara'
 if(['simeon','jemuel','jamin','ohad','jaquin','saul','zohar-heteo'].includes(k))destinos.Zera='zohar'
 if(['basemat-hija-de-ismael','reuel','nahat','sama','miza','zera-padre-de-jobab'].includes(k))destinos.Zera='zera'
 if(k==='jobab-rey-de-edom')destinos.Zera='zera-padre-de-jobab'
 if(k==='efron')destinos.Zohar='zohar-heteo'
 if(['acbor-padre-de-baal-hanan','mezaab'].includes(k))destinos.Hadar='hadar-rey-de-edom'
 if(k==='bedad')destinos.Hadad='hadad-rey-de-edom'
 if(['ismael','nebaiot','cedar','adbeel','mibsam','misma','duma','massa','tema','jetur','nafis','cedema'].includes(k))destinos.Hadad='hadar'
 const rx=/(?<![\p{L}\p{N}])(?:Zera|Zohar|Hadar|Hadad|Pérez|Zimrán|Asquenaz|Put|Amrafel)(?![\p{L}\p{N}])/gu
 return html.split(/(<a\b[^>]*>.*?<\/a>|<[^>]*>)/gs).map(s=>s.startsWith('<')?s:s.replace(rx,(n,i,t)=>{
   let d=destinos[n]
   if(k==='zera'&&n==='Zera')d=t.slice(i).startsWith('Zera, de Bosra')?'zera-padre-de-jobab':'zera'
   if(k==='zohar-heteo'&&n==='Zohar')d=t.slice(i).startsWith('Zohar en la Reina-Valera')?'zohar':'zohar-heteo'
   if(!d||!porId.has('onomastico/'+d))throw Error(k+' '+n)
   return d===k?n:'<a href="../'+d+'/index.html">'+n+'</a>'
 })).join('')
}
