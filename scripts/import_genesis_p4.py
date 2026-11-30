"""Importa las fuentes definitivas de P4 a una capa editorial sin publicación.

Uso: python scripts/import_genesis_p4.py fichas.docx bibliografia.docx coordenadas.docx
Requiere python-docx. Nunca modifica data/, docs/, P3 ni los documentos originales.
"""
from pathlib import Path
from collections import Counter, defaultdict
import argparse
import hashlib
import json
import re
import unicodedata
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'editorial/p4-genesis-25-50'
DATE = '2026-11-30'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def norm(s):
    return re.sub(r'\s+', ' ', ''.join(c for c in unicodedata.normalize('NFD', s.casefold()) if not unicodedata.combining(c))).strip()


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', norm(s)).strip('-')


def paragraphs(path):
    d = Document(path)
    ps = []
    for p in d.paragraphs:
        if not p.text.strip():
            continue
        # Conservar el texto y el formato significativo sin los campos de aprobación.
        md = ''.join(('*' + r.text + '*') if r.italic and r.text.strip() else r.text for r in p.runs)
        ps.append({'style': p.style.name, 'text': p.text.strip(), 'markdown': md.strip()})
    return ps, [[[c.text for c in row.cells] for row in t.rows] for t in d.tables]


def import_cards(ps, master):
    historical = {e['id'] for e in read(ROOT / 'data/registro_maestro.json')['entidades']}
    ids = {
        'Acán': 'acan-hijo-de-ezer', 'Acbor': 'acbor-padre-de-baal-hanan',
        'Arán': 'aran-hijo-de-disan', 'Beor': 'beor-padre-de-bela',
        'Ebal': 'ebal-hijo-de-sobal', 'Hori': 'hori-hijo-de-lotan',
        'Siquem (hijo de Hamor)': 'siquem-hijo-de-hamor', 'Uz': 'uz-hijo-de-disan',
    }
    markers = [(i, re.match(r'P4-ALT-\d{3}', p['text'])[0]) for i, p in enumerate(ps) if re.match(r'P4-ALT-\d{3}', p['text'])]
    assert len(markers) == 137
    bycode = {e['codigo']: e for e in master['entradas']}
    result, fixes, notes = [], [], []
    for n, (start, code) in enumerate(markers):
        end = markers[n+1][0] if n+1 < len(markers) else len(ps)
        row = bycode[code]
        group = ps[start+1:end]
        title = group[0]['text']
        eid = row['id'] or 'onomastico/' + ids.get(row['nombre'], slug(row['nombre']))
        assert eid not in historical, eid
        category = eid.split('/')[0]
        if title.startswith('Velo('):
            fixes.append({'codigo': code, 'tipo': 'espaciado_titulo', 'antes': title, 'despues': title.replace('Velo(', 'Velo (')})
            title = title.replace('Velo(', 'Velo (')
        sections = [{'heading': None, 'paragraphs': []}]
        source = []
        internal = False
        for p in group[1:]:
            text = p['text']
            end_content = 'DECISIÓN DEL EDITOR:' in text
            if end_content and not text.startswith('DECISIÓN DEL EDITOR:'):
                clean = text.split('DECISIÓN DEL EDITOR:', 1)[0].rstrip()
                fixes.append({'codigo': code, 'tipo': 'control_editorial_pegado_a_referencias',
                              'antes': text, 'despues': clean})
                p = {**p, 'text': clean, 'markdown': p['markdown'].split('DECISIÓN DEL EDITOR:', 1)[0].rstrip()}
                text = clean
            if text.startswith(('DECISIÓN DEL EDITOR:', 'Fuentes y control final')):
                break
            if text.startswith(('Identificador:', 'Control interno:', 'ENLACE FUTURO:')):
                if text.startswith('ENLACE FUTURO:'):
                    notes.append({'codigo': code, 'destino': 'P6', 'texto': text})
                    break
                continue
            if p['style'] == 'Heading 1':
                break
            source.append(p)
            if text == 'Nota editorial aprobada':
                internal = True
                continue
            if internal and text != 'Referencias':
                # P3 exige expresamente preservar incluso la reiteración
                # «traducido como traducido». No corregir una nota aprobada.
                notes.append({'codigo': code, 'destino': 'P6', 'ref': 'Gn 31:27',
                              'texto_original': text, 'texto': text,
                              'enlaces': ['instrumentos/tof', 'instrumentos/kinnor']})
                continue
            internal = False
            heading = p['style'] == 'Heading 3' and len(text) < 90
            if p['style'] == 'Heading 3' and not heading:
                fixes.append({'codigo': code, 'tipo': 'parrafo_con_estilo_de_titulo', 'texto': text})
            if '\nLa túnica de José' in text:
                first, sub = text.split('\n', 1)
                sections[-1]['paragraphs'].append(first)
                sections.append({'heading': sub, 'paragraphs': [], 'level': 3})
                continue
            if heading:
                label = text.replace('Hechos Bíblicos', 'Hechos bíblicos')
                if code == 'P4-ALT-102' and label == 'Identificación' and any(s['heading'] == label for s in sections):
                    label = 'Cultura'
                    fixes.append({'codigo': code, 'tipo': 'rotulo_duplicado', 'antes': 'Identificación (segundo)', 'despues': label})
                sections.append({'heading': label, 'paragraphs': []})
            else:
                md = p['markdown'] or text
                if sections[-1]['paragraphs'] and sections[-1]['paragraphs'][-1] == md:
                    fixes.append({'codigo': code, 'tipo': 'parrafo_consecutivo_duplicado', 'texto': text})
                    continue
                sections[-1]['paragraphs'].append(md)
            if end_content:
                break
        assert sections[0]['paragraphs'], code
        assert any(s['heading'] == 'Referencias' and s['paragraphs'] for s in sections), code
        name = title if category in ('onomastico', 'lugares') else title.split(' (')[0]
        body = '\n\n'.join(('### '+s['heading']+'\n\n' if s['heading'] else '')+'\n\n'.join(s['paragraphs']) for s in sections)
        result.append({'codigo': code, 'id': eid, 'category': category, 'name': name, 'title': title,
                       'body': body, 'text': title+'. '+body, 'sections': sections,
                       'referencias_p3': row['referencias'], 'mentions': [], 'aliases': [],
                       'estado_editorial': 'texto_definitivo_aprobado', 'publicado': False,
                       'source_paragraphs': source})
    assert len({e['id'] for e in result}) == 137
    for filename in ('alta-zera.json', 'alta-dison-hijo-de-ana.json'):
        extra = read(OUT/filename)
        assert extra['id'] not in historical and extra['id'] not in {e['id'] for e in result}
        result.append(extra)
    write('fichas.json', {'fecha': DATE, 'aprobacion': 'Entrega explícita de 137 textos definitivos por el editor, 30/11/2026, más dos altas adicionales por encargo; prevalece sobre las casillas y leyendas antiguas del Word.', 'entries': result})
    write('ajustes-de-importacion.json', fixes)
    write('notas-para-p6.json', notes)
    return result


def import_bibliography(ps, tables):
    existing = read(ROOT/'data/bibliography_apa7.json')['entries']
    kept = {19: None, 45: None, 71: None}
    sources, duplicates = [], []
    category = 'Bibliografía'
    groups = {0: 'Medidas', 11: 'Instrumentos', 26: 'Objetos', 65: 'Lugares', 108: 'Seres Vivos', 134: 'Materiales', 175: 'Tribus'}
    number = max(x['legacy'] for x in existing)
    for i, p in enumerate(ps):
        if i in groups:
            category = groups[i]
        text = p['text']
        if text.startswith(('Propuesta de ', 'Las tres referencias ', 'Observaciones de la revisión:')):
            continue
        if not re.match(r'^.{2,700}?\((?:[12]\d{3}(?:[–-]\d{0,4})?|s\. f\.)\)\.', text):
            continue
        number_existing = 19 if text.startswith('Brown,') else 45 if text.startswith('Koehler,') else 71 if text.startswith('Ryken,') else None
        if number_existing:
            target = next(b for b in existing if b['legacy'] == number_existing)
            duplicates.append({'source_paragraph': i, 'texto_aportado': text, 'id': target['id'], 'criterio': 'Conservar la edición y el identificador normalizados del repositorio.'})
            continue
        date_match = re.search(r'\((\d{4}|s\. f\.)', text)
        year = date_match[1] if date_match else 'sf'
        first = text.split(',')[0] if ',' in text.split('(')[0] else text.split('. (')[0]
        title = re.split(r'\((?:[12]\d{3}(?:[–-]\d{0,4})?|s\. f\.)\)\.\s+', text, maxsplit=1)[1]
        bid = 'bib-' + slug(first) + '-' + slug(year) + '-' + '-'.join(slug(title).split('-')[:5])
        assert bid not in {b['id'] for b in sources+existing}, bid
        number += 1
        apa = p['markdown'].replace('Texto completo.', '').strip()
        sources.append({'id': bid, 'legacy': number, 'apa': apa, 'categories': [category],
                        'source_paragraph': i, 'estado': 'aportada_por_editor', 'texto_original': text})
    write('bibliografia.json', {'fecha': DATE, 'entries': sources, 'reutilizadas': duplicates, 'correspondencias_del_documento': tables, 'nota': 'No se atribuye una consulta directa retrospectiva; las correspondencias del documento se conservan como bibliografía de apoyo.'})


def import_coordinates(tables, cards):
    mapping = ['abel-mizraim','adulam','alon-bacut','belen','belen','esec','galaad','gosen','mahanaim','migdal-eder','on','padan-aram','peniel','quezib','rehobot-pozo','rehobot-del-rio','seba-pozo','sitna','sucot-jacob','timnat']
    records = []
    for row, key in zip(tables[0][1:], mapping, strict=True):
        name, location, lat, lon, certainty = row
        lat = None if lat == '—' else float(lat)
        lon = None if lon == '—' else float(lon)
        mode = 'sin_marcador' if lat is None else 'referencia_regional' if key in ['galaad','gosen','padan-aram','alon-bacut'] else 'referencia_compartida' if key in ['belen','seba-pozo'] else 'hipotetico' if certainty == 'Baja' else 'identificacion_propuesta'
        records.append({'id': 'lugares/'+key, 'nombre_fuente': name, 'identificacion': location,
                        'lat': lat, 'lon': lon, 'certeza': certainty, 'representacion_p5': mode})
    write('coordenadas.json', {'fecha': DATE, 'datum': 'coordenadas decimales aportadas; datum no especificado en el documento', 'registros': records,
                             'nota': '20 filas, 19 fichas: Efrata y Belén comparten identidad. Los identificadores de emplazamiento del Word son nombres modernos, no IDs BIBLILU. No se crean geometrías ni marcadores en P4.'})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['fichas', 'bibliografia', 'coordenadas']:
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    master = read(ROOT/'editorial/p4-registro-maestro-altas-genesis-25-50.json')
    cards = import_cards(paragraphs(args.fichas)[0], master)
    bp, bt = paragraphs(args.bibliografia)
    import_bibliography(bp, bt)
    import_coordinates(paragraphs(args.coordenadas)[1], cards)
    write('fuentes.json', {'fecha': DATE, 'base_commit': 'd0ad696', 'documentos': [
        {'tipo': key, 'nombre': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
        for key, path in vars(args).items()], 'recuento': dict(Counter(e['category'] for e in cards if e['codigo'] not in ('P4-ALT-138', 'P4-ALT-139')))})
    print('Importadas 137 fichas definitivas más dos altas por encargo, bibliografía y 20 filas de coordenadas; fuentes públicas intactas.')


if __name__ == '__main__':
    main()
