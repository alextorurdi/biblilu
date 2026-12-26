(() => {
  const base=document.body.dataset.base||'';
  const dialog=document.querySelector('#entry-dialog');
  let entriesPromise, modalOrigin, requestSerial=0;
  document.addEventListener('click',async event=>{
    const link=event.target.closest('a[data-entry]');
    if(!link||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey||event.button!==0)return;
    if(!dialog)return;
    event.preventDefault();
    const request=++requestSerial;
    try{
      entriesPromise ||= fetch(base+'assets/entries.json').then(r=>{if(!r.ok)throw Error('fichas');return r.json()});
      const entry=(await entriesPromise)[link.dataset.entry==='lugares/tigris'?'lugares/hidekel':link.dataset.entry];if(request!==requestSerial)return;if(!entry)throw Error('entrada');
      const tribe=entry.tribe_modal, material=entry.material_modal, object=entry.object_modal, living=entry.living_modal, instrument=link.dataset.entry.startsWith('instrumentos/')?entry.instrument_modal:null;
      modalOrigin=link;
      const content=document.querySelector('#dialog-content');content.replaceChildren();
      const cat=document.createElement('p');cat.className='eyebrow';cat.textContent=entry.category;
      const title=document.createElement('h2');title.id='dialog-title';title.textContent=instrument?instrument.name:living?living.name:object?object.name:material?material.name:tribe?tribe.name:entry.title;
      if(tribe?.transliteration){const sub=document.createElement('span');sub.className='tribe-title-secondary';sub.style.display='block';sub.style.fontSize='.65em';sub.style.fontWeight='normal';sub.textContent=tribe.transliteration;title.append(sub);}
      if(material?.transliteration){const sub=document.createElement('span');sub.className='material-title-secondary';sub.style.display='block';sub.style.fontSize='.65em';sub.style.fontWeight='normal';sub.style.fontStyle='italic';sub.textContent=material.transliteration;title.append(sub);}
      if(object?.transliteration){const sub=document.createElement('span');sub.className='object-title-secondary';sub.textContent=object.transliteration;title.append(sub);}
      if(living?.transliteration||living?.qualifier){const sub=document.createElement('span');sub.className='living-title-secondary';sub.style.display='block';sub.style.fontSize='.65em';sub.style.fontWeight='normal';if(living.transliteration)sub.style.fontStyle='italic';sub.textContent=living.transliteration||'('+living.qualifier+')';title.append(sub);}
      if(instrument?.transliteration){const sub=document.createElement('span');sub.className='instrument-title-secondary';sub.textContent=instrument.transliteration;title.append(sub);}
      if(entry.onomastico_modal){const sub=document.createElement('span');sub.className='place-secondary';sub.lang='he-Latn';sub.textContent=entry.onomastico_modal.subtitulo;title.append(sub)}
      const place=entry.place_modal;
      if(place?.subtitle){const sub=document.createElement('span');sub.className='place-secondary';sub.textContent=place.subtitle;title.append(sub);}
      const paragraphs=place?place.paragraphs:instrument?instrument.paragraphs:living?living.paragraphs:object?object.paragraphs:material?material.paragraphs:[entry.body];
      const texts=paragraphs.map(body=>{const p=document.createElement('p');p.className='dialog-text';p.textContent=body;return p;});
      const full=document.createElement('a');full.href=instrument?base+'apendices/'+instrument.canonical+'/index.html':living?base+'apendices/'+living.canonical+'/index.html':object?base+'apendices/'+object.canonical+'/index.html':material?base+'apendices/'+material.canonical+'/index.html':tribe?base+'apendices/'+tribe.canonical+'/index.html':link.href;full.className='button';full.textContent='Abrir la ficha completa ↗';
      const referralLinks=[];const referral=place?.referral||living?.referral;if(referral){const p=document.createElement('p');p.className='dialog-text';const a=document.createElement('a');a.href=base+'apendices/'+referral.canonical+'/index.html';a.textContent='Ver '+referral.name+' ↗';p.append(a);referralLinks.push(p);}
      content.append(cat,title,...texts,...referralLinks,full);if(!dialog.open)dialog.showModal();dialog.scrollTop=0;dialog.querySelector('.close')?.focus();
      const relatedTribes={"lugares/ur-de-los-caldeos":"tribus/caldeos","onomastico/elam":"tribus/elamitas","lugares/elam":"tribus/elamitas","onomastico/sidon":"tribus/sidonios","lugares/sidon":"tribus/sidonios","onomastico/efrain":"tribus/efrain","onomastico/manases":"tribus/manases","onomastico/ruben":"tribus/ruben","onomastico/simeon":"tribus/simeon","onomastico/levi":"tribus/levitas","onomastico/jacob":"tribus/israelitas"};
      const related=relatedTribes[link.dataset.entry];
      if(related){
        const group=document.createElement('div');group.className='map-links related-tribe-links';
        const heading=document.createElement('strong');heading.textContent='Pueblo o tribu relacionado';group.append(heading);
        const a=document.createElement('a');a.href=base+'apendices/'+related+'/index.html';
        a.textContent='Consultar '+((await entriesPromise)[related]?.title||related.split('/')[1])+' ↗';group.append(a);content.append(group);
      }
      if(link.dataset.entry.startsWith('lugares/')){
        fetch(base+'assets/mapas/catalogo.json').then(r=>{if(!r.ok)throw Error('mapas');return r.json()}).then(maps=>{
          if(!title.isConnected||!dialog.open)return;
          const placeId=link.dataset.entry==='lugares/tigris'?'lugares/hidekel':link.dataset.entry;const matches=maps.filter(m=>m.labels.some(l=>l.entries.includes(placeId))||(placeId==='lugares/encina-de-more'&&m.id==='viaje-1'));
          const group=document.createElement('div');group.className='map-links';
          const heading=document.createElement('strong');heading.textContent='En los mapas';group.append(heading);
          for(const m of matches){const context=placeId==='lugares/encina-de-more'||(placeId==='lugares/rehobot-pozo'&&m.id==='p6-17-3');const a=document.createElement('a');a.href=base+'apendices/mapas/index.html#mapa='+m.id+(context?'&contexto=':'&lugar=')+encodeURIComponent(placeId);a.textContent=m.title+(context?' (contexto)':'')+' ↗';group.append(a)}
          if(!matches.length)group.append('Este lugar todavía no está señalado en los mapas disponibles.');
          content.append(group);
        }).catch(()=>{});
      }
      if(link.dataset.entry.startsWith('tribus/')){
        const group=document.createElement('div');group.className='map-links';
        const heading=document.createElement('strong');heading.textContent='En el Atlas de Pueblos';group.append(heading);
        const a=document.createElement('a');a.href=base+'apendices/atlas-pueblos/index.html#pueblo='+encodeURIComponent(tribe?.canonical||link.dataset.entry);
        a.textContent=tribe?.atlas_label||'Mostrar ubicación o estado de identificación ↗';group.append(a);content.append(group);
      }
      if(entry.onomastico_modal){
        const rutas=entry.onomastico_modal.arbol;
        if(rutas.length){
          const group=document.createElement('div');group.className='genealogy-person-links';
          const heading=document.createElement('strong');heading.textContent='Árboles genealógicos';group.append(heading);
          for(const ruta of rutas){
            const section=ruta.split('lamina=')[1],a=document.createElement('a');
            a.className='genealogy-person-link';a.href=base+'apendices/genealogias/index.html#'+ruta;
            a.textContent=(section==='general'?'Árbol general':section==='horeos'?'Horeos':'Lámina '+section)+' ↗';group.append(a)
          }
          content.append(group)
        }
      }else if(link.dataset.entry.startsWith('onomastico/')){
        const slug=link.dataset.entry.split('/')[1];
        fetch(base+'assets/genealogias/enlaces.json').then(r=>{if(!r.ok)throw Error('enlaces');return r.json()}).then(map=>{
          const person=map.entry_to_person&&map.entry_to_person[slug];
          if(!person||!title.isConnected||!dialog.open)return;
          const sheets=(map.person_to_sheets||{})[person]||['general'];
          const group=document.createElement('div');group.className='genealogy-person-links';
          const heading=document.createElement('strong');heading.textContent='Árboles genealógicos';group.appendChild(heading);
          for(const section of sheets){const a=document.createElement('a');a.className='genealogy-person-link';a.href=base+'apendices/genealogias/index.html#persona='+encodeURIComponent(person)+'&lamina='+encodeURIComponent(section);a.textContent=section==='general'?'Árbol general ↗':'Lámina '+section+' ↗';group.appendChild(a)}
          content.appendChild(group);
        }).catch(()=>{});
      }
    }catch{if(request===requestSerial)location.href=link.href}
  });
  dialog?.addEventListener('close',()=>{requestSerial++;modalOrigin?.focus();modalOrigin=null;});
  dialog?.querySelector('.close').addEventListener('click',()=>dialog.close());
  dialog?.addEventListener('click',e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close()}});
  let size=21;try{size=Number(localStorage.getItem('biblilu-font'))||21}catch{}size=Math.min(29,Math.max(17,size));
  const font=delta=>{size=Math.min(29,Math.max(17,size+delta));document.documentElement.style.setProperty('--reader',size+'px');try{localStorage.setItem('biblilu-font',size)}catch{}};font(0);
  document.querySelector('#font-minus')?.addEventListener('click',()=>font(-2));document.querySelector('#font-plus')?.addEventListener('click',()=>font(2));
  for(const [id,cls,noun] of [['toggle-images','hide-images','imágenes'],['toggle-colors','hide-colors','colores']])document.getElementById(id)?.addEventListener('click',e=>{const off=document.body.classList.toggle(cls);e.currentTarget.setAttribute('aria-pressed',String(off));e.currentTarget.textContent=(off?'Mostrar ':'Ocultar ')+noun});
  document.querySelector('#chapter-select')?.addEventListener('change',e=>location.href=e.target.value);
  const normalize=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
  document.querySelector('#entry-search')?.addEventListener('input',e=>{const query=normalize(e.target.value);let count=0;document.querySelectorAll('[data-search]').forEach(row=>{row.hidden=!normalize(row.dataset.search).includes(query);if(!row.hidden)count++});document.querySelector('#result-count').textContent=count?`${count} ${count===1?'entrada':'entradas'}`:'No hay entradas que coincidan con tu búsqueda.'});
})();

/* Notas accesibles y compatibilidad con enlaces de capítulos tradicionales */
(()=>{
 const dialog=document.querySelector('#note-dialog');let origin;
 document.addEventListener('click',e=>{
  const trigger=e.target.closest('a[data-note]');if(!trigger||!dialog||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
  const note=document.getElementById('fn-'+trigger.dataset.note);if(!note)return;e.preventDefault();origin=trigger;
  document.getElementById('note-dialog-title').textContent='Nota '+trigger.dataset.note;
  const area=document.getElementById('note-dialog-content');area.replaceChildren();area.append(note.querySelector('div').cloneNode(true));
  dialog.showModal();dialog.querySelector('.close').focus();
 });
 dialog?.querySelector('.close')?.addEventListener('click',()=>dialog.close());
 dialog?.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});
 dialog?.addEventListener('close',()=>origin?.focus());
 document.addEventListener('click',e=>{
  const a=e.target.closest('a[href]');if(!a||a.dataset.note)return;
  const m=a.getAttribute('href')?.match(/^(.*?)genesis\/([123])\/index\.html#v(\d+)$/);
  if(!m)return;
  const c=Number(m[2]),v=Number(m[3]),unit=c===1||(c===2&&v<=3)?1:2;
  a.setAttribute('href',m[1]+'genesis/'+unit+'/index.html#gn-'+c+'-'+v);
 },true);
 if(location.pathname.match(/\/genesis\/2\/index\.html$/)&&/^#v[123]$/.test(location.hash))location.replace('../1/index.html#gn-2-'+location.hash.slice(2));
})();

/* Imagen lateral sincronizada con los capítulos bíblicos de la escena Paraíso */
(()=>{
 const gallery=document.querySelector('[data-scene-illustrations]');
 if(!gallery)return;
 const chapter3=document.getElementById('gn-3-1');
 const expulsion=document.getElementById('gn-3-24');
 const descent=document.getElementById('gn-4-17');
 const music=document.getElementById('gn-4-21');
 const cruelty=gallery.dataset.scene==='crueldad';
 if(cruelty?(!descent||!music):(!chapter3||!expulsion))return;
 const figures=Array.from(gallery.querySelectorAll('figure[data-illustration]'));
 let current=null,scheduled=false;
 function update(){
  scheduled=false;
  /* El cambio ocurre cuando empieza a leerse el nuevo capítulo. */
  const readingLine=Math.max(90,Math.min(window.innerHeight*0.42,350));
  let scene=cruelty?'envy':'eden';
  if(cruelty){
   if(descent.getBoundingClientRect().top<=readingLine)scene='lineage';
   if(music.getBoundingClientRect().top<=readingLine)scene='music';
  }else{
   if(chapter3.getBoundingClientRect().top<=readingLine)scene='fall';
   if(expulsion.getBoundingClientRect().top<=readingLine)scene='sword';
  }
  if(scene===current)return;
  current=scene;
  for(const figure of figures){
   const active=figure.dataset.illustration===scene;
   figure.classList.toggle('is-active',active);
   figure.setAttribute('aria-hidden',active?'false':'true');
  }
 }
 function schedule(){
  if(scheduled)return;
  scheduled=true;
  window.requestAnimationFrame(update);
 }
 window.addEventListener('scroll',schedule,{passive:true});
 window.addEventListener('resize',schedule);
 window.addEventListener('hashchange',schedule);
 window.addEventListener('pageshow',schedule);
 window.addEventListener('load',schedule);
 schedule();
})();


/* Navegación bidireccional entre el Onomástico y las láminas genealógicas. */
(()=>{
 const base=document.body.dataset.base||'';
 const frame=document.querySelector('.genealogy-frame');
 if(frame){
  const initial=frame.getAttribute('src').split('#')[0];
  const full=document.querySelector('.genealogy-actions .button');
  function route(){
   const params=new URLSearchParams(location.hash.slice(1));
   const person=params.get('persona'),section=params.get('lamina');
   let hash='';
   if(person&&/^[a-z0-9_-]+$/.test(person))hash='#persona='+encodeURIComponent(person);
   else if(section&&/^(general|[0-9]{2})$/.test(section))hash='#lamina='+encodeURIComponent(section);
   const src=initial+hash;
   if(frame.getAttribute('src')!==src)frame.setAttribute('src',src);
   if(full)full.setAttribute('href',src);
  }
  route();
  window.addEventListener('hashchange',route);
 }
 // Las fichas homónimas de Lugares y Onomástico no comparten representación genealógica.
 const inOnomastico=location.pathname.includes('/apendices/onomastico/');
 const directory=inOnomastico?document.querySelector('.directory .entry-list'):null;
 const entry=inOnomastico?document.querySelector('.entry .entry-body'):null;
 if(!directory&&!entry)return;
 const match=location.pathname.match(/\/apendices\/onomastico\/([^/]+)\/(?:index\.html)?$/);
 fetch(base+'assets/genealogias/enlaces.json').then(r=>{
  if(!r.ok)throw Error('enlaces genealógicos');
  return r.json();
 }).then(map=>{
  const links=map.entry_to_person||{};
  if(directory){
   for(const row of directory.querySelectorAll('.entry-row.onomastico')){
    const slug=(row.getAttribute('href')||'').split('/')[0];
    if(!links[slug]||row.querySelector('.genealogy-index-mark'))continue;
    const mark=document.createElement('span');
    mark.className='genealogy-index-mark';
    mark.title='Representado en los árboles genealógicos';
    mark.setAttribute('role','img');
    mark.setAttribute('aria-label','Incluido en los árboles genealógicos');
    mark.innerHTML='<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M12 6v5M5 17v-6h14v6"/><rect x="9" y="2" width="6" height="4" rx="1"/><rect x="2" y="17" width="6" height="5" rx="1"/><rect x="16" y="17" width="6" height="5" rx="1"/></svg>';
    const arrow=row.querySelector('span:last-child');
    if(arrow){
     const tail=document.createElement('span');
     tail.className='entry-row-tail';
     arrow.replaceWith(tail);
     tail.append(mark,arrow);
    }else row.append(mark);
   }
  }
  const id=match&&links[match[1]];
  if(entry&&id&&!document.querySelector(".entry-body[data-ron]")){
    entry.querySelectorAll('.genealogy-person-link,.genealogy-person-links').forEach(a=>a.remove());
    const sheets=(map.person_to_sheets||{})[id]||['general'];
    const group=document.createElement('div');group.className='genealogy-person-links';
    const heading=document.createElement('strong');heading.textContent='Árboles genealógicos';group.appendChild(heading);
    for(const key of sheets){
      const link=document.createElement('a');link.className='genealogy-person-link';
      link.href=base+'apendices/genealogias/index.html#persona='+encodeURIComponent(id)+'&lamina='+encodeURIComponent(key);
      link.textContent=key==='general'?'Árbol general ↗':'Lámina '+key+' ↗';
      group.appendChild(link);
    }
    const h=Array.from(entry.querySelectorAll('h2')).find(x=>x.textContent.trim()==='Relaciones familiares');
    const anchor=h&&h.nextElementSibling&&h.nextElementSibling.tagName==='P'?h.nextElementSibling:null;
    if(anchor)anchor.after(group);else entry.append(group);
  }
 }).catch(()=>{ /* Se conservan las fichas si no está disponible el índice de vínculos. */ });
})();


/* v0.3.1 · Panel lateral fijo: árbol hasta Gn 5:24; cronología desde Gn 5:25. */
(()=>{
 const aside=document.querySelector('[data-scene-four-side]');
 const threshold=document.getElementById('gn-5-25');
 if(!aside||!threshold)return;
 const panels=Array.from(aside.querySelectorAll('figure[data-panel]'));
 if(!panels.length)return;
 let current='',scheduled=false;
 const update=()=>{
  scheduled=false;
  const readingLine=Math.max(90,Math.min(window.innerHeight*.42,350));
  const next=threshold.getBoundingClientRect().top<=readingLine?'chronology':'tree';
  if(next===current)return;
  current=next;
  for(const panel of panels){
   const active=panel.dataset.panel===next;
   panel.classList.toggle('is-active',active);
   panel.hidden=!active;
   panel.setAttribute('aria-hidden',String(!active));
  }
 };
 const schedule=()=>{
  if(scheduled)return;
  scheduled=true;
  window.requestAnimationFrame(update);
 };
 /* Escucha el desplazamiento de la página, incluidos los saltos a versículos. */
 window.addEventListener('scroll',schedule,{passive:true});
 window.addEventListener('resize',schedule);
 window.addEventListener('hashchange',schedule);
 window.addEventListener('pageshow',schedule);
 window.addEventListener('load',schedule);
 update();
})();


/* Escena 5 · Diluvio: ilustraciones sincronizadas con la lectura. */
(()=>{
 const aside=document.querySelector('[data-scene-five-side]');
 if(!aside)return;
 const order=[['construccion','gn-6-1'],['medidas','gn-6-14'],['tormenta','gn-7-17'],['paloma','gn-8-6'],['arcoiris','gn-8-18']];
 const stops=order.map(([name,id])=>({name,node:document.getElementById(id)}));
 const panels=Array.from(aside.querySelectorAll('figure[data-flood-panel]'));
 if(stops.some(x=>!x.node)||!panels.length)return;
 let current='',scheduled=false;
 function update(){
  scheduled=false;
  const readingLine=Math.max(90,Math.min(window.innerHeight*.42,350));
  let active=stops[0].name;
  for(const stop of stops)if(stop.node.getBoundingClientRect().top<=readingLine)active=stop.name;
  if(active===current)return;
  current=active;
  for(const figure of panels){
   const visible=figure.dataset.floodPanel===active;
   figure.hidden=!visible;
   figure.classList.toggle('is-active',visible);
   figure.setAttribute('aria-hidden',String(!visible));
  }
 }
 const schedule=()=>{if(scheduled)return;scheduled=true;requestAnimationFrame(update)};
 addEventListener('scroll',schedule,{passive:true});
 addEventListener('resize',schedule);
 addEventListener('pageshow',schedule);
 addEventListener('hashchange',schedule);
 addEventListener('load',schedule);
 update();
})();

/* Escena 6 · Dispersión: cambiar árbol lateral al entrar en Jafet, Cam o Sem. */
(()=>{
 const aside=document.querySelector('[data-scene-six-side]');
 if(!aside)return;
 const order=[['jafet','gn-10-1'],['cam','gn-10-6'],['sem','gn-10-21']];
 const stops=order.map(([key,id])=>({key,node:document.getElementById(id)}));
 const panels=[...aside.querySelectorAll('figure[data-dispersion-panel]')];
 if(stops.some(s=>!s.node)||panels.length!==3)return;
 let current='',waiting=false;
 const update=()=>{
  waiting=false;
  const readingLine=Math.max(90,Math.min(innerHeight*.42,350));
  let active=stops[0].key;
  for(const s of stops)if(s.node.getBoundingClientRect().top<=readingLine)active=s.key;
  if(active===current)return;
  current=active;
  for(const p of panels){
   const isActive=p.dataset.dispersionPanel===active;
   p.hidden=!isActive;
   p.classList.toggle('is-active',isActive);
   p.setAttribute('aria-hidden',String(!isActive));
  }
 };
 const schedule=()=>{if(!waiting){waiting=true;requestAnimationFrame(update)}};
 addEventListener('scroll',schedule,{passive:true});
 addEventListener('resize',schedule);
 addEventListener('pageshow',schedule);
 addEventListener('hashchange',schedule);
 addEventListener('load',schedule);
 update();

})();

/* Escena 8 · De Noé a Abram: árbol 06 hasta Gn 11:30, mapa desde Gn 11:31. */
(()=>{
  if (!document.body.classList.contains('scene-8')) return;
  const anchor=document.getElementById('gn-11-31');
  const genealogy=document.querySelector('.v05-genealogy');
  const map=document.querySelector('.v05-map');
  if (!anchor || !genealogy || !map) return;
  let scheduled=false;
  const update=()=>{
    scheduled=false;
    const readingLine=Math.max(90,Math.min(window.innerHeight*.42,350));
    const active=anchor.getBoundingClientRect().top<=readingLine;
    document.body.classList.toggle('v05-show-map',active);
    genealogy.setAttribute('aria-hidden',String(active));
    map.setAttribute('aria-hidden',String(!active));
  };
  const schedule=()=>{
    if(scheduled)return;
    scheduled=true;
    requestAnimationFrame(update);
  };
  addEventListener('scroll',schedule,{passive:true});
  addEventListener('resize',schedule);
  addEventListener('hashchange',schedule);
  addEventListener('pageshow',schedule);
  addEventListener('load',schedule);
  update();
})();



/* v0.6 · Mapas sincronizados en las escenas 9 (Viaje) y 10 (Guerra). */
(()=>{
  const isNine=document.body.classList.contains('scene-9');
  const isTen=document.body.classList.contains('scene-10');
  if(!isNine&&!isTen)return;
  const aside=document.querySelector('[data-v06-side]');
  if(!aside)return;
  const steps=isNine
    ? [['viaje-1','gn-12-1'],['viaje-2','gn-12-10'],['viaje-3','gn-13-5']]
    : [['guerra-1','gn-14-1'],['guerra-2','gn-14-5'],['guerra-3','gn-14-13'],[null,'gn-14-17']];
  const anchors=steps.map(([name,id])=>({name,node:document.getElementById(id)}));
  const panels=Array.from(aside.querySelectorAll('[data-v06-panel]'));
  if(anchors.some(a=>!a.node)||panels.length!==3)return;
  let selected,queued=false;
  const update=()=>{
    queued=false;
    const readingLine=Math.max(90,Math.min(window.innerHeight*.42,350));
    let active=steps[0][0];
    for(const step of anchors)if(step.node.getBoundingClientRect().top<=readingLine)active=step.name;
    if(active===selected)return;
    selected=active;
    for(const panel of panels){
      const on=panel.dataset.v06Panel===active;
      panel.hidden=!on;
      panel.setAttribute('aria-hidden',String(!on));
    }
  };
  const schedule=()=>{if(queued)return;queued=true;requestAnimationFrame(update);};
  addEventListener('scroll',schedule,{passive:true});
  addEventListener('resize',schedule);
  addEventListener('pageshow',schedule);
  addEventListener('hashchange',schedule);
  addEventListener('load',schedule);
  update();
})();


/* v0.7 · Sincronización de la ilustración y el mapa en «Promesas». */
(()=>{
  if(!document.body.classList.contains('scene-11'))return;
  const side=document.querySelector('[data-v07-side]');
  const transition=document.getElementById('gn-15-18');
  if(!side||!transition)return;
  const star=side.querySelector('[data-v07-panel="stars"]');
  const map=side.querySelector('[data-v07-panel="map"]');
  if(!star||!map)return;
  let last=null,scheduled=false;
  const update=()=>{
    scheduled=false;
    const line=Math.max(90,Math.min(window.innerHeight*.42,350));
    const showMap=transition.getBoundingClientRect().top<=line;
    if(last===showMap)return;
    last=showMap;
    star.hidden=showMap;
    map.hidden=!showMap;
    star.setAttribute('aria-hidden',String(showMap));
    map.setAttribute('aria-hidden',String(!showMap));
  };
  const schedule=()=>{if(scheduled)return;scheduled=true;requestAnimationFrame(update);};
  addEventListener('scroll',schedule,{passive:true});
  addEventListener('resize',schedule);
  addEventListener('pageshow',schedule);
  addEventListener('hashchange',schedule);
  addEventListener('load',schedule);
  update();
})();

/* Enlaces contextuales familiares para fichas ya publicadas; sin fusionar homónimos. */
(()=>{
 const entry=document.querySelector('.entry .entry-body');
 if(!entry||!location.pathname.includes('/apendices/onomastico/'))return;
 const base=document.body.dataset.base||'';
 fetch(base+'assets/genealogias/familiares.json').then(r=>r.json()).then(names=>{
   const canon=Object.entries(names).filter(([name])=>!['Varona','Zera','Zohar','Hadar'].includes(name)).sort((a,b)=>b[0].length-a[0].length);
   const expr=new RegExp('(?<![\\p{L}\\p{N}])('+canon.map(([s])=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')(?![\\p{L}\\p{N}])','gu');
   const slug=location.pathname.match(/\/onomastico\/([^/]+)\//)?.[1];
   const head=Array.from(entry.querySelectorAll('h2')).find(x=>x.textContent.trim()==='Relaciones familiares');
   const p=head&&head.nextElementSibling;
   if(!p||p.tagName!=='P')return;
   const walker=document.createTreeWalker(p,NodeFilter.SHOW_TEXT);const nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);
   for(const node of nodes){if(node.parentElement?.closest('a'))continue;const txt=node.nodeValue;if(!txt)continue;expr.lastIndex=0;const matches=[...txt.matchAll(expr)];if(!matches.length)continue;
     const frag=document.createDocumentFragment();let pos=0;
     for(const m of matches){
       const n=m[0];let target=names[n];
       if(['Bela','Elón','Hadar','Jobab','Saúl','Súa'].includes(n)){
         target=n==='Elón'&&/Elón heteo/.test(txt)?'elon-padre-de-basemat':
           n==='Súa'&&/hija de Súa/.test(txt)?'sua-suegro-de-juda':null;
       }
       frag.appendChild(document.createTextNode(txt.slice(pos,m.index)));if(target&&target!==slug){const a=document.createElement('a');a.href=base+'apendices/onomastico/'+target+'/index.html';a.textContent=n;frag.appendChild(a)}else frag.appendChild(document.createTextNode(n));pos=m.index+n.length}
     frag.appendChild(document.createTextNode(txt.slice(pos)));node.replaceWith(frag);
   }
 }).catch(()=>{});
})();

/* Referencias bíblicas estructuradas de las fichas que todavía carecían de ellas. */
(()=>{
 const article=document.querySelector('article.entry');
 if(!article||!location.pathname.includes('/apendices/onomastico/'))return;
 const already=Array.from(article.querySelectorAll('.backlinks h2')).some(h=>h.textContent.trim()==='Menciones bíblicas');
 if(already)return;
 const base=document.body.dataset.base||'';
 const slug=location.pathname.match(/\/onomastico\/([^/]+)\//)?.[1];if(!slug)return;
 fetch(base+'assets/entries.json').then(r=>r.json()).then(data=>{
   const refs=data['onomastico/'+slug]?.mentions||[];
   if(!refs.length)return;
   const div=document.createElement('div');div.className='backlinks';
   const title=document.createElement('h2');title.textContent='Menciones bíblicas';div.appendChild(title);
   const p=document.createElement('p');
   for(const [i,ref] of refs.entries()){
     if(i)p.appendChild(document.createTextNode(' · '));
     const m=ref.match(/^Gn\s+(\d+):(\d+)/),c=m&&Number(m[1]),v=m&&Number(m[2]);
     if(c&&c<=24){
       const scene=c===24?'24':[20,21,22,23].includes(c)?'20':[18,19].includes(c)?'18':[16,17].includes(c)?'16':[12,13].includes(c)?'12':c===15?'15':c===14?'14':c===11?(v<=9?'11':'11-10'):[6,7,8,9].includes(c)?'6':c===5?'5':String(c);
       const a=document.createElement('a');a.href=base+'genesis/'+scene+'/index.html#gn-'+c+'-'+v;a.textContent=ref;p.appendChild(a);
     }else p.appendChild(document.createTextNode(ref));
   }
   div.appendChild(p);article.appendChild(div);
 }).catch(()=>{});
})();


// APA 7: compatibilidad de citas anteriores en páginas ya publicadas.
(() => {
  'use strict';
  const names = {
    'brown et al., 1906':'bib-brown-driver-briggs-1906-lexicon',
    'brown, 1906':'bib-brown-driver-briggs-1906-lexicon',
    'hess, 2007':'bib-hess-r-2007-8',
    'hess, 1992':'bib-hess-r-1992-48',
    'ivantchik, 2018':'bib-ivantchik-2018-scythians',
    'zadok, 2018':'bib-zadok-2018-iskuza',
    'jones, 1856':'bib-jones-a-1856-11',
    'the new open bible, 1990':'bib-the-new-open-1990-14',
    'kitchen, 2003':'bib-kitchen-k-2003-34',
    'demsky, 2023':'bib-demsky-2023-genealogy',
    'glueck, 1951':'bib-glueck-n-1951-36',
    'hamilton, 1990':'bib-hamilton-v-1990-7',
    'sayce, 1899':'bib-sayce-a-1899-20',
    'olbrycht, 2000':'bib-olbrycht-m-2000-21',
    'redford, 2001':'bib-redford-d-2001-35',
    'antigüedades, 1.6':'bib-josefo-f-2024-29',
    'antigüedades, 1,6':'bib-josefo-f-2024-29',
    'antigüedades, 1,6,4':'bib-josefo-f-2024-29',
    'hidalgo de la vega et al., 2008':'bib-hidalgo-de-la-2008-28',
    'kopanias, 2015':'bib-kopanias-k-2015-32',
    'gowan, 1988':'bib-gowan-d-1988-23',
    'tiras, 1988':'bib-tiras-1988-33',
    'block,1998':'bib-block-d-1998-24',
    'burney,2004':'bib-burney-c-2004-25',
    'gurney, 1952':'bib-gurney-o-1952-26',
    'barjamovic, 2011':'bib-barjamovic-g-2011-27',
    'weeden, 2017':'bib-weeden-2017-tabal',
    'hirsch & hyvernat, 1904':'bib-hirsch-hyvernat-1904-gopher-wood',
    'garcía-moreno, 1987':'bib-garcia-moreno-a-1987-5',
    'taylor, 2024':'bib-taylor-p-2024-12',
    'friedmann, 2013':'bib-friedmann-j-2013-4',
    'gordon, 1997':'bib-gordon-c-1997-6',
    'day, 2013':'bib-day-j-2013-69',
    'rey, 2017':'bib-rey-j-s-2017-70',
    'john day, 2012':'bib-day-2012-giants',
    'jacobsen, 1939':'bib-jacobsen-1939-sumerian',
    'algaze, 2013':'bib-algaze-g-2013-38',
    'ryken, wilhoit y longman, 1998':'bib-ryken-l-wilhoit-1998-71'
  };
  const key=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
  const normalized=Object.fromEntries(Object.entries(names).map(([k,v])=>[key(k),v]));
  document.querySelectorAll('a[href*="bibliografia/index.html"]').forEach(link=>{
    const raw=link.textContent.trim();
    if(!/^\[[^\[\]]+\]$/.test(raw))return;
    const id=normalized[key(raw.slice(1,-1))];
    if(id)link.href=link.href.split('#')[0]+'#'+id;
    else if(!/\d{4}/.test(raw))link.replaceWith(document.createTextNode(raw));
  });
})();
