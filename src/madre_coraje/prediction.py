"""Entrenamiento/selección/estado S2. Funciona con sensores inaccesibles."""
from __future__ import annotations

import json
from pathlib import Path
import time
import numpy as np
import pandas as pd
from scipy.special import gammaincc
from scipy.stats import gamma

from .accumulation import GammaModel,fit_gamma,physical_mean
from .validation import prediction_records,choose_alpha,evaluate

CUTOFF=pd.Timestamp('2026-08-31')
TARGET=pd.Timestamp('2026-11-23 06:00')


def save_json(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')


def target_states(models,inventory,history,alpha,target=TARGET):
    output=[]
    past=history[pd.to_datetime(history.fecha)<pd.Timestamp(target)]
    latest=past.groupby('id').fecha.max()
    for row in inventory[inventory.tipo!='BASE'].sort_values('id').itertuples():
        model=models[row.tipo];start=pd.Timestamp(latest.get(row.id,row.fecha_alta)).normalize()+pd.Timedelta(hours=6)
        capacity=float(row.capacidad_kg);now=pd.Timestamp(target)
        next_day=now.normalize()+pd.Timedelta(days=2 if row.tipo=='TEX' else 7,hours=8)
        mean=float(model.cumulative_mean([row.id],[start],[now])[0]);shape=max(mean/model.theta,1e-8)
        future_mean=float(model.cumulative_mean([row.id],[start],[next_day])[0])
        kg=float(physical_mean(mean,model.theta,capacity));rate=float(model.daily_mean([row.id],[now.normalize()])[0,0])
        output.append({'id':row.id,'tipo':row.tipo,'capacity_kg':capacity,'capacidad_kg':capacity,
                       'level_pct':100*kg/capacity,'kg_expected':kg,'rate_kg_day':rate,
                       'rate_sd':float(np.sqrt(model.theta*rate)),
                       'kg_p05':float(min(capacity,gamma.ppf(.05,a=shape,scale=model.theta))),
                       'kg_p95':float(min(capacity,gamma.ppf(.95,a=shape,scale=model.theta))),
                       'p_current':float(gammaincc(shape,capacity/model.theta)),
                       'p_defer':float(gammaincc(max(future_mean/model.theta,1e-8),capacity/model.theta)),
                       'days_to_full':max((capacity-mean)/max(rate,1e-6),0.),
                       'demand_expected':mean,'demand_p05':float(gamma.ppf(.05,a=shape,scale=model.theta)),
                       'demand_p95':float(gamma.ppf(.95,a=shape,scale=model.theta)),
                       'origin':'estimado','last_empty':str(start),'age_days':(now-start).total_seconds()/86400,
                       'gamma_shape':shape,'gamma_scale':model.theta,'alpha':float(alpha[row.tipo]),
                       'horizon_days':(next_day-now).total_seconds()/86400,
                       'next_opportunity':str(next_day),'emitted_at':str(now),
                       'new_container':row.id not in model.ids,'model':'Gamma estacional' if model.advanced else 'Baseline censurado'})
    return output


def run_models(inventory,history,root,quick=False):
    root=Path(root);started=time.perf_counter();h=history.copy();h['fecha']=pd.to_datetime(h.fecha)
    (root/'outputs/validation').mkdir(parents=True,exist_ok=True)
    train=h[h.fecha<=CUTOFF].copy();holdout=h[h.fecha>CUTOFF].copy()
    if len(train)!=3262 or len(holdout)!=427:raise ValueError('Split temporal original no coincide')
    internal={'baseline':[],'gamma':[]};fits=[]
    folds=[('2025-08-31','2025-12-31'),('2025-12-31','2026-04-30'),('2026-04-30','2026-08-31')]
    for cutoff,end in folds:
        past=train[train.fecha<=cutoff];future=train[(train.fecha>cutoff)&(train.fecha<=end)]
        for family in ['baseline','gamma']:
            models={typ:fit_gamma(inventory,past,typ,advanced=family=='gamma') for typ in ['TEX','ACE']}
            recs=prediction_records(models,inventory,future)
            for record in recs:record['training_cutoff']=cutoff
            internal[family].extend(recs)
            fits.append({'fold_cutoff':cutoff,'fold_end':end,'family':family,
                         'n_evaluation':len(future),'fits':{t:m.fit_info for t,m in models.items()}})
    scores={}
    # Selección por MAE físico no censurado de predicciones estrictamente fuera de muestra internas.
    for family,recs in internal.items():
        valid=[r for r in recs if not r['censored'] and r['observed_kg'] is not None]
        scores[family]=float(np.mean([abs(r['predicted_kg']-min(max(r['observed_kg'],0),r['capacity_kg'])) for r in valid]))
    selected=min(scores,key=scores.get)
    alpha,alpha_info=choose_alpha(internal[selected],internal['baseline'])
    models={};validation={};all_records={}
    for family in ['baseline','gamma']:
        models[family]={typ:fit_gamma(inventory,train,typ,advanced=family=='gamma') for typ in ['TEX','ACE']}
        recs=prediction_records(models[family],inventory,holdout)
        all_records[family]=recs;validation[family]=evaluate(recs,alpha)
        save_json(root/'models'/f'{family}.json',{t:m.export() for t,m in models[family].items()})
        flat=pd.DataFrame(recs).drop(columns=['alert_dates','alert_risks'])
        flat.to_csv(root/'outputs/validation'/f'{family}_predictions.csv',index=False,encoding='utf-8-sig')
        alerts=[]
        for rec in recs:
            dates=[d for d,p in zip(rec['alert_dates'],rec['alert_risks']) if p>=alpha[rec['tipo']]]
            alerts.append({'id':rec['id'],'tipo':rec['tipo'],'visit':rec['fecha'],'p_alert':rec['alert_probability'],
                           'alpha':alpha[rec['tipo']],'alert':bool(dates),'first_alert':dates[0] if dates else None,
                           'censored_observed':rec['censored'],'lead_days':(pd.Timestamp(rec['fecha'])-pd.Timestamp(dates[0])).days if dates else None})
        pd.DataFrame(alerts).to_csv(root/'outputs/validation'/f'{family}_alerts.csv',index=False,encoding='utf-8-sig')
    summary={'selected_model':selected,'selected_by':'MAE físico no censurado fuera de muestra en 3 folds internos',
             'internal_mae':scores,'alpha':alpha,'alpha_details':alpha_info,'folds':fits,
             'train_n':len(train),'holdout_n':len(holdout),'train_cutoff':str(CUTOFF.date()),
             'holdout_start':str(holdout.fecha.min().date()),'holdout_end':str(holdout.fecha.max().date()),
             'metrics':validation,'final_fits':{f:{t:m.fit_info for t,m in ms.items()} for f,ms in models.items()},
             'elapsed_seconds':time.perf_counter()-started,
             'uncertainty':'Gamma condicional; no bootstrap de parámetros; cold start usa efecto individual cero del grupo',
             'limitations':['Eventos cortos no se identifican por separado; barrio omitido por confusión con identidad.',
                            'Verano escolar proxy julio/agosto; enero proxy post Navidad en ACE.',
                            'No coeficiente libre de fines de semana, exposición casi constante.',
                            'Intervalos condicionales de proceso, no cobertura garantizada de demanda latente censurada.',
                            'Alerta anticipa episodio observado en visita, no su instante exacto de inicio.']}
    predictions=target_states(models[selected],inventory,h,alpha)
    save_json(root/'outputs/validation/metrics.json',summary)
    save_json(root/'outputs/validation/target_predictions.json',predictions)
    pd.DataFrame(internal[selected]).drop(columns=['alert_dates','alert_risks']).to_csv(root/'outputs/validation/internal_predictions.csv',index=False,encoding='utf-8-sig')
    ids=inventory[inventory.tipo!='BASE'].id.tolist()
    dates=pd.date_range('2026-01-01','2026-12-31');daily=np.zeros((len(dates),len(ids)))
    for typ,model in models[selected].items():
        ix=[j for j,i in enumerate(ids) if model.metadata.get(i) is not None]
        daily[:,ix]=model.daily_mean([ids[j] for j in ix],dates)
    return {'selected_model':selected,'models':models,'validation':summary,'predictions':predictions,
            'daily_rates':daily,'daily_ids':ids,'theta':{t:m.theta for t,m in models[selected].items()},
            'alpha':alpha,'internal_selection':scores,'validation_records':all_records}
