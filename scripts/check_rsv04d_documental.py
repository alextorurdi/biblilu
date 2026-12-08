#!/usr/bin/env python3
"""RSV-04d: documentary comparison against approved source audit and integrated HTML."""
import json,re
from pathlib import Path
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];E=R/'editorial/rsv-seres-vivos';A=R/'docs/apendices/animales';OUT=R/'build/rsv04d';OUT.mkdir(parents=True,exist_ok=True)
audit=json.loads((E/'rsv04b-cotejo.json').read_text())['fuentes']
ref={(m['id'],m['n']):m for m in audit}
rows=[];issues=[]
for i in (1,2,3):
    rep=json.loads((E/f'rsv04c{i}-manifiesto.json').read_text())
    for m in rep['imagenes_detalle']:
        slug=m['ficha'];n=m.get('n',1);s=BeautifulSoup((A/slug/'index.html').read_text(),'html.parser')
        figs=s.select('figure.species-photo');fig=figs[n-1];cap=fig.figcaption;txt=cap.get_text(' ',strip=True)
        assert cap.select_one('a[href="'+m['source']+'"]'),slug
        assert m['caption'] in txt,slug
        if m['license_url']:assert cap.select_one('a[href="'+m['license_url']+'"]'),slug
        assert m['author'] in txt or m.get('credit','___') in txt,slug
        if i<3 and slug!='zarzal':
            x=ref[(slug,n)];assert m['source']==x['fuente'] and m['license']==x['licencia'] and x['coincide'],slug
            if i==2:assert m['original_sha1']==x['sha1'],slug
        elif slug=='zarzal':
            assert m['license']=='CC BY 3.0' and 'Choresh' in m['source'],slug
        else:
            assert m['license'].startswith('Dominio público'),slug
            if 'commons' in m:assert m['original_sha1']==m['original_sha1_expected'],slug
        assert 'WebP' in txt,slug
        rows.append({'ficha':slug,'n':n,'autor':m['author'],'fuente':m['source'],'licencia':m['license'],'pie':m['caption'],'estado':'coincide con manifiesto y decisión'})
assert len(rows)==36
(OUT/'documental.json').write_text(json.dumps({'imagenes':rows,'reservas':['El cotejo de fuentes originales se realizó en RSV-04b/c; este control compara registros y manifiestos, no constituye garantía jurídica de titularidad.','Taxones ilustrativos y convenciones artísticas requieren inspección visual; la fotografía no prueba una identificación bíblica.']},ensure_ascii=False,indent=2)+'\n')
print('RSV04D DOCUMENTAL',json.dumps({'creditos':len(rows),'fuentes':len(rows),'licencias':len(rows),'pies':len(rows),'incidencias':issues},ensure_ascii=False),flush=True)
