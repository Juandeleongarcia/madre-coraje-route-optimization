"""Evaluación cronológica. Etiquetas posteriores jamás alimentan el ajuste."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.special import gammainc, gammaincc
from scipy.stats import gamma

from .accumulation import physical_mean


def prediction_records(models, inventory, history):
    inv=inventory.set_index('id')
    output=[]
    for row in history.itertuples():
        model=models[row.tipo];capacity=float(inv.loc[row.id,'capacidad_kg'])
        end=pd.Timestamp(row.fecha);start=end-pd.Timedelta(days=int(row.dias_desde_ultima))
        mean=float(model.cumulative_mean([row.id],[start],[end])[0]);shape=max(mean/model.theta,1e-8)
        physical=float(physical_mean(mean,model.theta,capacity))
        median=float(min(capacity,gamma.ppf(.5,a=shape,scale=model.theta)))
        lower=float(min(capacity,gamma.ppf(.05,a=shape,scale=model.theta)))
        upper=float(min(capacity,gamma.ppf(.95,a=shape,scale=model.theta)))
        probability=float(gammaincc(shape,capacity/model.theta))
        # Alertas emitidas en oportunidades reales antes de la visita, con >=1 día.
        # Horizonte nominal conocido; si la ronda nominal ya pasó, próxima oportunidad dinámica.
        probabilities=[]; issue_dates=[]
        for issue in pd.date_range(start+pd.Timedelta(days=1),end-pd.Timedelta(days=1)):
            if issue.weekday() not in ([0,2,4] if row.tipo=='TEX' else [0]):continue
            nominal=start+pd.Timedelta(days=14 if row.tipo=='TEX' else 28)
            if nominal<=issue:
                delta=1
                while (issue+pd.Timedelta(days=delta)).weekday() not in ([0,2,4] if row.tipo=='TEX' else [0]):delta+=1
                nominal=issue+pd.Timedelta(days=delta)
            exposure=float(model.cumulative_mean([row.id],[start],[nominal])[0])
            probabilities.append(float(gammaincc(max(exposure/model.theta,1e-8),capacity/model.theta)))
            issue_dates.append(str(issue.date()))
        alert_probability=max(probabilities,default=0.)
        raw=float(row.kg_recogidos) if pd.notna(row.kg_recogidos) else None
        censored=row.estado_observado=='desbordado'
        output.append({'id':row.id,'tipo':row.tipo,'fecha':str(end.date()),'interval_start':str(start.date()),
                       'days':int(row.dias_desde_ultima),'capacity_kg':capacity,'observed_kg':raw,
                       'censored':censored,'state':row.estado_observado,'mean_demand':mean,
                       'predicted_kg':physical,'predicted_median_kg':median,'kg_p05':lower,'kg_p95':upper,
                       'p_overflow':probability,'alert_probability':alert_probability,
                       'alert_dates':issue_dates,'alert_risks':probabilities,
                       'earliest_issue':issue_dates[0] if issue_dates else None,
                       'horizon_note':'(peso) condicionado a fecha final; (alerta) calendario nominal conocido, >=1 día de margen',
                       'new_container':row.id not in model.ids})
    return output


def confusion(labels, predictions):
    labels=np.asarray(labels,bool);predictions=np.asarray(predictions,bool)
    tp=int((labels&predictions).sum());fp=int((~labels&predictions).sum())
    fn=int((labels&~predictions).sum());tn=int((~labels&~predictions).sum())
    return {'tp':tp,'fp':fp,'fn':fn,'tn':tn,'actual_overflows':tp+fn,
            'recall':tp/(tp+fn) if tp+fn else None,'precision':tp/(tp+fp) if tp+fp else None,
            'f1':2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None,'n':len(labels)}


def choose_alpha(records, reference=None):
    """Coste por alerta de servicio/traslado compartido, vs episodio no anticipado.

    Este proxy de costes fija alertas dentro de train; el optimizador usa después
    costes exactos de la ruta. No se calibra con el holdout ni con sensores.
    """
    result={};details={}
    for tipo in ['TEX','ACE']:
        rows=[r for r in records if r['tipo']==tipo]
        labels=np.array([r['censored'] for r in rows]);p=np.array([r['alert_probability'] for r in rows])
        service=6 if tipo=='TEX' else 4;lam=30 if tipo=='TEX' else 20
        # 1 km marginal compartido y 2,4 minutos de conducción por visita.
        collect_cost=21*(service+2.4)/60+(.42 if tipo=='TEX' else .26)
        alpha_economic=collect_cost/lam
        if reference is not None:
            ref=[r for r in reference if r['tipo']==tipo]
            ref_p=np.array([r['alert_probability'] for r in ref])
            max_fn=int((labels & (ref_p<alpha_economic)).sum())
        else:max_fn=int((labels & (p<alpha_economic)).sum())
        candidates=sorted(set([0.,1.,alpha_economic]+np.clip(p,0,1).tolist()))
        scored=[]
        for alpha in candidates:
            alert=p>=alpha;fn=int((labels&~alert).sum())
            cost=float(collect_cost*alert.sum()+lam*fn)
            if fn<=max_fn:scored.append((cost,fn,-alpha,alpha))
        chosen=min(scored)[-1] if scored else 0.
        result[tipo]=float(chosen)
        details[tipo]={'alpha':float(chosen),'economic_indifference_risk':alpha_economic,
                       'marginal_collection_proxy_eur':collect_cost,'overflow_cost_eur':lam,
                       'max_fn_baseline_service_floor':max_fn,'internal_n':len(rows),
                       'objective':'coste_alertas + coste_episodio*FN; no peor FN que baseline económico',
                       'note':'Proxy de calibración, no coste exacto de rutas; α solo usa predicciones temporales internas.'}
    return result,details


def evaluate(records, alpha):
    result={}
    for tipo in ['TEX','ACE']:
        rows=[r for r in records if r['tipo']==tipo]
        known=[r for r in rows if r['observed_kg'] is not None]
        exact=[r for r in known if not r['censored']]
        def error_metrics(subset,physical=True):
            if not subset:return {'n':0,'mae':None,'rmse':None,'bias':None}
            obs=np.array([min(max(r['observed_kg'],0),r['capacity_kg']) if physical else r['observed_kg'] for r in subset])
            pred=np.array([r['predicted_kg'] for r in subset]);error=pred-obs
            return {'n':len(subset),'mae':float(np.abs(error).mean()),'rmse':float(np.sqrt((error**2).mean())),
                    'bias':float(error.mean())}
        labels=np.array([r['censored'] for r in rows]);prob=np.array([r['p_overflow'] for r in rows])
        alarms=np.array([r['alert_probability']>=alpha[tipo] for r in rows])
        cf=confusion(labels,alarms)
        lead=[]
        for row in rows:
            issued=[pd.Timestamp(d) for d,p in zip(row['alert_dates'],row['alert_risks']) if p>=alpha[tipo]]
            if row['censored'] and issued:lead.append((pd.Timestamp(row['fecha'])-min(issued)).days)
        coverage=float(np.mean([r['kg_p05']<=min(max(r['observed_kg'],0),r['capacity_kg'])<=r['kg_p95'] for r in exact])) if exact else None
        reliability=[]
        bins=np.array([0,.1,.3,.5,.7,.9,1.00001])
        for low,high in zip(bins[:-1],bins[1:]):
            mask=(prob>=low)&(prob<high)
            if mask.any():reliability.append({'low':float(low),'high':min(float(high),1.),'n':int(mask.sum()),
                                               'predicted':float(prob[mask].mean()),'observed':float(labels[mask].mean())})
        result[tipo]={**error_metrics(exact),'physical_non_censored':error_metrics(exact),
                      'registered_non_censored':error_metrics(exact,False),
                      'physical_all_known_proxy':error_metrics(known),
                      'registered_all_known':error_metrics(known,False),
                      'alerts':cf,'alpha':alpha[tipo],'n_visits':len(rows),'n_missing_weight':len(rows)-len(known),
                      'interval_90_coverage_non_censored_proxy':coverage,
                      'interval_90_mean_width':float(np.mean([r['kg_p95']-r['kg_p05'] for r in exact])) if exact else None,
                      'brier_visit_overflow':float(np.mean((prob-labels)**2)) if len(rows) else None,
                      'calibration':reliability,'median_alert_lead_days':float(np.median(lead)) if lead else None,
                      'alert_scope':'anticipa etiqueta de episodio observado en visita, no momento exacto del primer cruce',
                      'interval_scope':'90% de proceso condicional; proxy físico clip(Y,0,C), sin garantía de cobertura de demanda censurada',
                      'weight_scope':'principal: E[min(A,C)] contra clip(Y,0,C), no censurados con peso; error demanda latente censurada no calculado'}
    return result
