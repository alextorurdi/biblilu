#!/usr/bin/env python3
"""Cotejo read-only de licencias Commons, preservando metadatos exactos por archivo."""
import json,re,time,subprocess
from pathlib import Path
from urllib.parse import urlsplit,unquote,urlencode
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];O=R/'build/rsv04b';O.mkdir(parents=True,exist_ok=True)
BASE='6a0c55911b7a6c3e08dd33684e59f59730d8d78b'
inventory=json.loads((R/'editorial/rsv-seres-vivos/rsv04a-inventario.json').read_text())
imgs=[i for e in inventory['entradas'] for i in e['imagenes']]
assert len(imgs)==30
def fetch(params):
    url='https://commons.wikimedia.org/w/api.php?'+urlencode(params)
    for n in range(2):
        try:
            with urlopen(Request(url,headers={'User-Agent':'BIBLILU editorial image provenance audit (https://github.com/alextorurdi/biblilu)','Accept':'application/json'}),timeout=15) as r:
                return json.load(r)
        except (HTTPError,URLError,TimeoutError) as e:
            if n==1:raise
            time.sleep(2)
def clean(s):return BeautifulSoup(s or '','html.parser').get_text(' ',strip=True)
def title(x):return unquote(urlsplit(x['enlaces_fuente'][0]).path.split('/wiki/',1)[1]).replace('_',' ')
results=[]
for start in range(0,len(imgs),5):
    group=imgs[start:start+5];titles=[title(x) for x in group]
    try:
        data=fetch({'action':'query','format':'json','formatversion':2,'redirects':1,'prop':'imageinfo','iiprop':'url|size|sha1|mime|timestamp|extmetadata','titles':'|'.join(titles),'iiextmetadatalanguage':'en'})
        pages={x['title']:x for x in data.get('query',{}).get('pages',[])}
        mapping={x['from']:x['to'] for k in ('normalized','redirects') for x in data.get('query',{}).get(k,[])}
        for x,t in zip(group,titles):
            final=t
            for _ in range(5):
                if final not in mapping:break
                final=mapping[final]
            p=pages.get(final,{})
            info=(p.get('imageinfo') or [{}])[0];m=info.get('extmetadata',{})
            def val(k):return clean(m.get(k,{}).get('value',''))
            a={'id':x['id'],'n':x['n'],'origen':x['origen'],'titulo_solicitado':t,'titulo_resuelto':final,'pagina_id':p.get('pageid'),'fuente':x['enlaces_fuente'][0],'licencia_declarada':x['licencias_declaradas'],'autor':val('Artist'),'credito':val('Credit'),'licencia':val('LicenseShortName'),'licencia_url':val('LicenseUrl'),'uso':val('UsageTerms'),'copyrighted':val('Copyrighted'),'restricciones':val('Restrictions'),'descripcion':val('ImageDescription')[:500],'archivo':info.get('url'),'pagina_archivo':info.get('descriptionurl'),'dimensiones':[info.get('width'),info.get('height')],'bytes':info.get('size'),'mime':info.get('mime'),'sha1':info.get('sha1'),'timestamp':info.get('timestamp'),'estado':'metadatos_recuperados' if info.get('url') and val('LicenseShortName') else 'sin_metadatos_suficientes'}
            results.append(a)
    except Exception as e:
        for x,t in zip(group,titles):results.append({'id':x['id'],'n':x['n'],'titulo_solicitado':t,'fuente':x['enlaces_fuente'][0],'estado':'consulta_fallida','error':str(e)})
    time.sleep(1)
assert len(results)==30
(O/'commons.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
for x in results:print('RSV04B FUENTE',json.dumps(x,ensure_ascii=False),flush=True)
print('RSV04B RESUMEN',json.dumps({'consultadas':len(results),'metadatos':sum(x['estado']=='metadatos_recuperados' for x in results),'sin_metadatos':sum(x['estado']!='metadatos_recuperados' for x in results)}),flush=True)
subprocess.run(['git','diff','--exit-code',BASE,'--','docs','data','assets','scripts/build.py'],cwd=R,check=True)
