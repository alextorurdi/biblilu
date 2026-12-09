#!/usr/bin/env python3
"""HOM-01: read-only evidence inventory; no semantic decisions or site edits."""
import argparse, collections, hashlib, json, pathlib, re, subprocess, unicodedata, xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
R=pathlib.Path(__file__).resolve().parents[1]
E=R/'editorial/hom-menciones'
OUT=R/'build/hom01'
OUT.mkdir(parents=True,exist_ok=True)
def load(p): return json.loads((R/p).read_text(encoding='utf-8'))
def save(name,o): (OUT/name).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def blob(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
def heb(s): return ''.join(c for c in s if '\u05d0'<=c<='\u05ea')
def refs(s): return [m.group() for m in re.finditer(r'\b(?:Gn|Génesis)\s+\d+(?::\d+(?:\s*[-–—]\s*(?:\d+:)?\d+)?(?:\s*,\s*\d+(?:\s*[-–—]\s*\d+)?)*)?',s or '')]
def key(c,v):return f'Gn {int(c)}:{int(v)}'
def parse_anchor(h):
    m=re.search(r'#gn-(\d+)-(\d+)$',h or '')
    return key(*m.groups()) if m else None
def section(soup,title):
    for h in soup.select('h2,h3'):
        if norm(h.get_text(' ',strip=True))==norm(title):
            nodes=[]
            for n in h.next_siblings:
                if getattr(n,'name',None) in ('h2','h3'):break
                if getattr(n,'get_text',None):nodes.append(n.get_text(' ',strip=True))
            return '\n'.join(nodes)
    return ''
def exact(s):return bool(re.fullmatch(r'Gn \d+:\d+',s or ''))
def sortref(s):
    m=re.fullmatch(r'Gn (\d+):(\d+)',s)
    return tuple(map(int,m.groups())) if m else (999,999)
def dedup(x):return list(dict.fromkeys(x))
def source_verse_candidates(refs0,verses):
    """Expand only syntactically explicit single-chapter references. Expansion is not a mention."""
    found=set(); unresolved=[]
    for ref in refs0:
        m=re.fullmatch(r'(?:Gn|Génesis)\s+(\d+):(.+)',ref)
        if not m:unresolved.append(ref);continue
        chapter=int(m[1])
        for unit in re.split(r'\s*,\s*',m[2]):
            a=re.fullmatch(r'(\d+)(?:\s*[-–—]\s*(\d+))?',unit)
            if not a:unresolved.append(ref);continue
            lo=int(a[1]);hi=int(a[2] or a[1])
            if hi<lo or hi-lo>200:unresolved.append(ref);continue
            for v in range(lo,hi+1):
                k=key(chapter,v)
                if k in verses:found.add(k)
                else:unresolved.append(k)
    return sorted(found,key=sortref),dedup(unresolved)
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--oshb',required=True);a=parser.parse_args()
    base=load('editorial/hom-menciones/hom01-matriz-base.json')
    inv=load('editorial/hom-menciones/hom00-inventario.json')
    man=load('editorial/rim-instrumentos/rim06c-candidato.json')
    source={x['id']:x for x in load('data/entries.json')}
    master={x['id']:x for x in load('data/registro_maestro.json')['entidades']}
    modals=load('docs/assets/entries.json')
    bes={key(x['chapter'],x['verse']):x['text'] for x in load('data/genesis_1_24_bes.json')+load('data/genesis_25_50_bes.json')}
    assert len(bes)==1533
    xml=pathlib.Path(a.oshb).read_bytes()
    assert blob(xml)=='dcc8be362134981d3054e9b64d3a465d08492a33',blob(xml)
    ns={'o':'http://www.bibletechnologies.net/2003/OSIS/namespace'}
    corpus={}; mt_refs={}; lemma_index=collections.defaultdict(set); form_lemmas=collections.defaultdict(set)
    for v in ET.fromstring(xml).findall('.//o:verse',ns):
        m=re.fullmatch(r'Gen\.(\d+)\.(\d+)',v.get('osisID',''))
        if not m:continue
        mt_ref=key(*m.groups())
        c,vnum=map(int,m.groups())
        # OSHB includes explicit KJV verse-number annotations for the Gen 31/32 shift.
        ref=key(31,55) if (c,vnum)==(32,1) else key(32,vnum-1) if c==32 else mt_ref
        if ref!=mt_ref:
            marker='KJV:Gen.'+ref.removeprefix('Gn ').replace(':','.')
            assert any(n.text==marker for n in v.findall('o:note',ns)),(mt_ref,ref)
        words=[]
        assert ref not in corpus,ref
        for w in v.findall('.//o:w',ns):
            word=''.join(w.itertext()); raw=w.get('lemma','')
            # OSHB codes may include affixes and suffix letters; preserve raw attributes.
            codes=[re.sub(r'\s+','',x) for x in re.findall(r'(?<!\d)\d{1,4}(?:\s*[a-z](?![a-z]))?(?!\d)',raw)]
            words.append({'forma':word,'lemma':raw,'morfologia':w.get('morph'),'id':w.get('id')})
            for code in codes:lemma_index[code].add(ref)
            components=word.split('/')
            for part in components:
                form=heb(part)
                if len(form)>=2:
                    for code in codes:form_lemmas[form].add(code)
        corpus[ref]=words;mt_refs[ref]=mt_ref
    missing=sorted(set(bes)-set(corpus),key=sortref);extra=sorted(set(corpus)-set(bes),key=sortref)
    assert not missing and not extra,(missing,extra)
    verse_info={};note_info={};entries=collections.defaultdict(list);errors=[]
    categories={'tribus','materiales','objetos','animales'}
    for rel in inv['escenas']:
        path=R/rel;raw=path.read_bytes()
        assert blob(raw)==man['inventario_docs'][rel][1],rel
        s=BeautifulSoup(raw,'html.parser');notes={n['id'][3:]:n for n in s.select('li[id^="fn-"]')}
        for n,nod in notes.items():
            assert n not in note_info,n
            note_info[n]={'escena':rel,'texto':nod.get_text(' ',strip=True),'html':str(nod)}
        for v in s.select('.verse-inline[id^="gn-"]'):
            ref=parse_anchor('#'+v['id'])
            assert ref not in verse_info,ref
            ns0=[n['data-note'] for n in v.select('a[data-note]')]
            verse_info[ref]={'escena':rel,'texto_BES':bes[ref],'notas':ns0}
            for a0 in v.select('a[data-entry]'):
                id=a0['data-entry']
                if id.split('/')[0] in categories:entries[id].append({'ref':ref,'capa':'texto','texto':a0.get_text(' ',strip=True),'href':a0.get('href'),'escena':rel})
            for n in ns0:
                assert n in notes,(ref,n)
                for a0 in notes[n].select('a[data-entry]'):
                    id=a0['data-entry']
                    if id.split('/')[0] in categories:entries[id].append({'ref':ref,'capa':'nota','nota':int(n),'texto':a0.get_text(' ',strip=True),'href':a0.get('href'),'escena':rel})
    assert set(verse_info)==set(bes) and len(note_info)==262
    assert sum(len(v['notas']) for v in verse_info.values())==263
    rsv=load('editorial/rsv-seres-vivos/rsv06b4-matriz.json')
    rt=load('editorial/rt-tribus/rt05f-cotejo-gentilicios.json')
    rsv_by={x['id']:x for x in rsv['filas']}
    rt_by={x['ficha']:x for x in rt['resultados']}
    out=[];counts=collections.Counter()
    for f in base['filas']:
        id=f['id'];cat=id.split('/')[0];row=source[id];m=master[id];modal=modals.get(id)
        raw=(R/f['ruta']).read_bytes()
        assert blob(raw)==man['inventario_docs'][f['ruta']][1],id
        s=BeautifulSoup(raw,'html.parser');article=s.select_one('article')
        body=article.get_text(' ',strip=True) if article else s.get_text(' ',strip=True)
        if not article:assert id=='tribus/amorreo',id
        title=s.select_one('h1')
        etym=section(s,'Etimología')
        academic=section(s,'Referencias')
        actual=[]
        for link in (article or s).select('a[href]'):
            h=link['href'];ref=parse_anchor(h)
            if not ref or 'genesis/' not in h:continue
            target=(R/f['ruta']).parent/h.split('#')[0]
            target=target.resolve()
            try:rel=target.relative_to(R).as_posix()
            except ValueError:rel=str(target)
            valid=ref in verse_info and rel==verse_info[ref]['escena']
            actual.append({'ref':ref,'href':h,'texto':link.get_text(' ',strip=True),'p6':link.get('data-p6-backref'),'destino_valido':valid})
        if any(not l['destino_valido'] for l in actual):errors.append({'id':id,'tipo':'retorno_HTML_destino','links':[l for l in actual if not l['destino_valido']]})
        ref_catalog=row.get('references','') or ''
        # keep raw text and explicit strings; shorthand without a book may require manual resolution.
        refs_raw=dedup(refs(body)+refs(ref_catalog)+[x['ref'] for x in f['complejas']])
        academic_pairs,unresolved=source_verse_candidates(refs_raw,bes)
        seed_hebrew=dedup(heb(x) for x in re.findall(r'[\u0591-\u05f4]+',etym) if len(heb(x))>=2)
        seed_codes={x.removeprefix('H') for x in re.findall(r'\bH\d{1,4}[a-z]?\b',etym)}
        form_matches={form:sorted(form_lemmas.get(form,set())) for form in seed_hebrew}
        # Inferred codes are discovery hints only, never automatic lexical certification.
        codes=seed_codes|{code for cs in form_matches.values() for code in cs}
        original_candidates=set().union(*(lemma_index[c] for c in codes)) if codes else set()
        names=dedup([row.get('name','')]+[x for x in [row.get('title','')] if x and '(' not in x])
        bes_candidates=set()
        for name in names:
            if not name or len(name)<3:continue
            rx=re.compile(r'(?<!\w)'+re.escape(norm(name))+r'(?!\w)')
            bes_candidates.update(ref for ref,t in bes.items() if rx.search(norm(t)))
        pairs={p['ref']:{**p,'fuentes_candidatura':['base']} for p in f['pares']}
        def add(ref,layer):
            if ref not in bes:return
            p=pairs.setdefault(ref,{'ref':ref,'historica':False,'entradas':[],'retornos':[],'estado':'pendiente_cotejo_semantico','fuentes_candidatura':[]})
            if layer not in p['fuentes_candidatura']:p['fuentes_candidatura'].append(layer)
        for link in actual:add(link['ref'],'retorno_HTML')
        for ref in academic_pairs:add(ref,'referencia_academica_expandida_no_mencion')
        for ref in original_candidates:add(ref,'concordancia_candidata')
        for ref in bes_candidates:add(ref,'nombre_literal_BES')
        actual_refs={x['ref'] for x in actual}
        model_refs={parse_anchor(h) for h in row.get('reference_links',[]) if parse_anchor(h)}
        for ref,p in pairs.items():
            p['BES']=verse_info[ref]
            p['entradas_HTML']=[x for x in entries[id] if x['ref']==ref]
            p['retornos_HTML']=[x for x in actual if x['ref']==ref]
            p['lemas_candidatos_presentes']=sorted(c for c in codes if ref in lemma_index[c])
            p['clasificacion']='pendiente_revision_semantica'
        historic=row.get('mentions',[])
        assert historic==m.get('menciones_registradas',[]) and (modal is None or historic==modal.get('mentions',[])),id
        record={'id':id,'nombre':f['nombre'],'principal':f['principal'],'remision':f['remision'],'ruta':f['ruta'],'sha_html':blob(raw),'titulo_HTML':title.get_text(' ',strip=True) if title else None,'titulo_documento':s.title.get_text(' ',strip=True) if s.title else None,'secciones':[h.get_text(' ',strip=True) for h in s.select('article h2,article h3')],'etimologia_HTML':etym,'referencias_HTML':academic,'referencias_catalogo':ref_catalog,'menciones_historicas':historic,'retornos_catalogo':row.get('reference_links',[]),'retornos_HTML':actual,'solo_retorno_HTML':sorted(actual_refs-model_refs,key=sortref),'solo_retorno_catalogo':sorted(model_refs-actual_refs,key=sortref),'referencias_Gn_detectadas':refs_raw,'referencias_no_expandidas':unresolved,'candidatos_hebreo':{'formas_etimologia':form_matches,'codigos_explicitos':sorted(seed_codes),'codigos_inferidos_no_certificados':sorted(codes-seed_codes),'versiculos':sorted(original_candidates,key=sortref)},'candidatos_nombre_BES':sorted(bes_candidates,key=sortref),'evidencia_anterior':rsv_by.get(id) if cat=='animales' else rt_by.get(id.split('/')[1]) if cat=='tribus' else None,'complejas':f['complejas'],'extragenesicas':f['extragenesicas'],'pares':sorted(pairs.values(),key=lambda x:sortref(x['ref'])),'estado':'cotejo_documental_automatizado_completado_semantica_pendiente'}
        out.append(record)
        counts['registros']+=1;counts['pares_base']+=len(f['pares']);counts['pares_ampliados']+=len(pairs);counts['fichas_con_semillas_hebreas']+=bool(codes);counts['fichas_sin_semillas_hebreas']+=not bool(codes);counts['retornos_HTML']+=len(actual);counts['retornos_catalogo']+=len(row.get('reference_links',[]));counts['fichas_con_diferencias_retornos']+=actual_refs!=model_refs
        print('HOM01 FICHA',id,len(pairs),len(actual),len(codes),flush=True)
    assert len(out)==156 and counts['pares_base']==861
    attribution='Original work of the Open Scriptures Hebrew Bible available at https://github.com/openscriptures/morphhb'
    summary={'fase':'HOM-01','base':base['base'],'estado':'cotejo_documental_completo_clasificacion_pendiente','totales':dict(counts),'versiculos':len(bes),'notas':len(note_info),'llamadas':263,'escenas':len(inv['escenas']),'fuente_original':{'nombre':'OSHB/WLC','commit':'6a5db284c715c18b239422e57bb89684e6a19f00','git_blob':blob(xml),'equivalencia_numeracion':{k:v for k,v in mt_refs.items() if k!=v},'sha256':hashlib.sha256(xml).hexdigest(),'atribucion':attribution,'licencia':'CC BY 4.0 (lemas y morfología); WLC dominio público'},'incidencias':errors,'limites':['Coincidencias automáticas no son decisiones E/R/C/A/X/D. No certifica concordancia exhaustiva por ficha; validar asignación de lemas, variantes, homónimos, sentidos y referencias no expandidas.','Referencias abreviadas sin libro y rangos contextuales requieren cotejo manual.','No modifica sitio ni catálogos.']}
    save('resumen.json',summary)
    save('matriz.json',{'resumen':summary,'filas':out})
    save('corpus.json',{'atribucion':attribution,'versiculos':{ref:{**verse_info[ref],'hebreo':corpus[ref],'ref_MT':mt_refs[ref]} for ref in bes},'notas':note_info})
    print('HOM01 SUMMARY',json.dumps(summary,ensure_ascii=False),flush=True)
    assert not subprocess.check_output(['git','diff','--','docs','data'],cwd=R)
if __name__=='__main__':main()
