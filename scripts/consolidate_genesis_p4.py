"""Consolida las altas aprobadas y metadatos P4 sin alterar el cierre P3 ni docs/."""
from pathlib import Path
from collections import defaultdict, Counter
import json
import re
import unicodedata
import hashlib

ROOT = Path(__file__).resolve().parents[1]
P4 = ROOT/'editorial/p4-genesis-25-50'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(name, value):
    (P4/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def norm(text):
    return ''.join(c for c in unicodedata.normalize('NFD', text.lower()) if not unicodedata.combining(c)).strip()


def refkey(ref):
    return [int(n) for n in re.findall(r'\d+', ref)]


def retrospective():
    """Revisión contextual de las 42 altas de Materiales/Objetos en Gn 1–24.

    El texto final valida los sentidos de las fichas; los enlaces en las escenas
    quedan para P6. Se conservan también los falsos positivos como controles.
    """
    patterns = {
        'materiales': {'aceite':r'aceites?', 'agua':r'aguas?', 'balsamo':r'bálsamos?',
            'leche':'leche', 'lino':'lino', 'madera':r'maderas?|leña', 'miel':'miel',
            'mirra':'mirra', 'perfume':r'perfumes?', 'piel-animal':r'piel(?:es)?',
            'polvo':'polvo', 'rocio':'rocío', 'sal':'sal', 'sangre':'sangre', 'vino':'vino'},
        'objetos': {'anillo':r'anillos?', 'arco-y-flechas':r'arcos?|flechas?|saetas?',
            'aretes':r'aretes?|pendientes?|zarcillos?', 'baston':r'bastón|bastones|varas?|cayados?',
            'cabana':r'cabañas?', 'cama':r'camas?|lechos?', 'canasta':r'canastas?',
            'carro':r'carros?', 'cetro':r'cetros?', 'cilicio':'cilicio', 'cisterna':r'cisternas?',
            'copa':r'copas?', 'escalera-de-jacob':r'escaleras?', 'espada':r'espadas?',
            'estela':r'estelas?', 'idolo':r'ídolos?', 'majano':r'majanos?', 'manto':r'mantos?',
            'mesa':r'mesas?', 'pozo':r'pozos?', 'saco':r'sacos?|costales?',
            'sello-y-cordon':r'sellos?|cordón|cordones', 'terafin':r'teraf(?:ín|ines)',
            'tumba':r'sepulcros?|tumbas?|sepultura', 'tunica':r'túnicas?',
            'velo':r'velos?', 'yugo':r'yugos?'}
    }
    source = ROOT/'data/genesis.json'
    rows = []
    for v in read(source):
        ref = 'Gn %s:%s' % (v['chapter'], v['verse'])
        for category, entries in patterns.items():
            for slug, pattern in entries.items():
                for match in re.finditer(r'\b(?:'+pattern+r')\b', v['text'], re.I):
                    eid = category+'/'+slug
                    excluded, note = False, 'Mención contextual compatible con la ficha definitiva.'
                    if eid == 'materiales/vino' and ref not in ['Gn 9:21','Gn 14:18','Gn 19:32','Gn 19:33','Gn 19:34','Gn 19:35']:
                        excluded, note = True, 'Forma del verbo venir; no es la bebida.'
                    elif eid == 'materiales/sal' and ref != 'Gn 19:26':
                        excluded, note = True, 'Imperativo de salir; no es la sustancia.'
                    elif eid == 'objetos/arco-y-flechas' and v['chapter'] == 9:
                        excluded, note = True, 'Arco iris; conservar su ficha especial.'
                    elif eid == 'objetos/espada' and ref == 'Gn 3:24':
                        excluded, note = True, 'Conservar la ficha específica Espada de fuego.'
                    elif eid == 'objetos/mesa' and ref == 'Gn 10:30':
                        excluded, note = True, 'Topónimo; no es mobiliario.'
                    elif eid == 'objetos/pozo' and ref == 'Gn 14:10':
                        excluded, note = True, 'Pozos de asfalto; no son pozos de agua.'
                    elif eid == 'objetos/velo' and ref == 'Gn 20:16':
                        excluded, note = True, 'Velo figurado; no atribuir una prenda física.'
                    elif eid == 'objetos/arco-y-flechas' and ref == 'Gn 21:16':
                        note = 'Expresión de distancia; no prueba un arco físicamente presente.'
                    elif eid == 'objetos/aretes':
                        note = 'Anillo nasal de Rebeca; la ficha definitiva incluye ese uso de nezem.'
                    elif eid == 'objetos/pozo' and ref in ['Gn 16:14','Gn 24:62']:
                        note = 'Conservar los enlaces al Pozo del Viviente en Lugares; resolver límites del enlace en P6.'
                    rows.append({'ref':ref, 'literal':match[0], 'start':match.start(), 'end':match.end(),
                                 'id':None if excluded else eid, 'candidato':eid,
                                 'estado':'excluido_por_contexto' if excluded else 'validado_contexto_P4',
                                 'nota':note})
    assert sum(r['id']=='materiales/agua' for r in rows)==52
    result = {'fecha':'2026-11-30','version':'RVR1960','fuente':'data/genesis.json',
              'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
              'alcance':'42 altas de Materiales y Objetos; variantes contrastadas con las fichas definitivas y acuerdos P3. No es una nueva extracción de Gn 25–50.',
              'patrones':patterns,'menciones':rows,
              'control_adicional':'Gn 14:3 Mar Salado conserva exclusivamente lugares/mar-salado; Gn 2:6 vapor no se convierte en Rocío.',
              'enlaces_en_escenas':'pendientes_P6_sin_modificar_RVR1960'}
    write('retrospectiva-genesis-1-24.json',result)
    return rows


def consolidate():
    cards = read(P4/'fichas.json')['entries']
    historical = read(ROOT/'data/registro_maestro.json')['entidades']
    historical_ids = {e['id'] for e in historical}
    byid = {e['id']: dict(e) for e in cards}
    all_ids = historical_ids | set(byid)
    byname = {(e['category'],norm(e['name'].split(' (')[0])):e['id'] for e in cards}
    # Las variantes se guardan como búsquedas, sin crear entidades nuevas.
    aliases = {
        'lugares/belen':['Belén','Efrata','Efratá'], 'lugares/abel-mizraim':['Atad'],
        'lugares/pacto-jacob-laban':['Jegar-sahaduta','Galeed','Galaad (hito del pacto)','Mizpa'],
        'lugares/seba-pozo':['Pozo de Seba'], 'lugares/sitna':['Pozo de Sitna'],
        'lugares/esec':['Pozo de Esec'], 'lugares/rehobot-pozo':['Pozo de Rehobot'],
        'lugares/rehobot-del-rio':['Rehobot junto al Río'], 'lugares/sucot-jacob':['Sucot de Jacob'],
        'animales/ciervo':['Cierva'], 'animales/almendro':['Almendra','Almendras'],
        'materiales/madera':['Leña'], 'materiales/piel-animal':['Piel de animal'],
        'tribus/israelitas':['Israel','Hebreos'], 'objetos/terafin':['Terafines'],
        'medidas/qesita':['Quesitá','Quesitás'],
    }
    for eid, values in aliases.items():
        byid[eid]['aliases'] = values
    remissions = []
    for eid,name,target in [('tribus/israel','Israel','tribus/israelitas'),('tribus/hebreos','Hebreos','tribus/israelitas'),('animales/almendra','Almendra','animales/almendro')]:
        assert eid not in all_ids
        remissions.append({'id':eid,'category':eid.split('/')[0],'name':name,'title':name,
                           'body':'Ver '+byid[target]['name']+'.','redirect_to':target,
                           'mentions':[], 'publicado':False})
    mentions, updates, unresolved = [], defaultdict(set), []
    counts = Counter()
    source = read(ROOT/'data/p3-catalogo-reconciliado-genesis-25-50.json')['menciones']
    for m in source:
        eid = m['id']
        if eid is None and m['estado']=='clasificado_sin_id':
            eid = ('onomastico/zera-padre-de-jobab' if m['ref']=='Gn 36:33' and m['categoria']=='onomastico' and norm(m['literal'])=='zera' else byname.get((m['categoria'],norm(m['literal']))))
            if eid == 'onomastico/zera-padre-de-jobab' and m['ref'] != 'Gn 36:33':
                eid = None
            if eid:
                counts['menciones_sin_id_resueltas'] += 1
        # P5-GEN-01: corrección autorizada, preservando el ID original de P3.
        if m['ref']=='Gn 36:25' and eid=='onomastico/dison-hijo-de-seir' and norm(m['literal'])=='dison':
            eid = 'onomastico/dison-hijo-de-ana'
            counts['menciones_reasignadas_P5'] += 1
        if eid=='onomastico/dison-hijo-de-ana' and m['ref']!='Gn 36:25':
            raise AssertionError('Destino Disón hijo de Aná fuera de contexto')
        # Las exclusiones y jefaturas sin ficha conservan el estado P3.
        if eid and eid not in all_ids:
            raise AssertionError('Destino P3 no materializado: '+eid)
        entry = {k:m.get(k) for k in ['ref','chapter','verse','start','end','literal','categoria','estado','fuentes']}
        entry.update({'id':eid, 'id_p3':m['id'], 'origen':'P3 cerrado; rectificación editorial P5-GEN-01' if eid=='onomastico/dison-hijo-de-ana' else 'P3 cerrado; resolución de identidades P4'})
        mentions.append(entry)
        if eid and m['estado'] not in ['excluido_aprobado','exclusion_personal_aprobada']:
            updates[eid].add(m['ref'])
        elif not eid and m['estado']=='clasificado_sin_id':
            unresolved.append(entry)
    retro = retrospective()
    for m in retro:
        if m['id']:
            assert m['id'] in byid
            updates[m['id']].add(m['ref'])
    for eid, card in byid.items():
        card.pop('source_paragraphs', None)
        card['mentions'] = sorted(updates[eid],key=refkey)
        card['related'] = []
        card['bibliography'] = []
    supplemental = read(P4/'complemento-bibliografico.json')
    for decision in supplemental['decisiones']:
        assert decision['estado']=='aprobado_por_editor'
        for eid in decision['fichas']:
            e=byid[eid]
            e['body']=e['body'].replace(decision['antes'],decision['despues'])
            e['text']=e['text'].replace(decision['antes'],decision['despues'])
            e['sections']=[{**s,'paragraphs':[p.replace(decision['antes'],decision['despues']) for p in s['paragraphs']]} for s in e['sections']]
    historical_bib=read(ROOT/'data/bibliography_apa7.json')
    bib_import=read(P4/'bibliografia.json')
    books=historical_bib['entries']+bib_import['entries']
    for book in books:
        if book.get('source_paragraph')==102:
            book['entry_ids']=['lugares/timnat']
            book['apa'] += ' https://odg.bibelwissenschaft.de/ortsnamen/ortsname.php?n=118'
        if book.get('source_paragraph')==100:
            book['apa']='Gaß, E. (2005). *Die Ortsnamen des Richterbuchs in historischer und redaktioneller Perspektive* (Abhandlungen des Deutschen Palästina-Vereins, Vol. 35). Harrassowitz.'
            book['paginas_citadas']='369–372'
            book['verificacion_url']='https://www.palaestina-verein.de/wp/wordpress/?portfolio=adpv-35'
        if book.get('source_paragraph')==99:
            book['apa']='Kotter, W. R. (1992). Timnah. En D. N. Freedman (Ed.), *The Anchor Bible dictionary* (Vol. 6, pp. 556–557). Doubleday.'
        if book.get('source_paragraph')==101:
            book['apa']='Jericke, D. (2013). *Die Ortsangaben im Buch Genesis*. Vandenhoeck & Ruprecht.'
            book['paginas_citadas']='231–233'
    next_legacy=max(b['legacy'] for b in books)
    for b in supplemental['entries']:
        next_legacy+=1
        books.append({**b,'legacy':next_legacy})
    labelmap={}
    for b in books:
        if 'citation_label' in b:
            label=b['citation_label']
        else:
            author=b['apa'].split(',')[0].replace('*','')
            year=re.search(r'\((\d{4}|s\. f\.)',b['apa'])
            label=author+', '+year[1] if year else ''
        if label:
            labelmap.setdefault(norm(label),[]).append(b['id'])
    labelmap[norm('Brown et al., 1906')]=['bib-brown-driver-briggs-1906-lexicon']
    labelmap[norm('Koehler et al., 2001')]=['bib-koehler-l-baumgartner-1994-45']
    labelmap[norm('Koehler et al., 1994–2000')]=['bib-koehler-l-baumgartner-1994-45']
    # Coincidencia por autor y año, con contexto específico para obras homónimas.
    unresolved_citations=[]
    for card in byid.values():
        body=norm(card['body'])
        links=[]
        for label,bids in labelmap.items():
            author,year=label.rsplit(', ',1)
            short=author.replace(' et al.','')
            if not re.search(re.escape(short)+r'(?: et al\.)?\s*(?:,|\()\s*'+re.escape(year),body):
                continue
            possible=[b for b in books if b['id'] in bids and (not b.get('entry_ids') or card['id'] in b['entry_ids'])]
            if len(possible)==1:
                links.append({'label':label,'id':possible[0]['id']})
            elif len(possible)>1:
                unresolved_citations.append({'id':card['id'],'label':label,'candidatos':[b['id'] for b in possible]})
        # Citas narrativas con páginas interpuestas, sin cambiar su redacción.
        if 'rahkonen' in body:
            links.append({'label':'Rahkonen, 2019','id':'bib-rahkonen-2019-personal-names'})
        if card['id']=='lugares/dinaba':
            links.append({'label':'Detlef Jericke','id':'bib-jericke-2016-dinaba'})
        if card['id']=='lugares/timnat':
            links.append({'label':'Timnat','id':next(b['id'] for b in books if b.get('source_paragraph')==102)})
        card['citation_links']=list({x['id']:x for x in links}.values())
        card['bibliography']=sorted({x['id'] for x in links})
    def source_ids(label):
        normalized=norm(label)
        if normalized.startswith('brown'):return ['bib-brown-driver-briggs-1906-lexicon']
        if normalized.startswith('koehler'):return ['bib-koehler-l-baumgartner-1994-45']
        if normalized=='sahd':return [b['id'] for b in books if b.get('source_paragraph')==57]
        surname=normalized.split(' (')[0].split(' et al.')[0].replace(' y ', ' ')
        years=re.findall(r'\d{4}',normalized)
        result=[]
        for b in books:
            apa=norm(b['apa'].replace('*',''))
            if apa.startswith(surname.split(' ')[0]) and (not years or any(y in apa for y in years)):
                # Evitar mezclar ediciones de Smith, de Vaux o Van der Toorn.
                result.append(b['id'])
        return result
    def associate(card, ids):
        card['bibliography']=sorted(set(card['bibliography'])|set(ids))
    tables=bib_import['correspondencias_del_documento']
    for label,description in tables[0][1:]:
        associate(byid['instrumentos/tof'],source_ids(label))
    for table_index,cat in [(1,'objetos'),(4,'animales')]:
        for label,description in tables[table_index][1:]:
            for card in byid.values():
                if card['category']!=cat:continue
                name=norm(card['name'])
                desc=norm(description)
                if name in desc or (name=='sello y cordon' and 'sello' in desc) or desc in ['las nueve fichas','etimologia general de los objetos'] or ('flora' in desc and name in ['alamo','almendro','encina','mandragora','platano oriental','trigo']):
                    associate(card,source_ids(label))
    for name,labels in tables[5][1:]:
        card=next(c for c in byid.values() if c['category']=='materiales' and norm(c['name'])==norm(name))
        for label in labels.split(';'):
            associate(card,source_ids(label.strip()))
    for card in byid.values():
        if card['category']=='medidas' and card['id'] in ['medidas/qesita','medidas/kibra']:
            associate(card,[b['id'] for b in books if b.get('source_paragraph') in [3,5,6]]+['bib-brown-driver-briggs-1906-lexicon','bib-koehler-l-baumgartner-1994-45'])
            if card['id']=='medidas/qesita':associate(card,[b['id'] for b in books if b.get('source_paragraph')==8])
        if card['category']=='tribus':
            paragraphs=[181,182,217,218,219]
            if card['id'] in ['tribus/edomitas','tribus/ismaelitas','tribus/madianitas']:
                paragraphs += [201,202,203,204,205,206]
            else:
                paragraphs += [186,187,188,192,193,194,195,196,197,210,211,212,213]
            associate(card,[b['id'] for b in books if b.get('source_paragraph') in paragraphs]+['bib-brown-driver-briggs-1906-lexicon','bib-koehler-l-baumgartner-1994-45'])
    write('bibliografia-consolidada.json',{**historical_bib,'total':len(books),'entries':books})
    write('control-citas.json',{'ambiguas':unresolved_citations,'nota':'Enlaces de cita y bibliografía de apoyo se distinguen. Los documentos aportados constituyen la fuente editorial; no se afirma consulta íntegra de cada obra.'})
    # Relaciones inequívocas ya aprobadas; no inferir parentescos ni identidades.
    pairs = [
        ('onomastico/dison-hijo-de-ana','onomastico/ana-hijo-de-zibeon'),
        ('onomastico/dison-hijo-de-ana','onomastico/aholibama-mujer-de-esau'),
        ('onomastico/dison-hijo-de-seir','onomastico/hemdan'),
        ('onomastico/dison-hijo-de-seir','onomastico/esban'),
        ('onomastico/dison-hijo-de-seir','onomastico/itran'),
        ('onomastico/dison-hijo-de-seir','onomastico/queran'),
        ('onomastico/zera-padre-de-jobab','onomastico/jobab-rey-de-edom'),
        ('onomastico/debora-nodriza-rebeca','onomastico/rebeca'),
        ('onomastico/debora-nodriza-rebeca','lugares/alon-bacut'),
        ('onomastico/hamor','onomastico/siquem-hijo-de-hamor'),
        ('onomastico/siquem-hijo-de-hamor','lugares/siquem'),
        ('onomastico/hira','lugares/adulam'),('onomastico/potifera','lugares/on'),
        ('onomastico/potifar','onomastico/jose'),
        ('lugares/padan-aram','lugares/haran'),('lugares/padan-aram','lugares/mesopotamia'),
        ('lugares/alon-bacut','lugares/bet-el'),('lugares/seba-pozo','lugares/beerseba'),
        ('lugares/gosen','lugares/egipto'),('lugares/rameses','lugares/gosen'),
        ('lugares/edom','onomastico/esau'),('lugares/edom','tribus/edomitas'),
        ('lugares/pacto-jacob-laban','objetos/majano'),
        ('lugares/esec','lugares/gerar'),('lugares/sitna','lugares/gerar'),
        ('lugares/rehobot-pozo','lugares/gerar'),
        ('lugares/sucot-jacob','objetos/cabana'),
        ('objetos/pozo','objetos/cisterna'),('objetos/estela','objetos/majano'),
        ('objetos/idolo','objetos/terafin'),('objetos/sello-y-cordon','objetos/anillo'),
        ('objetos/manto','objetos/tunica'),('objetos/baston','objetos/cetro'),
        ('objetos/cilicio','objetos/saco'),('objetos/tunica','materiales/piel-animal'),
        ('objetos/carro','animales/caballo'),('instrumentos/tof','instrumentos/kinnor'),
        ('medidas/qesita','medidas/siclo'),('medidas/diezmo','medidas/quinto'),
        ('materiales/aceite','animales/olivo'),('materiales/vino','animales/vid'),
        ('materiales/agua','objetos/pozo'),('materiales/agua','objetos/cisterna'),
        ('materiales/mirra','materiales/perfume'),
    ]
    for tribe,person in [('aser','aser'),('benjamin','benjamin'),('dan','dan'),('efrain','efrain'),('gad','gad'),('isacar','isacar'),('juda','juda'),('levitas','levi'),('manases','manases'),('neftali','neftali'),('ruben','ruben'),('simeon','simeon'),('zabulon','zabulon'),('israelitas','jacob'),('edomitas','esau'),('ismaelitas','ismael'),('madianitas','madian')]:
        pairs.append(('tribus/'+tribe,'onomastico/'+person))
    related_old = defaultdict(set)
    for left,right in pairs:
        assert left in all_ids and right in all_ids, (left,right)
        for a,b in [(left,right),(right,left)]:
            if a in byid: byid[a]['related'].append(b)
            else: related_old[a].add(b)
    overrides = []
    for e in historical:
        extra = updates[e['id']] - set(e.get('menciones_registradas', []))
        if extra or related_old[e['id']]:
            overrides.append({'id':e['id'], 'add_mentions':sorted(extra,key=refkey),
                              'add_related':sorted(related_old[e['id']]),
                              'estado':'metadatos_aprobados_P3_sin_reescritura_del_texto'})
    variants_existing = {'lugares/pozo-del-viviente-que-me-ve':['Beer-lahai-roi'], 'lugares/shur':['Sur'], 'lugares/bet-el':['Betel','Luz','El-Betel']}
    for eid,als in variants_existing.items():
        item=next((e for e in overrides if e['id']==eid),None)
        if item is None:
            item={'id':eid,'add_mentions':[],'add_related':[]};overrides.append(item)
        item['add_aliases']=als
    # SV-29 ya se encuentra corregida en la fuente: no volver a editar Vaca.
    cow=next(e for e in read(ROOT/'data/entries.json') if e['id']=='animales/vaca')
    assert cow['body']=='Ver Ganado Bovino.'
    write('catalogo.json',{'fecha':'2026-11-30','estado':'implementado_en_capa_editorial_no_publicado',
                          'entries':list(byid.values()), 'remissions':remissions,
                          'existing_updates':overrides,'variants_existing':variants_existing})
    write('menciones-resueltas.json',{'fuente':'data/p3-catalogo-reconciliado-genesis-25-50.json','menciones':mentions,'sin_ficha_conservados':unresolved})
    counts.update({'altas':len(cards),'remisiones':len(remissions),'fichas_existentes_con_metadatos':len(overrides),
                   'menciones_p3_preservadas':len(mentions),'sin_ficha_conservados':len(unresolved),
                   'menciones_retrospectivas_validas':sum(m['id'] is not None for m in retro),
                   'falsos_positivos_retrospectivos_descartados':sum(m['id'] is None for m in retro)})
    write('control-integracion.json',dict(counts))
    print(dict(counts))


if __name__=='__main__':
    consolidate()
