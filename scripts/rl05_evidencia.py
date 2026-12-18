"""Evidencia textual y de navegación para RL-05, sin escribir en la edición."""
import json
import re
import hashlib
import posixpath
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import defaultdict, Counter
from urllib.parse import unquote
from lxml import html

ROOT=Path(__file__).resolve().parents[1]
RL=ROOT/'editorial/rl-lugares'
F=RL/'cartografia/rl04f'
HOM=ROOT/'editorial/hom-menciones'
OSHB='6a5db284c715c18b239422e57bb89684e6a19f00'
GEN_SHA='dcc8be362134981d3054e9b64d3a465d08492a33'


def check(ok,*details):
    if not ok:
        raise ValueError(details)


def blob(p):
    data=(ROOT/p).read_bytes()
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()


def read(p):
    return json.loads((ROOT/p).read_text(encoding='utf-8'))


def by_id(items):
    values={s['id']:s for s in items}
    check(len(values)==len(items),'duplicado')
    return values


def verse(c,v):
    return f'Gn {c}:{v}'


def number(r):
    return tuple(map(int,r[3:].split(':')))


def tidy(s):
    return ' '.join(s.split())


def original(xml):
    # Edición y equivalencia de numeración empleadas en HOM-01.
    check(blob(xml)==GEN_SHA,'edición OSHB')
    passage={}
    ns='{http://www.bibletechnologies.net/2003/OSIS/namespace}'
    for v in ET.parse(ROOT/xml).iter(ns+'verse'):
        tag,c,t=v.get('osisID').split('.')
        c,t=int(c),int(t)
        check(tag=='Gen',tag)
        source=verse(c,t)
        ref=verse(31,55) if (c,t)==(32,1) else verse(32,t-1) if c==32 else source
        if ref!=source:
            check(any(x.text=='KJV:Gen.'+ref[3:].replace(':','.') for x in v.findall(ns+'note')),ref)
        check(ref not in passage,ref)
        words=[]
        for w in v.iter(ns+'w'):
            lemma=w.get('lemma','')
            codes=re.findall(r'(?<!\d)\d{1,4}(?:\s*[a-z](?![a-z]))?(?!\d)',lemma)
            words.append((w.get('id'),tuple(re.sub(r'\s+','',n) for n in codes),''.join(w.itertext()),w.get('morph')))
        passage[ref]=(source,words)
    return passage


def bible():
    sources=read('data/genesis_1_24_bes.json')+read('data/genesis_25_50_bes.json')
    bes={verse(s['chapter'],s['verse']):s['text'] for s in sources}
    check(len(bes)==len(sources)==1533,'censo')
    return bes


def resolve(source,href):
    path,_,anchor=unquote(href).partition('#')
    return (posixpath.normpath(posixpath.join(posixpath.dirname(source),path)) if path else source,anchor)


def parse_anchor(a):
    match=re.fullmatch(r'gn-(\d+)-(\d+)',a)
    return verse(*match.groups()) if match else None


def load_html(path):
    return html.fromstring((ROOT/path).read_text(encoding='utf-8'))


def raw_text(v,mark=None):
    def inner(n):
        c=set(n.get('class','').split())
        if c.intersection(['fn-marker','verse-num','p6-fn-marker','p6-note-marker']) or n.get('data-note'):
            return ''
        if n.get('data-source-char') is not None:
            return n.get('data-source-char')
        return ('⟢' if n is mark else '')+(n.text or '')+''.join(inner(k)+(k.tail or '') for k in n)
    return tidy(inner(v))


def scenes():
    bes=bible()
    files=read(HOM/'hom00-inventario.json')['escenas']
    verses,notes,links={},{},defaultdict(list)
    check(len(files)==len(set(files))==34,'escenas')
    for file in files:
        doc=load_html(file)
        local={}
        for li in doc.xpath('//li[starts-with(@id,"fn-")]'):
            n=li.get('id')[3:]
            check(n not in notes,n)
            notes[n]=dict(escena=file,texto=tidy(li.text_content()),llamadas=[])
            local[n]=li
        for v in doc.xpath('//*[contains(concat(" ",@class," ")," verse-inline ") and starts-with(@id,"gn-")]'):
            ref=parse_anchor(v.get('id'))
            check(ref in bes and ref not in verses,ref)
            numbers=[e.get('data-note') for e in v.xpath('.//a[@data-note]')]
            verses[ref]={'escena':file,'ancla':v.get('id'),'BES':bes[ref],'visible':raw_text(v),'notas':numbers}
            for n in numbers:
                notes[n]['llamadas'].append(ref)
            for layer,element in [('texto',v)]+[(n,local[n]) for n in numbers]:
                for a in element.xpath('.//a[@data-entry]'):
                    path,anchor=resolve(file,a.get('href',''))
                    code=a.get('data-entry')
                    start=None
                    if layer=='texto':
                        before,after=raw_text(v,a).split('⟢')
                        start=len(before)
                        check(before+after==tidy(bes[ref]) and after.startswith(tidy(a.text_content())),ref,code)
                    links[ref].append(dict(id=code,inicio=start,texto=tidy(a.text_content()),capa=layer,href=a.get('href'),
                                           ruta_correcta=path=='docs/apendices/'+code+'/index.html' and not anchor))
    check(verses.keys()==bes.keys(),'versículos')
    return verses,notes,links


def old():
    src=by_id([x for x in read('data/entries.json') if x['id'].startswith('lugares/')])
    master=by_id([x for x in read('data/registro_maestro.json')['entidades'] if x['id'].startswith('lugares/')])
    modals={k:v for k,v in read('docs/assets/entries.json').items() if k.startswith('lugares/')}
    return src,master,modals


def backlinks(master,verses):
    back,extra,articles,other=defaultdict(list),defaultdict(list),defaultdict(list),defaultdict(list)
    for i,r in master.items():
        path=r['ruta']
        doc=load_html(path)
        for link in doc.xpath('//main//a[@href]'):
            href=link.get('href')
            dest,anchor=resolve(path,href)
            label=tidy(link.text_content())
            layer=set(k for a in link.iterancestors() for k in a.get('class','').split())
            ref=parse_anchor(anchor)
            if ref:
                rec=dict(ref=ref,href=href,texto=label,valido=ref in verses and dest==verses[ref]['escena'])
                if layer.intersection(['backlinks','p6-backlinks']):
                    back[i].append(rec)
                else:
                    extra[i].append(rec)
            elif 'related-articles' in layer or dest.startswith('docs/articulos/'):
                articles[i].append(dict(texto=label,href=href,destino=dest))
            elif dest.startswith('docs/apendices/') and dest.count('/')==4 and '/mapas/' not in dest:
                other[i].append(dict(texto=label,href=href,destino=dest))
    return back,extra,articles,other


def academic(row):
    filename=row['redaccion']['archivo']
    check(blob(filename)==row['redaccion']['sha'],filename)
    book=read(filename)
    rec,=[e for e in book.get('registros',[book]) if e.get('id_ficha',e.get('id'))==row['id']]
    return rec,book.get('fuentes',book.get('bibliografia'))


def expand(label,verses):
    """Expandir solo Gn. Conservar la expresión bibliográfica original en la matriz."""
    order=sorted(verses,key=number)
    lengths=Counter(number(v)[0] for v in order)
    def interval(c,v,d,w):
        check(d in lengths and c in lengths,(c,d))
        l=verse(c,v)
        h=verse(d,w or lengths[d])
        start,end=order.index(l),order.index(h)
        check(start<=end,label)
        return order[start:end+1]
    core=re.sub(r' \([^()]*\)$','',label[3:]).replace(', especialmente 10:30','')
    out=[]
    for group in core.replace('–','-').split('; '):
        if ':' not in group:
            ch=list(map(int,group.split('-')))
            out+=interval(ch[0],1,ch[-1],None)
            continue
        ch,parts=group.split(':',1)
        for block in parts.split(','):
            a,sep,b=block.partition('-')
            d,w=b.split(':') if ':' in b else (ch,b if sep else a)
            out+=interval(int(ch),int(a),int(d),int(w))
    check(out and len(out)==len(set(out)),label)
    return out


def references(items,verses):
    units,urls,source_keys=set(),set(),set()
    local=set()
    reservations=defaultdict(list)
    locators,source_rows,types=0,0,Counter()
    refs={}
    covered=set()
    bibliography={}
    for i,x in items.items():
        rec,table=academic(x)
        bib=rec['bibliografia']
        for k in bib:
            desc=table[k]
            check(all(desc.get(m) for m in ['autor','url','acceso','localizador']),i,k)
            source_keys.add((x['redaccion']['archivo'],k))
            source_rows+=1
            for token in desc['url'].split('; '):
                if token.startswith(('http://','https://')):
                    check(' ' not in token,k)
                    urls.add(token)
                elif token.startswith(('data/','docs/','editorial/')):
                    check((ROOT/token).exists(),token)
                    local.add(token)
                else:
                    check(token.startswith('bibliografía heredada'),token)
        uses=Counter()
        for u in rec['matriz_trazabilidad']:
            check(u['id'] not in units and u['fuentes'] and u['localizadores'],i,u['id'])
            units.add(u['id'])
            check(set(u['fuentes'])=={l['fuente'] for l in u['localizadores']} and
                  set(u['fuentes'])<=set(bib),i,u['id'])
            check(all(l['localizador'] and l['acceso'] for l in u['localizadores']),i,u['id'])
            uses.update(u['fuentes'])
            for k in u['fuentes']:
                desc=table[k]
                if re.search(r'pendiente|no (?:se ha |se ha[n]? podido )?(?:consultad|cotejad|verificad|accesible)|heredad|extracto|resumen|sin acceso|parcial|sin consultar|fragmento',desc['acceso'],re.I):
                    reservations[i].append((k,u['id']))
            locators+=len(u['localizadores'])
        flagged={k:[u for key,u in reservations[i] if key==k] for k in bib if any(key==k for key,u in reservations[i])}
        bibliography[i]=dict(indicios_de_acceso_limitado_RL03=flagged,expediente=x['redaccion']['archivo'],sha=x['redaccion']['sha'],
                              unidades=len(rec['matriz_trazabilidad']),usos={k:uses[k] for k in bib})
        refs[i]=[]
        for field in ('apoyo','apoyo_Genesis','apoyo_externo'):
            for label in rec['referencias'].get(field,[]):
                row=dict(cita=label)
                if label.startswith('Gn '):
                    all_refs=expand(label,verses)
                    covered.update((i,v) for v in all_refs)
                    row.update(tipo='Gn',versiculos=[v[3:] for v in all_refs])
                elif label.startswith(('1QapGen','Jubileos')):
                    row.update(tipo='recepción')
                else:
                    row.update(tipo='fuera_de_Génesis')
                types[row['tipo']]+=1
                refs[i].append(row)
    summary=dict(unidades=len(units),localizadores=locators,asignaciones=source_rows,
                 asignaciones_sin_uso_en_matriz=sum(n==0 for b in bibliography.values() for n in b['usos'].values()),
                 unidades_con_indicios_de_acceso_limitado_RL03=len({u for v in reservations.values() for k,u in v}),
                 claves_por_expediente=len(source_keys),url_web_distintas=len(urls),rutas_locales=len(local),apoyo=dict(types),
                 parejas_Gn_de_apoyo=len(covered))
    check([len(units),locators,source_rows,sum(types.values()),types['Gn']]==[893,1669,819,489,237],summary)
    return dict(control=summary,alcance='Validación de claves, localizadores y destinos de Génesis. Las citas de apoyo se conservan aparte. Las obras externas requieren comprobación sustantiva por afirmación. Los indicios de acceso limitado son un filtro del campo acceso de RL-03. No certifican ni descartan la lectura actual.',
                fuentes=bibliography,referencias=refs,
                rutas_locales={k:blob(k) if (ROOT/k).is_file() else 'directorio' for k in sorted(local)}),covered


def lexical(mt):
    """Generar indicios, sin inferir automáticamente el referente de un nombre."""
    index=defaultdict(list)
    for line in (RL/'rl05/lemas.txt').read_text(encoding='utf-8').splitlines():
        slug,*groups=line.split()
        for g in groups:
            seq=g.split('+')
            index[seq[0]].append(('lugares/'+slug,seq))
    hits=defaultdict(list)
    for r,(source,words) in mt.items():
        for pos,(_,codes,_,_) in enumerate(words):
            for code in codes:
                for i,seq in index[code]:
                    span=words[pos:pos+len(seq)]
                    if len(span)==len(seq) and all(c in w[1] for c,w in zip(seq,span)):
                        hits[i,r].append(dict(lema='+'.join(seq),ids=[w[0] for w in span]))
    return dict(hits)


BCV='38cc83b455948923177f6f3acdf4b8f87412215b'
BCV_SHA='b9b38b6cf57a3b4f72cf9fb5a6b115cdcba7d5af'
BOOKS={'Éx':'Exod','Ex':'Exod','Nm':'Num','Dt':'Deut','Jos':'Josh','Jue':'Judg',
    'Rut':'Ruth','Rt':'Ruth','1 S':'1Sam','2 S':'2Sam','1 R':'1Kgs','2 R':'2Kgs',
    '1 Cr':'1Chr','2 Cr':'2Chr','Neh':'Neh','Sal':'Ps','Pr':'Prov','Cnt':'Song',
    'Is':'Isa','Jer':'Jer','Ez':'Ezek','Dn':'Dan','Os':'Hos','Jl':'Joel','Am':'Amos',
    'Abdías':'Obad','Jon':'Jonah','Miq':'Mic','Nah':'Nah','Hab':'Hab','Zac':'Zech',
    'Mt':'Matt','Mr':'Mark','Lc':'Luke','Jn':'John','Hch':'Acts','2 Co':'2Cor','Gá':'Gal',
    'Heb':'Heb','2 P':'2Pet','Jud':'Jude','Ap':'Rev','1 Mac':'1Macc'}


def external_support(refs,path,verses):
    """Solo leer la tabla numérica default. Nunca ejecutar JavaScript externo."""
    check(blob(path)==BCV_SHA,'tabla BCV')
    raw=(ROOT/path).read_text(encoding='utf-8').split('chapters: {',1)[1].split('}',1)[0]
    table={k:json.loads(v) for k,v in re.findall(r'"?(\w+)"?: (\[[\d, ]+\])',raw)}
    check(table['Gen']==[sum(number(r)[0]==c for r in verses) for c in range(1,51)],'capítulos')
    def fields(citation):
        part=re.sub(r' \([^()]*\)$','',citation).replace('–','-')
        name,=[k for k in BOOKS if part==k or part.startswith(k+' ')]
        osis=BOOKS[name]
        sizes=table[osis]
        def point(c,v):
            c,v=int(c),int(v)
            check(1<=c<=len(sizes) and 1<=v<=sizes[c-1],citation,c,v)
            return c,v
        spans=[]
        tail=part[len(name):].strip()
        if len(sizes)==1:
            tail='1:'+tail if tail else '1'
        for chunk in tail.split('; '):
            ch,sep,vers=chunk.partition(':')
            if not sep:
                seq=ch.split('-')
                spans.append([point(seq[0],1),point(seq[-1],sizes[int(seq[-1])-1])])
            else:
                for v in vers.split(','):
                    start,_,end=v.partition('-')
                    d,w=end.split(':') if ':' in end else (ch,end or start)
                    spans.append([point(ch,start),point(d,w)])
        check(spans and all(a<=b for a,b in spans),citation)
        return osis,[f'{a}:{b}-{c}:{d}' for (a,b),(c,d) in spans]
    count=segments=0
    used=set()
    for block in refs['referencias'].values():
        for rec in block:
            if rec['tipo']=='fuera_de_Génesis':
                osis,ranges=fields(rec['cita'])
                rec.update(libro_osis=osis,intervalos=ranges,clase='A')
                count+=1
                used.add(osis)
                segments+=len(ranges)
            elif rec['tipo']=='recepción':
                rec.update(clase='A')
            else:
                rec.update(tratamiento='X_desglosada' if len(rec['versiculos'])>1 else 'apoyo')
    check(count==250,count)
    refs['control'].update(apoyos_externos_acotados=count,intervalos_externos=segments,libros_externos=len(used))
    refs['versificacion']=dict(fuente='OpenBible.info, Bible Passage Reference Parser',
        version=BCV,archivo='esm/lang/en.js',tabla='default',blob=BCV_SHA,
        alcance='Solo límites de citas principales. Mantener anotaciones de variantes hebreas y tradiciones. No crear enlaces fuera de Génesis.')
