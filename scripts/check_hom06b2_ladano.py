#!/usr/bin/env python3
"""HOM-06b.2: isolated graphics regression; does not rewrite the site."""
import ast, html, json, re, hashlib
from pathlib import Path
from urllib.parse import quote
from bs4 import BeautifulSoup
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'
source=(ROOT/'scripts/build.py').read_text(encoding='utf-8')
tree=ast.parse(source)
model=json.loads((ROOT/'data/materiales_revision.json').read_text())
approved=json.loads((ROOT/'editorial/hom-menciones/hom03l2-candidato.json').read_text())['graficos']['seleccion_aprobada']
env={'H':html.escape,'quote':quote,'MATERIAL_REVISION':model}
funcs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'local_material_figure','material_figure','body_with_genealogy'}]
assert len(funcs)==3
exec(compile(ast.Module(body=funcs,type_ignores=[]),'build.py','exec'),env)
e={'id':'materiales/ladano','category':'materiales','name':'Ládano'}
env.update(entrybody=lambda e,pre:'<h2>Características y usos</h2>',byid={})
page=DOCS/'apendices/materiales/ladano/index.html'
soup=BeautifulSoup(page.read_text(),'html.parser')
figures=soup.select('figure.material-photo[data-hom]')
assert [f['data-hom'] for f in figures]==['L-G1','L-G3']
generated=BeautifulSoup(env['material_figure'](e)+env['body_with_genealogy'](e),'html.parser')
assert generated.select('h2')[0].find_next_sibling()['data-hom']=='L-G3'
assert [str(f) for f in generated.select('figure')]==[str(f) for f in figures]
report=[]
for fig,record in zip(figures,approved):
    assert fig.img['alt']==record['alt']
    assert record['pie'] in fig.figcaption.get_text()
    assert record['autor'] in fig.figcaption.get_text()
    assert record['licencia_url'] in [a['href'] for a in fig.figcaption.select('a')]
    asset=(page.parent/fig.img['src']).resolve()
    assert asset.is_relative_to(DOCS/'assets') and asset.is_file()
    with Image.open(asset) as im:
        assert im.format=='JPEG'
        size=im.size
        im.verify()
    report.append({'id':record['id'],'size':size,'bytes':asset.stat().st_size,'sha256':hashlib.sha256(asset.read_bytes()).hexdigest()})
index=BeautifulSoup((DOCS/'apendices/materiales/index.html').read_text(),'html.parser')
rows=index.select('a.entry-row.materiales')
assert len(rows)==28 and len({r['href'] for r in rows})==28
assert index.select_one('a[href="ladano/index.html"] .material-index-mark')
assert len(soup.select('header nav a'))==4
print(json.dumps({'status':'ok','scope':'isolated figure generation, JPEG verification and index','assets':report,'entries':len(rows)},ensure_ascii=False,indent=2))
