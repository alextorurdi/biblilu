#!/usr/bin/env node
// Auditoría T2 en Chrome instalado; sin dependencias externas.
import fs from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {spawn,execFileSync} from 'node:child_process';
import path from 'node:path';
import os from 'node:os';
import http from 'node:http';
import {pathToFileURL,fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const t6=process.env.BIBLILU_T6==='1';
const draft=path.join(root,'editorial/t5-genesis-1-24/candidato/borradores'),out=path.join(root,t6?'build/t6-browser':'build/t5-browser');
await fs.mkdir(out,{recursive:true});
const load=async p=>JSON.parse(await fs.readFile(path.join(root,p),'utf8'));
const source=await load('data/genesis_1_24_bes.json'), fmt=await load('data/genesis_1_24_bes_formato.json');
const expected=new Map(source.map(v=>['gn-'+v.chapter+'-'+v.verse,v.text]));
assert.equal(expected.size,659);assert.equal(fmt.length,659);
for(const v of fmt){assert.equal(v.parts.map(p=>p.text).join(''),expected.get('gn-'+v.chapter+'-'+v.verse));assert.equal(v.revisado,false);}
const layer=await load('editorial/t3-genesis-1-24/control-cobertura-y-capa-provisional.json');
const expectedLinks=new Map(layer.enlaces_propuestos.map(l=>[l.ref+'|'+l.inicio+'|'+l.id,l]));
assert.equal(expectedLinks.size,1203);
const resourcePlan=await load('editorial/t5-genesis-1-24/plan-insercion-recursos.json');
const approvedNotes=t6?(await load('editorial/t6-genesis-1-24/plan-revision-notas.json')).notas:[];
const profile=await fs.mkdtemp(path.join(os.tmpdir(),'t2-chrome-'));
const chrome=['google-chrome','google-chrome-stable','chromium','chromium-browser'].find(x=>{try{execFileSync('which',[x],{stdio:'ignore'});return true}catch{return false}});
if(!chrome)throw Error('No se encontró Chrome/Chromium instalado');
const proc=spawn(chrome,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--remote-debugging-port=9222','--user-data-dir='+profile,'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const base='http://127.0.0.1:9222';
const report={fase:t6?'T6':'T5',alcance:'maquetas T5; control DOM, imágenes, paneles, destinos locales y viewport; no aprobación visual humana',browser:chrome,viewports:{},errors:[]};
const ck=(ok,msg)=>{if(!ok)report.errors.push(msg)};
let ws;
try{
 let ready=false;for(let i=0;i<80;i++){try{ready=(await fetch(base+'/json/version')).ok}catch{}if(ready)break;await sleep(250)}
 if(!ready)throw Error('Chrome no inició');
 const target=await (await fetch(base+'/json/new?about:blank',{method:'PUT'})).json();
 ws=new WebSocket(target.webSocketDebuggerUrl);
 await new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true})});
 let seq=0;const waiting=new Map();
 ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.id&&waiting.has(m.id)){const {resolve,reject}=waiting.get(m.id);waiting.delete(m.id);m.error?reject(Error(JSON.stringify(m.error))):resolve(m.result)}});
 const call=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;waiting.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}))});
 const evaluate=async fn=>{const r=await call('Runtime.evaluate',{expression:'('+fn.toString()+')()',returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value};
 await call('Page.enable');
 const server=http.createServer(async(req,res)=>{try{const u=new URL(req.url,'http://127.0.0.1');const f=path.resolve(root,'.'+decodeURIComponent(u.pathname));if(!f.startsWith(root+path.sep))throw Error('ruta');const data=await fs.readFile(f);const types={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json','.svg':'image/svg+xml','.webp':'image/webp','.jpg':'image/jpeg','.png':'image/png'};res.writeHead(200,{'Content-Type':types[path.extname(f)]||'application/octet-stream'});res.end(data)}catch{res.writeHead(404);res.end('Not found')}});await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 const site='http://127.0.0.1:'+server.address().port+'/editorial/t5-genesis-1-24/candidato/';
 try{
 for(const [label,width,height] of [['escritorio',1280,900],['movil',390,844]]){
  await call('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
  const totals={versiculos:0,exactos:0,anclas_historicas:0,notas:0,destinos_notas:0,parrafos:0,cortes:0,rayas:0,incisos:0,href_sin_destino:0},seen=new Set(),seenLinks=new Set(),per=[];
  for(let i=1;i<=15;i++){
   const file=path.join(draft,String(i).padStart(2,'0'),'index.html'),url=pathToFileURL(file).href;
   await call('Page.navigate',{url});
   let loaded=false;for(let t=0;t<80;t++){try{loaded=await evaluate(()=>document.readyState==='complete'&&!!document.querySelector('.verse-inline'));if(loaded&&await evaluate(()=>location.href)===url)break}catch{}await sleep(50);}
   ck(loaded,label+' escena '+i+' carga');
   const r=await evaluate(async()=>{
    const imgs=[...document.querySelectorAll('img')];await Promise.all(imgs.map(img=>img.decode().catch(()=>{})));
    const figures=[...document.querySelectorAll('.t5-figure')].map(f=>({asset:f.dataset.asset,src:f.querySelector('img')?.getAttribute('src'),ok:!!f.querySelector('img')?.naturalWidth,alt:f.querySelector('img')?.alt,side:!!f.closest('.t5-side'),after:f.closest('.resource-slot')?.dataset.after||f.closest('[data-panel]')?.dataset.after}));
    const sidebar=document.querySelector('.t5-side');const sidebarVisible=!!sidebar&&getComputedStyle(sidebar).display!=='none';const buttons=[...document.querySelectorAll('.t5-side-nav button')];let panelTest=true;if(sidebarVisible&&buttons.length>1){buttons.at(-1).click();panelTest=!sidebar.querySelectorAll('[data-panel]')[buttons.length-1].hidden;buttons[0].click();}
    return await (()=>{
    const ids=[...document.querySelectorAll('[id]')].map(e=>e.id);
    const verses=[...document.querySelectorAll('.verse-inline')].map(v=>{const b=v.querySelector('.bes-text').cloneNode(true);b.querySelectorAll('[data-source-char]').forEach(x=>x.replaceWith(document.createTextNode(x.dataset.sourceChar)));return [v.id,b.textContent]});
    const dashes=[...document.querySelectorAll('.p2-spoken-dash')];
    const badDash=dashes.filter(x=>{if(x.previousElementSibling?.classList.contains('p2-dialogue-break'))return false;const v=x.closest('.verse-inline');if(!v)return true;const t=v.querySelector('.bes-text');if(t?.textContent?.trim().startsWith('—'))return false;if(v.previousElementSibling?.classList.contains('p2-inline-narrator-mark')||v.querySelector('.p2-inline-narrator-mark'))return false;return true}).map(x=>x.closest('.verse-inline')?.id);
    const noTarget=[...document.querySelectorAll('a[href^="#"]')].filter(a=>!document.getElementById(a.hash.slice(1))).map(a=>a.hash);
    const entityLinks=[...document.querySelectorAll('a.entry-link')].map(a=>{const b=a.cloneNode(true);b.querySelectorAll('[data-source-char]').forEach(x=>x.replaceWith(document.createTextNode(x.dataset.sourceChar)));return {key:a.dataset.ref+'|'+a.dataset.inicio+'|'+a.dataset.entry,text:b.textContent,nested:!!a.querySelector('a'),id:a.dataset.entry,href:a.getAttribute('href'),ref:a.closest('.verse-inline')?.id}});
    const noteCheck={visible:[...document.querySelectorAll('.notes li[id^="fn-"]')].map(e=>({id:Number(e.id.slice(3)),text:e.textContent,number:e.getAttribute('value'),returnLink:!!e.querySelector('a[href="#fnref-'+e.id.slice(3)+'"]')})),markers:[...document.querySelectorAll('sup.fn-marker a[id^="fnref-"]')].map(e=>({id:Number(e.id.slice(6)),ref:e.closest('.verse-inline')?.id})),retired:[...document.querySelectorAll('.legacy-note-anchor')].map(e=>({id:e.id,ref:e.closest('.verse-inline')?.id,text:e.textContent})),door:document.querySelector('#fn-150 a[data-entry="objetos/puerta"]')?.getAttribute('href'),italic:document.querySelector('#fn-150 em')?.textContent};
    return {noteCheck,figures,sidebarVisible,panelTest,entityLinks,ids,verses,badDash,noTarget,width:document.documentElement.scrollWidth,noteRefs:ids.filter(x=>/^fnref-\d+$/.test(x)).length,notes:ids.filter(x=>/^fn-\d+$/.test(x)).length,legacy:ids.filter(x=>/^v\d+(?:-\d+)?$/.test(x)).length,paragraphs:document.querySelectorAll('.prose-paragraph').length,cuts:document.querySelectorAll('.resource-slot').length,dashes:dashes.length,incisos:document.querySelectorAll('.p2-inline-narrator-mark').length,otherHrefs:[...document.querySelectorAll('a[href]:not([href^="#"])')].map(a=>a.getAttribute('href')),cases:{response:document.querySelectorAll('#gn-18-15 .speech .divine').length,prayer:document.querySelectorAll('#gn-24-12 .thought').length,prayerDash:document.querySelectorAll('#gn-24-12 .p2-spoken-dash').length,quote:document.querySelectorAll('#gn-24-7 .speech .divine').length}};
    })();
   });
   const plan=resourcePlan.recursos.filter(x=>x.escena===i);const keys=new Set(r.figures.map(x=>x.asset));ck(keys.size===plan.length&&plan.every(x=>keys.has(x.asset)),label+' escena '+i+' cobertura recursos');ck(r.figures.every(x=>x.ok&&x.alt),label+' escena '+i+' imagen no cargada o sin alt');for(const fig of r.figures){const ex=plan.find(x=>x.asset===fig.asset);ck(!!ex&&fig.after===ex.despues&&path.resolve(path.dirname(file),decodeURIComponent(fig.src))===path.resolve(root,ex.fuente),label+' recurso '+fig.asset+' ruta o posición');}ck(r.sidebarVisible===(label==='escritorio')&&r.panelTest,label+' panel lateral '+i);
   ck(r.ids.length===new Set(r.ids).size,label+' escena '+i+' IDs duplicados');
   if(t6){const exp=approvedNotes.filter(n=>n.escena===i),visible=exp.filter(n=>n.decision_T6!=='retirar'),retired=exp.filter(n=>n.decision_T6==='retirar');const nc=r.noteCheck;
    ck(nc.visible.length===visible.length&&nc.markers.length===visible.length,label+' escena '+i+' notas visibles');
    for(const n of visible){const a=nc.visible.find(x=>x.id===n.id),m=nc.markers.find(x=>x.id===n.id);ck(!!a&&a.number===String(n.id)&&a.returnLink&&!!m&&m.ref==='gn-'+n.ref.replace(':','-'),label+' nota '+n.id+' numeración/retorno/referencia');}
    ck(nc.retired.length===retired.length*2,label+' escena '+i+' anclas retiradas');
    for(const n of retired)for(const id of ['fn-'+n.id,'fnref-'+n.id])ck(nc.retired.some(a=>a.id===id&&a.ref==='gn-'+n.ref.replace(':','-')&&a.text===''),label+' ancla retirada '+id);
    if(i===15)ck(nc.door?.endsWith('objetos/puerta/index.html')&&nc.italic==='posean tus descendientes la puerta de sus enemigos',label+' nota 150 cursiva y ficha');
   }
   ck(r.width<=width+1,label+' escena '+i+' overflow '+r.width);
   ck(!r.badDash.length,label+' escena '+i+' rayas sin salto o inciso '+r.badDash.join(','));
   ck(!r.noTarget.length,label+' escena '+i+' ancla ausente '+r.noTarget.join(','));
   for(const href of r.otherHrefs){if(!/^[a-z]+:/i.test(href)){const rel=decodeURIComponent(href.split(/[?#]/)[0]);if(rel)ck(existsSync(path.resolve(path.dirname(file),rel)),label+' escena '+i+' ruta ausente '+href)}}
   for(const l of r.entityLinks){const ex=expectedLinks.get(l.key);ck(!!ex&&!seenLinks.has(l.key)&&!l.nested&&l.text===ex.termino&&l.ref==='gn-'+ex.ref.replace(':','-')&&l.href.endsWith(ex.id+'/index.html'),label+' enlace '+l.key);seenLinks.add(l.key)}
   let exact=0;for(const [k,v] of r.verses){ck(!seen.has(k),label+' duplicado '+k);seen.add(k);ck(expected.get(k)===v,label+' texto distinto '+k);exact+=Number(expected.get(k)===v)}
   if(i===13)ck(r.cases.response===1,label+' Gn 18:15 color');
   if(i===15){ck(r.cases.prayer===1&&r.cases.prayerDash===0,label+' Gn 24:12 pensamiento');ck(r.cases.quote>=1,label+' Gn 24:7 cita divina')}
   for(const [k,v] of Object.entries({versiculos:r.verses.length,exactos:exact,anclas_historicas:r.legacy,notas:r.noteRefs,destinos_notas:r.notes,parrafos:r.paragraphs,cortes:r.cuts,rayas:r.dashes,incisos:r.incisos,href_sin_destino:r.noTarget.length}))totals[k]+=v;
   const metrics=await call('Page.getLayoutMetrics'),h=Math.ceil(metrics.cssContentSize.height);
   const img=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:{x:0,y:0,width,height:h,scale:1}});
   await fs.writeFile(path.join(out,String(i).padStart(2,'0')+'-'+label+'.png'),Buffer.from(img.data,'base64'));
   per.push({recursos:keys.size,escena:i,versiculos:r.verses.length,exactos:exact,ancho_scroll:r.width,rayas:r.dashes,incisos:r.incisos,parrafos:r.paragraphs});
  }
  ck(seenLinks.size===expectedLinks.size,label+' cobertura enlaces '+seenLinks.size);
  totals.enlaces=seenLinks.size;
  totals.recursos=resourcePlan.recursos.length;
  ck(seen.size===659&&[...expected.keys()].every(k=>seen.has(k)),label+' cobertura');
  for(const [k,v] of Object.entries({versiculos:659,exactos:659,anclas_historicas:114,notas:153,destinos_notas:153,parrafos:307,cortes:47,rayas:185,href_sin_destino:0}))ck(totals[k]===v,label+' '+k+'='+totals[k]+' esperado '+v);
  if(t6){totals.notas_visibles=149;totals.notas_retiradas=4;}report.viewports[label]={totales:totals,escenas:per};
 }
 const navigate=async (url,fn)=>{await call('Page.navigate',{url});for(let i=0;i<120;i++){try{if(await evaluate(fn))return true}catch{}await sleep(50)}return false};
 await call('Emulation.setDeviceMetricsOverride',{width:1280,height:900,deviceScaleFactor:1,mobile:false});
 const mapURL=site+'visores/mapas/index.html';
 let ready=await navigate(mapURL+'#mapa=ararat&lugar=lugares/montes-de-ararat',()=>document.querySelector('#map-status')?.textContent.includes('Ararat / Urartu'));
 ck(ready,'visor: Ararat cargado y rótulo regional');
 if(ready){const a=await evaluate(()=>{const svg=document.querySelector('#map-canvas').shadowRoot.querySelector('svg'),v=svg.getAttribute('viewBox');document.getElementById('map-in').click();const zoom=svg.getAttribute('viewBox')!==v;document.getElementById('map-reset').click();return {zoom,reset:svg.getAttribute('viewBox')===v,options:document.getElementById('map-select').options.length,ficha:[...document.querySelectorAll('#map-caption a')].some(a=>a.href.includes('lugares/montes-de-ararat/index.html'))};});ck(a.zoom&&a.reset&&a.options===26&&a.ficha,'visor: zoom, catálogo 26 y ficha Ararat')}
 ready=await navigate(mapURL+'#mapa=viaje-1&contexto=lugares%2Fencina-de-more',()=>document.querySelector('#map-status')?.textContent.includes('sin punto propio'));
 ck(ready,'visor: contexto More sin punto');
 if(ready){const a=await evaluate(()=>{const input=document.getElementById('map-search');input.value='Encina de More';input.dispatchEvent(new Event('input',{bubbles:true}));return {found:[...document.querySelectorAll('#map-results a')].some(a=>a.textContent.includes('Encina de More')),ficha:[...document.querySelectorAll('#map-caption a')].some(a=>a.href.includes('encina-de-more/index.html'))};});ck(a.found&&a.ficha,'visor: búsqueda y ficha More')}
 ready=await navigate(mapURL+'#mapa=guerra-2&lugar=lugares/el-paran',()=>document.querySelector('#map-status')?.textContent.includes('El-Parán'));
 ck(ready,'visor: El-Parán resaltado');
 if(ready)ck(await evaluate(()=>document.querySelector('#map-caption').textContent.includes('Arabá')&&[...document.querySelectorAll('#map-caption a')].some(a=>a.href.includes('el-paran/index.html'))),'visor: hipótesis y ficha El-Parán');
 const geneURL=site+'visores/genealogias/index.html';
 ready=await navigate(geneURL+'#lamina=03',()=>document.querySelector('#viewer svg')?.textContent.includes('Asquenaz'));
 ck(ready,'visor genealógico: Asquenaz');
 ready=await navigate(geneURL+'#lamina=04',()=>document.querySelector('#viewer svg')?.textContent.includes('Put'));
 ck(ready,'visor genealógico: Put');
 if(ready)ck(await evaluate(()=>[...document.querySelectorAll('#viewer svg title')].some(t=>t.textContent==='casluhim->filisteos')),'visor genealógico: PA-04a');
 report.visores={mapas:26,casos:['Ararat','More','El-Parán','lámina 03','lámina 04'],interaccion:'zoom, restablecer, búsqueda, fichas, selección de láminas'};
 }finally{await new Promise(resolve=>server.close(resolve));}
}catch(e){report.errors.push(String(e));}finally{ws?.close();proc.kill();await fs.writeFile(path.join(out,'informe.json'),JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));}
if(report.errors.length)process.exitCode=1;
