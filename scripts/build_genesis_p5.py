"""Vista P5 de revisión: genera P4 y añade la lámina horea al visor copiado.
No escribe en data/, assets/ ni docs/ del repositorio.
Uso: python scripts/build_genesis_p5.py --output /tmp/biblilu-p5-review
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
P5 = ROOT / 'editorial/p5-genesis-25-50'
SHEET = 'horeos'
DATA = re.compile(r'(<script id="data" type="application/json">)(.*?)(</script>)', re.S)
SVG_NS = '{http://www.w3.org/2000/svg}'

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def integrate(output):
    folder = output / 'assets/genealogias'
    viewer = folder / 'visor.html'
    links_path = folder / 'enlaces.json'
    html = viewer.read_text(encoding='utf-8')
    links = read(links_path)
    match = DATA.search(html)
    assert match and 'id="t-horeos"' not in html
    data = json.loads(match.group(2))
    historical_nodes = {n['id']: n for n in data['nodes']}
    historical_families = list(data['families'])
    original_sections = dict(data['sections'])
    svg = (P5 / 'horeos.svg').read_text(encoding='utf-8').strip()
    tree = ET.fromstring(svg)
    source = read(P5 / 'genealogias-propuestas.json')
    assert [l['id'] for l in source['laminas']] == [SHEET]
    relations = source['laminas'][0]['relaciones']
    assert len(source['laminas_descartadas']) == 2
    lookup = {}
    names = {}
    for group in tree.iter(SVG_NS + 'g'):
        eid = group.get('data-entry')
        if not eid:
            continue
        slug = eid.split('/', 1)[1]
        title = group.find(SVG_NS + 'title').text
        name, ref = title.rsplit(' · Gn ', 1)
        # Reutilizar el identificador histórico de la misma ficha, no el nombre.
        node_id = links['entry_to_person'].get(slug, group.get('data-node'))
        assert node_id not in lookup.values()
        assert (output / 'apendices' / eid / 'index.html').is_file(), eid
        lookup[eid] = node_id
        names[eid] = name
        if node_id not in historical_nodes:
            sex = 'F' if slug in {'timna-hija-de-seir','aholibama-mujer-de-esau'} else 'M'
            note = 'Genealogía complementaria: no se establece una cadena individual hasta Adán.'
            if slug == 'timna-hija-de-seir':
                note += ' Hermana de Lotán (Gn 36:22); no se identifica automáticamente con la concubina de Elifaz.'
            if slug == 'dison-hijo-de-seir':
                note += ' Gn 36:26 se atribuye a este personaje por decisión editorial P5-GEN-01.'
            data['nodes'].append(dict(id=node_id, name=name, sex=sex, ref=ref,
                                      note=note, kind='person', traced_from_adam=False))
        else:
            assert links['person_to_entry'][node_id] == slug
        links['person_to_entry'][node_id] = slug
        links['entry_to_person'][slug] = node_id
        sheets = links['person_to_sheets'].setdefault(node_id, [])
        if SHEET not in sheets:
            sheets.append(SHEET)
    assert len(lookup) == 29
    assert len(data['nodes']) == len(historical_nodes) + 28
    for i, relation in enumerate(relations):
        parent, child = lookup[relation['desde']], lookup[relation['hacia']]
        if relation['tipo'] == 'hermandad_explicita':
            # No convertir una relación entre hermanos en una filiación.
            continue
        assert relation['tipo'] in {'filiacion_explicita','filiacion_aprobada_por_editor'}
        data['families'].append(dict(id='p5-horeos-%02d' % i, parents=[parent],
                                     children=[child], ref=relation['ref'].removeprefix('Gn '),
                                     section=SHEET, relation='direct', note=relation['nota']))
    assert len(data['families']) == len(historical_families) + 27
    data['sections'][SHEET] = 'Seir y los horeos · Gn 36:20–28'
    for eid, node_id in lookup.items():
        svg = svg.replace('data-entry="' + eid + '"', 'data-entry="' + eid + '" data-person="' + node_id + '"', 1)
    assert len(re.findall(r'data-person="[^"]+"', svg)) == 29
    html = html.replace('</select>', '<option value="horeos">Complementaria · Seir y los horeos</option></select>', 1)
    match = DATA.search(html)
    encoded = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    html = html[:match.start()] + '<template id="t-horeos">' + svg + '</template>' + match.group(1) + encoded + match.group(3) + html[match.end():]
    html = html.replace('#canvas .selected text{stroke:#e7cb71;stroke-width:1.5}', '#canvas .selected text{stroke:none;font-weight:bold}#canvas .selected rect{stroke:#a4471d;stroke-width:3}', 1)
    html = html.replace('Árbol general y 18 láminas de las filiaciones del libro.', 'Árbol general, láminas históricas y lámina complementaria de Seir y los horeos.', 1)
    html = html.replace('Pareja incluida como contexto; sin cadena individual hasta Adán en Génesis.', 'Sin cadena individual hasta Adán en Génesis.')
    assert all(data['sections'][k] == v for k,v in original_sections.items())
    assert data['families'][:len(historical_families)] == historical_families
    assert all(next(n for n in data['nodes'] if n['id']==k) == v for k,v in historical_nodes.items())
    # Comprobar la decisión P5-GEN-01 sin confundir ambos homónimos.
    seir = lookup['onomastico/dison-hijo-de-seir']
    ana = lookup['onomastico/dison-hijo-de-ana']
    children = {x for f in data['families'] if f['section']==SHEET and seir in f['parents'] for x in f['children']}
    assert children == {lookup['onomastico/'+s] for s in ('hemdan','esban','itran','queran')}
    assert not any(ana in f['parents'] for f in data['families'] if f['section']==SHEET)
    viewer.write_text(html, encoding='utf-8')
    write_json(links_path, links)
    print('P5 genealogías: 29 nodos en lámina, 28 nuevos, Aholibama reutilizada, 27 filiaciones; visor histórico conservado.')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if output == ROOT or ROOT in output.parents or output.exists():
        parser.error('La salida debe ser una ruta externa inexistente.')
    subprocess.run([sys.executable, str(ROOT/'scripts/build_genesis_p4.py'), '--output', str(output)], check=True)
    integrate(output)
    subprocess.run([sys.executable, str(ROOT/'scripts/check_genesis_p4.py'), '--preview', str(output)], check=True)

if __name__ == '__main__':
    main()
