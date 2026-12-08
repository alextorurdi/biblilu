#!/usr/bin/env python3
"""Integrate approved RSV-05c.22-26, verify exact scope and link changes."""
from pathlib import Path
from bs4 import BeautifulSoup
import re,json,html,subprocess,collections
R=Path(__file__).resolve().parents[1];A=R/'docs/apendices/animales';B=R/'docs/bibliografia/index.html';C=R/'data/bibliography_apa7.json';E=R/'editorial/rsv-seres-vivos'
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
bdb='bib-brown-driver-briggs-1906-lexicon'
change('alamo',[('El término hebreo liḇneh (לִבְנֶה) deriva de la raíz lbn (לבן), relacionada con el color blanco. Su denominación podría aludir a la coloración de la corteza o de las hojas del árbol.','El término hebreo <em>liḇneh</em> (לִבְנֶה) se ha relacionado con la raíz <em>lbn</em>, asociada al color blanco. Entre las explicaciones propuestas se encuentra la posible alusión a una secreción resinosa blanquecina ('+link(bdb,'Brown et al., 1906')+').')],[bdb])
change('becerro',[('Cría del ganado bovino, también llamada ternero. El hebreo <em>ʿēḡel</em> (עֵגֶל) designa al becerro; su femenino se emplea en Gn 15:9. ('+link(bdb,'Brown et al., 1906')+').','Cría del ganado bovino, también llamada ternero. El hebreo <em>ʿēḡel</em> (עֵגֶל) designa al becerro, mientras que su forma femenina, <em>ʿeḡlāh</em> (עֶגְלָה), designa a la novilla, como la mencionada en Génesis 15:9 ('+link(bdb,'Brown et al., 1906')+').')])
change('cabra',[('El término hebreo <em>ʿēz</em> (עֵז) significa «cabra».','El término hebreo <em>ʿēz</em> (עֵז) designa habitualmente a la cabra hembra.')])
change('ganado-bovino',[('Otros términos permiten distinguir animales concretos, como <em>šôr</em> (שׁוֹר), «buey» o «toro», y <em>ʿēḡel</em> (עֵגֶל), «becerro» o «ternero».','Otros términos permiten distinguir animales concretos, como <em>šôr</em> (שׁוֹר), que designa a un individuo del ganado bovino sin especificar necesariamente su sexo, y <em>ʿēḡel</em> (עֵגֶל), «becerro» o «ternero».')])
change('asno-montes',[('Denominación genérica del asno salvaje. En el contexto bíblico se relaciona habitualmente con el onagro asiático ('+link(bdb,'Brown et al., 1906')+').','Denominación genérica del asno salvaje. El término hebreo <em>pereʾ</em> (פֶּרֶא) significa «asno salvaje» ('+link(bdb,'Brown et al., 1906')+'). En el contexto bíblico se relaciona habitualmente con el onagro asiático, aunque el término no determina por sí solo la especie.')])
change('leon',[('Lāḇîʾ (לָבִיא): león o leona, utilizado principalmente en textos poéticos.','Lāḇîʾ (לָבִיא): león, utilizado principalmente en textos poéticos; posiblemente también leona en algunos contextos, aunque esta acepción no es inequívoca ('+link(bdb,'Brown et al., 1906')+').')],[bdb])
change('ciervo',[('<p>La palabra presenta formas afines en otras lenguas semíticas, como el arameo y el árabe.</p>','<p>La palabra presenta formas afines en otras lenguas semíticas, como el arameo y el árabe.</p><p>En Génesis 49:21, algunos especialistas han propuesto una vocalización alternativa del término hebreo que permitiría interpretar la imagen como la de un terebinto. BES 2026 conserva la identificación con la cierva, conforme a la vocalización del texto masorético ('+link(bdb,'Brown et al., 1906')+').</p>')],[bdb])
terms={3839:'liḇneh',1736:'dûḏāʾîm',3869:'lûz',8247:'šāqēḏ',437:'ʾallôn',436:'ʾēlôn',424:'ʾēlāh',8384:'təʾēnāh',5742:'ʿădāšîm',2132:'zayiṯ',2406:'ḥiṭṭāh',1612:'gefen',3754:'kerem',5695:'ʿēḡel',5697:'ʿeḡlāh',5483:'sûs',5795:'ʿēz',1423:'gədî',8163:'śāʿîr',352:'ʾayil',7716:'śeh',6629:'ṣōʾn',3532:'keḇeś',7353:'rāḥēl',1241:'bāqār',7794:'šôr',5861:'ʿayiṭ',6158:'ʿōrēḇ',3123:'yônāh',1469:'gôzāl',8449:'tôr',6501:'pereʾ',354:'ʾayyāl',355:'ʾayyālāh',738:'ʾărî / ʾaryēh',3833:'lāḇîʾ',3715:'kəp̄îr',7826:'šaḥal',3918:'layiš',1482:'gûr',2061:'zəʾēḇ',5175:'nāḥāš',8207:'šəfîfōn',7431:'remeś'}
adds={bdb:[('https://biblehub.com/bdb/'+str(h)+'.htm',t+' (H'+str(h)+')') for h,t in terms.items()]+[('https://www.blueletterbible.org/lexicon/h6510/csb/wlc/0-1/','pārāh (H6510; transcripción alternativa)'),('https://www.blueletterbible.org/lexicon/h6501/web/wlc/','pereʾ (H6501; transcripción alternativa)')]}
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
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05c2226-control.json'")
exec(compile(audit,'audit_rsv05c2226','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
before=json.loads((E/'rsv05c1221-control.json').read_text());after=json.loads((E/'rsv05c2226-control.json').read_text())
expected=dict(before['resumen'])
for field in ['enlaces_internos','anclas_internas','enlaces_bibliograficos','citas_en_texto']:expected[field]+=3
assert expected==after['resumen'],(expected,after['resumen'])
assert not after['incidencias']
for name in ['entrantes_bes','retornos_p6','entrantes_sin_retorno','retornos_sin_entrante','relaciones_salientes','relaciones_entrantes']:assert before[name]==after[name],name
for r,s in zip(before['fichas'],after['fichas']):
    assert r['ficha']==s['ficha'] and r['fuentes']==s['fuentes'] and r['apoyo']==s['apoyo'],r['ficha']
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={'docs/apendices/animales/'+x+'/index.html' for x in ['alamo','becerro','cabra','ganado-bovino','asno-montes','leon','ciervo']}|{'docs/bibliografia/index.html','data/bibliography_apa7.json'},diff
(E/'rsv05c2226-integracion.json').write_text(json.dumps({'fichas':7,'fuentes_actualizadas':updated,'accesos_nuevos':added,'accesos_ya_existentes':existing,'archivos':diff,'resumen':after['resumen'],'reservas':['BDB: 36 asociaciones cotejadas en transcripciones electrónicas, no facsímil; defectos H6510/H6501/H1469 registrados']},ensure_ascii=False,indent=2)+'\n')
