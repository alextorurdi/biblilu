#!/usr/bin/env python3
"""HOM-01c: curated lexeme selection + evidence separation, no production edits."""
import collections, hashlib, json, pathlib, re, subprocess, unicodedata
R=pathlib.Path(__file__).resolve().parents[1]
E=R/'editorial/hom-menciones'; OUT=R/'build/hom01c';OUT.mkdir(parents=True,exist_ok=True)
def load(p):return json.loads((R/p).read_text(encoding='utf-8'))
def save(p,o):(OUT/p).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sortref(s):return tuple(map(int,re.fullmatch(r'Gn (\d+):(\d+)',s).groups()))
def norm(s):return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
def codes(word):
    return [n+(a or '') for n,a in re.findall(r'(?<!\d)(\d{1,4})(?:\s*([a-z]))?(?!\d)',word['lemma'])]
def root(code):return 'H'+re.sub(r'[a-z]$','',code)
def wordmatch(w,strong,sub=None):
    return any(root(c)==strong and (not sub or c in sub) for c in codes(w))
def phrases(words,construct):
    found=[]
    cs=construct['codigos_consecutivos']
    for i in range(len(words)-len(cs)+1):
        segment=words[i:i+len(cs)]
        if all(wordmatch(w,c) for w,c in zip(segment,cs)):
            found.append({'descripcion':construct['descripcion'],'codigos':cs,'palabras':segment})
    return found
def filterpass(f,strong,ref,bes):
    x=f.get('filtros_codigo',{}).get(strong)
    if not x:return True
    if 'versiculos' in x and ref not in x['versiculos']:return False
    if 'bes' in x and not re.search(x['bes'],norm(bes)):return False
    return True
# Exact lexical labels and common inflections are discovery signals, not proof of meaning.
PATTERNS={
'tribus':{
'amalecitas':'amalecitas?','amonitas':'amonitas?','amorreo':'amorre[oa]s?','amorreos':'amorre[oa]s?','araceo':'arace[oa]s?','arvadeo':'arvade[oa]s?','cadmoneos':'cadmone[oa]s?','cananeo':'canane[oa]s?','ceneos':'cene[oa]s?','cenezeos':'ceneze[oa]s?','egipcios':'egipci[oa]s?','emitas':'emitas?|emim','ferezeo':'fereze[oa]s?','filisteos':'filiste[oa]s?','gergeseo':'gergese[oa]s?','hamateo':'hamate[oa]s?','heteo':'hete[oa]s?|hititas?|hijos de het','heveo':'heve[oa]s?','horeos':'hore[oa]s?','jebuseo':'jebuse[oa]s?','moabitas':'moabitas?','refaitas':'refaitas?|refaim','sineo':'sine[oa]s?','zemareo':'zemare[oa]s?','zuzitas':'zuzitas?|zuzim','sidonios':'sidoni[oa]s?','elamitas':'elamitas?','caldeos':'calde[oa]s?','aser':'aser','benjamin':'benjamin','dan':'dan','edomitas':'edomitas?|edom','efrain':'efrain','gad':'gad','isacar':'isacar','ismaelitas':'ismaelitas?','israelitas':'israelitas?|israel|hebre[oa]s?','juda':'juda','levitas':'levitas?|levi','madianitas':'madianitas?|medanitas?','manases':'manases','neftali':'neftali','ruben':'ruben','simeon':'simeon','zabulon':'zabulon','israel':'israel|israelitas?','hebreos':'hebre[oa]s?'},
'materiales':{'arena':'arenas?','asfalto':'asfalto','bedelio':'bedelio','brea':'brea','bronce':'bronce|cobre','gofer':'gofer','hierro':'hierro','ladrillo':'ladrillos?','piedra':'piedras?|rocas?','onice':'onice','oro':'oro','plata':'plata','aceite':'aceites?','agua':'aguas?','balsamo':'balsamo','leche':'leche','lino':'lino','madera':'madera|lena|maderos?','miel':'miel','mirra':'mirra|ladano','perfume':'perfumes?','piel-animal':'piel(?:es)?|cuero','polvo':'polvo','rocio':'rocio','sal':'sal|salado','sangre':'sangre','vino':'vinos?|mosto'},
'objetos':{'altar':'altares?|altar','arca-de-noe':'arca','arco-iris':'arcoiris|arco iris','espada-encendida':'espada de fuego|espada encendida','tienda':'tiendas?','torre-de-babel':'torre','puerta':'puertas?|entradas?','anillo':'anillos?','arco-y-flechas':'arcos?|flechas?|arqueros?','aretes':'aretes?|pendientes?','baston':'baston|bastones','cabana':'cabanas?|refugios?|enramadas?','cama':'camas?|lecho','canasta':'canastas?|cestas?','carro':'carros?|carretas?','cetro':'cetro|baston de mando','cilicio':'cilicio|tela aspera','cisterna':'cisternas?','copa':'copas?','escalera-de-jacob':'escalera','espada':'espadas?|cuchillo','estela':'estelas?|pilar(?:es)?','idolo':'idolos?','majano':'majano|monton de piedras','manto':'mantos?','mesa':'mesas?','pozo':'pozos?','saco':'sacos?','sello-y-cordon':'sellos?|cordon','terafin':'terafines?|terafin','tumba':'tumbas?|sepulcros?|sepultura','tunica':'tunicas?','velo':'velos?','yugo':'yugos?','abrevadero':'abrevaderos?|canales de agua','brazalete':'brazaletes?'},
'animales':{'arbol-de-la-ciencia-del-bien-y-del-mal':'arbol del conocimiento del bien y del mal','asno':'asn[oa]s?','arbol-de-la-vida':'arbol de la vida','becerro':'becerr[oa]s?|terner[oa]s?','burro':'burr[oa]s?','cabra':'cabras?|cabrit[oa]s?|machos cabrios','camello':'camell[oa]s?','cardo':'cardos?','carnero':'carneros?','centaurea':'espinos?','cordero':'corder[oa]s?','cuervo':'cuervos?','higuera':'higueras?|higos?','nefilim':'nefilim','olivo':'olivos?|aceitunas?','oveja':'ovejas?','paloma':'palomas?','palomino':'pichon|pichones','querubin':'querubin|querubines','ganado-bovino':'ganado bovino|bueyes|buey|toros?|vacas?|becerr[oa]s?|terner[oa]s?','serpiente':'serpientes?','tortola':'tortolas?','vaca':'vacas?','vid':'vid|vides|parras?','vina':'vinas?','aves-de-rapina':'aves de rapina|aves rapaces|aves de presa','angel-de-jehova':'angel del senor|angel de jehova|angel de dios','angeles':'angeles|angel','tamarisco':'tamariscos?','matorral':'matorrales?|matorral','zarzal':'arbustos?|matorrales?|matorral','serpiente-natural':'serpientes?|viboras?','lentejas':'lentejas?','onagro':'onagros?|asno salvaje|asno montes','asno-montes':'asno montes|asno salvaje','alamo':'alamos?','almendro':'almendros?','caballo':'caballos?','ciervo':'cierv[oa]s?','encina':'encinas?|terebintos?','leon':'leon|leones|leonas?','lobo':'lobos?','mandragora':'mandragoras?','platano-oriental':'platanos? oriental(?:es)?','trigo':'trigo','almendra':'almendras?'}}
HOMONIMOS_TRIBUS={'aser','benjamin','dan','efrain','gad','isacar','juda','levitas','manases','neftali','ruben','simeon','zabulon','israel','israelitas','hebreos','edomitas'}
# Manual evidence for cases already read. It is not approval of any change.
def manual_rows():
    out={}
    def setrow(id,refs,label,reason):
        for ref in refs.split():
            out[(id,'Gn '+ref)]={'clase_preliminar':label,'justificacion':reason}
    setrow('tribus/amorreo','10:16 14:7 14:13 15:16 15:21 48:22','remision_historica','Ruta histórica: no crear cómputo autónomo.')
    setrow('tribus/hebreos','14:13 39:14 39:17 40:15 41:12 43:32','E_remision','H5680 gentilicio explícito; ya corresponde al referente Israelitas; política de remisión pendiente.')
    setrow('tribus/sidonios','10:15 10:19 49:13','C','H6721 fundador o ciudad; H6722 no aparece.')
    setrow('tribus/elamitas','10:22 14:1 14:9','C','H5867 persona o región, no pueblo explícito.')
    setrow('tribus/amalecitas','36:12 36:16','C','Amalec individuo/jefe H6002, no gentilicio.')
    setrow('tribus/moabitas','36:35','C','Moab región, no gentilicio.')
    setrow('tribus/moabitas','19:37','E','Segundo uso H4124 colectivo, BES moabitas.')
    setrow('tribus/amonitas','19:38','E','H5983 colectivo, BES amonitas.')
    setrow('tribus/cananeo','28:1 28:6 28:8','E','H3667 en expresión hijas de Canaán, BES cananeas.')
    setrow('tribus/heteo','10:15','C','Het fundador individual, no gentilicio.')
    setrow('tribus/madianitas','36:35','E','H4080 colectivo, BES madianitas.')
    setrow('tribus/israelitas','32:28 33:20 35:10 35:21 35:22 37:3 37:13 43:6 43:8 43:11 45:28 46:1 46:2 46:29 46:30 47:29 47:31 48:2 48:8 48:10 48:11 48:13 48:14 48:21 49:2 50:2','C','Jacob individual o nombre compuesto; no mención de pueblo.')
    setrow('tribus/israelitas','46:5','D','Original hijos de Israel, BES sus hijos; revisar identificación por nota y contexto.')
    setrow('tribus/israelitas','49:24','D','Título poético Roca de Israel; interpretación individual/colectiva.')
    setrow('animales/almendra','43:11','E','H8247 semilla, BES almendras.')
    setrow('animales/almendro','43:11','C','Fruto, no árbol; remisión Almendra conserva evidencia específica.')
    setrow('animales/asno-montes','16:12','E_remision','H6501, asno salvaje; coordinar Onagro.')
    setrow('animales/becerro','15:9 18:7 18:8','E','H5697a becerra o ben-bāqār, ternero.')
    setrow('animales/burro','12:16 22:3 22:5 24:35 30:43 32:5 34:28 36:24 42:26 42:27 43:18 43:24 44:3 44:13 45:23 47:17 49:14','E_remision','H2543, BES asno(s); sinónimo, no duplicar automáticamente.')
    setrow('animales/carnero','15:9 22:13 31:38 32:14','E','H352a animal, BES carnero(s).')
    setrow('animales/cordero','21:28 21:29 21:30 22:7 22:8','E','H3535 corderas o H7716 cordero según BES.')
    setrow('animales/cordero','30:32 30:33 30:35 30:40','D','H3775 oveja joven; BES ovejas/crías; revisar distinción de ficha.')
    setrow('animales/cordero','21:31 26:33','C','Notas contextuales, sin término cordero en ese versículo.')
    setrow('animales/matorral','22:13','E_remision','H5442; BES arbustos; coordinar ficha principal.')
    setrow('animales/nefilim','6:4','R','H5303, nota 55 identifica término; identidad/etimología reservadas.')
    setrow('animales/nefilim','6:1','C','Contexto de Gn 6:4, no H5303.')
    setrow('animales/palomino','15:9','E','H1469, BES pichón, especie no determinada.')
    setrow('animales/querubin','3:24','E','H3742, BES querubines.')
    setrow('animales/vaca','32:15 41:2 41:3 41:4 41:18 41:19 41:20 41:26 41:27','E','H6510, vacas.')
    setrow('animales/vaca','33:13','E_candidata','H1241 colectivo con lactancia concreta, BES vacas.')
    setrow('animales/vaca','46:32 47:17','D','BES vacas, original bovino colectivo; resolver sexo y ficha principal.')
    setrow('animales/vina','9:20','E','H3754 viña, distinta de vid individual.')
    setrow('objetos/mesa','43:34','C_o_D','H7979 ausente, BES explicita mesa, original porciones de delante de él.')
    setrow('objetos/puerta','24:60','R','H8179; nota 147 recupera puerta de enemigos.')
    setrow('objetos/cabana','33:17','E_o_R','H5521 y nota 203; no topónimo H5523.')
    setrow('objetos/cilicio','37:34','E_o_R','H8242 y nota 220; BES tela áspera.')
    setrow('animales/cabra','37:34','C','Nota 220 habla de material usual, no atestiguado en el versículo.')
    setrow('objetos/arco-iris','9:13 9:14 9:16','E','H7198 en contexto del pacto y arcoíris.')
    setrow('objetos/arco-y-flechas','9:13 9:14 9:16','C','H7198 arcoíris, no arma.')
    setrow('objetos/cilicio','42:25 42:27 42:35','C','H8242 saco contenedor, no tejido de duelo.')
    setrow('objetos/saco','37:34','C','H8242 tejido de duelo, no contenedor.')
    setrow('objetos/baston','30:37 30:38 30:39 30:41','C','H4731 ramas, no bastón.')
    setrow('objetos/cetro','38:18 38:25','C','H4294 bastón personal de Judá, no cetro.')
    setrow('objetos/cetro','49:16 49:28','C','H7626 tribu, no cetro.')
    setrow('objetos/brazalete','24:22 24:30 24:47','E','H6781a brazalete; H5141 nasal separado.')
    setrow('objetos/aretes','24:22 24:30 24:47','D','H5141 anillo nasal, no oreja; comprobar alcance histórico de Aretes.')
    setrow('objetos/anillo','24:22 24:30 24:47','E_candidata','H5141 anillo nasal en BES; distinguir anillo de mano.')
    setrow('objetos/anillo','38:18','D','Sello H2368; forma anular no especificada.')
    setrow('objetos/cisterna','40:15 41:14','C','H953 prisión, no cisterna.')
    setrow('objetos/pozo','37:20 37:22 37:24 37:28 37:29','D','BES pozo, original bôr foso/cisterna; coordinar con ficha Cisterna.')
    setrow('animales/cabra','27:11 27:23','C','H8163a velludo; no cabra.')
    setrow('animales/cabra','37:31','E','H8163b y H5795, BES cabrito.')
    setrow('animales/angeles','32:3 32:6','C','H4397 mensajeros humanos.')
    setrow('animales/serpiente-natural','3:1 3:2 3:4 3:13 3:14','C','H5175 personaje sobrenatural, ficha específica.')
    setrow('animales/serpiente','49:17','C','H5175/H8207 serpiente natural/víbora.')
    setrow('materiales/madera','1:11 1:12 1:29 2:9 2:16 2:17 3:1 3:2 3:3 3:6 3:8 3:11 3:12 3:17 3:22 3:24 18:4 18:8 23:17','C','H6086 árbol vivo, no madera como material.')
    setrow('materiales/madera','40:19','D','H6086 árbol o poste de ejecución, BES árbol.')
    setrow('materiales/mirra','37:25 43:11','D','H3910 ládano probable, BES perfume; no equiparar con H4753 mirra.')
    setrow('materiales/perfume','37:25 43:11','E_candidata','H3910 y H5219 aromáticos; BES distingue especias y perfume; cotejar término concreto.')
    return out
def main():
    old=load('build/hom01/matriz.json')
    corpus=load('build/hom01/corpus.json')
    rules=load('editorial/hom-menciones/hom01c1-lemas.json')
    checked16=load('editorial/hom-menciones/hom01c2-cotejo-16.json')
    base=load('editorial/hom-menciones/hom01-matriz-base.json')
    old_by={f['id']:f for f in old['filas']};base_by={f['id']:f for f in base['filas']}
    vv=corpus['versiculos'];assert len(vv)==1533
    assert len(rules['filas'])==len(old_by)==156 and set(old_by)=={f['id'] for f in rules['filas']}
    assert sum(len(f['pares']) for f in old['filas'])==7202
    assert {f['id'] for f in checked16['filas']}=={f['id'] for f in old['filas'] if not (f['candidatos_hebreo']['codigos_explicitos'] or f['candidatos_hebreo']['codigos_inferidos_no_certificados'])}
    manual=manual_rows(); rows=[]; summary=collections.Counter(); bycat=collections.defaultdict(collections.Counter)
    for f in rules['filas']:
        id=f['id'];cat,slug=id.split('/')
        orig=old_by[id]; earlier=base_by[id]; prior={p['ref']:p for p in orig['pares']}; anchors={p['ref'] for p in earlier['pares']}
        core={x['strong'] for x in f['lemas_nucleo']};cond={x['strong'] for x in f['lemas_condicionados']}
        assert core|cond
        assert slug in PATTERNS[cat],id
        label_re=re.compile(r'(?<!\w)(?:'+PATTERNS[cat][slug]+r')(?!\w)')
        restrictions=f.get('restriccion_corpus',{})
        lexical={}; rejected={}; raw_refs=set(); phrase_count=0
        for ref,v in vv.items():
            chap=sortref(ref)[0];words=v['hebreo'];bes=v['texto_BES']
            hits=[];discarded=[]
            for w in words:
                for strong in sorted({root(c) for c in codes(w)}&(core|cond)):
                    raw_refs.add(ref)
                    if not wordmatch(w,strong,f.get('sublemas',{}).get(strong)):
                        discarded.append({'strong':strong,'palabra':w,'motivo':'sublema excluido'});continue
                    if not filterpass(f,strong,ref,bes):
                        discarded.append({'strong':strong,'palabra':w,'motivo':f.get('filtros_codigo',{}).get(strong,{}).get('motivo','filtro contextual')});continue
                    hits.append({'strong':strong,'palabra':w,'tipo':'nucleo' if strong in core else 'condicionado'})
            ph=[p for c in f.get('construcciones',[]) for p in phrases(words,c)]
            if ph:raw_refs.add(ref)
            allowed=(not restrictions.get('capitulos') or chap in restrictions['capitulos']) and chap not in restrictions.get('excluir_capitulos',[]) and ('versiculos' not in restrictions or ref in restrictions['versiculos']) and (not restrictions.get('requiere_alguno') or any(h['strong'] in restrictions['requiere_alguno'] for h in hits)) and (not restrictions.get('requiere_construccion') or bool(ph))
            if not allowed and (hits or ph):
                discarded.extend({**h,'motivo':'restriccion de referente/sintagma'} for h in hits);hits=[];ph=[]
            if hits or ph:
                lexical[ref]={'hits':hits,'sintagmas':ph,'literal_BES':bool(label_re.search(norm(bes)))}
                phrase_count+=len(ph)
            if discarded:rejected[ref]=discarded
        active=anchors|set(lexical)|set(f.get('pasajes_contexto',[]))|{p['ref'] for p in orig['pares'] if p.get('retornos_HTML')}|{ref for (mid,ref) in manual if mid==id}
        # Preserve academic-only and broad automatic evidence in separate layers. No data are deleted.
        audit=[]
        for ref,p in prior.items():
            if ref not in active:
                audit.append({'ref':ref,'fuentes_anteriores':p['fuentes_candidatura'],'lemas_automaticos':p.get('lemas_candidatos_presentes',[]),'motivo':'fuera de cola prioritaria: no concordancia curada, ni ancla, ni retorno HTML; evidencia conservada','literal_BES_previo':'nombre_literal_BES' in p['fuentes_candidatura']})
        pairs=[]
        for ref in sorted(active,key=sortref):
            assert ref in vv,(id,ref)
            v=vv[ref]; p=prior.get(ref,{}); l=lexical.get(ref,{'hits':[],'sintagmas':[],'literal_BES':bool(label_re.search(norm(v['texto_BES'])))})
            notes=[{'nota':int(n),'texto':corpus['notas'][str(n)]['texto']} for n in v['notas']]
            manual_label=manual.get((id,ref))
            if manual_label:status=manual_label['clase_preliminar'];reason=manual_label['justificacion']
            elif f.get('solo_remision_historica'):status='remision_historica';reason='Sin cómputo autónomo.'
            elif ref in rejected and not l['hits'] and not l['sintagmas']:status='contextual_o_discutida';reason='Homónimo o sentido rechazado en concordancia; comprobar documento y referente antes de proponer.'
            elif l['hits'] or l['sintagmas']:
                if cat=='tribus' and slug in HOMONIMOS_TRIBUS:status='D_colectivo_o_proyeccion';reason='Nombre compartido; decisión editorial por referente colectivo/proyección.'
                elif f['remision']:status='D_remision';reason='Concordancia; política de atribución sin duplicación pendiente.'
                elif l['literal_BES'] and (any(h['tipo']=='nucleo' for h in l['hits']) or l['sintagmas']):status='E_candidata';reason='Coincidencia de lema seleccionado y denominación BES; verificar acepción e identidad.'
                else:status='D_o_R';reason='Lema pertinente o sintagma condicionado; verificar sentido, paráfrasis BES y nota explícita.'
            else:status='C_o_D';reason='Evidencia documental sin lema seleccionado en este versículo; revisar paráfrasis y referencias.'
            pairs.append({'ref':ref,'ref_MT':v['ref_MT'],'BES':v['texto_BES'],'escena':v['escena'],'historica':p.get('historica',False),'entradas_HTML':p.get('entradas_HTML',[]),'retornos_HTML':p.get('retornos_HTML',[]),'retornos_catalogo':p.get('retornos',[]),'notas':notes,'fuentes_anteriores':p.get('fuentes_candidatura',[]),'concordancia':l,'homonimos_filtrados':rejected.get(ref,[]),'clasificacion_preliminar':status,'justificacion':reason,'aprobacion_pendiente':True})
        data={'id':id,'nombre':f['nombre'],'principal':f['principal'],'remision':f['remision'],'criterio':f['criterio'],'lemas_nucleo':f['lemas_nucleo'],'lemas_condicionados':f['lemas_condicionados'],'construcciones':f.get('construcciones',[]),'filtros_codigo':f.get('filtros_codigo',{}),'sublemas':f.get('sublemas',{}),'restriccion_corpus':restrictions,'semillas_automaticas_anteriores':orig['candidatos_hebreo'],'referencias_HTML':orig['referencias_HTML'],'referencias_catalogo':orig['referencias_catalogo'],'referencias_no_expandidas':orig['referencias_no_expandidas'],'complejas':orig['complejas'],'extragenesicas':orig['extragenesicas'],'pares':pairs,'evidencia_no_prioritaria':audit,'rechazos_concordancia':[{'ref':ref,'BES':vv[ref]['texto_BES'],'palabras':v} for ref,v in sorted(rejected.items(),key=lambda x:sortref(x[0]))],'concordancia_curada_refs':sorted(lexical,key=sortref),'estado':'cotejo_lexicografico_individual_hecho_decisiones_por_versiculo_pendientes'}
        rows.append(data)
        metrics={'registros':1,'pares_base':len(anchors),'ampliada_anterior':len(prior),'concordancia_curada':len(lexical),'pares_activos':len(pairs),'pares_anteriores_no_prioritarios':len(audit),'pares_anteriores_conservados':len(set(prior)&active),'pares_nuevos':len(active-set(prior)),'parejas_con_homonimos_filtrados':len(rejected),'construcciones_ocurrencias':phrase_count,'sin_concordancia_curada':int(not lexical),'manuales':sum((id,p['ref']) in manual for p in pairs)}
        summary.update(metrics);bycat[cat].update(metrics)
        print('HOM01C FICHA',id,len(lexical),len(pairs),len(audit),len(rejected),flush=True)
        assert anchors<=active and len(pairs)==len({p['ref'] for p in pairs})
        assert set(prior)==(set(prior)&active)|{p['ref'] for p in audit}
    assert summary['registros']==156 and summary['pares_base']==861
    assert summary['ampliada_anterior']==summary['pares_anteriores_conservados']+summary['pares_anteriores_no_prioritarios']
    assert summary['pares_activos']==summary['pares_anteriores_conservados']+summary['pares_nuevos']
    statuses=collections.Counter(p['clasificacion_preliminar'] for f in rows for p in f['pares'])
    report={'fase':'HOM-01c','estado':'cotejo_lexicografico_y_depuracion_completados_propuestas_semanticas_pendientes','totales':dict(summary),'por_categoria':{k:dict(v) for k,v in bycat.items()},'clasificaciones_preliminares':dict(statuses),'sin_concordancia_curada':[f['id'] for f in rows if not f['concordancia_curada_refs']],'fichas_previamente_sin_semillas':len(checked16['filas']),'fuentes':rules['fuentes'],'controles':{'base_861_preservada':True,'cobertura_156':True,'sin_duplicados_por_ficha_versiculo':True,'particion_7202_completa':True,'numeracion_MT_preservada':True,'sin_modificacion_operativa':True},'limites':['E/R y D/C son valoraciones preliminares, no aprobación de nuevas menciones. La evidencia lexicográfica se ha cotejado por ficha; las decisiones exhaustivas de acepción, referencias abreviadas y remisiones se harán por categoría HOM-02–05.','Las coincidencias no prioritarias siguen conservadas para detectar omisiones o paráfrasis; no son bajas de menciones.','Las reglas semánticas específicas y los 16 casos se han leído individualmente; la correspondencia automática BES no sustituye la lectura contextual.']}
    save('resumen.json',report)
    for cat in PATTERNS:save(cat+'.json',{'resumen':dict(bycat[cat]),'filas':[x for x in rows if x['id'].startswith(cat+'/')]})
    save('matriz-depurada.json',{'resumen':report,'filas':rows})
    print('HOM01C SUMMARY',json.dumps(report,ensure_ascii=False),flush=True)
    assert not subprocess.check_output(['git','diff','--','docs','data','assets'],cwd=R)
if __name__=='__main__':main()
