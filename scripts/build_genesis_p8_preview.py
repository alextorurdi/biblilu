#!/usr/bin/env python3
"""Entrada P8 del generador oficial: archivo permanente + capa verificada + cartografía."""
import argparse, shutil, tempfile, json
from pathlib import Path
from integrar_genesis_p8 import build, inventory
from armonizar_cartografia_p8 import apply

ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'editorial/p8-genesis-25-50'


def correct_jericke(site):
    """P8-BIB-01, aprobada por el editor el 04/12/2026."""
    import html, re
    from datetime import date
    from urllib.parse import urlparse
    p=site/'bibliografia/index.html'
    original=p.read_text(encoding='utf-8')
    data=json.loads((PACKAGE/'cotejo-lexicos-lugares-20261204.json').read_text(encoding='utf-8'))
    records={r['id']:r for r in data['registros'] if r['id'].startswith('bib-jericke-2016-')}
    assert len(records)==7
    months='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
    seen=set()
    def replace(m):
        block=m[0]
        id=re.search(r' id="(bib-jericke-2016-[^"]+)"',block)[1]
        r=records[id]
        seen.add(id)
        year=re.search(r'Jericke, D\. \((2016[a-g])\)',block)[1]
        d=date.fromisoformat(r['ultima_actualizacion'])
        updated=f'{d.day} de {months[d.month-1]} de {d.year}'
        url='https://www.odb.bibelwissenschaft.de/ortsnamen/ortsname.php?'+urlparse(r['fuente']).query
        plain=f'Jericke, D. ({year}). {r["titulo"]}. En J. C. Gertz & E. Gaß (Eds.), Ortsangaben der Bibel (odb). Actualizado el {updated}. Recuperado el 4 de diciembre de 2026, de {url}'
        ref=(f'Jericke, D. ({year}). {html.escape(r["titulo"])}. En J. C. Gertz &amp; E. Gaß (Eds.), '
             f'<em>Ortsangaben der Bibel (odb)</em>. Actualizado el {updated}. Recuperado el 4 de diciembre de 2026, de '
             f'<a class="bib-external" href="{html.escape(url,quote=True)}" rel="noopener noreferrer" target="_blank">{html.escape(url)}</a>')
        block,n=re.subn(r'<p class="bib-reference">[\s\S]*?</p>',lambda _: '<p class="bib-reference">'+ref+'</p>',block)
        assert n==1,id
        block,n=re.subn(r'data-search="[^"]*"',lambda _: 'data-search="'+html.escape(plain.lower(),quote=True)+'"',block)
        assert n==1,id
        return block
    result,n=re.subn(r'<article class="bib-item"[^>]* id="bib-jericke-2016-[^"]+"[^>]*>[\s\S]*?</article>',replace,original)
    assert n==7 and seen==set(records)
    assert re.findall(r'\bid="([^"]+)"',original)==re.findall(r'\bid="([^"]+)"',result)
    assert len(re.findall(r'<article class="bib-item"',result))==222
    p.write_text(result,encoding='utf-8')
    print('P8-BIB-01: 7 referencias de Jericke corregidas; 222 referencias e identificadores conservados.')



def correct_bib02(site):
    """P8-BIB-02a–m: correcciones aprobadas el 04/12/2026."""
    import html, re
    p=site/'bibliografia/index.html'
    original=p.read_text(encoding='utf-8')
    def doi(value):
        url='https://doi.org/'+value
        return ' <a class="bib-external" href="'+url+'" rel="noopener noreferrer" target="_blank">'+url+'</a>'
    replacements={
        'bib-brown-driver-briggs-1906-lexicon':('A Hebrew and English lexicon of the Old Testament</em>','A Hebrew and English lexicon of the Old Testament: With an appendix containing the Biblical Aramaic, based on the lexicon of William Gesenius as translated by Edward Robinson</em>',''),
        'bib-koehler-l-baumgartner-1994-45':('(HALOT, 5 vols.)','(M. E. J. Richardson, trad. y ed.; HALOT, 5 vols.)',''),
        'bib-jericke-2013-die-ortsangaben-im-buch-genesis':('Die Ortsangaben im Buch Genesis</em>','Die Ortsangaben im Buch Genesis: Ein historisch-topographischer und literarisch-topographischer Kommentar</em>',''),
        'bib-van-wolde-2002-inna':('Van Wolde, E. (2002)','Van Wolde, E. J. (2002)',''),
        'bib-riley-2014-the-hand-drum-and-israelite':('13</em>(1).','13</em>(1), 23–47.',''),
        'bib-paz-2007-drums-women-and-goddesses-drumming':('Academic Press Fribourg.','Academic Press Fribourg; Vandenhoeck &amp; Ruprecht.',''),
        'bib-routledge-r-2015-51':('A tall story?','A tall story? Who were the Nephilim and how did they survive the flood?',doi('10.53751/001c.29386')),
        'bib-algaze-g-2013-38':('68–95','68–94',doi('10.4324/9780203096604.ch4')),
        'bib-day-2012-giants':('and the giants.','and the giants: Disputed points in the interpretation of Genesis 6:1–4.',''),
        'bib-emerton-1975-some-problems-in-genesis-xxxviii':('25</em>, 338–361.','25</em>(2), 338–361.',doi('10.2307/1516950')),
        'bib-hess-r-2009-44':('Genesis 1–11</em>','Genesis 1–11: Saving the Children</em>',''),
        'bib-granger-taylor-s-f-linen-digital-egypt-for-universities':('/digitegypt/','/digitalegypt/',''),
        'bib-elliger-1997-biblia-hebraica-stuttgartensia-5-ed':('(5.ª ed. corregida)','(A. Schenker, responsable de la 5.ª ed. corregida)',''),
    }
    seen=set()
    def replace(m):
        block=m[0]
        id=re.search(r' id="([^"]+)"',block)[1]
        if id not in replacements: return block
        old,new,extra=replacements[id]
        ref=re.search(r'<p class="bib-reference">([\s\S]*?)</p>',block)
        expected=2 if id=='bib-granger-taylor-s-f-linen-digital-egypt-for-universities' else 1
        assert ref and ref[1].count(old)==expected,id
        body=ref[1].replace(old,new)+extra
        block=block[:ref.start(1)]+body+block[ref.end(1):]
        plain=html.unescape(re.sub(r'<[^>]+>','',body)).lower()
        block,n=re.subn(r'data-search="[^"]*"',lambda _: 'data-search="'+html.escape(plain,quote=True)+'"',block)
        assert n==1,id
        seen.add(id)
        return block
    result=re.sub(r'<article class="bib-item"[^>]*>[\s\S]*?</article>',replace,original)
    assert seen==set(replacements)
    assert re.findall(r'\bid="([^"]+)"',original)==re.findall(r'\bid="([^"]+)"',result)
    assert len(re.findall(r'<article class="bib-item"',result))==222
    def internal(s):
        return [u for u in re.findall(r'href="([^"]+)"',s) if not u.startswith(('https://','http://'))]
    assert internal(original)==internal(result)
    p.write_text(result,encoding='utf-8')
    print('P8-BIB-02a–m: 13 referencias corregidas, 3 DOI nuevos; anclas y enlaces internos conservados.')



def correct_tiras(site):
    """P8-BIB-03: ficha y sustitución bibliográfica aprobadas el 04/12/2026."""
    import html, re
    p=site/'apendices/onomastico/tiras/index.html'
    s=p.read_text(encoding='utf-8')
    data=json.loads((PACKAGE/'cotejo-bibliografico-lote-05-20261204.json').read_text(encoding='utf-8'))
    decision=next(x for x in data['incidencias'] if x['id']=='P8-BIB-03')
    identification=decision['propuesta_identificacion']
    etymology=decision['propuesta_etimologia']
    def cite(id, label):
        return '<a href="../../../bibliografia/index.html#'+id+'">'+label+'</a>'
    ident=html.escape(identification).replace('turuša','<em>turuša</em>').replace('Skinner, 1910',cite('bib-skinner-1910-genesis','Skinner, 1910')).replace('Demsky, 2023',cite('bib-demsky-2023-genealogy','Demsky, 2023')).replace('Billigmeier (1977, p. 9)',cite('bib-billigmeier-1977-troy-taruisa-etruscans','Billigmeier (1977, p. 9)'))
    etym=html.escape(etymology).replace('tîrās','<em>tîrās</em>').replace('Strong, 1890',cite('bib-strong-1890-concordance','Strong, 1890'))
    assert 'bib-tiras-1988-33' in s
    def section(s, heading, content):
        pat=r'(<h2>'+heading+r'</h2>\s*<p>)[\s\S]*?(</p>)'
        result,n=re.subn(pat,lambda m:m[1]+content+m[2],s)
        assert n==1,heading
        return result
    s=section(s,'Identificación',ident)
    s=section(s,'Etimología',etym)
    # La sección de referencias se añade sin tocar genealogía, relaciones ni menciones.
    s,n=re.subn(r'(<h2>Etimología</h2>\s*<p>[\s\S]*?</p>)',lambda m:m[1]+'<h2>Referencias</h2><p><a href="../../../genesis/10/index.html#gn-10-2">Gn 10:2</a>; 1 Cr 1:5.</p>',s,count=1)
    assert n==1 and 'bib-tiras-1988-33' not in s
    p.write_text(s,encoding='utf-8')
    p=site/'assets/entries.json'
    entries=json.loads(p.read_text(encoding='utf-8'))
    entry=entries['onomastico/tiras']
    assert '[Tiras, 1988]' in entry['body']
    entry['body']='Hijo de Jafet. Relaciones familiares. Hijo de Jafet y hermano de Gomer, Magog, Madai, Javán, Tubal y Mesec. Identificación. '+identification+' Etimología. '+etymology+' Referencias. Gn 10:2; 1 Cr 1:5.'
    p.write_text(json.dumps(entries,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    p=site/'bibliografia/index.html'
    s=p.read_text(encoding='utf-8')
    pat=r'<article class="bib-item"[^>]* id="bib-tiras-1988-33"[^>]*>[\s\S]*?</article>'
    match=re.search(pat,s)
    assert match and len(re.findall(pat,s))==1
    old=match[0]
    assert 'id="ref-33"' in old
    new_id='bib-billigmeier-1977-troy-taruisa-etruscans'
    url='https://www.talanta.nl/wp-content/uploads/2014/10/Billigmeier-5-10.pdf'
    ref='Billigmeier, J.-Chr. (1977). Troy, Taruiša, and the Etruscans. <em>Talanta, 8–9</em>, 5–10. <a class="bib-external" href="'+url+'" rel="noopener noreferrer" target="_blank">'+url+'</a>'
    plain=html.unescape(re.sub(r'<[^>]+>','',ref)).lower()
    block='<article class="bib-item" data-categories="Estudios bíblicos|Historia y arqueología" data-search="'+html.escape(plain,quote=True)+'" id="'+new_id+'"><span aria-hidden="true" class="bib-legacy-anchor" id="ref-33"></span><span class="bib-legacy-anchor" id="bib-tiras-1988-33" title="Referencia anterior sustituida en P8-BIB-03"></span><p class="bib-reference">'+ref+'</p><details class="bib-uses"><summary>Fichas relacionadas · 1</summary><ul><li><a href="../apendices/onomastico/tiras/index.html">Tiras</a></li></ul></details></article>'
    s=s[:match.start()]+s[match.end():]
    # Insertar alfabéticamente entre Biga y Bloch.
    pos=re.search(r'<article class="bib-item"[^>]* id="bib-bloch-2010-industrial-apiculture-in-the-jordan"',s)
    assert pos
    s=s[:pos.start()]+block+s[pos.start():]
    for id in ('bib-skinner-1910-genesis','bib-demsky-2023-genealogy','bib-strong-1890-concordance'):
        pat=r'<article class="bib-item"[^>]* id="'+id+r'"[^>]*>[\s\S]*?</article>'
        def back(m):
            b=m[0]
            assert 'tiras/index.html' not in b and '</ul></details>' in b
            b,n=re.subn(r'(<summary>[^<]*?· )(\d+)(</summary>)',lambda x:x[1]+str(int(x[2])+1)+x[3],b)
            if n==0:
                b,n=re.subn(r'(<summary>Utilizado en BIBLILU · )(\d+)( referencias?</summary>)',lambda x:x[1]+str(int(x[2])+1)+' referencias</summary>',b)
            assert n==1,id
            return b.replace('</ul></details>','<li><a href="../apendices/onomastico/tiras/index.html">Tiras</a></li></ul></details>')
        s,n=re.subn(pat,back,s)
        assert n==1,id
    assert len(re.findall(r'<article class="bib-item"',s))==222
    ids=re.findall(r'\bid="([^"]+)"',s)
    assert len(ids)==len(set(ids)) and new_id in ids and 'bib-tiras-1988-33' in ids
    p.write_text(s,encoding='utf-8')
    print('P8-BIB-03: ficha, índice, bibliografía y cuatro enlaces inversos sincronizados; 222 referencias.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--genesis-p8-preview',required=True,type=Path,metavar='SALIDA')
    args=parser.parse_args()
    output=args.genesis_p8_preview.resolve()
    docs=(ROOT/'docs').resolve()
    if output==docs or docs in output.parents or output.exists():
        raise ValueError('La salida debe ser nueva, fuera de docs/.')
    parts=sorted((PACKAGE/'base-p6').glob('base-p6.zip.part-*'))
    if not parts: raise FileNotFoundError('Archivo permanente P6 ausente')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        tmp=Path(tmp)
        base=tmp/'base-p6.zip'
        with base.open('wb') as out:
            for part in parts:
                with part.open('rb') as src: shutil.copyfileobj(src,out)
        site=tmp/'site'
        build(base,PACKAGE,site)
        apply(site)
        correct_jericke(site)
        correct_bib02(site)
        correct_tiras(site)
        original=json.loads((PACKAGE/'manifest.json').read_text(encoding='utf-8'))['final']
        final=inventory(site)
        assert set(final)==set(original),'No añadir ni eliminar archivos en armonización'
        changed=sorted(k for k in final if final[k]!=original[k])
        assert len(changed)==17 and {'bibliografia/index.html','assets/entries.json','apendices/onomastico/tiras/index.html'} <= set(changed),(len(changed),changed)
        site.rename(output)
    print(f'Generador oficial: {len(final)} archivos; {len(changed)} archivos modificados por cartografía y bibliografía; sin publicación.')
if __name__=='__main__': main()
