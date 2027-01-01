(()=>{
'use strict';
const $=i=>document.getElementById('ff-'+i),box=document.getElementById('ecosistemas');
const {a,g,views,files}=JSON.parse($('data').textContent),env=Object.keys(g);
const order=views.map((v,i)=>i).sort((a,b)=>views[a][0]-views[b][0]);
let current=0,searchTarget=null;
function button(label,fn,host){const b=document.createElement('button');b.textContent=label;b.onclick=fn;host.append(b);return b}
function mark(e,active){e.setAttribute('aria-pressed',String(active))}
function entry(i,label,parent){
 const [slug,name]=a[i],el=document.createElement('a');
 el.href=slug+'/index.html';el.dataset.entry='animales/'+slug;el.textContent=label;el.title=name;el.setAttribute('aria-label',name);parent.append(el);return el
}
env.forEach((s,i)=>$('env').add(new Option(s,i)));
const scene=$('scene'), frame=$('stage'), cards=new Map(), shapes=new Map();

let zoom=1,x=0,y=0,origin,drag=false,selected=null,touch=null,serial=0;
function render(){
 x=Math.max(frame.clientWidth*(1-zoom),Math.min(x,0));
 y=Math.max(frame.clientHeight*(1-zoom),Math.min(y,0));
 scene.style.transform='translate('+x+'px,'+y+'px) scale('+zoom+')';
 frame.style.touchAction=scene.style.touchAction=zoom>1?'none':'pan-y';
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
  if(!document.getElementById('entry-dialog').open&&!scene.querySelector('polygon:hover')&&!$('key').querySelector('a:hover'))select(null);
 });
});
function select(i){
 selected=i;
 shapes.forEach((s,j)=>s.classList.toggle('active',i===j));
 cards.forEach((s,j)=>s.classList.toggle('active',i===j));
 $('status').textContent=i==null?'Toca una vez para identificar y otra para abrir. Con ratón, haz clic.':a[i][1];
 $('read').hidden=i==null;
}
// El enlace de la leyenda puede estar fuera de la pantalla. Al cerrar,
// el foco debe volver a la figura sin desplazar la lámina.
function openShape(i){
 const link=cards.get(i).cloneNode(false);
 link.hidden=true;
 box.append(link);
 shapes.get(i).focus({preventScroll:true});
 link.click();
 link.remove();
}
function scale(v){
 const next=Math.min(4,Math.max(1,v));
 x=(x-frame.clientWidth/2)*next/zoom+frame.clientWidth/2;
 y=(y-frame.clientHeight/2)*next/zoom+frame.clientHeight/2;zoom=next;
 if(zoom>1&&shapes.has(selected)){
  const b=shapes.get(selected).getBBox();
  x=frame.clientWidth*(.5-zoom*(b.x+b.width/2)/240);
  y=frame.clientHeight*(.5-zoom*(b.y+b.height/2)/420);
 }
 render()
}
$('plus').onclick=()=>scale(zoom*1.5);
$('minus').onclick=()=>scale(zoom/1.5);
$('reset').onclick=()=>{searchTarget=null;touch=null;select(null);scale(1);$('find').value='';$('results').hidden=true};
$('names').onclick=()=>mark($('names'),scene.classList.toggle('names'));
$('read').onclick=()=>cards.get(selected)?.click();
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
const svg=tag=>document.createElementNS(scene.namespaceURI,tag);
function show(k,save=true,focus=null){
 const seq=++serial;
 searchTarget=focus;current=k;const [group,title,note,points,related]=views[k];
 $('env').value=group;$('title').textContent=title;$('note').textContent=note;
 $('count').textContent=(order.indexOf(k)+1)+' / '+views.length;
 $('tabs').replaceChildren();const here=order.filter(j=>views[j][0]===group);
 $('tabs').hidden=here.length<2;
 here.forEach(j=>mark(button(views[j][1],()=>show(j),$('tabs')),j===k));
 touch=null;drag=false;zoom=1;x=y=0;render();
 scene.replaceChildren();scene.setAttribute('aria-label',title);
 frame.classList.remove('failed');frame.classList.add('busy');
 $('key').replaceChildren();$('related').replaceChildren();cards.clear();shapes.clear();select(null);
 points.forEach(([i])=>{
  const key=entry(i,a[i][1],$('key'));cards.set(i,key);
  key.onfocus=()=>select(i);key.onclick=()=>{searchTarget=null;select(i)};
  key.onpointerenter=e=>{if(e.pointerType==='mouse')select(i)};
  key.onpointerleave=e=>{if(e.pointerType==='mouse'&&selected===i)select(searchTarget)};
 });
 $('more').hidden=!related.length;related.forEach(i=>entry(i,a[i][1],$('related')));
 const img=svg('image');
 img.setAttribute('width',240);img.setAttribute('height',420);
 img.setAttribute('preserveAspectRatio','none');
 frame.style.aspectRatio=files[title].ratio;
 img.onerror=()=>{if(serial===seq)frame.classList.add('failed')};
 img.onload=()=>{
  if(serial!==seq)return;
  const labels=[];
  for(const [i,cx,cy,coords] of points){
   const poly=svg('polygon'),label=svg('text'),name=a[i][1];
   poly.setAttribute('points',coords);poly.setAttribute('role','button');poly.setAttribute('tabindex','0');
   poly.setAttribute('aria-label',name);poly.dataset.slug=a[i][0];
   shapes.set(i,poly);scene.append(poly);
   poly.onpointerleave=e=>{if(e.pointerType==='mouse'&&selected===i)select(searchTarget)};
 poly.onpointermove=e=>{if(e.pointerType==='mouse'&&!e.buttons&&(e.movementX||e.movementY))select(i)};
   poly.onfocus=()=>select(i);
   poly.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();select(i);openShape(i)}};
   poly.onclick=e=>{
    if(drag)return;searchTarget=null;
    select(i);
    if(e.pointerType==='touch'&&touch!==i){touch=i;return}
    touch=null;openShape(i)
   };
   label.textContent=name.split(' (')[0];label.setAttribute('aria-hidden','true');
   if(label.textContent.length>12)label.classList.add('long');
   label.setAttribute('x',cx);label.setAttribute('y',cy+2);labels.push(label)
  }
  scene.append(...labels);frame.classList.remove('busy');fitLabels();
  if(focus!=null){
   const dest=shapes.get(focus)||$('related').querySelector('[data-entry="animales/'+a[focus][0]+'"]');
   dest.focus({preventScroll:true});dest.scrollIntoView({block:'center'});
  }
 };
 img.setAttribute('href','../../assets/'+files[title].file+'?v='+files[title].sha256.slice(0,12));
 scene.append(img);
 if(save)history.replaceState({...history.state,plate:k},'', '#ecosistemas');
}
function fitLabels(){
 if(!scene.classList.contains('names')||box.hidden)return;
 const used=[];
 for(const text of scene.querySelectorAll('text')){
  const w=text.getComputedTextLength()/2+1;
  let xx=Number(text.dataset.cx??=text.getAttribute('x')),yy=Number(text.dataset.cy??=text.getAttribute('y'));
  xx=Math.max(w+1,Math.min(239-w,xx));
  for(const dy of [0,-11,11,-22,22,-33,33]){
   if(yy+dy<8||yy+dy>417||used.some(([u,v,r])=>Math.abs(u-xx)<r+w&&Math.abs(v-yy-dy)<10))continue;
   yy+=dy;break
  }
  text.setAttribute('x',xx);text.setAttribute('y',yy);used.push([xx,yy,w]);
 }
}
$('names').addEventListener('click',fitLabels);new ResizeObserver(fitLabels).observe(frame);
$('grid').onclick=()=>{const open=$('gallery').hidden;$('gallery').hidden=!open;$('grid').setAttribute('aria-expanded',open);
 if(!$('gallery').childElementCount){
  views.forEach((v,j)=>{
   const b=button('',()=>{show(j);$('gallery').hidden=true;$('grid').setAttribute('aria-expanded','false');$('grid').focus();box.scrollIntoView({block:'start'})},$('gallery'));
   const thumb=new Image();thumb.loading='lazy';thumb.alt='';thumb.src='../../assets/'+files[v[1]].file;
   b.append(thumb,document.createTextNode((j+1)+' · '+v[1]));
  });
 }
};
const jump=step=>show(order[(order.indexOf(current)+step+order.length)%order.length]);
$('prev').onclick=()=>jump(-1);$('next').onclick=()=>jump(1);
$('env').onchange=()=>show(views.findIndex(v=>v[0]===+$('env').value));
$('full').hidden=!document.fullscreenEnabled;
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen().then(()=>box.scrollIntoView());
document.addEventListener('fullscreenchange',()=>{$('full').textContent=document.fullscreenElement?'Salir':'Pantalla completa'});
const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
$('find').oninput=()=>{
 const q=norm($('find').value.trim()),res=$('results');res.replaceChildren();res.hidden=!q;if(!q)return;
 a.forEach(([slug,name],i)=>{
  if(!norm(name+' '+slug).includes(q))return;
  let k=views.findIndex(v=>v[3].some(p=>p[0]===i)),point=k>=0;
  if(!point)k=views.findIndex(v=>v[4].includes(i));
  button(name+' · '+views[k][1]+(point?'':' · relacionada'),()=>{
    $("find").value="";res.hidden=true;show(k,true,i);
  },res)
 });if(!res.childElementCount)res.textContent='Sin coincidencias.';
};
function sync(){
 const visual=location.hash==='#ecosistemas';
 $('list').hidden=visual;box.hidden=!visual;mark($('alpha'),!visual);mark($('visual'),visual);
 if(visual&&(!scene.childElementCount||history.state?.plate!==current))show(views[history.state?.plate]?history.state.plate:current,false)
}
$('mode').hidden=false;
$('visual').onclick=()=>{history.replaceState({...history.state,plate:current},'','#ecosistemas');sync()};
$('alpha').onclick=()=>{history.replaceState(history.state,'',location.pathname+location.search);sync()};
addEventListener('hashchange',sync);addEventListener('pageshow',sync);sync()
})();
