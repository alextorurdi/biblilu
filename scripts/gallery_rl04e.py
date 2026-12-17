"""Índice de originales de RL-04e y previsualización independiente de la web.

Con --zip se necesitan los 36 originales verificados en build/rl04e/originales.
Sin parámetros se usa solo el material de revisión en Git.
"""
import argparse
import hashlib
from html import escape as q
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parents[1]
RL=ROOT/'editorial/rl-lugares'
E=RL/'cartografia/rl04e'
TEMP=ROOT/'build/rl04e'


def digest(b):
    return hashlib.sha256(b).hexdigest()


def url(label,addr):
    return '<a href="'+q(addr)+'">'+q(label)+'</a>'


def data(text):
    ts=zipfile.ZipInfo(text,(2026,12,17,12,0,0))
    ts.external_attr=(0o100644<<16)
    ts.compress_type=zipfile.ZIP_STORED
    return ts


def gallery(rows,R,preview=False):
    out=['''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>BIBLILU · Lugares · Originales en revisión</title>
    <style>
    *{box-sizing:border-box;overflow-wrap:anywhere}body{max-width:70rem;margin:auto;padding:1.2rem;background:#f8f6f1;color:#242c2a;font:1rem/1.53 system-ui,sans-serif}
    h1,h2{font-family:Georgia,serif;font-weight:normal;line-height:1.13;color:#183e39}h1{font-size:clamp(2rem,4vw,3rem);margin:.45rem 0}h2{font-size:1.8rem;margin:.5rem 0}header{padding:1rem 0}a{color:#185853;text-underline-offset:.2em}
    nav{display:flex;gap:.45rem;flex-wrap:wrap;padding:1rem 0}nav a{font-size:.92rem;padding:.28rem .7rem;border:1px solid #b8c5bb;background:white;border-radius:4px;text-decoration:none}
    a:hover,a:focus{color:#993d13;text-decoration:underline}article{display:grid;grid-template-columns:52% 1fr;align-items:center;gap:1.5rem;padding:1.7rem 0;border-top:1px solid #aeb8ac}img{display:block;width:100%;height:auto;max-height:70vh;object-fit:contain;background:#eeede7}
    small{font-size:.83rem;color:#425650}b{color:#835123;font:600 .78rem/1.5 system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase}
    p{margin:.75rem 0}.note{font-size:.93rem;border-left:3px solid #b8c5bb;padding-left:.9rem}.p{max-width:75ch}code{overflow-wrap:anywhere;font-size:.81rem}summary{cursor:pointer}details{margin:.7rem 0}footer{margin:1rem 0}
    @media(max-width:730px){article{grid-template-columns:1fr;gap:.6rem}body{padding:1rem}img{max-height:52vh}}
    .agua{border-left:3px solid #347a75;background:#e6eeea;padding:.85rem 1rem;margin-bottom:1.3rem}.agua nav{padding:.75rem 0 0}.agua strong{color:#174641}.agua a{background:#fff;border-color:#96aea4}
    article:target{border-top:3px solid #347a75}#inicio{padding-bottom:.5rem}nav a:focus-visible{outline:2px solid #347a75}
    </style>
    <header id="inicio"><b>BIBLILU · Génesis · RL-04e · Revisión 2 &nbsp; / &nbsp; 17 de diciembre de 2026</b><h1>Lugares en imágenes</h1>
    <p class="p">Esta propuesta incluye 36 imágenes para 32 fichas. En el Jordán, el Mar Salado y el Nilo, la primera imagen muestra el paisaje y la segunda ilustra otro aspecto del texto. Las dos vistas de Sodoma presentan hipótesis distintas.</p>
    <p class="p">Pulsa sobre una imagen para ver su archivo original. Los archivos se conservan íntegros con nombres locales. Los enlaces de fuente y licencia requieren conexión. Esta selección está en revisión.</p></header>''']
    names={x['id'][8:]:x['titulo'] for x in rows if x['figuras']}
    water=('jordan','mar-salado','nilo','hidekel','jaboc','eufrates')
    out.append('<section class="agua"><strong>Seis paisajes incorporados a la propuesta</strong><nav aria-label="Paisajes">'+
               ''.join(url(names[k],'#'+k) for k in water)+'</nav></section>')
    out.append('<b>Índice de fichas</b><nav aria-label="Fichas">'+
               ''.join(url(label,'#'+key) for key,label in names.items())+'</nav>')
    lines=[]
    for x in rows:
        for j,fig in enumerate(x['figuras']):
            key=fig['recurso'];r=R[key];path='originales/'+r['original']
            if preview:
                path='muestras/'+r['copia']['nombre']
            lines.append(r['sha256']+'  '+path)
            linkid=x['id'][8:]+('' if not j else '-2')
            links=url('Archivo en Commons',r['fuente'])+' · '+url(r['licencia'] if r['licencia']!='Public domain' else 'Dominio público según la fuente',r['licencia_url'])
            credit=q(r['credito']).replace('https://exhibo.art',url('https://exhibo.art','https://exhibo.art')).replace('www.mikepeel.net',url('www.mikepeel.net','https://www.mikepeel.net/'))
            changed='<br>'+q(r['cambios'])+' '+q(r['condicion_copia']) if preview else ''
            out.append(f'''<article id="{linkid}"><a href="{path}"><img loading="lazy" decoding="async" src="{path}" alt="{q(fig['alt'])}" width="{r['pixeles'][0]}" height="{r['pixeles'][1]}"></a>
<div><b>{len(lines):02} &nbsp; · &nbsp; {q(fig['clase'])}</b><h2>{q(x['titulo'])}</h2><p>{q(fig['pie'])}</p>
<p class="note">{q(fig['anclaje']['apartado'])}, tras el párrafo {fig['anclaje']['despues_de_parrafo']}. {q(fig['criterio'])}</p>
<small>{credit}<br>{links}{changed}</small><details><summary>Datos del original</summary><p>{q(r['archivo'])}<br>{r['pixeles'][0]} × {r['pixeles'][1]} px · {r['bytes']} bytes</p><code>SHA-256 {r['sha256']}</code></details><small><a href="#inicio">Volver al índice</a></small></div></article>''')
    out.append('<footer>Selección editorial de BIBLILU. Los archivos conservan las condiciones indicadas en cada crédito.</footer></html>')
    result='\n'.join(out)
    if preview:
        result=result.replace('ver su archivo original. Los archivos se conservan íntegros con nombres locales.', 'abrir su copia de revisión. Los créditos indican la licencia y los cambios aplicados al original.')
    return {'Indice.html':result.encode(),'SHA256SUMS.txt':('\n'.join(lines)+'\n').encode()}


def build(archive=False):
    doc=json.loads((RL/'rl04e-propuestas.json').read_text(encoding="utf-8"))
    rows=doc['registros']
    R={r['id']:r for r in doc['fuentes'] if r['uso']=='propuesto'}
    original=gallery(rows,R)
    expected=doc['archivo_originales']
    if digest(original['Indice.html'])!=expected['sha256_indice']:
        raise ValueError('Índice distinto al conservado')
    page=TEMP/'revision'
    page.mkdir(parents=True,exist_ok=True)
    (page/'muestras').mkdir(exist_ok=True)
    for r in R.values():
        relative=Path('muestras')/r['copia']['nombre']
        if relative!=Path('muestras')/(r['id']+'.webp') or Path(r['id']).name!=r['id']:
            raise ValueError(relative)
        shutil.copyfile(E/relative,page/relative)
    (page/'Indice.html').write_bytes(gallery(rows,R,True)['Indice.html'])
    if archive:
        zfile=TEMP/expected['nombre']
        if zfile.name!='RL-04e-originales-v2.zip' or zfile.parent!=TEMP:
            raise ValueError(zfile)
        entries=[R[f['recurso']] for x in rows for f in x['figuras']]
        for r in entries:
            if r['original'] not in (r['id']+'.jpg',r['id']+'.png'):
                raise ValueError(r['original'])
            if digest((TEMP/'originales'/r['original']).read_bytes())!=r['sha256']:
                raise ValueError('Original cambiado '+r['original'])
        with zipfile.ZipFile(zfile,'x') as z:
            for r in entries:
                path='originales/'+r['original']
                z.writestr(data(path),(TEMP/path).read_bytes())
            for name,content in original.items():
                z.writestr(data(name),content)
        if digest(zfile.read_bytes())!=expected['sha256']:
            raise ValueError('El archivo no coincide')
        print(zfile)
    return page/'Indice.html'


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--zip',action='store_true')
    print(build(parser.parse_args().zip))
