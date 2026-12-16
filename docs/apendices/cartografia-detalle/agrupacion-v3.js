/* RL-04b.2d.16d: screen-space groups; canonical coordinates remain immutable. */
(() => {
  'use strict';
  const radius = 36;
  const layer = el('g', {id:'clusters'}, map);
  const panel = document.createElement('section');
  panel.id = 'cluster-panel'; panel.hidden = true;
  panel.setAttribute('aria-labelledby','cluster-heading');
  $('selection').before(panel);
  const style = document.createElement('style');
  style.textContent = '#cluster-panel{border:1px solid #87978b;border-radius:4px;padding:12px;margin:12px 0;background:#fff}#cluster-panel h2{font-size:18px;margin:0 0 8px}#cluster-panel ul{list-style:none;padding:0;margin:8px 0}#cluster-panel li button{width:100%;text-align:left;margin:3px 0;overflow-wrap:anywhere}.cluster{cursor:pointer}.cluster:focus{outline:none}.cluster:focus .cluster-disc,.cluster:hover .cluster-disc{stroke:#a4471d;stroke-width:3}.cluster-count{font:700 12px Arial,sans-serif;pointer-events:none}.marker-hit{fill:transparent;pointer-events:all}';
  document.head.append(style);
  const note = document.createElement('span');
  note.textContent = ' · Número: grupo de referentes próximos (no una localización común).';
  document.querySelector('.legend').append(note);
  const nodes = [...document.querySelectorAll('.marker')];
  for (const g of nodes) {
    const scale = g.querySelector('.scale');
    const hit = el('circle',{r:12,class:'marker-hit'},scale);
    scale.insertBefore(hit,scale.firstChild);
  }
  let groups = new Map(), active = null;
  function closePanel(restore=false) {
    const key=active; active=null; panel.hidden=true; panel.replaceChildren();
    if (restore && groups.has(key)) groups.get(key).node.focus();
  }
  function showPanel(key) {
    const group=groups.get(key); if(!group) return;
    if(active===key && !panel.hidden){closePanel(true);return;}
    active=key; panel.replaceChildren(); panel.hidden=false;
    const heading=document.createElement('h2'); heading.id='cluster-heading'; heading.textContent=group.ids.length+' referentes próximos';
    const close=document.createElement('button'); close.type='button'; close.textContent='Cerrar grupo'; close.onclick=()=>closePanel(true);
    const list=document.createElement('ul');
    for (const i of group.ids) {
      const li=document.createElement('li'), b=document.createElement('button'); b.type='button'; b.dataset.member=String(i);
      b.textContent=(markers[i][0]?'Tribu: ':'Lugar: ')+markers[i][3];
      b.onclick=()=>{closePanel();choose(i);$('selection').querySelector('a')?.focus();}; li.append(b);list.append(li);
    }
    panel.append(heading,close,list); list.querySelector('button').focus();
  }
  panel.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();closePanel(true);}});
  const originalLayout=layout;
  layout=function(){
    const focused=document.activeElement?.dataset?.clusterKey;
    map.setAttribute('viewBox',view.join(' '));
    const ctm=map.getScreenCTM();
    if(!ctm||!ctm.a||!ctm.d){originalLayout();return;}
    const scale=1/Math.hypot(ctm.a,ctm.b), bounds=map.getBoundingClientRect();
    const visible=[];
    for(const g of nodes){
      const i=+g.dataset.index,m=markers[i],show=permitted(m)&&inside(m,view);
      g.style.display=show?'':'none';g.setAttribute('tabindex',show?'0':'-1');g.querySelector('.scale').setAttribute('transform',`scale(${scale})`);g.querySelector('.label').style.visibility='hidden';
      if(show){const p=new DOMPoint(m[1],m[2]).matrixTransform(ctm);visible.push({i,x:p.x,y:p.y});}
    }
    // Greedy fixed representatives, rather than transitive chaining or moving coordinates.
    const buckets=[];
    for(const p of visible){let best=null,dist=Infinity;for(const b of buckets){const d=Math.hypot(p.x-b.x,p.y-b.y);if(d<=radius&&d<dist){best=b;dist=d;}}if(best)best.ids.push(p.i);else buckets.push({x:p.x,y:p.y,ids:[p.i]});}
    groups=new Map(); layer.replaceChildren();
    const occupied=[]; const singles=[];
    for(const b of buckets){
      if(b.ids.length===1){singles.push(nodes[b.ids[0]]);occupied.push({left:b.x-12,right:b.x+12,top:b.y-12,bottom:b.y+12,i:b.ids[0]});continue;}
      const key=b.ids.join(','),m=markers[b.ids[0]];
      for(const i of b.ids){nodes[i].style.display='none';nodes[i].setAttribute('tabindex','-1');}
      const g=el('g',{class:'cluster',transform:`translate(${m[1]} ${m[2]})`,role:'button',tabindex:0,'aria-label':b.ids.length+' referentes próximos','data-cluster-key':key},layer);
      const sz=el('g',{transform:`scale(${scale})`},g);
      el('circle',{r:18,class:'marker-hit'},sz);
      el('circle',{r:14,class:'cluster-disc',fill:b.ids.includes(selected)?'#a4471d':'#285d4a',stroke:'#fff','stroke-width':2},sz);
      el('text',{class:'cluster-count',x:0,y:0,dy:'.35em','text-anchor':'middle',fill:'#fff'},sz).textContent=b.ids.length;
      g.onclick=()=>showPanel(key);g.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();showPanel(key);}};
      groups.set(key,{ids:b.ids,node:g});occupied.push({left:b.x-18,right:b.x+18,top:b.y-18,bottom:b.y+18,i:-1});
    }
    if(active!==null&&!groups.has(active))closePanel();
    if(focused&&groups.has(focused))groups.get(focused).node.focus();
    singles.sort((a,b)=>(+b.dataset.index===selected)-(+a.dataset.index===selected));
    for(const g of singles){const t=g.querySelector('.label');t.style.visibility='visible';const r=t.getBoundingClientRect(),i=+g.dataset.index;
      if(r.right>bounds.right-2||r.left<bounds.left||r.top<bounds.top||r.bottom>bounds.bottom||occupied.some(q=>q.i!==i&&r.left<q.right+3&&r.right>q.left-3&&r.top<q.bottom+3&&r.bottom>q.top-3))t.style.visibility='hidden';else occupied.push({left:r.left,right:r.right,top:r.top,bottom:r.bottom,i:-1});}
  };
  // Preserve the alternative full list and all existing controls.
  layout();
})();
