"""Reúne lo que RL-05 debe cotejar. No aplica altas, bajas ni enlaces."""
from collections import defaultdict
import json
from build_rl04f import ROOT, RL, FOLDER, key, read, blob, check


def prepare(files=blob):
    consolidated=RL/'rl03n4-candidato-consolidado.json'
    reviewed=read(consolidated)
    refs=key(reviewed['registros'])
    merged=key(read(FOLDER/'integracion.json')['registros'])
    check(merged.keys()==refs.keys(),'censo')
    incidence=[issue for field in ('incidencias','incidencias_transversales_heredadas','incidencias_lotes')
               for issue in reviewed[field] if 'RL05' in issue['estado']]
    checklist,targets,unresolved={},defaultdict(list),{}
    internal=set()
    units=supports=0
    for i,r in refs.items():
        src=ROOT/r['redaccion']['archivo']
        check(blob(src)==r['redaccion']['sha']==merged[i]['fuente'],i)
        sheet=read(src)
        item,=[rec for rec in sheet.get('registros',[sheet]) if rec.get('id_ficha',rec.get('id'))==i]
        citations=item['referencias']
        check(citations['menciones_BES']==r['menciones_BES']==merged[i]['menciones_base_RL05'],i)
        for ref in citations['menciones_BES']:
            checklist.setdefault(ref,[]).append(i)
        supports+=sum(len(citations.get(k,[])) for k in ('apoyo','apoyo_Genesis','apoyo_externo'))
        units+=len(item['matriz_trazabilidad'])
        outgoing=item['relaciones_candidatas']
        check(len(set(outgoing))==len(outgoing) and i not in outgoing,i)
        check(set(outgoing)-set(refs)==set(r['relaciones_transversales_por_cotejar']),i,'relaciones')
        if item.get('relaciones_no_resueltas'):
            unresolved[i]=item['relaciones_no_resueltas']
        for target in outgoing:
            if target in refs:
                internal.add((i,target))
            else:
                targets[target].append(i)
    candidates=[]
    annotated='onomastico/eliezer (ID por cotejar RL-05)'
    check(targets[annotated]==['lugares/damasco'],'anotación de trabajo')
    for raw,origins in sorted(targets.items()):
        route='onomastico/eliezer' if raw==annotated else raw
        path=ROOT/'docs/apendices'/route/'index.html'
        check(path.resolve().is_relative_to(ROOT/'docs/apendices'),route)
        candidates.append(dict(origenes=origins,destino_fuente=raw,ruta_candidata=route,sha_html=files(path)))
    unpaired=sorted([a,b] for a,b in internal if (b,a) not in internal)
    paired=sorted([a,b] for a,b in internal if a<b and (b,a) in internal)
    check(len(internal)==len(paired)*2+len(unpaired),'direcciones')
    grouped=dict(sorted(checklist.items(),key=lambda item:tuple(map(int,item[0][3:].split(':')))))
    cave=refs['lugares/cueva-de-macpela']
    check(cave['menciones_BES']==[] and cave['contextuales_pendientes_RL02']==['Gn 50:5']
          and refs['lugares/rehoboot']['menciones_BES']==['Gn 10:11'],'reservas')
    stats=dict(fichas=len(refs),unidades=units,pares_ficha_versiculo=sum(map(len,grouped.values())),
               versiculos=len(grouped),entradas_de_apoyo=supports,relaciones_internas=len(internal),
               pares_reciprocos=len(paired),direcciones_sin_inversa=len(unpaired),
               transversales=sum(map(len,targets.values())),destinos=len(candidates),
               entradas_sin_resolver=sum(map(len,unresolved.values())),
               candidatas_cueva=len(cave['pendientes_menciones_RL02']),incidencias_heredadas=len(incidence))
    check(list(stats.values())==[106,893,379,259,489,480,174,132,52,38,20,10,9],stats)
    return dict(estado='entrada_para_cotejo_RL05',publicacion=False,
                origen=consolidated.name,sha=blob(consolidated),control=stats,
                alcance='Los conteos conservan las listas de origen. Una entrada de apoyo puede agrupar varias citas. La existencia de una página no resuelve el homónimo ni implica aprobar el enlace. Las relaciones sin inversa requieren criterio editorial.',
                reservas=dict(cueva=cave['pendientes_menciones_RL02'],contexto_cueva=['Gn 50:5'],
                    rehobot_ir='Gn 10:11 figura una vez como R proyectada en la nota de «amplias calles». Cotejar numeración y anclaje.',
                    rehobot_pozo='Comprobar la identificación geográfica de la lámina de Isaac frente a Gn 26:22. No confundir los tres Rehobot.',
                    damasco='Retener la anotación original fuera de la URL. La ficha de Eliezer de Damasco contiene Gn 15:2-3.',
                    egipto='Conservar la excepción editorial hasta Éxodo y las dos vueltas en el módulo externo.'),
                incidencias=incidence,por_versiculo=grouped,destinos_externos=candidates,
                relaciones_reciprocas=paired,relaciones_unidireccionales=unpaired,
                pendientes_de_identificacion=unresolved)


if __name__=='__main__':
    data=prepare()
    check(read(FOLDER/'entrega-rl05.json')==data,'La base de cotejo ha cambiado')
    print(json.dumps(data['control'],ensure_ascii=False))
