"""Genera una vista de revisión P4 sin modificar la web publicada.

python scripts/build_genesis_p4.py --output /tmp/biblilu-p4-review
python scripts/build_genesis_p4.py --dossiers

La salida HTML es una copia de docs/ con las altas y metadatos aprobados.
No se incorpora al pipeline público hasta la integración de P8–P9.
Solo necesita la biblioteca estándar de Python.
"""
from collections import defaultdict
from html import escape, unescape
from pathlib import Path
import argparse
import json
import re
import shutil
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
P4 = ROOT / 'editorial/p4-genesis-25-50'
LABELS = {'onomastico': 'Onomástico', 'lugares': 'Lugares',
          'animales': 'Seres Vivos', 'materiales': 'Materiales', 'tribus': 'Tribus',
          'objetos': 'Objetos y Símbolos', 'instrumentos': 'Instrumentos Musicales',
          'medidas': 'Medidas y Unidades'}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def norm(text):
    return ''.join(c for c in unicodedata.normalize('NFD', text.casefold())
                   if not unicodedata.combining(c))


def plain(text):
    return re.sub(r'\s+', ' ', text.replace('*', '')).strip()


def inline(text, citations=()):
    # El documento solo utiliza cursivas, no HTML ejecutable.
    out = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', escape(text))
    for citation in citations:
        label = citation['label']
        if ', ' not in label:
            continue
        author, year = label.rsplit(', ', 1)
        pattern = re.escape(author) + r'\s*(?:,|\()\s*' + re.escape(year)
        out = re.sub(pattern, lambda m: '<a href="../../../bibliografia/index.html#'
                     + escape(citation['id']) + '">' + m[0] + '</a>', out, flags=re.I)
    return out


def book_label(book):
    match = re.search(r'^.*?\((?:[12]\d{3}(?:[–-]\d{0,4})?|s\. f\.)\)', book['apa'])
    return plain(match[0] if match else book['apa'])


def entry_href(eid, base='../../../apendices/'):
    return base + eid + '/index.html'


def related_html(ids, names):
    if not ids:
        return ''
    return '<h2>Fichas relacionadas</h2><ul>' + ''.join(
        '<li><a href="' + entry_href(eid) + '">' + escape(names[eid]) + '</a></li>'
        for eid in ids) + '</ul>'


def render_card(card, books, names):
    cat = card['category']
    body = '<article class="section entry"><p class="crumb"><a href="../../index.html">Apéndices</a> / <a href="../index.html">' + LABELS[cat] + '</a></p>'
    body += '<p class="eyebrow ' + cat + '">' + LABELS[cat] + '</p><h1>' + escape(card['title']) + '</h1><div class="entry-body ' + cat + '">'
    if card.get('redirect_to'):
        target = card['redirect_to']
        body += '<p>Ver <a href="' + entry_href(target) + '">' + escape(names[target]) + '</a>.</p>'
    else:
        for section in card['sections']:
            if section['heading']:
                tag = 'h3' if section.get('level') == 3 else 'h2'
                body += '<' + tag + '>' + escape(section['heading']) + '</' + tag + '>'
            body += ''.join('<p>' + inline(p, card['citation_links']) + '</p>' for p in section['paragraphs'])
        cited = {c['id'] for c in card['citation_links']}
        for title, ids in [('Fuentes citadas', sorted(cited)),
                           ('Bibliografía de apoyo', sorted(set(card['bibliography']) - cited))]:
            if ids:
                body += '<h2>' + title + '</h2><ul>' + ''.join(
                    '<li><a href="../../../bibliografia/index.html#' + bid + '">'
                    + escape(book_label(books[bid])) + '</a></li>' for bid in ids) + '</ul>'
        body += related_html(card['related'], names)
    return '<main id="contenido">' + body + '</div></article></main>'


def update_index(path, cat, cards, updates):
    text = path.read_text(encoding='utf-8')
    match = re.search(r'<div class="entry-list">(.*?)</div>', text, re.S)
    if not match:
        raise ValueError('Índice sin lista: ' + str(path))
    rows = re.findall(r'<a class="entry-row\b.*?</a>', match[1], re.S)
    for update in updates:
        if update['id'].split('/')[0] != cat or not update.get('add_aliases'):
            continue
        href = update['id'].split('/')[1] + '/index.html'
        for i, row in enumerate(rows):
            if 'href="' + href + '"' in row:
                rows[i] = re.sub(r'data-search="([^"]*)"', lambda m: 'data-search="' + m[1]
                                 + ' ' + escape(' '.join(update['add_aliases'])) + '"', row)
    for card in cards:
        search = ' '.join([card['title'], card['name']] + card.get('aliases', []))
        rows.append('<a class="entry-row ' + cat + '" data-search="' + escape(search.lower())
                    + '" href="' + card['id'].split('/')[1] + '/index.html"><strong>'
                    + escape(card['name']) + '</strong><span>↗</span></a>')
    rows.sort(key=lambda s: norm(unescape(re.sub('<[^>]+>', '', s))))
    text = text[:match.start(1)] + ''.join(rows) + text[match.end(1):]
    text = re.sub(r'\d+ ENTRADAS', str(len(rows)) + ' ENTRADAS', text)
    text = re.sub(r'(id="result-count"[^>]*>)\d+ entradas', r'\g<1>' + str(len(rows)) + ' entradas', text)
    path.write_text(text, encoding='utf-8')


def build_bibliography(output, books, cards):
    path = output / 'bibliografia/index.html'
    text = path.read_text(encoding='utf-8')
    articles = {re.search(r' id="([^"]+)"', a)[1]: a
                for a in re.findall(r'<article class="bib-item".*?</article>', text, re.S)}
    uses = defaultdict(list)
    for card in cards:
        for bid in card['bibliography']:
            uses[bid].append(card)
    for bid, book in books.items():
        if bid not in articles:
            apa = inline(book['apa'])
            apa = re.sub(r'https?://[^\s<]+', lambda m: '<a class="bib-external" href="' + m[0]
                         + '" rel="noopener noreferrer" target="_blank">' + m[0] + '</a>', apa)
            articles[bid] = '<article class="bib-item" id="' + bid + '" data-search="' + escape(plain(book['apa']).lower()) + '" data-categories="' + escape('|'.join(book['categories'])) + '"><span class="bib-legacy-anchor" id="ref-' + str(book['legacy']) + '" aria-hidden="true"></span><p class="bib-reference">' + apa + '</p></article>'
        if uses[bid]:
            extra = '<details class="bib-uses"><summary>Fichas relacionadas · ' + str(len(uses[bid])) + '</summary><ul>'
            extra += ''.join('<li><a href="../apendices/' + card['id'] + '/index.html">' + escape(card['name']) + '</a></li>' for card in uses[bid]) + '</ul></details>'
            articles[bid] = articles[bid].replace('</article>', extra + '</article>')
    start = text.index('<div class="bib-list" id="bibliography-list">')
    end = text.index('<p id="bibliography-empty"', start)
    listing = '<div class="bib-list" id="bibliography-list">' + ''.join(
        articles[bid] for bid in sorted(books, key=lambda bid: norm(plain(books[bid]['apa'])))) + '</div>'
    text = text[:start] + listing + text[end:]
    text = text.replace('<strong>69</strong> referencias', '<strong>' + str(len(books)) + '</strong> referencias')
    text = text.replace('>69 referencias</p>', '>' + str(len(books)) + ' referencias</p>')
    text = text.replace('Fuentes citadas y consultadas', 'Fuentes citadas y bibliografía de apoyo')
    categories = sorted({c for b in books.values() for c in b['categories']})
    options = '<option value="Todas las materias">Todas las materias</option>' + ''.join('<option value="' + escape(c) + '">' + escape(c) + '</option>' for c in categories)
    text = re.sub(r'(<select id="bibliography-filter">).*?(</select>)', lambda m: m[1] + options + m[2], text, flags=re.S)
    path.write_text(text, encoding='utf-8')


def dossiers(catalog, books, names):
    (P4 / 'fichas').mkdir(exist_ok=True)
    for cat, label in LABELS.items():
        lines = ['# ' + label + ' · Textos definitivos P4', '',
                 'Aprobados el 30/11/2026. Integrados en la versión editorial; publicación reservada a P9.', '']
        for card in catalog['entries']:
            if card['category'] != cat:
                continue
            lines += ['## ' + card['title'], '', '`' + card['codigo'] + '` · `' + card['id'] + '`', '', card['body'], '']
            if card['bibliography']:
                lines += ['**Bibliografía asociada:**', ''] + ['- [' + book_label(books[b]) + '](../bibliografia.md#' + b + ')' for b in card['bibliography']] + ['']
            if card['related']:
                lines += ['**Fichas relacionadas:** ' + '; '.join(names[e] + ' (`' + e + '`)' for e in card['related']) + '.', '']
        (P4 / 'fichas' / (cat + '.md')).write_text('\n'.join(lines), encoding='utf-8')
    lines = ['# Bibliografía consolidada P4', '',
             'Se conservan las 69 referencias históricas, se incorporan 89 del documento aportado y 29 citadas en las fichas. Las correspondencias de apoyo no implican consulta íntegra de las obras.', '']
    for bid in sorted(books, key=lambda bid: norm(plain(books[bid]['apa']))):
        book = books[bid]
        lines += ['<a id="' + bid + '"></a>', '', '### ' + book_label(book), '', book['apa'], '']
    (P4 / 'bibliografia.md').write_text('\n'.join(lines), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--dossiers', action='store_true')
    args = parser.parse_args()
    catalog = read(P4 / 'catalogo.json')
    books = {b['id']: b for b in read(P4 / 'bibliografia-consolidada.json')['entries']}
    historical = read(ROOT / 'docs/assets/entries.json')
    names = {eid: e['title'] for eid, e in historical.items()}
    names.update({e['id']: e['name'] for e in catalog['entries'] + catalog['remissions']})
    if args.dossiers:
        dossiers(catalog, books, names)
    if not args.output:
        if not args.dossiers:
            parser.error('Indicar --output o --dossiers')
        return
    output = args.output.resolve()
    # Evitar una publicación accidental y cualquier sobreescritura.
    if output == ROOT or ROOT in output.parents or output.exists():
        parser.error('La salida debe ser un directorio inexistente fuera del repositorio')
    shutil.copytree(ROOT / 'docs', output)
    template = (ROOT / 'docs/apendices/onomastico/abel/index.html').read_text(encoding='utf-8')
    for card in catalog['entries'] + catalog['remissions']:
        page = re.sub(r'<main\b.*?</main>', lambda _: render_card(card, books, names), template, flags=re.S)
        page = re.sub(r'<title>.*?</title>', lambda _: '<title>' + escape(card['name']) + ' · BIBLILU</title>', page)
        destination = output / 'apendices' / card['id'] / 'index.html'
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(page, encoding='utf-8')
        historical[card['id']] = {'title': card['title'], 'category': LABELS[card['category']],
                                  'body': plain(card['body']), 'mentions': card['mentions']}
    for update in catalog['existing_updates']:
        page = output / 'apendices' / update['id'] / 'index.html'
        text = page.read_text(encoding='utf-8')
        extra = related_html(update['add_related'], names)
        if update['add_mentions']:
            extra += '<h2>Referencias adicionales</h2><p>' + escape('; '.join(update['add_mentions'])) + '</p>'
        if extra:
            text = text.replace('</article></main>', '<section class="entry-body">' + extra + '</section></article></main>')
        page.write_text(text, encoding='utf-8')
        old = historical[update['id']]
        old['mentions'] = list(dict.fromkeys(old['mentions'] + update['add_mentions']))
    for cat in LABELS:
        cards = [e for e in catalog['entries'] + catalog['remissions'] if e['category'] == cat]
        update_index(output / 'apendices' / cat / 'index.html', cat, cards, catalog['existing_updates'])
    (output / 'assets/entries.json').write_text(json.dumps(historical, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    build_bibliography(output, books, catalog['entries'])
    print('Vista P4: 137 fichas, 3 remisiones, 139 actualizaciones de metadatos, 187 fuentes. ' + str(output))


if __name__ == '__main__':
    main()
