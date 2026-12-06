#!/usr/bin/env python3
"""NAV-01: normalize only global navigation, preserving all other bytes."""
import argparse
import os
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LINKS = [('Los libros','index.html#libros'),('Apéndices','apendices/index.html'),('Bibliografía','bibliografia/index.html'),('Artículos','articulos/index.html')]
NAV = re.compile(r'<nav\b[^>]*\baria-label=["\']Principal["\'][^>]*>[\s\S]*?</nav>', re.I)
VIEWER = 'assets/genealogias/visor.html'
VIEW_STYLE = '<style>nav[aria-label="Principal"]{display:flex;flex-wrap:wrap;justify-content:center;gap:12px 32px;padding:12px 0;font:inherit}nav[aria-label="Principal"] a{color:inherit;text-decoration:none}nav[aria-label="Principal"] a:hover{text-decoration:underline}</style>'
def canonical(path, root):
    prefix = os.path.relpath(root, path.parent).replace(os.sep, '/')
    prefix = '' if prefix == '.' else prefix + '/'
    return '<nav aria-label="Principal">' + ''.join(f'<a href="{prefix}{url}">{label}</a>' for label,url in LINKS) + '</nav>'

def normalize(root, check=False):
    root = Path(root)
    pages = sorted(root.rglob('*.html'))
    if not pages:
        raise RuntimeError('No HTML pages')
    changed = []
    errors = []
    for path in pages:
        rel = path.relative_to(root).as_posix()
        before = path.read_bytes().decode('utf-8')
        expected = canonical(path, root)
        matches = list(NAV.finditer(before))
        if len(matches) == 1:
            after = NAV.sub(lambda _: expected, before, count=1)
        elif not matches and rel == VIEWER:
            after, n = re.subn(r'<header>', lambda _: VIEW_STYLE + '<header>' + expected, before, count=1)
            if n != 1:
                errors.append(rel + ': missing viewer header')
                continue
        elif not matches and re.search(r'<header\b[^>]*class="header"[^>]*>[\s\S]*?<nav>', before):
            after, n = re.subn(r'(<header\b[^>]*class="header"[^>]*>[\s\S]*?)<nav>[\s\S]*?</nav>', lambda m: m[1]+expected, before, count=1)
            if n != 1:
                errors.append(rel + ': legacy header not replaced')
                continue
        elif not matches and re.search(r'<meta\b[^>]*http-equiv="refresh"', before, re.I):
            after, n = re.subn(r'<body\b[^>]*>', lambda m: m[0]+VIEW_STYLE+expected, before, count=1)
            if n != 1:
                errors.append(rel + ': redirect body missing')
                continue
        elif not matches and rel == 'apendices/cartografia-detalle/index.html':
            after = before.replace('</style>', '</style>'+VIEW_STYLE+expected, 1)
        else:
            errors.append(rel + ': principal nav count ' + str(len(matches)))
            continue
        if after != before:
            changed.append(rel)
        if NAV.findall(after) != [expected]:
            errors.append(rel + ': noncanonical menu')
        for label,url in LINKS:
            target = root / url.split('#')[0]
            if not target.is_file():
                errors.append(rel + ': missing ' + url)
        if after != before and not check:
            path.write_bytes(after.encode('utf-8'))
    if 'id="libros"' not in (root/'index.html').read_text(encoding='utf-8'):
        errors.append('Missing #libros')
    print(f'NAV-01 pages={len(pages)} changed={len(changed)} errors={len(errors)}')
    for item in changed: print('CHANGE', item)
    if errors or (check and changed):
        raise SystemExit('\n'.join(errors) or 'Noncanonical navigation')
    return changed

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--root', type=Path, default=ROOT/'docs')
    args = p.parse_args()
    normalize(args.root, args.check)
