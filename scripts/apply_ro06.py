#!/usr/bin/env python3
"""RO-06a–d: synchronize certified Objects HTML and validate without publishing."""
# Historical mutation is only permitted in a pre-HOM checkout.
from pathlib import Path as _HomPath
_hom_editorial = _HomPath(__file__).resolve().parents[1] / 'editorial/hom-menciones'
if any(p.exists() or p.is_symlink() for p in (_hom_editorial/'hom06c-plan.json', _hom_editorial/'hom06c-candidato.json')):
    raise SystemExit('HOM: procedimiento histórico bloqueado; usar un snapshot anterior aislado.')

import json,re,subprocess
from pathlib import Path
from urllib.parse import urlsplit
from bs4 import BeautifulSoup,NavigableString,Tag
R=Path(__file__).resolve().parents[1];D=R/'docs';E=R/'editorial/ro-objetos';OUT=R/'build/ro06-control'
BASE='19d8d84fa3eb676d895dbb7f2a325fa6b35943f6'
PRE_REL='2f01b4e505d1ea94639af02fc22226639bbb2bec'
NEW={'objetos/cabana':'Gn 33:17','objetos/arco-y-flechas':'Gn 49:23'}
EXTERNAL='animales/arbol-de-la-vida animales/camello animales/cuervo animales/paloma animales/querubin lugares/babel lugares/bet-el lugares/mamre materiales/asfalto materiales/oro materiales/piedra medidas/codo medidas/siclo onomastico/jabal onomastico/noe'.split()
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def old(p,ref=BASE):return subprocess.check_output(['git','show',ref+':'+p.relative_to(R).as_posix()],cwd=R,text=True)
def parse(s):return BeautifulSoup(s,'html.parser')
def plain(n):return n.get_text().strip()
def section(h):
    if h is None:return []
    out=[]
    for n in h.next_siblings:
        if getattr(n,'name',None) in ('h2','nav'):break
        if isinstance(n,Tag):out.append(n)
    return out
def heading(s,name):return next((h for h in s.select('h2') if plain(h)==name),None)
def links(nodes):return [a for n in nodes for a in n.select('a[href]')]
def resolve(p,href):
    u=urlsplit(href)
    if u.scheme or u.netloc:return None
    d=(p.parent/u.path).resolve() if u.path else p
    if d.is_dir():d=d/'index.html'
    return d,u.fragment
def relids(p,s,alllinks=False):
    a=links(section(heading(s,'Fichas relacionadas'))) if not alllinks else (s.select_one('article') or s).select('a[href]')
    out=[]
    for x in a:
        t=resolve(p,x['href'])
        if t and t[0].name=='index.html' and t[0].is_relative_to(D/'apendices') and len(t[0].relative_to(D/'apendices').parts)==3:
            id=t[0].relative_to(D/'apendices').as_posix().removesuffix('/index.html')
            if not t[1] and id not in out:out.append(id)
    return out
def md(n):
    if isinstance(n,NavigableString):return str(n)
    if not isinstance(n,Tag):return ''
    v=''.join(md(c) for c in n.children)
    if n.name in ('em','i'):return '*'+v+'*'
    if n.name in ('strong','b'):return '**'+v+'**'
    if n.name=='br':return '\n'
    # Links remain structured in reference_links, bibliography and related;
    # preserve the inline visible wording and emphasis in academic body.
    return v
def model():
    out={}
    for p in sorted((D/'apendices/objetos').glob('*/index.html')):
        id='objetos/'+p.parent.name;s=parse(p.read_text(encoding='utf-8'));h=s.select_one('h1');sub=h.select_one('.object-title-secondary')
        assert sub,id
        tr=plain(sub);name=''.join(str(c) for c in h.contents if isinstance(c,NavigableString)).strip()
        b=s.select_one('.entry-body.objetos');assert b,id
        intro=[]
        for n in b.children:
            if getattr(n,'name',None)=='h2':break
            if getattr(n,'name',None)=='p':intro.append(plain(n))
        assert len(intro)==(2 if id=='objetos/puerta' else 1) and all(intro),id
        refs=section(heading(b,'Referencias'));assert refs,id
        ref_links=[]
        for a in links(refs):
            t=resolve(p,a['href'])
            if t and t[0].is_relative_to(D/'genesis') and t[1].startswith('gn-'):
                ref_links.append(t[0].relative_to(D).as_posix()+'#'+t[1])
        bib=[urlsplit(a['href']).fragment for a in links(section(heading(b,'Bibliografía de apoyo'))) if urlsplit(a['href']).fragment.startswith('bib-')]
        related=relids(p,b)
        blocks=[]
        for n in b.children:
            if not isinstance(n,Tag) or n.name=='figure':continue
            if n.name=='h2':blocks.append('### '+plain(n))
            elif n.name=='p':blocks.append(md(n).strip())
            elif n.name in ('ul','ol'):blocks.append('\n'.join('- '+md(x).strip() for x in n.select('li')))
            elif n.name=='details':blocks.append('\n'.join(md(x).strip() for x in n.select('summary,p')))
            else:blocks.append(md(n).strip())
        full='\n\n'.join(x for x in blocks if x)
        assert len(full)>len(' '.join(intro)) and '###' in full,id
        out[id]=dict(name=name,transliteration=tr,title=f'{name} ({tr})',canonical=id,paragraphs=intro,body='\n\n'.join(intro),full_body=full,references='\n'.join(plain(n) for n in refs),reference_links=list(dict.fromkeys(ref_links)),bibliography=bib,related=related)
    assert len(out)==36 and sum(len(x['related']) for x in out.values())==101
    assert sum(len(x['bibliography']) for x in out.values())==106
    return out
def integrate():
    m=model();mp=D/'assets/entries.json';sp=R/'data/entries.json';rp=R/'data/registro_maestro.json'
    modal=load(mp);source=load(sp);registry=load(rp);smap={x['id']:x for x in source};rmap={x['id']:x for x in registry['entidades']}
    assert len(modal)==597 and len(smap)==len(rmap)==598
    additions={}
    for id,x in m.items():
        v,s,r=modal[id],smap[id],rmap[id]
        for obj,key in [(v,'mentions'),(s,'mentions'),(r,'menciones_registradas')]:
            if id in NEW and NEW[id] not in obj[key]:
                obj[key].append(NEW[id]);additions.setdefault(id,[]).append(key)
        v.update(title=x['title'],category='Objetos y símbolos',body=x['body'],object_modal={k:x[k] for k in ('name','transliteration','canonical','paragraphs')})
        s.update(name=x['name'],title=x['title'],body=x['full_body'],text=x['name']+'. '+x['full_body'],modal_body=x['body'],transliteration=x['transliteration'],canonical=id,references=x['references'],reference_links=x['reference_links'],related=x['related'],bibliography=x['bibliography'])
        r.update(nombre=x['name'],titulo=x['title'],transliteracion=x['transliteration'],referencias_biblicas=x['references'],enlaces_referencias=x['reference_links'],relaciones_fichas=x['related'],bibliografia_apoyo=x['bibliography'])
    changes={}
    for id in EXTERNAL:
        p=D/'apendices'/id/'index.html'
        prior=relids(p,parse(old(p,PRE_REL)),True);now=relids(p,parse(p.read_text()),True)
        add=[k for k in now if k.startswith('objetos/') and k not in prior]
        removed=[k for k in prior if k.startswith('objetos/') and k not in now]
        assert not removed,(id,removed)
        # Reconcile the approved object links present in the certified HTML only;
        # preserve pre-existing metadata and every unrelated field.
        if add:
            for obj,key in [(smap[id],'related'),(rmap[id],'relaciones_fichas')]:
                obj[key]=list(dict.fromkeys(obj.get(key,[])+add))
        changes[id]=add
    save(mp,modal);save(sp,source);save(rp,registry)
    save(E/'ro06-modelo-integrado.json',dict(fase='RO-06',model=m,menciones_anadidas=additions,retornos_externos=changes))
    js=R/'assets/app.js';pub=D/'assets/app.js';a=js.read_text();assert a==pub.read_text()
    if 'object=entry.object_modal' not in a:
        replacements=[
            ('const tribe=entry.tribe_modal, material=entry.material_modal;','const tribe=entry.tribe_modal, material=entry.material_modal, object=entry.object_modal;'),
            ('title.textContent=material?material.name:tribe?tribe.name:entry.title;','title.textContent=object?object.name:material?material.name:tribe?tribe.name:entry.title;'),
            ('const paragraphs=material?material.paragraphs:[entry.body];',"""if(object?.transliteration){const sub=document.createElement('span');sub.className='object-title-secondary';sub.textContent=object.transliteration;title.append(sub);}
      const paragraphs=object?object.paragraphs:material?material.paragraphs:[entry.body];"""),
            ("full.href=material?base+'apendices/'+material.canonical+'/index.html':","full.href=object?base+'apendices/'+object.canonical+'/index.html':material?base+'apendices/'+material.canonical+'/index.html':")]
        for f,t in replacements:assert a.count(f)==1,f;a=a.replace(f,t)
        js.write_text(a);pub.write_text(a)
    # Preserve pre-existing public PA-09 CSS additions; append identical scoped rule.
    rule='\n#entry-dialog .object-title-secondary{display:block;margin-top:7px;color:var(--muted);font:italic 400 .65em/1.45 Arial,Helvetica,sans-serif;letter-spacing:normal;overflow-wrap:anywhere}\n'
    for css in (R/'assets/style.css',D/'assets/style.css'):
        a=css.read_text()
        if '#entry-dialog .object-title-secondary' not in a:css.write_text(a+rule)
def static():
    mp=D/'assets/entries.json';sp=R/'data/entries.json';rp=R/'data/registro_maestro.json'
    m=model();manifest=load(E/'ro06-modelo-integrado.json');assert m==manifest['model']
    modal=load(mp);source={x['id']:x for x in load(sp)};registry={x['id']:x for x in load(rp)['entidades']}
    prev=[json.loads(old(mp)),{x['id']:x for x in json.loads(old(sp))},{x['id']:x for x in json.loads(old(rp))['entidades']}]
    for i,(cur,pre) in enumerate(zip([modal,source,registry],prev)):
        assert cur.keys()==pre.keys() and {k for k in cur if k.startswith('objetos/')}==set(m)
        for k in cur:
            if k in m:continue
            expected=pre[k].copy()
            if i and k in EXTERNAL and manifest['retornos_externos'][k]:
                key='related' if i==1 else 'relaciones_fichas'
                expected[key]=list(dict.fromkeys(expected.get(key,[])+manifest['retornos_externos'][k]))
            assert cur[k]==expected,(i,k)
    assert len(modal)==597 and len(source)==len(registry)==598
    assert subprocess.check_output(['git','diff','--name-only',BASE,'--','docs/apendices','docs/genesis','docs/bibliografia','data/bibliography_apa7.json'],cwd=R,text=True).strip()==''
    for id,x in m.items():
        v,s,r=modal[id],source[id],registry[id]
        assert v['title']==s['title']==r['titulo']==x['title']
        assert s['name']==r['nombre']==x['name'] and s['transliteration']==r['transliteracion']==x['transliteration']
        assert v['body']==s['modal_body']==x['body'] and s['body']==x['full_body']
        assert v['object_modal']=={k:x[k] for k in ('name','transliteration','canonical','paragraphs')}
        assert v['category']=='Objetos y símbolos' and not re.search(r'###|\*\*|\[[^\]]+\]\(',v['body']),id
        assert s['references']==r['referencias_biblicas']==x['references']
        assert s['reference_links']==r['enlaces_referencias']==x['reference_links']
        assert s['related']==r['relaciones_fichas']==x['related']
        assert s['bibliography']==r['bibliografia_apoyo']==x['bibliography']
        for cur,pre,key in [(v,prev[0][id],'mentions'),(s,prev[1][id],'mentions'),(r,prev[2][id],'menciones_registradas')]:
            expected=pre[key].copy()
            if id in NEW and NEW[id] not in expected:expected.append(NEW[id])
            assert cur[key]==expected,(id,key)
    assert m['objetos/majano']['transliteration']=='gal'
    assert (R/'assets/app.js').read_bytes()==(D/'assets/app.js').read_bytes()
    for css in (R/'assets/style.css',D/'assets/style.css'):
        prior=old(css);current=css.read_text()
        assert current.startswith(prior) and current[len(prior):].strip().startswith('#entry-dialog .object-title-secondary{'),css
    assert (R/'assets/style.css').read_text().split('#entry-dialog .object-title-secondary')[-1]==(D/'assets/style.css').read_text().split('#entry-dialog .object-title-secondary')[-1]
    real={}
    for p in sorted((D/'genesis').glob('*/index.html')):
        soup=parse(p.read_text())
        for a in soup.select('a[data-entry^="objetos/"]'):
            id=a['data-entry'];assert id in m,id
            # Prefer triggers in main visible text; notes may require opening note first.
            if not a.find_parent(['details']) and not a.find_parent(id=re.compile(r'^fn-')):
                real.setdefault(id,p.relative_to(D).as_posix())
    report=dict(modales=36,modal_total=597,fuente_y_registro=598,parrafos_dobles=['objetos/puerta'],relaciones=101,bibliografia_apoyos=106,disparadores_reales=real,fixtures=sorted(set(m)-set(real)),menciones=manifest['menciones_anadidas'],retornos_externos=manifest['retornos_externos'])
    save(OUT/'static.json',report);print('RO06 STATIC',json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':
    integrate();static()
