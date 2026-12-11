#!/usr/bin/env python3
"""RM-06: synchronize Materiales with the approved HTML, without touching other categories."""
# Historical mutation is only permitted in a pre-HOM checkout.
from pathlib import Path as _HomPath
_hom_editorial = _HomPath(__file__).resolve().parents[1] / 'editorial/hom-menciones'
if any(p.exists() or p.is_symlink() for p in (_hom_editorial/'hom06c-plan.json', _hom_editorial/'hom06c-candidato.json')):
    raise SystemExit('HOM: procedimiento histórico bloqueado; usar un snapshot anterior aislado.')

import json,re
from pathlib import Path
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]
D=R/'docs'; E=R/'editorial/rm-materiales'
def load(p): return json.loads(p.read_text(encoding='utf-8'))
def save(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def read(p): return p.read_text(encoding='utf-8')
def parse(s):return BeautifulSoup(s,'html.parser')
def plain(n):return n.get_text().strip()
def section(h):
    out=[]
    for n in h.next_siblings:
        if getattr(n,'name',None) in ('h2','nav'):break
        if getattr(n,'name',None):out.append(n)
    return out
FIX={'leche':'productos lácteos..','perfume':'religiosas y funerarias..','piel-animal':'flexible y duradero..','polvo':'su fragilidad y su mortalidad..'}
NEW={'materiales/polvo':'Gn 28:14','materiales/perfume':'Gn 37:25','materiales/agua':'Gn 49:25'}
def model():
    directory=D/'apendices/materiales'
    idx=parse(read(directory/'index.html'))
    routes=[a['href'] for a in idx.select('a.entry-row.materiales[href]')]
    assert len(routes)==len(set(routes))==27
    out={}
    for route in routes:
        p=directory/route; id='materiales/'+p.parent.name
        soup=parse(read(p)); h=soup.select_one('h1');sub=h.select_one('.material-title-secondary')
        assert sub
        translit=plain(sub); name=''.join(str(x) for x in h.contents if isinstance(x,str)).strip()
        body=soup.select_one('.entry-body.materiales')
        assert body
        intro=[]
        for n in body.children:
            if getattr(n,'name',None)=='h2':break
            if getattr(n,'name',None)=='p':intro.append(plain(n))
        assert 1<=len(intro)<=2 and all(intro),id
        headers={plain(h):h for h in body.select('h2')}
        refs=section(headers['Referencias'])
        related=section(headers['Fichas relacionadas'])
        assert len(related)==1 and related[0].name=='ul',id
        destinations=[a['href'].removeprefix('../../../apendices/').removesuffix('/index.html') for a in related[0].select('a[href]')]
        assert destinations and len(destinations)==len(set(destinations))
        assert all((D/'apendices'/d/'index.html').is_file() for d in destinations)
        ref_links=list(dict.fromkeys(a['href'].removeprefix('../../../') for node in refs for a in node.select('a[href*="#gn-"]')))
        # Source body retains academic paragraphs, headings and list text; exact HTML
        # and links stay in the approved pages. Structured references and relations separate.
        blocks=[]
        for n in body.children:
            if not getattr(n,'name',None) or n.name=='figure':continue
            if n.name=='h2':blocks.append('### '+plain(n))
            elif n.name=='p':blocks.append(plain(n))
            elif n.name in ('ul','ol'):blocks.append('\n'.join('- '+plain(x) for x in n.select('li')))
            elif n.name=='details':blocks.append('\n'.join(plain(x) for x in n.select('summary,p')))
            else:blocks.append(plain(n))
        full='\n\n'.join(x for x in blocks if x)
        assert full.startswith('\n\n'.join(intro)),id
        out[id]={'name':name,'transliteration':translit,'title':f'{name} ({translit})','paragraphs':intro,'body':'\n\n'.join(intro),'canonical':id,'full_body':full,'references':'\n'.join(plain(n) for n in refs),'reference_links':ref_links,'related':destinations}
    assert len(out)==27 and sum(len(x['paragraphs'])==2 for x in out.values())==5
    return out
def apply():
    for slug,phrase in FIX.items():
        p=D/'apendices/materiales'/slug/'index.html';s=read(p)
        assert s.count(phrase)==1 and phrase in s.split('<h2>Hechos bíblicos</h2>')[0],slug
        p.write_text(s.replace(phrase,phrase[:-1]),encoding='utf-8')
    m=model()
    mp=D/'assets/entries.json';sp=R/'data/entries.json';rp=R/'data/registro_maestro.json'
    modal=load(mp);source=load(sp);registry=load(rp)
    assert len(modal)==597 and len(source)==len(registry['entidades'])==598
    assert {k for k in modal if k.startswith('materiales/')}==set(m)
    assert {x['id'] for x in source if x['id'].startswith('materiales/')}==set(m)
    assert {x['id'] for x in registry['entidades'] if x['id'].startswith('materiales/')}==set(m)
    mention_additions={}
    for id,x in m.items():
        v=modal[id];s=next(z for z in source if z['id']==id);r=next(z for z in registry['entidades'] if z['id']==id)
        for obj,key in [(v,'mentions'),(s,'mentions'),(r,'menciones_registradas')]:
            if id in NEW and NEW[id] not in obj[key]:
                obj[key].append(NEW[id])
                mention_additions.setdefault(id,[]).append(key)
        v.update(title=x['title'],body=x['body'],material_modal={k:x[k] for k in ('name','transliteration','canonical','paragraphs')})
        s.update(name=x['name'],title=x['title'],body=x['full_body'],text=x['name']+'. '+x['full_body'],modal_body=x['body'],transliteration=x['transliteration'],canonical=id,references=x['references'],reference_links=x['reference_links'],related=x['related'])
        r.update(nombre=x['name'],titulo=x['title'],ficha_principal=id,transliteracion=x['transliteration'],referencias_biblicas=x['references'],enlaces_referencias=x['reference_links'],relaciones_fichas=x['related'])
        if id=='materiales/plata' and 'keseph' not in r['variantes_aprobadas']:r['variantes_aprobadas'].append('keseph')
        if 'editorial/rm-materiales/rm06-propuestas.md' not in r['fuentes']:r['fuentes'].append('editorial/rm-materiales/rm06-propuestas.md')
    save(mp,modal);save(sp,source);save(rp,registry)
    save(E/'rm06-modelo-integrado.json',{'fase':'RM-06','principales':27,'modal_total':len(modal),'source_total':len(source),'correcciones':FIX,'menciones_anadidas':mention_additions,'model':m})
    print('RM06 INTEGRATION',json.dumps({'modales':27,'introducciones_dobles':5,'menciones_anadidas':mention_additions},ensure_ascii=False),flush=True)
if __name__=='__main__':apply()
