"""Verificar el expediente de RL-04d sin repetir la captura de Chromium."""
from audit_rl04c import ROOT, RL, EVIDENCE, CAT, read, blob, check, keyed
from audit_rl04_index import plan


def validate():
    protocol = read(RL/"rl04a4-protocolo-revision-individual.json")
    c, d = protocol["subfases"][2:4]
    check((c["id"],d["id"])==("RL-04c","RL-04d"),"orden de trabajo")
    check(plan() == read(RL/"rl04c-indice-candidato.json"), "índice")
    data = read(RL/"rl04d-propuestas.json")
    inputs = data['fuentes'] + data['decision_lectura']['archivos']
    inputs += c['avance']['expediente'] + [c['avance']['lectura'],d['avance']['lectura'],d['avance']['informe']]
    for obj in inputs:
        check(blob(obj['path'])==obj['sha'],obj['path'])
    check(blob(c['avance']['informe'])==c['avance']['sha'], "propuestas de ficha")
    check(not data['publicacion'] and not protocol['publicacion'], "candidato")
    rows = keyed(data['registros'])
    original = keyed(read(CAT))
    planned = keyed(read(EVIDENCE/'catalogo-candidato.json'))
    expected = [(i,f"{group['id']}.{n}") for group in d['lotes'] for n,i in enumerate(group['mapas'],1)]
    check([(i,x['propuesta']) for i,x in rows.items()]==expected and
          rows.keys()==original.keys()==planned.keys() and len(rows)==26, "lotes")
    for i, row in rows.items():
        check(row['archivo']['sha']==blob(row['archivo']['path']) and
              row['sha_escena']==blob(ROOT/'docs/genesis'/row['escena']/'index.html'),i,"originales")
        check(row['observacion'] and row['ajuste_propuesto'] and row['estado']=='propuesta_pendiente',
              i,"revisión")
        check(row['asociaciones_candidatas']==[dict(indice=l['index'],rotulo=l['label'],destinos=l['entries'])
              for l in planned[i]['labels']] and row['contextos']==planned[i].get('contextos',[]),i,"asociaciones")
        check(row['rotulos_base']==len(original[i]['labels']) and
              row['rotulos_candidatos']==len(planned[i]['labels']),i,"recuento")
        if row['formato']=='webp':
            check(all('px' not in x for x in row['mediciones_base'].values()),i,"texto incrustado")
        else:
            check(all(x['rotulos']==row['rotulos_base'] for x in row['mediciones_base'].values()),i,"SVG")
    svg = sum(len(m['labels']) for m in planned.values() if m.get('kind')!='raster')
    raster = sum(len(m['labels']) for m in planned.values() if m.get('kind')=='raster')
    context = sum(len(m.get('contextos',[])) for m in planned.values())
    check((svg,raster,context)==(143,31,1), "opciones")
    check([l['label'] for l in planned['promesas']['labels'] if l['index'] in (9,10)] ==
          ['Brazo oriental','del Nilo'],"rótulo partido")
    results = data["prototipo"]["resultados"]
    check([r['ancho'] for r in results]==[320,390,1440] and data['prototipo']['conclusion']=='success',
          "pruebas")
    selections = 0
    for result in results:
        w = str(result['ancho'])
        baseline = data['prueba_base']['control'][w]
        measures = [x['mediciones_base'][w] for x in rows.values()]
        check(sum(m.get('menos_12',0) for m in measures)==baseline['menos_de_12_px'] and
              all(m['zoom']==8 and m['desborde']==0 for m in measures) and
              sum(len(m.get('solapes',[])) for m in measures)==baseline['cajas_intersectadas_pares'],w)
        check(result["rotulos"]==svg and result['svg']==svg-1 and result['ilustrados']==raster and
              result['contextos']==context and result['pequenos']==0 and result['minimo_svg']>=16, w)
        selections += result['svg'] + result['ilustrados'] + result['contextos']
    check(selections==data['prototipo']['selecciones']==522, "selector")
    print(f"{len(rows)} mapas, {len(results)*len(rows)} vistas iniciales y {selections} selecciones documentadas")


if __name__=="__main__":
    validate()
