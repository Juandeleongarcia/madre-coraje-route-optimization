"""Pipeline técnico. Entradas originales inmutables, salidas calculadas y selladas."""
from pathlib import Path
import argparse,hashlib,importlib.metadata,json,pickle,platform,sys,time,os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from madre_coraje.io_data import load_data,verify_originals,data_quality,write_json,records,sha256
from madre_coraje.prediction import run_models
from madre_coraje.routing import solve_routes,clock,exact_small_tour
from madre_coraje.route_validator import validate_route
from madre_coraje.history import historical_diagnosis

def export_sheet(route):
    rows=[]
    for trip in route['trips']:
        rows.append({'viaje':trip['index'],'evento':'SALIDA BASE','orden':0,'id':'BASE','barrio':'Guadalcacín','hora':clock(trip['start_min']),'kg_esperados':None,'motivo':''})
        for stop in trip['stops']:
            rows.append({'viaje':trip['index'],'evento':'RECOGIDA','orden':stop['order'],'id':stop['id'],'barrio':stop['barrio'],'hora':clock(stop['arrival_min']),'fin_servicio':clock(stop['service_end_min']),'kg_esperados':stop['kg_expected'],'motivo':''})
        rows.append({'viaje':trip['index'],'evento':'RETORNO Y DESCARGA','orden':len(trip['stops'])+1,'id':'BASE','barrio':'Guadalcacín','hora':clock(trip['return_min']),'fin_servicio':clock(trip['end_min']),'kg_esperados':trip['kg_expected'],'motivo':''})
    for c in route['containers']:
        if not c['served']:rows.append({'viaje':None,'evento':'APLAZADO','orden':None,'id':c['id'],'barrio':c['barrio'],'hora':None,'kg_esperados':c['kg_expected'],'motivo':c['defer_reason']})
    path=ROOT/'outputs/route_sheets'/f"{route['scenario']}_{route['waste']}.csv";path.parent.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows).to_csv(path,index=False,encoding='utf-8-sig',float_format='%.4f')

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--all',action='store_true');parser.add_argument('--cached',action='store_true',help='Reutiliza modelos/validación propios congelados')
    parser.add_argument('--s2-only',action='store_true',help='Predicciones y rutas S2 sin abrir sensores')
    parser.add_argument('--replicas',type=int,default=3);parser.add_argument('--skip-annual',action='store_true',help='Reutiliza año ya calculado; no cambia políticas')
    args=parser.parse_args();started=time.perf_counter()
    for folder in ['outputs/validation','outputs/planning','outputs/annual','outputs/figures','models','data/processed','frontend/data']: (ROOT/folder).mkdir(parents=True,exist_ok=True)
    integrity=verify_originals(include_sensors=not args.s2_only)
    inv,hist,dist=load_data();quality=data_quality(inv,hist,dist)
    write_json(ROOT/'outputs/data_quality.json',quality)
    print('1/7 · Modelos y validación temporal',flush=True)
    cache=ROOT/'models/fitted.pkl'
    if args.cached and cache.exists():result=pickle.loads(cache.read_bytes())
    else:
        result=run_models(inv,hist,ROOT)
        cache.write_bytes(pickle.dumps(result,protocol=5))
    print('2/7 · Dos rutas S2 y congelación antes de sensores',flush=True)
    routes={};reports={}
    for waste in ['TEX','ACE']:
        key='S2_'+waste;routes[key]=solve_routes(result['predictions'],inv,dist,'S2',waste)
        reports[key]=validate_route(routes[key],inv,dist,raise_on_error=True)
        write_json(ROOT/'outputs/planning'/f'{key}.json',routes[key]);export_sheet(routes[key])
    write_json(ROOT/'outputs/planning/S2_predictions.json',result['predictions'])
    seal={name:sha256(ROOT/name) for name in ['outputs/planning/S2_TEX.json','outputs/planning/S2_ACE.json','outputs/planning/S2_predictions.json','models/baseline.json','models/gamma.json']}
    write_json(ROOT/'outputs/planning/S2_frozen.json',{'hashes':seal,'cutoff':'2026-08-31','emission':'2026-11-23 06:00 Europe/Madrid','sensors_read':False})
    if args.s2_only:
        print('S2 finalizado sin leer sensores.',flush=True);return
    # Imports/lectura de sensor solo tras sellar decisiones y parámetros S2.
    from madre_coraje.sensor_state import build_sensor_states
    from madre_coraje.economics import compare_sensors,common_day_comparison,sensitivity
    from madre_coraje.simulation import candidate_ranking,run_annual
    print('3/7 · S1 y contraste independiente',flush=True)
    sensors=pd.read_csv(ROOT/'data/raw/lecturas_sensores.csv',parse_dates=['fecha_hora'])
    s1=build_sensor_states(inv,hist,sensors,result['predictions'])
    write_json(ROOT/'outputs/planning/S1_states.json',s1)
    for waste in ['TEX','ACE']:
        key='S1_'+waste;routes[key]=solve_routes(s1,inv,dist,'S1',waste)
        reports[key]=validate_route(routes[key],inv,dist,raise_on_error=True)
        write_json(ROOT/'outputs/planning'/f'{key}.json',routes[key]);export_sheet(routes[key])
    contrast=compare_sensors(result['predictions'],sensors,routes)
    comparison=common_day_comparison(routes,s1)
    write_json(ROOT/'outputs/comparison_sensor.json',contrast);write_json(ROOT/'outputs/comparison_day.json',comparison)
    assert all(sha256(ROOT/name)==digest for name,digest in seal.items()),'S2 cambiado después de sensores'
    write_json(ROOT/'outputs/route_validation.json',reports)
    print('4/7 · Reconstrucción histórica 2025',flush=True)
    historical=historical_diagnosis(inv,hist,dist);write_json(ROOT/'outputs/historical_2025.json',historical)
    rank=candidate_ranking(inv,result['predictions'],contrast)
    print('5/7 · Año tipo emparejado',flush=True)
    if args.skip_annual:
        annual=json.loads((ROOT/'outputs/annual/summary.json').read_text(encoding='utf-8'))
    else:annual=run_annual(inv,dist,result,s1,rank,ROOT,replicas=max(1,args.replicas))
    sens=sensitivity(annual)
    from madre_coraje.risk_sensitivity import run_risk_sensitivity
    from madre_coraje.capacity_sensitivity import run_capacity_sensitivity
    sens['risk_reoptimized']=run_risk_sensitivity(inv,dist,result,s1,ROOT)
    sens['capacity_reoptimized']=run_capacity_sensitivity(inv,dist,result,s1,ROOT)
    write_json(ROOT/'outputs/sensitivity.json',sens)
    flat=[]
    for family,bytype in result['validation']['metrics'].items():
        for waste,m in bytype.items():flat.append({'model':family,'waste':waste,**m,**m['alerts'],'n':m['n'],
          'coverage':m['interval_90_coverage_non_censored_proxy'],'brier':m['brier_visit_overflow']})
    validation_records=[]
    for family,recs in result['validation_records'].items():
        for r in recs:validation_records.append({**r,'model':family})
    predictive={'selected_model':result['selected_model'],'metrics':flat,'validation':result['validation'],
      'predictions':validation_records,'target_predictions':result['predictions'],'sensor_comparison':contrast}
    manifest={'schema_version':1,'project':'Madre Coraje · proyecto académico UAX','operation_date':'2026-11-23',
      'cutoff':'2026-08-31','seed':20261123,'original_hashes':integrity,'elapsed_seconds':time.perf_counter()-started,
      'versions':{n:importlib.metadata.version(n) for n in ['numpy','pandas','scipy','matplotlib','pytest']},'python':platform.python_version(),
      'method':'Heurística factible con capacidad robusta; sin certificado de optimalidad',
      'selected_model':result['selected_model'],'sensor_cost_annual':4914,'simulated':True}
    app={'metadata':manifest,'inventory':records(inv),'routes':routes,'historical':historical,
      'predictive':predictive,'comparison':comparison,'annual':annual,'sensitivity':sens}
    print('6/7 · Exportación, figuras y documentación',flush=True)
    write_json(ROOT/'outputs/results.json',app);write_json(ROOT/'frontend/data/app.json',app)
    write_json(ROOT/'outputs/run_manifest.json',manifest)
    for key in routes:
        dest=ROOT/'frontend/data'/f'{key}.csv';dest.write_bytes((ROOT/'outputs/route_sheets'/f'{key}.csv').read_bytes())
    from madre_coraje.reporting import generate_figures,generate_documents
    generate_figures(app,ROOT);generate_documents(app,ROOT)
    verify_originals()
    print('7/7 · Pipeline completo. Cuatro rutas válidas; resultados y aplicación actualizados.',flush=True)
    print(json.dumps({k:v['summary'] for k,v in routes.items()},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
