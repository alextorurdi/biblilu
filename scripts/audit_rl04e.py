"""Verificar la propuesta RL-04e sin red ni cambios en la web.

Uso sencillo con Python 3.12 y Pillow. --zip contrasta también los originales.
--browser comprueba el índice en Chrome o Chromium con Playwright.
"""
import argparse
from collections import Counter
import hashlib
import html
import json
from pathlib import Path
import re
import shutil
from zipfile import ZipFile

from PIL import Image, ImageOps

from gallery_rl04e import ROOT, RL, E, build, digest, gallery


def check(ok, *msg):
    if not ok:
        raise ValueError(msg)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def git(path):
    b = path.read_bytes()
    return hashlib.sha1(f'blob {len(b)}\0'.encode() + b).hexdigest()


def unique(rows):
    by_id = {r['id']: r for r in rows}
    check(len(by_id) == len(rows), 'IDs repetidos')
    return by_id


def validate(archive=None):
    protocol = read(RL/'rl04a4-protocolo-revision-individual.json')
    doc = read(RL/'rl04e-propuestas.json')
    report = (RL/'rl04e-revision.md').read_text(encoding='utf-8')
    source = unique(read(E/'fuentes.json'))
    rows = unique(doc['registros'])
    master = unique(protocol['registros'])
    media = unique(doc['fuentes'])
    stats = doc['control']
    check(doc['publicacion'] is False and protocol['publicacion'] is False, 'alcance')
    check(len(rows) == 106 and rows.keys() == master.keys(), 'fichas')
    check(len(media) == 35 and media.keys() == source.keys(), 'fuentes')
    check(len({r['sha256'] for r in media.values()}) == 35, 'duplicados')
    check(Counter(a['grupo'] for a in rows.values()) ==
          {'RL-04e.1':19, 'RL-04e.2':10, 'RL-04e.3':77}, 'grupos')
    check(set(unique(doc['decisiones'])) == {f'RL-04e.{j}' for j in range(1,5)}, 'decisiones')
    advancement = protocol['subfases'][4]['avance']
    check(advancement['control'] == stats, 'resumen')
    for f in [doc['inventario'], advancement['propuestas'], advancement['lectura']]:
        check(git(ROOT/f['path']) == f['sha'], 'hash', f['path'])
    topics = unique(protocol['candidatos_graficos'])
    check(len(topics) == 22 and {t['ficha'] for t in topics.values()} ==
          {i for i, x in rows.items() if x['temas']}, 'temas')
    check({i[8:] for i, x in rows.items() if x['temas'] and not x['figuras']} ==
          {'peniel','rameses','sefar'}, 'temas sin recurso')
    runs = {e['run']:e['recuperados'] for e in doc['lotes']}
    check(Counter(k for ids in runs.values() for k in ids) == Counter(media.keys()), 'lotes')
    check(Counter(r['uso'] for r in media.values()) ==
          {'propuesto':30,'descartado':4,'reserva':1}, 'selección')
    for sid, r in media.items():
        check(re.fullmatch(r'[a-z0-9-]+',sid) and r['archivo'] == source[sid]['archivo'] and
              r['ficha'] in rows and sid in runs[r['lote']], sid)
        check(r['fuente'].startswith('https://commons.wikimedia.org/wiki/File:') and
              r['original_url'].startswith('https://upload.wikimedia.org/') and
              r['bytes'] > 0 and r['credito'].strip() and r['revision'].endswith('Z') and
              re.fullmatch('[a-f0-9]{64}',r['sha256']) and re.fullmatch('[a-f0-9]{40}',r['sha1']),
              sid,'procedencia')
        check(r['pixeles_codificados'][::-1 if r['orientacion_exif'] in (5,6,7,8) else 1]
              == r['pixeles'], sid,'orientación')
        if r['uso'] != 'propuesto':
            check('copia' not in r and r['motivo'], sid,'excluido')
            continue
        lic = r['licencia']
        if lic == 'Public domain':
            check(r['licencia_url'] == r['fuente']+'#Licensing',sid)
        else:
            legal = 'publicdomain/zero/1.0/' if lic == 'CC0' else 'licenses/'+lic[3:].lower().replace(' ','/')+'/'
            check(r['licencia_url'] == 'https://creativecommons.org/'+legal, sid,'licencia')
        check(r['cambios'] and r['condicion_copia'] and not r['restricciones'],sid,'condiciones')
        thumb = r['copia']
        check(thumb['nombre'] == sid+'.webp',sid)
        f = E/'muestras'/thumb['nombre']
        check(digest(f.read_bytes()) == thumb['sha256'] and f.stat().st_size == thumb['bytes'],sid,'archivo')
        with Image.open(f) as im:
            im.load()
            w,h = r['pixeles']
            a,b = im.size
            check(im.format == 'WEBP' and [a,b] == thumb['pixeles'] and max(a,b) == min(1600,max(w,h))
                  and a<=w and b<=h and abs(w*b-h*a)<=max(w,h),sid,'escala')
    linked = []
    for i, row in rows.items():
        m = master[i]
        ref = row['fuente_academica']
        check(row['titulo']==m['titulo'] and row['destino']==m['principal'] and
              row['temas']==m['temas_graficos'] and row['grupo']==m['propuesta_RL04e'],i)
        path = ROOT/ref['archivo']
        check(ref == m['fuente_academica'] and git(path)==ref['sha'],i,'redacción')
        acad = read(path)
        matches = [z for z in acad.get('registros',[acad]) if z.get('id_ficha',z.get('id'))==i]
        check(len(matches)==1,i,'referencia')
        figs = row['figuras']
        for k in row['temas']:
            check(topics[k]['ficha']==i and topics[k]['recursos_propuestos']==[f['recurso'] for f in figs],i)
        if not figs:
            expected = ('remision' if i!=m['principal'] else 'solo_control_tecnico' if i=='lugares/egipto'
                        else 'sin_imagen_adicional')
            check(row['grupo']=='RL-04e.3' and row['criterio'] in report and row['propuesta']==expected,i)
            continue
        check(i==m['principal'] and i!='lugares/egipto' and row['grupo']==('RL-04e.1' if row['temas'] else 'RL-04e.2')
              and row['propuesta']=='con_imagen',i,'selección')
        if i=='lugares/sodoma':
            check([z['recurso'] for z in figs]==['sodoma-sur','sodoma-norte'] and
                  figs[0]['anclaje']==figs[1]['anclaje'] and row['composicion'],i)
        else:
            check(len(figs)==1,i)
        for f in figs:
            sid = f['recurso']
            anchor = f['anclaje']
            sections = [v for v in matches[0]['secciones'] if v['titulo']==anchor['apartado']]
            k = anchor['despues_de_parrafo']
            check(len(sections)==1 and 1<=k<=len(sections[0]['parrafos']),i,'párrafo')
            check(digest(sections[0]['parrafos'][k-1].encode())==anchor['sha256'],i,'anclaje')
            check(media[sid]['ficha']==i and f['pie'] in report and html.escape(f['alt']) in report and
                  f['alt'] and f['alt']!=f['pie'] and f['criterio'] and
                  report.count('src="cartografia/rl04e/muestras/'+sid+'.webp"')==1,i,'galería')
            linked.append(sid)
    picked = {k:r for k,r in media.items() if r['uso']=='propuesto'}
    check(len(linked)==30 and set(linked)==set(picked) and media['rameses']['uso']=='reserva','asignación')
    check({p.name for p in (E/'muestras').iterdir()}=={k+'.webp' for k in linked},'copias huérfanas')
    check(Counter(picked[s]['licencia'] for s in linked) == stats['licencias'] and
          sum(r['copia']['bytes'] for r in picked.values()) == stats['bytes_webp'] and
          sum(r['bytes'] for r in picked.values()) == stats['bytes_originales'], 'totales')
    refs = gallery(doc['registros'],picked)
    saved = doc['archivo_originales']
    check(digest(refs['Indice.html'])==saved['sha256_indice'],'índice')
    if archive:
        check(archive.stat().st_size==saved['bytes'] and digest(archive.read_bytes())==saved['sha256'],'ZIP')
        with ZipFile(archive) as z:
            check(len(z.namelist()) == saved['entradas'] == 32 and not z.testzip(),'CRC')
            for k, data in refs.items():
                check(z.read(k)==data,k)
            for s,r in picked.items():
                path='originales/'+r['original']
                raw=z.read(path)
                check(len(raw)==r['bytes'] and digest(raw)==r['sha256'] and hashlib.sha1(raw).hexdigest()==r['sha1'],path)
                with z.open(path) as f, Image.open(f) as im:
                    check(r['pixeles']==list(ImageOps.exif_transpose(im).size),path)
        print('ZIP completo, 30 originales, índice, CRC, SHA-1 y SHA-256 conformes')
    print('RL-04e · 106 fichas, 22 temas, 35 fuentes, 30 anclajes en 29 fichas y 77 decisiones sin imagen propia')


def browser():
    from playwright.sync_api import sync_playwright
    path = build()
    errors = []
    with sync_playwright() as pw:
        exe = shutil.which('google-chrome') or shutil.which('chromium')
        br = pw.chromium.launch(executable_path=exe)
        page = br.new_page()
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.on('requestfailed',lambda r: errors.append(r.url))
        page.goto(path.as_uri())
        check(page.locator('article').count()==30 and page.locator('nav a').count()==29,'índice')
        check(page.evaluate('Array.from(document.querySelectorAll("nav a")).every(a=>document.querySelector(a.hash))'),'destinos')
        page.evaluate('''async () => {
            await Promise.all([...document.images].map(img => {
                img.loading='eager'
                return img.decode()
            }))
        }''')
        for width in (320,390,1440):
            page.set_viewport_size(dict(width=width,height=920))
            page.locator('details').evaluate_all("ds=>ds.forEach(d=>d.open=true)")
            check(page.evaluate('document.documentElement.scrollWidth') <= width,'desborde',width)
            page.locator('details').evaluate_all("ds=>ds.forEach(d=>d.open=false)")
            page.locator('nav a[href="#sodoma"]').click()
            check(page.url.endswith('#sodoma') and page.evaluate('''() => {
                const views=[...document.querySelectorAll('article[id^="sodoma"] img')]
                return views.length===2 && views[0].clientWidth===views[1].clientWidth &&
                [...document.images].every(i=>i.naturalWidth>0 && i.alt && i.parentNode.href===i.src)
            }'''),width,'imágenes')
            page.locator('#sodoma a[href="#inicio"]').click()
            check(page.url.endswith('#inicio') and not errors,width,errors)
            print(width,'px · 30 imágenes, 29 destinos, pareja y vuelta al índice')
        br.close()


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--zip',type=Path)
    cli.add_argument('--browser',action='store_true')
    args=cli.parse_args()
    validate(args.zip)
    if args.browser:
        browser()
