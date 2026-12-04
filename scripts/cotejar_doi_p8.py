#!/usr/bin/env python3
"""Cotejo de metadatos de DOI, sin modificar referencias ni atribuciones."""
import argparse, concurrent.futures, json, re, time, unicodedata
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, urlparse, unquote
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

class Bibliography(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows=[]; self.current=None; self.in_reference=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='article' and 'bib-item' in a.get('class','').split():
            self.current={'id':a['id'],'search':a.get('data-search',''),'urls':[]}
        elif self.current and tag=='p' and 'bib-reference' in a.get('class','').split(): self.in_reference=True
        elif self.current and self.in_reference and tag=='a' and a.get('href','').startswith(('https://','http://')):
            self.current['urls'].append(a['href'])
    def handle_endtag(self,tag):
        if tag=='p': self.in_reference=False
        elif tag=='article' and self.current:
            self.rows.append(self.current); self.current=None

def norm(s):
    s=unicodedata.normalize('NFKD',s or '').casefold()
    return ' '.join(re.findall(r'[a-z0-9]+',''.join(c for c in s if not unicodedata.combining(c))))

def doi(url):
    p=urlparse(url)
    return unquote(p.path.lstrip('/')) if p.hostname in ('doi.org','dx.doi.org') and p.path.startswith('/10.') else None

def check(row, d):
    record={'id':row['id'],'doi':d,'referencia':row['search']}
    api='https://api.crossref.org/works/'+quote(d,safe='/')
    try:
        req=Request(api,headers={'User-Agent':'BIBLILU bibliographic metadata review/1.0 (https://github.com/alextorurdi/biblilu)','Accept':'application/json'})
        with urlopen(req,timeout=12) as res: m=json.load(res)['message']
    except (HTTPError,URLError,TimeoutError,ValueError,KeyError) as e:
        return {**record,'estado':'no_comprobado','error':str(e)}
    title=(m.get('title') or [''])[0]
    author=(m.get('author') or [{}])[0]
    years={k:v['date-parts'][0][0] for k in ('published','published-print','published-online','issued') if (v:=m.get(k)) and v.get('date-parts') and v['date-parts'][0]}
    ref=norm(row['search'])
    year=re.search(r'\((\d{4})[a-z]?(?:[,)]|\s)',row['search'])
    flags=[]
    if not title or norm(title) not in ref: flags.append('titulo_revisar')
    family=author.get('family','')
    if year and family and norm(family) not in ref.split(' '+year[1]+' ')[0]: flags.append('autor_revisar')
    if year and int(year[1]) not in years.values(): flags.append('anio_revisar')
    page=m.get('page')
    if page and norm(page) not in ref: flags.append('paginas_revisar')
    return {**record,'estado':'requiere_revision' if flags else 'coincidencia_automatizada','avisos':flags,'crossref':{'titulo':title,'autor':author,'fechas':years,'revista_o_libro':(m.get('container-title') or [''])[0],'volumen':m.get('volume'),'numero':m.get('issue'),'paginas':page,'url':m.get('URL')},'fuente':api}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('bibliografia');ap.add_argument('salida');args=ap.parse_args()
    parser=Bibliography();parser.feed(Path(args.bibliografia).read_text(encoding='utf-8'))
    assert len(parser.rows)==222
    work=[(r,d) for r in parser.rows for d in dict.fromkeys(filter(None,map(doi,r['urls'])))]
    records=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for record in pool.map(lambda x:check(*x),work):
            records.append(record)
            print(record['id'],record['estado'],flush=True)
    counts={s:sum(r['estado']==s for r in records) for s in ('coincidencia_automatizada','requiere_revision','no_comprobado')}
    result={'alcance':'Metadatos Crossref; diferencias son avisos, no correcciones. No verifica contenido ni respaldo de una atribución. No equivale a comprobar enlaces no DOI.','entradas':len(parser.rows),'entradas_con_enlaces_externos':sum(bool(r['urls']) for r in parser.rows),'entradas_con_doi':len({r['id'] for r,d in work}),'doi_consultados':len(work),'resumen':counts,'registros':records}
    Path(args.salida).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(counts,ensure_ascii=False))
if __name__=='__main__':main()
