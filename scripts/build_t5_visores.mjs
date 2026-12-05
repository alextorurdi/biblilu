#!/usr/bin/env node
// Adapt the existing interactive viewers for the isolated T5 candidate.
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const base='editorial/t5-genesis-1-24';
const dest=path.join(root,base,'candidato/visores');
const read=p=>fs.readFile(path.join(root,p),'utf8');
const cat=JSON.parse(await read(base+'/recursos/catalogo-mapas-candidato.json'));
const plan=JSON.parse(await read(base+'/plan-insercion-recursos.json'));
const routes=JSON.parse(await read('editorial/t0-transicion-genesis-bes2026.json')).inventario.escenas.slice(0,15);
const altas=JSON.parse(await read('editorial/t4-genesis-1-24/altas-aprobadas.json')).entries.map(x=>x.id);
const sourceByAsset=Object.fromEntries(plan.recursos.filter(r=>r.tipo==='mapa').map(r=>[r.asset,r.fuente]));
const docs='../../../../../docs/';
const t4='../../../../t4-genesis-1-24/candidato/apendices/';
await fs.mkdir(path.join(dest,'mapas'),{recursive:true});
await fs.mkdir(path.join(dest,'genealogias'),{recursive:true});
const relative=(dir,target)=>path.relative(dir,path.join(root,target)).split(path.sep).map(encodeURIComponent).join('/');
const mapDir=path.join(dest,'mapas');
for(const m of cat){
 const src=sourceByAsset[m.asset]||'docs/assets/'+m.asset;
 await fs.access(path.join(root,src));m.source=relative(mapDir,src);
 const scene=routes.find(x=>x.ruta===('docs/genesis/'+m.scene+'/index.html'));
 m.sceneHref=scene?'../../borradores/'+String(scene.numero).padStart(2,'0')+'/index.html':docs+'genesis/'+m.scene+'/index.html';
 if(m.asset.endsWith('.svg')){
  const svg=await read(src);
  const texts=[...svg.matchAll(/<text\b[^>]*>([\s\S]*?)<\/text>/g)].map(x=>x[1].replace(/<[^>]+>/g,'').trim());
  for(const l of m.labels)assert(l.index<texts.length,m.id+' índice '+l.index);
 }
}
await fs.writeFile(path.join(mapDir,'catalogo.json'),JSON.stringify(cat,null,2));
let mapHTML=await read('docs/apendices/mapas/index.html');
const viewer=mapHTML.slice(mapHTML.indexOf('<div id="map-viewer"'),mapHTML.indexOf('<p class="source-note">'));
assert(viewer.includes('map-canvas'));
mapHTML='<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Mapas · BIBLILU · T5</title><link rel="stylesheet" href="'+docs+'assets/style.css"><body><main class="section"><p class="eyebrow">BIBLILU · CANDIDATO T5 NO PUBLICADO</p><h1>Mapas del Génesis</h1><p class="intro">26 mapas. El resaltado identifica rótulos, no localizaciones arqueológicas seguras. Las referencias contextuales no crean puntos propios.</p><p><a href="../../borradores/index.html">Volver a las escenas candidatas</a></p>'+viewer+'<p class="source-note">Vista candidata: las referencias de Génesis 25–50 y las fichas anteriores conservan sus destinos publicados.</p></main><script src="visor.js" defer></script></body></html>';
await fs.writeFile(path.join(mapDir,'index.html'),mapHTML);
let mapJS=await read('docs/assets/mapas/visor.js');
mapJS=mapJS.replace("const base=document.body.dataset.base||'../../';","const base="+JSON.stringify(docs)+";\n const newIds=new Set("+JSON.stringify(altas)+");const ficha=eid=>(newIds.has(eid)?"+JSON.stringify(t4)+":base+'apendices/')+eid+'/index.html';");
mapJS=mapJS.replaceAll("base+'assets/'+m.asset","m.source").replace("m.source.replace(/\\.webp$/,'.png')","m.source").replace("base+'genesis/'+m.scene+'/index.html'","m.sceneHref").replaceAll("base+'apendices/'+eid+'/index.html'","ficha(eid)").replace("fetch(base+'assets/mapas/catalogo.json')","fetch('./catalogo.json')");
mapJS=mapJS.replace("if(!labels.length&&norm(m.title).includes(q))","for(const c of (m.contextos||[])){if(norm(c.label+' '+c.id.replaceAll('-',' ')).includes(q)){const a=document.createElement('a');a.href='#mapa='+m.id+'&contexto='+encodeURIComponent(c.id);a.textContent=c.label+' (contexto) · '+m.title;results.append(a);count++;}}\n   if(!labels.length&&norm(m.title).includes(q))");
mapJS=mapJS.replace("let drag,moved=false;","if(m.nota){const p=document.createElement('p');p.textContent=m.nota;caption.append(p);}for(const c of (m.contextos||[])){const p=document.createElement('p'),a=document.createElement('a');a.href=ficha(c.id);a.textContent=c.label+' ↗';p.append(a,document.createTextNode(' · '+c.texto));caption.append(p);if(new URLSearchParams(location.hash.slice(1)).get('contexto')===c.id)status.textContent=c.label+': referencia contextual, sin punto propio.';}\n   let drag,moved=false;");
assert(mapJS.includes("fetch('./catalogo.json')")&&mapJS.includes('m.sceneHref')&&mapJS.includes("c.texto"));
await fs.writeFile(path.join(mapDir,'visor.js'),mapJS);
let gene=await read('docs/assets/genealogias/visor.html');
// The original viewer embeds all SVG templates and relationship data.
// Only the two approved visible spellings change; lowercase person IDs remain unchanged.
gene=gene.replaceAll('Askenaz','Asquenaz').replaceAll('Fut','Put').replace("Según Reina-Valera 1960","Según BES 2026").replace("según Reina-Valera 1960. Los nombres de las imágenes de referencia se normalizan a esta versión.","según las láminas históricas con adaptación de Asquenaz y Put a BES 2026. Se conserva Casluhim → Filisteos (PA-04a); véase la nota editorial de Gn 10:14, pendiente de T6.").replaceAll("../../apendices/onomastico/",docs+"apendices/onomastico/").replace("fetch('./enlaces.json')","fetch("+JSON.stringify(docs+"assets/genealogias/enlaces.json")+")").replace("<header><div","<header><p><a href=\"../../borradores/index.html\">Volver a las escenas candidatas</a> · Candidato T5 no publicado</p><div");
await fs.writeFile(path.join(dest,'genealogias','index.html'),gene);
console.log(JSON.stringify({fase:'T5',visores:2,mapas:cat.length,laminas:'visor histórico completo; dos rótulos adaptados'}));
