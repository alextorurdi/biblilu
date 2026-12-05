#!/usr/bin/env node
// T5: rebuild a standalone preview, never modify docs or T4.
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const base='editorial/t5-genesis-1-24';
const output=path.join(root,base,'candidato/borradores');
const t4=path.join(root,'editorial/t4-genesis-1-24/candidato/borradores');
const plan=JSON.parse(await fs.readFile(path.join(root,base,'plan-insercion-recursos.json'),'utf8'));
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const relative=(dir,target)=>path.relative(dir,path.join(root,target)).split(path.sep).map(encodeURIComponent).join('/');
const css='body{max-width:1370px;padding:24px 4%;font-size:20px;line-height:1.75;color:#242d28;background:#f7f5ef;box-sizing:border-box}header{max-width:100%;margin-bottom:1.6rem}h1{font-size:clamp(2.5rem,5vw,4rem);font-weight:400}.t5-layout{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:clamp(24px,4vw,70px);align-items:start}.t5-main{min-width:0}.t5-side{position:sticky;top:18px;max-height:calc(100vh - 36px);overflow:auto;min-width:0}.t5-figure{margin:0 0 1.5rem}.t5-figure img{display:block;width:100%;max-height:70vh;object-fit:contain;background:#efede5;border-radius:4px}.t5-figure figcaption,.t5-figure small{font:13px/1.5 system-ui,sans-serif;color:#65716a;display:block;margin-top:8px}.resource-slot{border:0;padding:0;margin:1.5rem 0}.resource-slot:empty{margin:0}.t5-mobile-only{display:none}.t5-side [hidden]{display:none!important}.t5-side .t5-figure{margin:0 0 14px}.t5-detail summary{font:15px/1.5 system-ui,sans-serif;cursor:pointer;color:#284b3d}.t5-detail{margin:1rem 0}.t5-side-nav{font:13px system-ui,sans-serif;display:flex;gap:8px;flex-wrap:wrap;margin:0 0 10px}.t5-side-nav button{font:inherit;border:1px solid #d9ddd3;background:#f7f5ef;color:#284b3d;border-radius:4px;padding:6px;cursor:pointer}.t5-side-nav button[aria-pressed=true]{background:#284b3d;color:#fff}.divine .entry-link{color:inherit}@media(max-width:850px){body{padding:16px;font-size:19px}.t5-layout{display:block}.t5-side{display:none}.t5-mobile-only{display:block}.t5-figure img{max-height:none}}';
const js='(()=>{const side=document.querySelector(".t5-side");if(!side||side.dataset.static==="true")return;const panels=[...side.querySelectorAll("[data-panel]")],buttons=[...side.querySelectorAll("button[data-target]")];if(!panels.length)return;const set=i=>{panels.forEach((p,j)=>p.hidden=j!==i);buttons.forEach((b,j)=>b.setAttribute("aria-pressed",String(j===i)));};buttons.forEach((b,i)=>b.addEventListener("click",()=>set(i)));const markers=panels.map(p=>document.getElementById("gn-"+p.dataset.after.replace(":","-")));const update=()=>{let index=0;for(let i=0;i<markers.length-1;i++){if(markers[i]&&markers[i].getBoundingClientRect().bottom<window.innerHeight*.36)index=i+1;}set(index);};let pending=false;addEventListener("scroll",()=>{if(!pending){pending=true;requestAnimationFrame(()=>{update();pending=false;});}},{passive:true});update();})();';
const sideOnly=(scene,r)=>!(r.mapa==='ararat'||scene===4&&r.asset==='enoc.svg'||scene===6&&r.tipo==='mapa'||(scene===9||scene===10)&&r.tipo==='ilustracion'||scene===15&&r.asset==='genealogias/19.svg');
const detail=(scene,r)=>r.tipo==='genealogia'&&[6,8].includes(scene);
const updated=s=>s.replaceAll('Hobá','Hoba').replaceAll('Shur','Sur').replaceAll('Moriah','Moria').replaceAll('Askenaz','Asquenaz').replaceAll('Fut','Put').replaceAll('Bet-el','Betel');
const counts=[];await fs.mkdir(output,{recursive:true});
for(let n=1;n<=15;n++){
 const scene=String(n).padStart(2,'0'),dir=path.join(output,scene);await fs.mkdir(dir,{recursive:true});
 let html=await fs.readFile(path.join(t4,scene,'index.html'),'utf8');const rows=plan.recursos.filter(r=>r.escena===n);
 for(const r of rows)await fs.access(path.join(root,r.fuente));
 const fig=(r,side=false)=>{const h=r.figuras_historicas[side?r.figuras_historicas.length-1:0]||{},alt=updated(h.alt||r.asset),caption=updated(h.caption||alt).replace(/Pulsar para ampliar/g,'Abrir imagen ampliada').replace(/Explorar árbol interactivo ↗/g,'Ver lámina').replace(/Explorar la lámina 19 del apéndice genealógico ↗/g,'Ver lámina 19').replace(/Descendientes de (Jafet|Cam|Sem)Gn 10/g,'Descendientes de $1 · Gn 10').replace(/Mapa de (Jafet|Cam|Sem)Génesis/g,'Mapa de $1 · Génesis');
 const src=relative(dir,r.fuente),image='<img loading="eager" decoding="async" src="'+src+'" alt="'+esc(alt)+'">';
 const viewer=r.tipo==='mapa'?'../../visores/mapas/index.html#mapa='+encodeURIComponent(r.mapa):r.tipo==='genealogia'?'../../visores/genealogias/index.html#lamina='+encodeURIComponent(r.asset.split('/').pop().replace('.svg','')):null;
 const link=viewer?'<a href="'+viewer+'" aria-label="Abrir visor interactivo: '+esc(alt)+'">'+image+'</a>':image;
 const extra=r.mapa==='guerra-2'?' · El-Parán: Elat o el Arabá; marcador orientativo.':r.mapa==='viaje-1'?' · Encina de More: entorno de Siquem, sin punto propio.':'';
 return '<figure class="t5-figure" data-asset="'+esc(r.asset)+'" data-type="'+r.tipo+'">'+link+'<figcaption>'+esc(caption+extra)+'</figcaption></figure>';};
 const sidebar=rows.filter(r=>sideOnly(n,r));const used=new Set();
 html=html.replace(/<div class="resource-slot" data-after="([^"]+)">[\s\S]*?<\/div>/g,(_,ref)=>{
  const at=rows.filter(r=>r.despues===ref);assert(at.length);const content=at.map(r=>{assert(!used.has(r.asset));used.add(r.asset);const mob=sideOnly(n,r)?' t5-mobile-only':'';let f=fig(r);if(detail(n,r))f='<details class="t5-detail"><summary>'+esc(r.figuras_historicas[0]?.caption||'Árbol genealógico')+'</summary>'+f+'</details>';return '<div class="t5-inline'+mob+'">'+f+'</div>';}).join('');
  return '<div class="resource-slot" data-after="'+ref+'">'+content+'</div>';
 });
 assert.equal(used.size,rows.length);
 // Separate T5 layout; links to five new fichas continue to target T4's candidate pages.
 html=html.replaceAll('href="../../apendices/','href="../../../../t4-genesis-1-24/candidato/apendices/');
 html=html.replace('<main><article class="verses">','<main class="t5-layout"><div class="t5-main"><article class="verses">');
 const fixed=n===8;const side='<aside class="t5-side" aria-label="Recursos gráficos de la escena" data-static="'+fixed+'">'+(!fixed&&sidebar.length>1?'<div class="t5-side-nav" aria-label="Seleccionar recurso">'+sidebar.map((r,i)=>'<button type="button" data-target="'+i+'" aria-pressed="'+(i===0)+'">'+(i+1)+'</button>').join('')+'</div>':'')+sidebar.map((r,i)=>'<div data-panel="'+i+'" data-after="'+r.despues+'"'+(!fixed&&i>0?' hidden':'')+'>'+fig(r,true)+'</div>').join('')+'</aside>';
 html=html.replace('</main><nav>','</div>'+side+'</main><nav>').replace('</style>',css+'</style>').replace('</body>','<script>'+js+'</script></body>').replace('Borrador T4</title>','Borrador T5</title>').replace('Borrador T4 no publicado. Enlaces de entidades incorporados; notas definitivas y recursos pendientes de T5–T6.','Borrador T5 no publicado. Recursos históricos incorporados; distribución lateral adaptable de revisión; notas definitivas pendientes de T6.');
 assert(!html.includes('Reserva de recursos tras Gn'));await fs.writeFile(path.join(dir,'index.html'),html);
 counts.push({escena:n,recursos:used.size,paneles:sidebar.length});
}
let index=await fs.readFile(path.join(t4,'index.html'),'utf8');index=index.replace('Quince escenas con enlaces de entidades incorporados; notas y recursos definitivos pendientes.','Quince escenas con enlaces y recursos gráficos. Maquetas T5; revisión visual y notas pendientes.').replace('href="../index.html"','href="../../../t4-genesis-1-24/candidato/index.html"');await fs.writeFile(path.join(output,'index.html'),index);
assert.equal(counts.reduce((n,x)=>n+x.recursos,0),plan.totales.recursos);
console.log(JSON.stringify({fase:'T5',recursos:plan.totales.recursos,escenas:counts,estado:'candidato_generado_no_publicado'}));
