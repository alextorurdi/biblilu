"""RT-06: synchronize tribal modal, source and registry data from approved pages."""
# Historical mutation is only permitted in a pre-HOM checkout.
from pathlib import Path as _HomPath
_hom_editorial = _HomPath(__file__).resolve().parents[1] / 'editorial/hom-menciones'
if any(p.exists() or p.is_symlink() for p in (_hom_editorial/'hom06c-plan.json', _hom_editorial/'hom06c-candidato.json')):
    raise SystemExit('HOM: procedimiento histórico bloqueado; usar un snapshot anterior aislado.')

import json,re,html
from pathlib import Path
from urllib.parse import unquote
R=Path(__file__).resolve().parents[1];D=R/'docs';E=R/'editorial/rt-tribus'
def read(p):return p.read_text(encoding='utf-8')
def load(p):return json.loads(read(p))
def save(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def plain(s):return html.unescape(re.sub(r'<[^>]+>','',s))
def model():
    atlas={x['properties']['id']:x for x in load(D/'assets/atlas/pentateuco.geojson')['features']}
    index=read(D/'apendices/tribus/index.html')
    routes=re.findall(r'<a class="entry-row tribus"[^>]*href="([^"]+)"',index)
    assert len(routes)==46 and len(atlas)==44
    out={}
    aliases={'tribus/hebreos':'tribus/israelitas','tribus/israel':'tribus/israelitas','tribus/amorreo':'tribus/amorreos'}
    for route in routes:
        id='tribus/'+route.split('/')[0]
        if id in aliases:continue
        s=read(D/'apendices/tribus'/route)
        title=re.search(r'<h1>(.*?)<span class="tribe-title-secondary">(.*?)</span></h1>',s,re.S)
        intro=re.search(r'<div class="entry-body tribus"><p>(.*?)</p>',s,re.S)
        cart=re.search(r'<div class="map-links"><strong>En el Atlas de Pueblos</strong><a href="([^"]+)">(.*?)</a></div>',s,re.S)
        refs=re.search(r'<h2>Referencias</h2>(.*?)(?=<h2>)',s,re.S)
        rel=re.search(r'<h2>Fichas relacionadas</h2>(.*?)(?=<h2>|</div></article>)',s,re.S)
        assert all((title,intro,cart,refs,rel)),id
        assert unquote(cart[1].split('#pueblo=')[1])==id,id
        body=plain(intro[1])
        assert body and '###' not in body and not re.search(r'The Sefaria Library\+1|xli\+1|Fichas nuevas',body),id
        related=re.findall(r'href="../../../apendices/([^"]+)/index.html"',rel[1])
        assert related and all((D/'apendices'/x/'index.html').is_file() for x in related),id
        f=atlas[id]
        out[id]={'name':plain(title[1]),'transliteration':plain(title[2]),'body':body,'canonical':id,'atlas_label':plain(cart[2]),'atlas_kind':f['properties']['kind'],'geographic':f['geometry'] is not None,'references':plain(refs[1]),'reference_links':re.findall(r'href="../../../([^"]+#gn-[^"]+)"',refs[1]),'related':related,'redirect':False}
    assert len(out)==44
    for id,canonical in aliases.items():
        name={'tribus/hebreos':'Hebreos','tribus/israel':'Israel','tribus/amorreo':'Amorreo'}[id]
        target=out[canonical]
        out[id]={'name':name,'transliteration':'','body':'Ver '+target['name']+'.','canonical':canonical,'atlas_label':target['atlas_label'],'atlas_kind':target['atlas_kind'],'geographic':target['geographic'],'references':'','reference_links':[],'related':[canonical],'redirect':True}
    return out
def apply():
    out=model()
    mp=D/'assets/entries.json'; sp=R/'data/entries.json'; rp=R/'data/registro_maestro.json'
    modal=load(mp);source=load(sp);registry=load(rp)
    assert len(modal)==597 and len(source)==598 and len(registry['entidades'])==598
    assert {x for x in modal if x.startswith('tribus/')}==set(out)-{'tribus/amorreo'}
    assert {x['id'] for x in source if x['id'].startswith('tribus/')}==set(out)
    assert {x['id'] for x in registry['entidades'] if x['id'].startswith('tribus/')}==set(out)
    for id,m in out.items():
        title=m['name']+(' ('+m['transliteration']+')' if m['transliteration'] else '')
        if id in modal:
            modal[id].update(title=title,body=m['body'],tribe_modal={k:m[k] for k in ('name','transliteration','canonical','atlas_label','redirect')})
        # Keep the full academic source, not just modal copy: read the approved
        # entry body as plain paragraphs/headings; refs and links are explicit.
        s=next(x for x in source if x['id']==id)
        full=m['body']
        if not m['redirect']:
            page=read(D/'apendices'/id/'index.html')
            content=re.search(r'<div class="entry-body tribus">([\s\S]*?)</div></article>',page)[1]
            content=re.sub(r'<div class="map-links">.*?</div>','',content,flags=re.S)
            full='\n\n'.join(plain(x[1]) for x in re.findall(r'<(p|h2|li)>(.*?)</\1>',content,re.S))
            # re.findall captures tag and content
            assert full.startswith(m['body']),id
        s.update(name=m['name'],title=title,body=full,text=m['name']+'. '+full,modal_body=m['body'],transliteration=m['transliteration'],canonical=m['canonical'],references=m['references'],reference_links=m['reference_links'],related=m['related'])
        r=next(x for x in registry['entidades'] if x['id']==id)
        r.update(nombre=m['name'],titulo=title,ficha_principal=m['canonical'],es_remision=m['redirect'],relaciones_fichas=m['related'] if not m['redirect'] else [],referencias_biblicas=m['references'],enlaces_referencias=m['reference_links'])
        if not m['redirect']:
            r['atlas_pueblos']={'id':id,'delimitacion':m['atlas_kind'],'representacion_geografica':m['geographic'],'fuente':'docs/assets/atlas/pentateuco.geojson'}
            r['remisiones_entrantes']=sorted(x for x,v in out.items() if v['redirect'] and v['canonical']==id)
        else:r['atlas_pueblos']=None
        if 'editorial/rt-tribus/rt06-propuestas.md' not in r['fuentes']:r['fuentes'].append('editorial/rt-tribus/rt06-propuestas.md')
    save(mp,modal);save(sp,source);save(rp,registry)
    save(E/'rt06-modelo-integrado.json',{'fase':'RT-06','principales':44,'remisiones_visibles':2,'historica':1,'model':out})
    print('RT06: 44 modales y 2 remisiones; 47 rutas fuente y registro; 597 modales totales.')
if __name__=='__main__':apply()
