#!/usr/bin/env python3
"""Integrate approved RSV-05c.12-21, verify exact scope and link changes."""
from pathlib import Path
from bs4 import BeautifulSoup
import re,json,html,subprocess,collections
R=Path(__file__).resolve().parents[1];A=R/'docs/apendices/animales';B=R/'docs/bibliografia/index.html';C=R/'data/bibliography_apa7.json';E=R/'editorial/rsv-seres-vivos'
kew='bib-royal-botanic-gardens-s-f-plants-of-the-world-online';ko='bib-koops-2012-each-according-to-its-kind';z='bib-zohary-1982-plants-of-the-bible-a';mu='bib-musselman-2012-a-dictionary-of-bible-plants';bdb='bib-brown-driver-briggs-1906-lexicon';hope='bib-hope-2005-all-creatures-great-and-small';al='bib-almathen-2016-dromedary';sa='bib-sapir-hen-ben-yosef-2013-domestic-camels';be='bib-bennett-2022-kungas'
def link(i,t):return f'<a href="../../../bibliografia/index.html#{i}">{t}</a>'
def soup(s):return BeautifulSoup(s,'html.parser')
def tx(a):return a.get_text(' ',strip=True)
def change(sl,edits,extra=()):
    p=A/sl/'index.html';old=p.read_text();new=old
    for a,b in edits:
        assert new.count(a)==1,(sl,a);new=new.replace(a,b,1)
    x,y=soup(old),soup(new)
    oldlinks=collections.Counter(t['href'] for t in x.select('a[href]'))
    newlinks=collections.Counter(t['href'] for t in y.select('a[href]'))
    assert newlinks==oldlinks+collections.Counter('../../../bibliografia/index.html#'+i for i in extra)
    for sel in ['figure','h1','h2','nav','details.p6-backlinks','img']:
        assert [str(t) for t in x.select(sel)]==[str(t) for t in y.select(sel)],(sl,sel)
    p.write_text(new)
change('platano-oriental',[('El árbol mencionado en estos pasajes se identifica generalmente con <em>Platanus orientalis</em>, especie presente en el antiguo Oriente Próximo ('+link(kew,'Plants of the World Online')+').','El árbol mencionado en estos pasajes se identifica generalmente con el plátano oriental ('+link(ko,'Koops, 2012')+'), <em>Platanus orientalis</em>, especie actualmente presente en la región ('+link(kew,'Plants of the World Online')+').')],[ko])
change('encina',[('Algunos términos traducidos tradicionalmente como «encina», especialmente el empleado en Génesis 35:4, probablemente designaban al terebinto (<em>Pistacia terebinthus</em>, incluido su sinónimo <em>Pistacia palaestina</em> según Plants of the World Online, o especies afines), perteneciente a una familia botánica diferente.','Algunos términos traducidos tradicionalmente como «encina», especialmente el empleado en Génesis 35:4, probablemente designaban al terebinto, perteneciente a una familia botánica diferente. Entre las especies propuestas se encuentran el terebinto de Palestina (<em>Pistacia terebinthus</em>, incluido su sinónimo <em>Pistacia palaestina</em> según '+link(kew,'Plants of the World Online')+') y el terebinto atlántico (<em>Pistacia atlantica</em>). '+link(z,'Zohary (1982, p. 111)')+' considera que este último pudo corresponder habitualmente al término hebreo <em>ʾēlāh</em>; la identificación de cada árbol bíblico sigue siendo incierta.')],[kew,z])
change('zarzal',[('סְבָךְ','סְבַךְ')])
change('lobo',[('El lobo mencionado en la Biblia se identifica con el lobo gris (Canis lupus), cuya presencia en el antiguo Israel está ampliamente aceptada.','El lobo mencionado en la Biblia se identifica con el lobo gris (Canis lupus), cuya presencia en el antiguo Israel está ampliamente aceptada ('+link(hope,'Hope, 2005')+').')],[hope])
change('camello',[('Las investigaciones genéticas y arqueozoológicas sitúan habitualmente este proceso hacia finales del segundo milenio o comienzos del primero a. C. ('+link(al,'Almathen et al., 2016')+'). Los estudios realizados en el valle de la Arabá documentan una presencia significativa de camellos domésticos a partir del último tercio del siglo X a. C. ('+link(sa,'Sapir-Hen y Ben-Yosef, 2013')+').','La evidencia arqueozoológica sitúa probablemente la domesticación del dromedario hacia finales del segundo milenio a. C. Los análisis genéticos de '+link(al,'Almathen et al. (2016)')+' respaldan la participación de poblaciones silvestres del sudeste de la península arábiga en el origen del dromedario doméstico. En el valle de la Arabá, '+link(sa,'Sapir-Hen y Ben-Yosef (2013)')+' sitúan la primera presencia significativa de camellos domésticos en el último tercio del siglo X a. C.')])
change('onagro',[('Las investigaciones de '+link(be,'Bennett et al. (2022)')+' han demostrado que los équidos conocidos como <em>kungas</em>, utilizados en la antigua Siria y Mesopotamia, eran híbridos de asnas domésticas y machos del asno salvaje sirio.','A partir del análisis de ADN antiguo de un équido hallado en Umm el-Marra (Siria), '+link(be,'Bennett et al. (2022)')+' concluyeron que los animales conocidos como <em>kungas</em>, utilizados en la antigua Siria y Mesopotamia, eran híbridos de primera generación de asnas domésticas y machos del asno salvaje sirio.')])
base='https://powo.science.kew.org/taxon/'
taxa=[
('776573-1','Populus alba'),('urn%3Alsid%3Aipni.org%3Anames%3A327052-2','Styrax officinalis'),
('60439867-2','Prunus amygdalus'),('729673-1','Prunus dulcis'),('urn%3Alsid%3Aipni.org%3Anames%3A12110-2','Amygdalus communis'),('249211-1','Silybum marianum'),
('urn%3Alsid%3Aipni.org%3Anames%3A190695-1/general-information','Centaurea iberica'),('191626-1','Centaurea solstitialis'),
('urn%3Alsid%3Aipni.org%3Anames%3A295963-1','Quercus coccifera'),('urn%3Alsid%3Aipni.org%3Anames%3A295898-1','Quercus calliprinos'),('296316-1','Quercus ithaburensis'),('urn%3Alsid%3Aipni.org%3Anames%3A70274-1','Pistacia terebinthus'),('urn%3Alsid%3Aipni.org%3Anames%3A70266-1','Pistacia palaestina'),('70236-1','Pistacia atlantica'),
('urn%3Alsid%3Aipni.org%3Anames%3A852556-1','Ficus carica'),('urn%3Alsid%3Aipni.org%3Anames%3A524872-1','Vicia lens'),('30001819-2','Lens culinaris'),
('urn%3Alsid%3Aipni.org%3Anames%3A816721-1','Mandragora autumnalis'),('816733-1','Mandragora officinarum'),('urn%3Alsid%3Aipni.org%3Anames%3A610675-1/general-information','Olea europaea'),('685873-1','Platanus orientalis'),('828051-1','Tamarix aphylla'),
('urn%3Alsid%3Aipni.org%3Anames%3A425811-1','Triticum monococcum'),('urn%3Alsid%3Aipni.org%3Anames%3A77189274-1','Triticum turgidum subsp. dicoccum'),('77188896-1','Triticum turgidum subsp. durum'),('332110-2','Triticum aestivum'),('30478388-2','Vitis vinifera')]
zp='https://www.silene.ong/wp-content/uploads/2018/10/Plants-of-the-Bible-Michael-Zohary.pdf#page='
adds={
kew:[(base+u,t) for u,t in taxa],
ko:[('https://tips.translation.bible/story/almond/','Almendro'),('https://tips.translation.bible/es/story/oak/','Encina'),('https://tips.translation.bible/es/story/terebinth/','Terebinto'),('https://tips.translation.bible/story/plane/','Plátano oriental'),('https://tips.translation.bible/story/tamarisk/','Tamarisco'),('https://tips.translation.bible/es/story/wheat/','Trigo')],
z:[(zp+p,'Pasaje indexado: '+t) for p,t in [('109','Encina, p. 108'),('112','Terebinto, p. 111'),('75','Trigo, pp. 74–75'),('130','Plátano oriental, p. 129')]],
mu:[('https://www.cambridge.org/core/books/abs/dictionary-of-bible-plants/oak-to-onion/BA6A5A88271D222B0D97A31E2154C36F','Extracto: Oak to Onion'),('https://www.cambridge.org/core/books/abs/dictionary-of-bible-plants/preface/17219C89B9A159DB9EFAE47298312DAD','Prefacio'),('https://www.cambridge.org/core/books/abs/dictionary-of-bible-plants/tamarisk-to-tumbleweed-gundelia/CD950B59D52A1DFFEE7F70C5F08EBE61','Registro de capítulo: Tamarisk to Tumbleweed')],
bdb:[('https://www.studylight.org/lexicons/eng/hebrew/1863.html','dardar (H1863)'),('https://biblehub.com/bdb/6975.htm','qôṣ (H6975)'),('https://biblehub.com/bdb/5442.htm','səḇaḵ (H5442)'),('https://www.blueletterbible.org/lexicon/h6196/wlc/wlc/','ʿarmôn (H6196)'),('https://biblehub.com/bdb/815.htm','ʾēšel (H815)')],
hope:[('https://tips.translation.bible/es/story/crow-raven/','Cuervo'),('https://tips.translation.bible/story/wolf/','Lobo')],
'bib-todd-2022-domestic-donkeys':[('https://www.ncbi.nlm.nih.gov/bioproject/PRJEB52849','BioProject'),('https://pubmed.ncbi.nlm.nih.gov/36074859/','Resumen PubMed')],
'bib-rossel-2008-donkey-domestication':[('https://pubmed.ncbi.nlm.nih.gov/18332433/','Resumen PubMed')],
al:[('https://pubmed.ncbi.nlm.nih.gov/27162355/','Resumen PubMed')],
sa:[('https://cris.tau.ac.il/en/publications/the-introduction-of-domestic-camels-to-the-southern-levant-eviden/','Resumen institucional'),('https://www.academia.edu/4800043/The_Introduction_of_Domestic_Camels_to_the_Southern_Levant_Evidence_from_the_Aravah_Valley_Sapir_Hen_and_Ben_Yosef_2013_Tel_Aviv','Transcripción HTML')],
'bib-librado-2021-domestic-horses':[('https://pubmed.ncbi.nlm.nih.gov/34671162/','Resumen PubMed'),('https://escholarship.org/uc/item/7r89c45v','Repositorio institucional')],
'bib-cantrell-2011-the-horsemen-of-israel-horses':[('https://www.eisenbrauns.org/books/titles/978-1-57506-204-4.html','Editorial'),('https://www.jstor.org/stable/10.5325/j.ctv1bxgzs7','Registro JSTOR')],
'bib-daly-2018-goat-genomes':[('https://discovery.ucl.ac.uk/id/eprint/10055921/','Repositorio UCL')],
'bib-daly-2025-sheep-genomes':[('https://pubmed.ncbi.nlm.nih.gov/39883774/','Resumen PubMed')],
'bib-bollongino-2012-taurine-cattle':[('https://academic.oup.com/mbe/article/29/9/2101/1077727','Editorial'),('https://pubmed.ncbi.nlm.nih.gov/22422765/','Resumen PubMed')],
be:[('https://www.ncbi.nlm.nih.gov/bioproject/786161','BioProject'),('https://pubmed.ncbi.nlm.nih.gov/35030024/','Resumen PubMed')]
}
cat=json.loads(C.read_text());entries={e['id']:e for e in cat['entries']};assert len(entries)==325
orig=B.read_text();new=orig
added=0;updated=0;existing=[]
for id,items in adds.items():
    ent=entries[id];existing.extend((id,u) for u,t in items if u in ent['enlaces_fuente']);items=[(u,t) for u,t in items if u not in ent['enlaces_fuente']];urls=[u for u,t in items];assert len(urls)==len(set(urls));added+=len(urls);updated+=bool(urls)
    ent['enlaces_fuente']+=urls
    pat=r'<article\b[^>]*\bid="'+re.escape(id)+r'"[^>]*>[\s\S]*?</article>'
    m=re.search(pat,new);assert m
    a=m[0];b=a
    p=re.search(r'<p class="bib-reference">([\s\S]*?)</p>',b);assert p
    suffix=''.join(' · <a class="bib-external" href="'+html.escape(u,quote=True)+'" rel="noopener noreferrer" target="_blank">'+html.escape(t)+'</a>' for u,t in items)
    b=b[:p.end()-4]+suffix+b[p.end()-4:]
    assert [(t['href'],tx(t)) for t in soup(a).select('details a[href]')]==[(t['href'],tx(t)) for t in soup(b).select('details a[href]')]
    new=new[:m.start()]+b+new[m.end():]
B.write_text(new);C.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05c1221-control.json'")
exec(compile(audit,'audit_rsv05c1221','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
before=json.loads((E/'rsv05c711-control.json').read_text());after=json.loads((E/'rsv05c1221-control.json').read_text())
expected=dict(before['resumen'])
for field in ['enlaces_internos','anclas_internas','enlaces_bibliograficos','citas_en_texto']:expected[field]+=4
assert expected==after['resumen'],(expected,after['resumen'])
assert not after['incidencias']
for name in ['entrantes_bes','retornos_p6','entrantes_sin_retorno','retornos_sin_entrante','relaciones_salientes','relaciones_entrantes']:assert before[name]==after[name],name
for r,s in zip(before['fichas'],after['fichas']):
    assert r['ficha']==s['ficha'] and r['fuentes']==s['fuentes'] and r['apoyo']==s['apoyo'],r['ficha']
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={'docs/apendices/animales/'+x+'/index.html' for x in ['platano-oriental','encina','zarzal','lobo','camello','onagro']}|{'docs/bibliografia/index.html','data/bibliography_apa7.json'},diff
(E/'rsv05c1221-integracion.json').write_text(json.dumps({'fichas':6,'fuentes_actualizadas':updated,'accesos_nuevos':added,'accesos_ya_existentes':existing,'archivos':diff,'resumen':after['resumen'],'reservas':['Zohary: texto indexado, sin facsímil','Koops/Zarzal y Musselman/Tamarisco pendientes','BDB: 30 asociaciones pendientes','Fuentes de domesticación: acceso parcial según lote5']},ensure_ascii=False,indent=2)+'\n')
