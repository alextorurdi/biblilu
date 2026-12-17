"""Verifica el archivo autónomo en Chromium sin red y guarda muestras de lectura."""
from io import BytesIO
from pathlib import Path
import hashlib
import json
import shutil

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from atlas_rl04f import ROOT, render, check

OUT=ROOT/'build/rl04f'
FILE=OUT/'atlas.html'
WIDTHS=(320,390,1440)
TEST_MAP=r'''() => {
  function verify(x, ...args){if(!x)throw Error([innerWidth,map.id,vi,...args].join(' / '))}
  function layout(){
    verify(document.documentElement.scrollWidth<=innerWidth,'desborde',document.documentElement.scrollWidth);
    const group=[...names.children], frame=field.getBoundingClientRect();
    const rects=group.map(e=>e.getBoundingClientRect());
    rects.forEach((b,j)=>{
      verify(b.left>=frame.left-1&&b.right<=frame.right+1&&b.top>=frame.top-1&&b.bottom<=frame.bottom+1,'recorte',group[j].textContent);
      for(const a of rects.slice(0,j))verify(a.right<=b.left||a.left>=b.right||a.bottom<=b.top||a.top>=b.bottom,'colisión',group[j].textContent);
    });
  }
  let views=0, read=0, turns=0, points=0, pics=0, variants=0, smaller=0;
  for(let n=0;n<maps.length;n++){
    scene(n);
    for(let k=0;k<map.vistas.length;k++){
      layer(k);select(null);layout();views++;
      verify(names.querySelector('button')&&names.querySelector('span'),'sin rótulos o hitos');
      if(names.children.length<view.rotulos.length+view.orientacion.length)smaller++;
      $('plus').click();verify(zoom===1.5,'ampliar');$('reset').click();verify(zoom===1,'restaurar');
      $('text').click();verify(!names.querySelector('button'),'rótulos');$('text').click();
      $('hills').click();verify(!names.querySelector('span'),'hitos');$('hills').click();
      if(view.marco==='jaboc'){
        verify(view.grupo.every(n=>names.querySelector('button[data-index="'+n+'"]')),'pareja de hipótesis');
        verify(!$('course').children.length&&$('osm').hidden,'capa opcional');
        $('river').click();verify($('course').children.length===2&&!$('osm').hidden&&$('osm').innerText.includes('ODbL'),'atribución');
        $('river').click();
      }
    }
    for(const q of map.opciones){
      $('choice').value=q.n;$('choice').dispatchEvent(new Event('change'));
      read++;layout();
      verify(selected===q&&$('chosen').innerText===q.nombre&&parseFloat(getComputedStyle($('chosen')).fontSize)>=17,'lectura',q.nombre);
      verify($('links').childElementCount===q.ids.length,'destinos',q.nombre);
      if(!map.lamina&&optionsFor(q)>=0){
        const el=activeMark();verify(el&&el.textContent===q.nombre,'sin resaltado',q.nombre);
        const b=el.getBoundingClientRect(),a=viewport.getBoundingClientRect();
        verify(b.left>=a.left-1&&b.right<=a.right+1&&b.top>=a.top-1&&b.bottom<=a.bottom+1,'fuera de vista',q.nombre);
        $('reset').click();$('center').click();verify(activeMark()&&zoom>1,'recentrado');
      }
      if(view.grupo)verify(view.grupo.every(n=>names.querySelector('button[data-index="'+n+'"]')),'rótulos separados',q.nombre);
      if(q.n===-1)verify(!activeMark()&&$('center').hidden,'árbol sin posición');
    }
  }
  for(const p of Object.values(places)){
    card(p.id);
    verify($('heading').textContent===p.titulo&&panel.scrollWidth<=panel.clientWidth+1,'ficha',p.id);
    for(const v of p.variantes){verify(p.busqueda.includes(fold(v)),'variante',v);variants++}
    for(const f of p.figuras){
      const fig=$('inside').querySelector('[data-photo="'+f.recurso+'"]');
      verify(fig&&fig.querySelector('img').alt===f.alt&&fig.querySelector('figcaption').textContent===f.pie&&fig.querySelectorAll('a').length>=2&&fig.querySelector('details p').textContent===f.parrafo,'figura',f.recurso);pics++;
    }
    if(p.detalle){verify($('inside').querySelector('.pin.'+p.detalle.tipo),'detalle',p.id);points++}
    const links=[...$('inside').querySelectorAll('[data-hash]')].map(e=>e.dataset.hash);
    verify(links.length===p.mapas.length,'vuelta',p.id);
    panel.close();
    for(const h of links){
      const qs=new URLSearchParams(h.slice(1)),target=qs.get('lugar')||qs.get('contexto');
      verify(target===p.id,'lugar',h);
      scene(maps.findIndex(m=>m.id===qs.get('mapa')),target);
      verify(selected&&selected.ids.includes(p.id),'retorno',h);turns++;
    }
  }
  for(const [alias,id] of Object.entries(db.alias))verify(!Object.hasOwn(places,alias)&&places[id],'alias',alias);
  return {views,read,turns,points,pics,variants,smaller}
}'''


def run():
    data=FILE.read_bytes()
    check(data==render(),'reproducibilidad')
    print('SHA-256',hashlib.sha256(data).hexdigest(),flush=True)
    with sync_playwright() as pw:
        exe=shutil.which('google-chrome') or shutil.which('chromium')
        br=pw.chromium.launch(executable_path=exe)
        for width in WIDTHS:
            page=br.new_page(viewport=dict(width=width,height=920),offline=True)
            errors=[]
            page.on('pageerror',lambda e: errors.append(str(e)))
            page.on('request',lambda r: errors.append(r.url[:100]) if r.url.startswith('http') else None)
            page.goto(FILE.as_uri(),timeout=60000)
            page.set_default_timeout(12000)
            check(not errors,errors)
            page.evaluate("()=>Promise.all([...Object.values(db.bases),...Object.values(db.fotos)].map(async q=>{const img=new Image();img.src=q.img;await img.decode()}))")
            page.screenshot(path=OUT/f'entrada-{width}.jpg',full_page=True,quality=88)
            result=page.evaluate(TEST_MAP)
            print(width,json.dumps(result),flush=True)
            check([result[k] for k in ('views','read','turns','points','pics','variants')]==[35,174,127,7,36,55],result)
            check(not errors,errors)
            page.locator('#find').click()
            page.locator('#query').fill('Hidekel')
            page.locator('#result button').click()
            check(page.locator('#heading').inner_text()=='Tigris','Hidekel')
            page.locator('#related button').first.click()
            page.wait_for_function("() => !panel.open&&selected&&selected.ids.includes('lugares/hidekel')")
            page.locator('#index').select_option(value='19')
            page.wait_for_function("() => map.id==='p6-23-1'")
            page.locator('#river').check()
            page.locator('#choice').select_option(value='1')
            page.screenshot(path=OUT/f'jaboc-{width}.jpg',full_page=True,quality=88)
            page.locator('#links button').first.click()
            check(page.locator('#heading').inner_text()=='Jaboc','Jaboc')
            page.screenshot(path=OUT/f'foto-{width}.jpg',quality=86)
            page.keyboard.press('Escape')
            page.locator('#viewport').focus()
            page.keyboard.press('+')
            check(page.evaluate('zoom')==1.5,'teclado')
            page.keyboard.press('0')
            check(page.evaluate('zoom')==1,'vista completa')
            if width!=390:
                w,h=(384,365) if width==1440 else (310,360)
                sheet=Image.new('RGB',(w*5,h*7),'#f8f6ee')
                pen=ImageDraw.Draw(sheet)
                page.mouse.move(0,0)
                frames=page.evaluate("maps.flatMap((m,n)=>m.vistas.map((v,k)=>[n,k,m.id]))")
                for t,(n,k,label) in enumerate(frames):
                    page.evaluate('async ([n,k])=>{scene(n);layer(k);select(null);await $("terrain").decode()}',[n,k])
                    shot=Image.open(BytesIO(page.locator('#viewport').screenshot()))
                    shot.thumbnail((w-8,h-27))
                    x,y=t%5*w,t//5*h
                    sheet.paste(shot,(x+(w-shot.width)//2,y+20));pen.text((x+6,y+3),f'{n+1:02} {label} ({k+1})',fill='#113e39')
                sheet.save(OUT/f'conjunto-{width}.jpg',quality=89)
            check(not errors,errors)
            page.close()
        br.close()


if __name__=='__main__':
    run()
