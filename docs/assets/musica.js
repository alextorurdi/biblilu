(()=>{
 document.getElementById("modos").hidden=false;
 const host=document.getElementById('musica');
 const alpha=document.getElementById('directorio-instrumentos');
 const tab=document.getElementById('modo-visual');
 const list=document.getElementById('modo-lista');
 function toggle(visual){
   alpha.hidden=visual;
   host.hidden=!visual;
   tab.setAttribute('aria-pressed',visual);
   list.setAttribute('aria-pressed',!visual);
 }
 function setMode(visual){
   toggle(visual);
   const url=new URL(location.href);
   url.hash=visual?'musica':'';
   history.replaceState({...history.state,musica:null},'',url);
 }
 list.onclick=()=>setMode(false);
 tab.onclick=()=>{
   setMode(true);
   if(!host.shadowRoot)mount();
 };
 const saved=history.state?.musica;
 if(saved && performance.getEntriesByType('navigation')[0]?.type==='back_forward'){
   toggle(true);
   mount(saved);
 }else if(location.hash==='#musica'){
   tab.click();
   requestAnimationFrame(()=>document.getElementById('modos').scrollIntoView({block:'start'}));
 }
 window.addEventListener('hashchange',()=>{
   if(location.hash==='#musica')tab.click();
   else if(!location.hash)list.click();
 });
 function mount(previous){
 const root=host.attachShadow({mode:'open'});
 root.append(document.getElementById('plantilla-musica').content.cloneNode(true));
 const {data,groups,labels,pics,notes,centers,names,cautions}=JSON.parse(document.getElementById('datos-musica').textContent);
 const areas=Object.assign({},...groups);
const el=id=>root.getElementById(id), frame=el('frame'), scene=el('scene'),keys=Object.keys(areas);
let selected='',touch='',zoom=1,x=0,y=0,origin,drag=false;
function render(){
 x=Math.max(frame.clientWidth*(1-zoom),Math.min(x,0));y=Math.max(frame.clientHeight*(1-zoom),Math.min(y,0));
 scene.style.transform='translate('+x+'px,'+y+'px) scale('+zoom+')';
 frame.style.touchAction=zoom>1?'none':'pan-y';
}
function center(k){
 const b=el(k).getBBox();x=frame.clientWidth*(.5-zoom*(b.x+b.width/2)/1536);y=frame.clientHeight*(.5-zoom*(b.y+b.height/2)/1024);render()
}
function findView(k,details){
 return groups.findIndex((g,i)=>(i>=4)===details && k in g)
}
// El diálogo devuelve el foco al origen, que puede haber quedado lejos del ratón.
let mouseCard=false;
document.addEventListener('click',e=>{
 if(e.isTrusted&&!document.getElementById('entry-dialog').open)mouseCard=e.pointerType==='mouse'&&e.detail>0;
},true);
document.getElementById('entry-dialog').addEventListener('close',()=>{
 if(!mouseCard)return;
 mouseCard=false;
 requestAnimationFrame(()=>{
  if(!document.getElementById('entry-dialog').open&&!scene.querySelector('polygon:hover'))select('');
 });
});
function select(k,move=false){
 if(k && areas[k] && !(k in groups[current]))show(findView(k,current>=4));selected=k;for(const j of keys)el(j).classList.toggle('active',j===k);
 el('status').textContent=k?[data[k].n,data[k].t,data[k].aviso].filter(Boolean).join(' · '):'Toca una vez para identificar y otra para abrir. Con ratón, haz clic.';
 root.querySelectorAll('[data-key]').forEach(b=>b.classList.toggle('active',b.dataset.key===k));el('read').hidden=!k;if(move&&zoom>1&&areas[k])center(k)
}
function openCard(k){
 const trigger=document.createElement('a');
 trigger.href='../'+data[k].id+'/index.html';
 trigger.dataset.entry=data[k].id;
 trigger.hidden=true;
 document.body.append(trigger);
 const origin=root.activeElement;
 document.getElementById('entry-dialog').addEventListener('close',()=>{
   trigger.remove();
   if(origin && !root.activeElement && document.activeElement===document.body)origin.focus({preventScroll:true});
 },{once:true});
 trigger.click();
   const dialog=document.getElementById('entry-dialog');
   const obs=new MutationObserver(()=>{
     if(!dialog.open)return;
     obs.disconnect();
     if(data[k].aviso){
       const caution=document.createElement('p');caution.className='dialog-text';caution.textContent=data[k].aviso;
       caution.style.cssText='font-size:0.9em;color:#6b5309;border-left:3px solid #bca968;padding-left:12px';
       dialog.querySelector('a.button')?.before(caution);
     }
   });
   obs.observe(dialog,{attributes:true,attributeFilter:['open']});
   dialog.addEventListener('close',()=>obs.disconnect(),{once:true});
}
for(const k of keys){
 const p=document.createElementNS(scene.namespaceURI,'polygon');p.id=k;p.setAttribute('points',areas[k]);p.setAttribute('tabindex','0');p.setAttribute('role','button');p.setAttribute('aria-label',data[k].n+' '+data[k].t);scene.append(p);
 const b=p.getBBox(),t=document.createElementNS(scene.namespaceURI,'text');t.id='name-'+k;t.textContent=data[k].short||data[k].n;if(t.textContent.length>12)t.classList.add('long');t.setAttribute('x',data[k].xy?.[0]??(b.x+b.width/2));t.setAttribute('y',data[k].xy?.[1]??(b.y+b.height*.55));scene.append(t);
 p.onpointerleave=e=>{if(e.pointerType==='mouse'&&selected===k)select('')};
 p.onpointermove=e=>{if(e.pointerType==='mouse'&&!e.buttons&&selected!==k&&(e.movementX||e.movementY))select(k)};
 p.onfocus=()=>select(k,!origin&&!document.getElementById('entry-dialog').open);
 p.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();openCard(k)}};
 p.onclick=e=>{if(drag)return;select(k);if(e.pointerType==='touch'&&touch!==k){touch=k;return}touch='';openCard(k)}
}
for(const k of Object.keys(data).sort((a,b)=>data[a].n.localeCompare(data[b].n,'es',{ignorePunctuation:true}))){
 const btn=document.createElement('button');btn.dataset.key=k;btn.textContent=data[k].n;btn.onclick=()=>{select(k,true);openCard(k)};el(areas[k]?'alpha':'groups').append(btn)
}
let current=0;
const last=[0,4];
function switchView(detail){
 if((current>=4)===detail)return;
 const key=selected, target=last[Number(detail)];
 show(key && areas[key] && !(key in groups[target])?findView(key,detail):target);
 if(key)select(key);
}
el('stories').onclick=()=>switchView(false);
el('details').onclick=()=>switchView(true);

function show(i){
 current=i;zoom=1;x=y=0;touch='';render();scene.querySelector('image').setAttribute('href',pics[i]);
 scene.setAttribute('aria-label',labels[i]);
 keys.forEach(k=>{for(let a of [el(k),el('name-'+k)])a.style.display=k in groups[i]?'':'none'});
 const detail=i>=4;
 last[Number(detail)]=i;
 el('stories').setAttribute('aria-pressed',!detail);
 el('details').setAttribute('aria-pressed',detail);
 el('tabs').classList.toggle('stories',!detail);
 scene.classList.toggle('stories-scene',!detail);
 for(const [k,points] of Object.entries(groups[i])){
   const poly=el(k),t=el('name-'+k);
   poly.setAttribute('points',points);
   const b=poly.getBBox(), pos=centers[i][k] || [b.x+b.width/2,b.y+b.height*.55];
   t.setAttribute('x',pos[0]);t.setAttribute('y',pos[1]);
   t.textContent=names[i][k]||data[k].short||data[k].n;
   t.classList.toggle('long',t.textContent.length>12);
   data[k].aviso=cautions[i][k]||'';
 }
 [...el('tabs').children].forEach((a,j)=>{a.hidden=(j>=4)!==detail;a.setAttribute('aria-pressed',j===i)});select('');
 el('note').textContent=notes[i];
}
labels.forEach((n,i)=>{const a=document.createElement('button');a.textContent=n;a.onclick=()=>{el('find').value='';show(i)};el('tabs').append(a)});
el('read').onclick=()=>openCard(selected);
el('names').onclick=e=>e.currentTarget.setAttribute('aria-pressed',scene.classList.toggle('names'));
function scale(v){const next=Math.min(4,Math.max(1,v));x=(x-frame.clientWidth/2)*next/zoom+frame.clientWidth/2;y=(y-frame.clientHeight/2)*next/zoom+frame.clientHeight/2;zoom=next;if(areas[selected])center(selected);else render()}
el('plus').onclick=()=>scale(zoom*1.5);el('minus').onclick=()=>scale(zoom/1.5);
el('reset').onclick=()=>{scale(1);touch='';select('');el('find').value=''};
el('full').hidden=!document.fullscreenEnabled;
el('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
document.addEventListener('fullscreenchange',()=>{el('full').textContent=document.fullscreenElement?'Salir':'Pantalla completa';if(document.fullscreenElement)host.scrollIntoView()});
new ResizeObserver(render).observe(frame);
frame.onpointerdown=e=>{drag=false;origin=[e.clientX-x,e.clientY-y,e.clientX,e.clientY]};
frame.onpointermove=e=>{if(!origin||zoom===1)return;if(Math.hypot(e.clientX-origin[2],e.clientY-origin[3])>5){drag=true;frame.setPointerCapture(e.pointerId);x=e.clientX-origin[0];y=e.clientY-origin[1];render()}};
for(const type of ['pointerup','pointercancel'])window.addEventListener(type,()=>{origin=null});
let pinch;
function fingers(e){
 const [a,b]=e.touches,r=frame.getBoundingClientRect();
 return [(a.clientX+b.clientX)/2-r.left,(a.clientY+b.clientY)/2-r.top,Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY)]
}
frame.addEventListener('touchstart',e=>{
 if(e.touches.length===2){e.preventDefault();origin=null;drag=true;const [u,v,d]=fingers(e);pinch=[(u-x)/zoom,(v-y)/zoom,zoom/Math.max(1,d)]}
},{passive:false});
frame.addEventListener('touchmove',e=>{
 if(pinch&&e.touches.length===2){e.preventDefault();const [u,v,d]=fingers(e);zoom=Math.min(4,Math.max(1,d*pinch[2]));x=u-pinch[0]*zoom;y=v-pinch[1]*zoom;render()}
},{passive:false});
frame.ontouchend=()=>{pinch=null};
const norm=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/[ʿʾ]/g,'');
el('find').oninput=e=>{touch='';let q=norm(e.target.value.trim());let k=q&&(Object.keys(data).find(k=>norm(data[k].n)===q)||Object.keys(data).find(k=>[data[k].n,k,data[k].t,...data[k].v].some(s=>norm(s).includes(q))));select(k,true);if(q&&!k)el('status').textContent='Sin coincidencias en el índice visual.'};
el('find').onkeydown=e=>{if(e.key==='Enter'&&selected){e.preventDefault();openCard(selected)}};
function remember(){
 const state=host.hidden?null:{
   current,last,selected,zoom,dx:x/frame.clientWidth,dy:y/frame.clientHeight,
   names:scene.classList.contains('names'),query:el('find').value
 };
 history.replaceState({...history.state,musica:state},'');
}
document.getElementById('entry-dialog').addEventListener('click',event=>{
 if(event.target.closest('a')&&!host.hidden)remember();
},true);
list.addEventListener('click',remember);
window.addEventListener('pageshow',e=>{
 if(e.persisted&&!host.hidden)document.getElementById('entry-dialog').close();
});
if(previous?.last)last.splice(0,2,...previous.last);
show(previous && groups[previous.current]?previous.current:0);
if(previous){
 if(previous.names)el('names').click();
 el('find').value=previous.query;
 if(previous.selected in data)select(previous.selected);
 zoom=previous.zoom;
 x=previous.dx*frame.clientWidth;
 y=previous.dy*frame.clientHeight;
 requestAnimationFrame(()=>frame.scrollIntoView({block:'center'}));
}
render()

 }
})();
