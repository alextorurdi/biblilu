#!/usr/bin/env node
// Apply the approved T6 notes to a freshly generated T5 preview.
// No committed scene, original note, verse source or published file is rewritten.
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const base='editorial/t6-genesis-1-24';
const draft=path.join(root,'editorial/t5-genesis-1-24/candidato/borradores');
const plan=JSON.parse(await fs.readFile(path.join(root,base,'plan-revision-notas.json'),'utf8'));
const notes=plan.notas;
assert.equal(notes.length,153);
assert(notes.every(n=>['conservar_literal','adaptar','retirar'].includes(n.decision_T6)));
const routes=new Map(notes.map(n=>[path.resolve(root,n.ruta),n.escena]));
const counts={conservar_literal:0,adaptar:0,retirar:0};
const removed=[],links=[];
const esc=s=>s.replaceAll('&','&amp;').replaceAll('"','&quot;');
for(let scene=1;scene<=15;scene++){
 const file=path.join(draft,String(scene).padStart(2,'0'),'index.html');
 const dir=path.dirname(file);
 let html=await fs.readFile(file,'utf8');
 for(const n of notes.filter(n=>n.escena===scene)){
  const id=n.id, action=n.decision_T6;
  counts[action]++;
  const placeholder=new RegExp('<li id="fn-'+id+'" value="'+id+'">[\\s\\S]*?<\\/li>','g');
  const marker=new RegExp('<sup class="fn-marker"><a id="fnref-'+id+'" href="#fn-'+id+'"[^>]*>'+id+'<\\/a><\\/sup>','g');
  assert.equal([...html.matchAll(placeholder)].length,1,'nota '+id);
  assert.equal([...html.matchAll(marker)].length,1,'llamada '+id);
  if(action==='retirar'){
   // Keep both legacy fragments on the corresponding verse, not in the visible list.
   html=html.replace(placeholder,'').replace(marker,'<span class="legacy-note-anchor" id="fnref-'+id+'" aria-hidden="true"></span><span class="legacy-note-anchor" id="fn-'+id+'" aria-hidden="true"></span>');
   removed.push({id,ref:n.ref});continue;
  }
  assert(n.html_definitivo&&n.html_definitivo.includes('id="fn-'+id+'"'));
  if(action==='conservar_literal')assert.equal(n.html_definitivo,n.html_original);
  let body=n.html_definitivo;
  // Retain original text and markup. Only rebase relative links for the isolated preview.
  body=body.replace(/href="([^"]+)"/g,(all,href)=>{
   if(href.startsWith('#')||/^[a-z]+:/i.test(href))return all;
   const [filePart,fragment]=href.split('#');
   let dest=path.resolve(root,path.dirname(n.ruta),filePart);
   const otherScene=routes.get(dest);
   if(otherScene)dest=path.join(draft,String(otherScene).padStart(2,'0'),'index.html');
   const rel=path.relative(dir,dest).split(path.sep).map(encodeURIComponent).join('/')+(fragment?'#'+fragment:'');
   links.push({id,original:href,destino:rel});
   return 'href="'+esc(rel)+'"';
  });
  body=body.replace('<li id="fn-'+id+'">','<li id="fn-'+id+'" value="'+id+'">');
  // The number is already explicit inside the original note; avoid duplicate ordered-list labels.
  html=html.replace(placeholder,()=>body).replace(marker,'<sup class="fn-marker"><a id="fnref-'+id+'" href="#fn-'+id+'" aria-label="Nota '+id+'">'+id+'</a></sup>');
 }
 html=html.replace('</style>','.notes ol{list-style:none;padding-inline-start:0}.notes li{margin:0 0 1em}.notes li>b{display:block}.legacy-note-anchor{display:inline;scroll-margin-top:2rem}</style>').replace('Borrador T5</title>','Borrador T6</title>').replace('Borrador T5 no publicado. Recursos históricos incorporados; distribución lateral adaptable de revisión; notas definitivas pendientes de T6.','Borrador T6 no publicado. Notas editoriales aprobadas; integración final pendiente de T8.');
 assert(!html.includes('redacción y posición definitiva pendientes.'));
 await fs.writeFile(file,html);
}
const indexFile=path.join(draft,'index.html');
let index=await fs.readFile(indexFile,'utf8');index=index.replace('Maquetas T5; revisión visual y notas pendientes.','Maquetas T6; notas aprobadas, revisión final pendiente.');await fs.writeFile(indexFile,index);
assert.deepEqual(counts,{conservar_literal:125,adaptar:24,retirar:4});
const report={fase:'T6',estado:'candidato_generado_no_publicado',escenas:15,notas_originales:153,notas_visibles:149,conteo:counts,retiradas:removed,enlaces_reubicados:links};
await fs.mkdir(path.join(root,'build/t6-browser'),{recursive:true});await fs.writeFile(path.join(root,'build/t6-browser/integracion-notas.json'),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({...report,enlaces_reubicados:links.length}));
