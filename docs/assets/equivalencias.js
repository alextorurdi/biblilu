(()=>{
'use strict';
const $=id=>document.getElementById(id);
const modes=$('um-modes'),table=$('equivalencias'),query=$('um-query'),group=$('um-group');
const data=JSON.parse($('um-data').textContent);
const normalize=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim();
function el(parent,tag,text,cls){
 const node=document.createElement(tag);
 if(text!=null)node.textContent=text;
 if(cls)node.className=cls;
 parent.append(node);return node
}
for(const g of data){
 group.add(new Option(g.title,g.title));
 g.box=el($('um-tables'),'div');
 g.count=el(el(g.box,'h2',g.title),'span');
 for(const part of g.parts){
  const t=part.box=el(g.box,'table');
  const cap=el(t,'caption',part.title);
  if(part.scale)el(cap,'span',part.scale);
  const heading=el(el(t,'thead'),'tr');
  for(const name of ['Unidad','Relación o uso','Equivalencia'])el(heading,'th',name).scope='col';
  const list=el(t,'tbody');
  for(const r of part.rows){
   const tr=r.tr=el(list,'tr'),th=el(tr,'th');th.scope='row';
   const link=el(th,'a',r.name);
   link.href=r.slug+'/index.html';link.dataset.entry='medidas/'+r.slug;
   el(link,'small',r.sub);
   el(tr,'td',r.relation);
   const v=el(tr,'td');
   el(v,'b',r.value);
   el(v,'span',r.status,'um-grade'+(['Variable','Incierta','Contextual'].includes(r.status)?' casual':''));
   if(r.size!=null){
    const bar=el(v,'span',null,'um-bar');bar.setAttribute('aria-hidden','true');
    el(bar,'i').style.width=r.size+'%';
   }
   r.search=normalize([g.title,part.title,r.name,r.sub,...r.aliases,r.relation,r.value,r.status].join(' '));
   tr.onclick=e=>{if(!e.target.closest('a')&&!getSelection().toString()&&!e.ctrlKey&&!e.metaKey)link.click()};
  }
 }
 const up=el(g.box,'button','Volver a los filtros ↑','um-up');
 up.type='button';
 up.onclick=()=>{modes.scrollIntoView({behavior:'instant'});group.focus({preventScroll:true})};
}
function filter(){
 const tokens=normalize(query.value).split(/\s+/);
 let total=0;
 for(const g of data){
  let count=0;
  for(const part of g.parts){
   let n=0;
   for(const r of part.rows){
    r.tr.hidden=!!(group.value&&group.value!==g.title)||!tokens.every(s=>r.search.includes(s));
    if(!r.tr.hidden)n++;
   }
   part.box.hidden=!n;count+=n
  }
  g.box.hidden=!count;g.count.textContent=count;total+=count
 }
 $('um-count').textContent=total?total+' de 66 entradas':'Sin coincidencias. Prueba otro término o restablece los filtros.';
}
function sync(){
 const show=location.hash==='#equivalencias';
 $('um-alpha').hidden=show;table.hidden=!show;
 for(const a of modes.children){
  if((a.hash==='#equivalencias')===show)a.setAttribute('aria-current','page');
  else a.removeAttribute('aria-current')
 }
}
group.onchange=filter;query.oninput=filter;
$('um-clear').onclick=()=>{group.value=query.value='';filter();query.focus()};
modes.hidden=false;filter();sync();
window.addEventListener('hashchange',sync);
window.addEventListener('pageshow',()=>{sync();filter()});
})();
