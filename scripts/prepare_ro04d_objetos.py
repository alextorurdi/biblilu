#!/usr/bin/env python3
"""RO-04d.2: local enlargement links; preserve source links in captions."""
from pathlib import Path
from bs4 import BeautifulSoup
import re
root=Path(__file__).resolve().parents[1]
folder=root/'docs/apendices/objetos'
count=0
for p in sorted(folder.glob('*/index.html')):
    h=p.read_text()
    def change(m):
        global count
        f=m.group(0)
        s=BeautifulSoup(f,'html.parser')
        im=s.select_one('img')
        assert im and len(s.select('img'))==1,p
        src=im['src'];assert not src.startswith(('http:','https:','//'))
        dest=(p.parent/src).resolve();assert dest.is_file(),dest
        tag=re.search(r'<img\b[^>]*>',f).group()
        parent=im.parent
        if parent.name=='a':
            href=parent['href']
            if p.parent.name in ('escalera-de-jacob','arca-de-noe') and (p.parent/href).is_file() and href.endswith(('.png','.svg','.webp','.jpg','.jpeg')):
                target=href
            else:target=src
            # preserve the original source in the caption; if not present, add it.
            cap=s.select_one('figcaption')
            if href!=target and href not in [a['href'] for a in cap.select('a[href]')]:
                raise ValueError(f'Original source not preserved: {p} {href}')
            f=re.sub(r'<a\b[^>]*>\s*'+re.escape(tag)+r'\s*</a>',lambda _:f'<a class="object-photo-view" href="{target}" aria-label="Ampliar imagen: {im["alt"].replace(chr(34),"&quot;")}" target="_blank" rel="noopener noreferrer">{tag}</a>',f,count=1)
        else:
            f=f.replace(tag,f'<a class="object-photo-view" href="{src}" aria-label="Ampliar imagen: {im["alt"].replace(chr(34),"&quot;")}" target="_blank" rel="noopener noreferrer">{tag}</a>',1)
        after=BeautifulSoup(f,'html.parser')
        assert after.select_one('img').parent.name=='a'
        assert str(after.select_one('figcaption'))==str(s.select_one('figcaption'))
        count+=1
        return f
    new=re.sub(r'<figure\b[\s\S]*?</figure>',change,h)
    assert new!=h or '<figure' in h,p
    p.write_text(new)
assert count==38,count
print('RO-04d.2: 38 accesos locales, pies preservados')
