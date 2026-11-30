"""Control editorial y de enlaces de la entrega definitiva P4 de Génesis.

python scripts/check_genesis_p4.py --preview /tmp/biblilu-p4-review --write
Solo utiliza la biblioteca estándar. No modifica fuentes ni páginas públicas.
"""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import argparse
import json
import re

ROOT = Path(__file__).resolve().parents[1]
P4 = ROOT / 'editorial/p4-genesis-25-50'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def normalized(text):
    return re.sub(r'\s+', ' ', text.replace('*', '')).strip().casefold()


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.ids, self.links, self.words = [], [], []
        self.feed(path.read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'a' and attrs.get('href'):
            self.links.append(attrs['href'])

    def handle_data(self, text):
        self.words.append(text)


def check(preview=None):
    raw = read(P4 / 'fichas.json')['entries']
    catalog = read(P4 / 'catalogo.json')
    cards, remissions = catalog['entries'], catalog['remissions']
    historical = read(ROOT / 'data/registro_maestro.json')['entidades']
    expected = {'onomastico': 34, 'lugares': 31, 'animales': 10, 'materiales': 15,
                'tribus': 17, 'objetos': 27, 'instrumentos': 1, 'medidas': 4}
    assert dict(Counter(c['category'] for c in cards)) == expected
    assert {c['codigo'] for c in cards} == {'P4-ALT-%03d' % n for n in range(1, 140)}
    ids = {c['id'] for c in cards + remissions}
    oldids = {c['id'] for c in historical}
    assert len(ids) == 142 and not ids & oldids
    allids = ids | oldids
    assert len(allids) == 593
    assert all(not e['publicado'] for e in cards + remissions)
    for r in remissions:
        assert r['redirect_to'] in {c['id'] for c in cards}
    for c in cards:
        assert set(c['related']) <= allids
        assert any(s['heading'] == 'Referencias' and s['paragraphs'] for s in c['sections'])
        assert 'DECISIÓN DEL EDITOR' not in c['body'] and 'Nota editorial aprobada' not in c['body']
    # Contrastar el texto con los párrafos importados, no solo contar fichas.
    for source, card in zip(raw, cards, strict=True):
        assert source['codigo'] == card['codigo']
        expected_paragraphs, internal, identification_count = [], False, 0
        for p in source['source_paragraphs']:
            text = p['text']
            if text == 'Nota editorial aprobada':
                internal = True
                continue
            if internal and text != 'Referencias':
                continue
            internal = False
            if card['codigo'] == 'P4-ALT-102' and text == 'Identificación':
                identification_count += 1
                if identification_count == 2:
                    text = 'Cultura'
            if card['id'] == 'medidas/qesita' and expected_paragraphs and text == expected_paragraphs[-1]:
                continue
            if card['id'] in ['lugares/dotan', 'lugares/quezib']:
                text = text.replace('Elitzur, 2014', 'Elitzur, 2004')
            expected_paragraphs.append(text)
        actual = ' '.join(' '.join(([s['heading']] if s['heading'] else []) + s['paragraphs']) for s in card['sections'])
        assert normalized(' '.join(expected_paragraphs)) == normalized(actual), 'Texto alterado: ' + card['id']
    assert all('Elitzur, 2014' not in c['body'] for c in cards)
    assert sum(c['body'].count('Elitzur, 2004') for c in cards) == 2
    for note in read(P4 / 'notas-para-p6.json'):
        if 'texto_original' in note:
            assert note['texto'] == note['texto_original']
    master = read(ROOT / 'editorial/p4-registro-maestro-altas-genesis-25-50.json')
    assert {e['id'] for e in master['entradas']} == {e['id'] for e in cards}
    retro = read(P4 / 'retrospectiva-genesis-1-24.json')['menciones']
    historical_verses = {'Gn %s:%s' % (v['chapter'], v['verse']): v['text']
                         for v in read(ROOT / 'data/genesis.json')}
    card_index = {e['id']: e for e in cards}
    for m in retro:
        assert historical_verses[m['ref']][m['start']:m['end']] == m['literal']
        if m['id']:
            assert m['ref'] in card_index[m['id']]['mentions']
    water = [m for m in retro if m['id'] == 'materiales/agua']
    assert len(water) == 52 and len({m['ref'] for m in water}) == 42
    assert not any(m['id'] == 'materiales/rocio' for m in retro)
    p3 = read(ROOT / 'data/p3-catalogo-reconciliado-genesis-25-50.json')['menciones']
    resolved = read(P4 / 'menciones-resueltas.json')['menciones']
    assert len(p3) == len(resolved) == 1973
    changes = 0
    reassigned = 0
    for before, after in zip(p3, resolved, strict=True):
        for key in ['ref', 'chapter', 'verse', 'start', 'end', 'literal', 'categoria', 'estado', 'fuentes']:
            assert before.get(key) == after.get(key), (key, before)
        assert before['id'] == after['id_p3']
        if before['id'] != after['id']:
            assert after['id'] in ids
            if before['id'] is None:
                assert before['estado'] == 'clasificado_sin_id'
                changes += 1
            else:
                assert before['ref']=='Gn 36:25' and before['literal']=='Disón'
                assert before['id']=='onomastico/dison-hijo-de-seir' and after['id']=='onomastico/dison-hijo-de-ana'
                reassigned += 1
        assert after['id'] is None or after['id'] in allids
    assert changes == 62 and reassigned == 1
    assert [m['ref'] for m in resolved if m['id']=='onomastico/dison-hijo-de-ana'] == ['Gn 36:25']
    assert 'onomastico/ana-hijo-de-zibeon' in card_index['onomastico/dison-hijo-de-ana']['related']
    assert all('onomastico/dison-hijo-de-seir' in card_index[e]['related'] for e in ["onomastico/hemdan","onomastico/esban","onomastico/itran","onomastico/queran"])
    assert any(u['id']=='onomastico/dison-hijo-de-seir' and 'Gn 36:25' not in u['add_mentions'] and set(["onomastico/hemdan","onomastico/esban","onomastico/itran","onomastico/queran"]) <= set(u['add_related']) for u in catalog['existing_updates'])
    assert sum(m['id'] is None and m['estado'] == 'clasificado_sin_id' for m in resolved) == 11
    assert sum(m['id'] is None and m['estado'] != 'clasificado_sin_id' for m in resolved) == 47
    assert [m['ref'] for m in resolved if m['id']=='onomastico/zera-padre-de-jobab'] == ['Gn 36:33']
    assert 'onomastico/jobab-rey-de-edom' in card_index['onomastico/zera-padre-de-jobab']['related']
    assert any(u['id']=='onomastico/jobab-rey-de-edom' and 'onomastico/zera-padre-de-jobab' in u['add_related'] for u in catalog['existing_updates'])
    books = read(P4 / 'bibliografia-consolidada.json')['entries']
    original_books = read(ROOT / 'data/bibliography_apa7.json')['entries']
    assert books[:len(original_books)] == original_books
    bids = {b['id'] for b in books}
    assert len(bids) == len(books) == 187
    assert len({b['legacy'] for b in books}) == 187
    assert len({normalized(b['apa']) for b in books}) == 187
    assert not read(P4 / 'control-citas.json')['ambiguas']
    for c in cards:
        assert set(c['bibliography']) <= bids
        assert {x['id'] for x in c['citation_links']} <= set(c['bibliography'])
    coords = read(P4 / 'coordenadas.json')['registros']
    assert len(coords) == 20 and len({r['id'] for r in coords}) == 19
    assert {r['id'] for r in coords} <= ids
    for r in coords:
        assert (r['lat'] is None) == (r['lon'] is None)
        if r['lat'] is not None:
            assert -90 <= r['lat'] <= 90 and -180 <= r['lon'] <= 180
    assert {r['id'] for r in coords if r['lat'] is None} == {'lugares/esec', 'lugares/sitna'}
    checks = {'fidelidad_textual': 139, 'altas_sin_colisiones': 139, 'remisiones_validas': 3,
              'rutas_historicas_conservadas': len(oldids), 'menciones_preservadas': 1973,
              'menciones_resueltas': changes, 'menciones_reasignadas_P5': reassigned, 'sin_ficha_conservados': 11,
              'exclusiones_y_contextos_sin_destino_conservados': 47,
              'referencias_bibliograficas': 187, 'referencias_historicas_intactas': 69,
              'coordenadas_importadas': 20, 'fichas_geograficas': 19,
              'menciones_retrospectivas_validas':sum(m['id'] is not None for m in retro),
              'falsos_positivos_retrospectivos_descartados':sum(m['id'] is None for m in retro)}
    if preview:
        preview = preview.resolve()
        cache = {}

        def page(path):
            if path not in cache:
                cache[path] = Page(path)
            return cache[path]

        paths = [preview / 'apendices' / c['id'] / 'index.html' for c in cards + remissions]
        paths += [preview / 'apendices' / cat / 'index.html' for cat in expected]
        paths += [preview / 'bibliografia/index.html']
        checked_links = 0
        for path in paths:
            parsed = page(path)
            assert len(parsed.ids) == len(set(parsed.ids)), 'Ancla duplicada: ' + str(path)
            for href in parsed.links:
                url = urlsplit(href)
                if url.scheme or url.netloc:
                    continue
                target = (path.parent / unquote(url.path)).resolve() if url.path else path
                if target.is_dir():
                    target = target / 'index.html'
                assert target.is_file(), (path, href)
                if url.fragment and target.suffix == '.html':
                    assert unquote(url.fragment) in page(target).ids, (path, href)
                checked_links += 1
        for card in cards:
            text = normalized(''.join(page(preview / 'apendices' / card['id'] / 'index.html').words))
            for section in card['sections']:
                for paragraph in section['paragraphs']:
                    assert normalized(paragraph) in text, 'Párrafo perdido en HTML: ' + card['id']
        for update in catalog['existing_updates']:
            path = preview / 'apendices' / update['id'] / 'index.html'
            parsed = page(path)
            text = normalized(' '.join(parsed.words))
            assert all(normalized(ref) in text for ref in update['add_mentions']), 'Menciones perdidas: ' + update['id']
            assert all('../../../apendices/' + eid + '/index.html' in parsed.links for eid in update['add_related']), 'Relaciones perdidas: ' + update['id']
        # Amorreo conserva su ruta histórica, aunque el catálogo emergente
        # publicado lo remite directamente a Amorreos y no lo enumera aparte.
        original_popups = set(read(ROOT / 'docs/assets/entries.json'))
        assert set(read(preview / 'assets/entries.json')) == original_popups | ids
        assert all((preview / 'apendices' / eid / 'index.html').is_file() for eid in oldids)
        checks.update({'paginas_nuevas_verificadas': 142, 'indices_verificados': 8,
                       'enlaces_locales_verificados': checked_links,
                       'fichas_existentes_con_metadatos_verificadas': len(catalog['existing_updates'])})
    return {'fecha': '2026-11-30', 'resultado': 'OK', 'controles': checks,
            'limites': 'Control editorial y técnico de P4. Recursos P5, escenas P6, revisión general P8 y publicación P9 permanecen pendientes.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    report = check(args.preview)
    if args.write:
        (P4 / 'control-validacion.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
