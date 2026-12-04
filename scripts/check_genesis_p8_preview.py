#!/usr/bin/env python3
"""Control P8 integral de la revisión generada, sin tocar los controles históricos."""
import argparse, collections, json, re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote, parse_qs

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.ids=[]; self.urls=[]; self.entries=[]; self.articles=[]
        self.feed(path.read_text(encoding='utf-8'))
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.append(a['id'])
        for key in ('href','src'):
            if a.get(key): self.urls.append(a[key])
        if 'data-entry' in a: self.entries.append(a['data-entry'])
        if tag=='article' and 'bib-item' in a.get('class','').split(): self.articles.append(a['id'])


def editorial_text_control(root):
    """Contrastar texto de las 34 escenas y notas P6 con las fuentes, no solo anclas."""
    import html
    import prepare_genesis_p2 as p2
    repo=Path(__file__).resolve().parents[1]
    historical=json.loads((repo/'data/genesis.json').read_text(encoding='utf-8'))
    _,scenes,expected,_=p2.structure()
    bes=p2.check_format(expected,p2.check_source(expected))
    normalize=lambda s:re.sub(r'\s+',' ',s).strip()
    def plain(s):
        return html.unescape(re.sub(r'<[^>]+>','',s))
    def clean(s):
        s=re.sub(r'<sup\b[^>]*class="[^"]*fn-marker[^"]*"[^>]*>[\s\S]*?</sup>','',s)
        s=re.sub(r'<a\b[^>]*class="[^"]*verse-num[^"]*"[^>]*>[\s\S]*?</a>','',s)
        s=re.sub(r'<span\b[^>]*data-source-char="([^"]+)"[^>]*>[\s\S]*?</span>',lambda m:m[1],s)
        return normalize(plain(s))
    files=list((root/'genesis').glob('*/index.html'))
    historic_actual={};bes_actual={};note_actual={}
    for file in files:
        s=file.read_text(encoding='utf-8')
        for m in re.finditer(r'<p\b[^>]*id="gn-(\d+)-(\d+)"[^>]*>([\s\S]*?)</p>',s):
            key=(int(m[1]),int(m[2]))
            if key[0]<=24:
                assert key not in historic_actual,key
                historic_actual[key]=clean(m[3]).replace('— ','')
        # Los versos inline pueden contener spans anidados: delimitar por el siguiente
        # verso o por fin de párrafo; los marcadores y etiquetas no son texto bíblico.
        for m in re.finditer(r'<span\b[^>]*class="verse-inline"[^>]*id="gn-(\d+)-(\d+)"[^>]*>([\s\S]*?)(?=<span\b[^>]*class="verse-inline"|</p>)',s):
            key=(int(m[1]),int(m[2]))
            assert key not in bes_actual,key
            bes_actual[key]=clean(m[3])
        for m in re.finditer(r'<li id="fn-(\d+)"[^>]*>[\s\S]*?<span class="p6-note-text">([\s\S]*?)</span>[\s\S]*?</li>',s):
            key=int(m[1]);assert key not in note_actual,key
            note_actual[key]=normalize(plain(m[2]))
    hist_expected={(v['chapter'],v['verse']):normalize(v['text']) for v in historical}
    bes_expected={(v['chapter'],v['verse']):normalize(v['text']) for v in bes}
    diff=[]
    for label,actual,expected in [('RVR60',historic_actual,hist_expected),('BES',bes_actual,bes_expected)]:
        for key in sorted(actual.keys()|expected.keys()):
            if actual.get(key)!=expected.get(key):diff.append([label,key,expected.get(key),actual.get(key)])
    note_expected={}
    for i in range(1,7):
        lot=json.loads((repo/f'editorial/p6-genesis-25-50/lote-{i:02d}.json').read_text(encoding='utf-8'))
        for scene in lot['escenas']:
            for n in scene['notas']:
                note_expected[n['numero']]=normalize(re.sub(r'\*+','',n['texto']))
    for key in sorted(note_expected.keys()|note_actual.keys()):
        if note_actual.get(key)!=note_expected.get(key):diff.append(['nota',key,note_expected.get(key),note_actual.get(key)])
    assert len(hist_expected)==659 and len(bes_expected)==874 and len(note_expected)==111
    print('P8 cotejo textual:',json.dumps({'RVR60':len(historic_actual),'BES':len(bes_actual),'notas_P6':len(note_actual),'diferencias':len(diff),'muestra':diff[:15]},ensure_ascii=False),flush=True)
    return {'RVR60':len(hist_expected),'BES':len(bes_expected),'notas_P6':len(note_expected),'diferencias':diff}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site',type=Path);parser.add_argument('report',type=Path)
    args=parser.parse_args();root=args.site.resolve()
    pages={p.resolve():Page(p) for p in root.rglob('*.html')}
    errors=[]; totals=collections.Counter(); dynamic=collections.Counter()
    verses=[]; notes=[]; scenes=0
    catalog=json.loads((root/'assets/entries.json').read_text(encoding='utf-8'))
    maps=json.loads((root/'assets/mapas/catalogo.json').read_text(encoding='utf-8'))
    map_ids={m['id'] for m in maps}
    for path,doc in pages.items():
        name=path.relative_to(root).as_posix()
        for id,n in collections.Counter(doc.ids).items():
            if n>1: errors.append([name,'id duplicado',id])
        if name.startswith('genesis/'):
            v=[x for x in doc.ids if re.fullmatch(r'gn-\d+-\d+',x)]
            if v: scenes+=1;verses+=v;notes += [x for x in doc.ids if re.fullmatch(r'fn-\d+',x)]
        for id in doc.entries:
            totals['contextuales']+=1
            if id not in catalog: errors.append([name,'ficha contextual ausente',id])
        for url in doc.urls:
            totals['enlaces']+=1
            u=urlsplit(url)
            if u.scheme or u.netloc: totals['externos']+=1;continue
            totals['locales']+=1
            dest=(path.parent/unquote(u.path)).resolve() if u.path else path
            if dest.is_dir():dest=dest/'index.html'
            if not dest.is_relative_to(root):errors.append([name,'fuera del sitio',url]);continue
            if not dest.is_file():errors.append([name,'archivo ausente',url]);continue
            if not u.fragment:continue
            totals['fragmentos']+=1
            if dest not in pages:continue
            frag=unquote(u.fragment)
            if frag in pages[dest].ids:continue
            # Rutas históricas redirigen los versículos por JavaScript.
            target=dest.relative_to(root).as_posix()
            if target=='genesis/3/index.html' and re.fullmatch(r'v[1-9]\d*',frag):dynamic['redireccion_gn3']+=1;continue
            params=parse_qs(u.fragment)
            if 'mapa' in params and target=='apendices/mapas/index.html':
                if params['mapa'][0] not in map_ids:errors.append([name,'mapa desconocido',url])
                else:dynamic['mapas']+=1
                continue
            if target in ('apendices/genealogias/index.html','assets/genealogias/visor.html') and ('lamina' in params or 'persona' in params):
                dynamic['genealogias']+=1;continue
            if target=='apendices/atlas-pueblos/index.html' and 'pueblo' in params:
                dynamic['atlas']+=1;continue
            errors.append([name,'ancla ausente',url])
    bib=pages[root/'bibliografia/index.html']
    assert len(bib.articles)==len(set(bib.articles))==222
    old='bib-tiras-1988-33';new='bib-billigmeier-1977-troy-taruisa-etruscans'
    assert old not in bib.articles and old in bib.ids and new in bib.articles and 'ref-33' in bib.ids
    tiras=pages[root/'apendices/onomastico/tiras/index.html']
    citations={urlsplit(u).fragment for u in tiras.urls if 'bibliografia/index.html#' in u}
    assert citations=={new,'bib-skinner-1910-genesis','bib-demsky-2023-genealogy','bib-strong-1890-concordance'},citations
    assert '[Tiras, 1988]' not in catalog['onomastico/tiras']['body']
    assert 'Billigmeier (1977, p. 9)' in catalog['onomastico/tiras']['body']
    assert len(maps)==25
    assert scenes==34 and len(verses)==len(set(verses))==1533 and len(notes)==len(set(notes))==264
    assert set(int(n.split('-')[1]) for n in notes)==set(range(1,265))
    textual=editorial_text_control(root)
    report={'cotejo_textual':textual,'paginas':len(pages),'archivos':sum(p.is_file() for p in root.rglob('*')),'escenas':scenes,'versiculos':len(verses),'notas':len(notes),'bibliografia':len(bib.articles),'mapas':len(maps),'enlaces':dict(totals),'fragmentos_dinamicos':dict(dynamic),'errores':errors,'alcance':'HTML estático: existencia de archivos/anclas, unicidad, catálogo contextual, alias históricos y destinos de mapas. Los parámetros de genealogía/atlas se comprueban funcionalmente en las pruebas de navegador; no se consultan URL externas.'}
    args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False),flush=True)
    assert not errors,errors[:30]
    assert not textual['diferencias'],textual['diferencias'][:15]
if __name__=='__main__':main()
