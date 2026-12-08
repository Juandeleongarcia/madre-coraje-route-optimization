"""Revisa artefactos vigentes sin reentrenar ni volver a simular."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from madre_coraje.io_data import load_data,verify_originals,write_json
from madre_coraje.route_validator import validate_route
from madre_coraje.economics import sensitivity

def main():
    inv,hist,dist=load_data();integrity=verify_originals()
    app=json.loads((ROOT/'outputs/results.json').read_text(encoding='utf-8'))
    routes={k:validate_route(v,inv,dist,raise_on_error=True) for k,v in app['routes'].items()}
    annual=app['annual'];a=annual['by_policy']['S1'];b=annual['by_policy']['S2']
    s=sensitivity(annual)
    old=app['sensitivity'];s.update({k:v for k,v in old.items() if k.endswith('_reoptimized')})
    diff_hours=b['hours']-a['hours']
    other=b['transport_cost']-a['transport_cost']+b['overflow_cost']-a['overflow_cost']
    s['driver_grid']=[{'eur_hour':c,'net_saving':other+c*diff_hours-4914} for c in [15,21,30,35,s['driver_hour_break_even'],50]]
    op_fixed=b['transport_cost']+b['driver_cost']-a['transport_cost']-a['driver_cost']
    diff_ep=b['overflow_cost']-a['overflow_cost']
    s['overflow_grid']=[{'multiplier':x,'net_saving':op_fixed+x*diff_ep-4914} for x in [.5,1,2,3,s['overflow_multiplier_break_even']]]
    s['monthly_grid']=[{'eur_month':m,'net_saving':annual['operating_saving']-90*(33+12*m)} for m in [0,.9,1.8,3.6]]
    s['final_conclusion']='Robusta en coste horario15–35€/h, coste de episodio0,5–3×base y cuota mensual0–3,60€. Umbrales teóricos: instalación38,95€, conductor46,34€/h o episodios7,81×base. Políticas fijas; no son ofertas de mercado.'
    app['sensitivity']=s
    for path in ['outputs/sensitivity.json']:write_json(ROOT/path,s)
    for path in ['outputs/results.json','frontend/data/app.json']:write_json(ROOT/path,app)
    metrics=app['predictive']['metrics'];sel=app['predictive']['selected_model'];g=[m for m in metrics if m['model']==sel]
    tp=sum(m['tp'] for m in g);fp=sum(m['fp'] for m in g);fn=sum(m['fn'] for m in g);tn=sum(m['tn'] for m in g)
    report={'originals':integrity,'routes':routes,'selected_model':sel,'pooled_confusion':{'TP':tp,'FP':fp,'FN':fn,'TN':tn,'recall':tp/(tp+fn),'precision':tp/(tp+fp),'f1':2*tp/(2*tp+fp+fn)},
      'sensitivity':s['final_conclusion'],'correction':'Bandera reasonable_price_crossing corregida: el cruce positivo no implica variación moderada.',
      'rank_first_10':[r['id'] for r in annual['ranking'][:10]],'n_ranked':len(annual['ranking']),
      'models_retrained':False,'annual_resimulated':False,'source_original_template_sha256':None}
    write_json(ROOT/'outputs/final_audit.json',report)
    print(json.dumps({k:v for k,v in report.items() if k!='routes'},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
