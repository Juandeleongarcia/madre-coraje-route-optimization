"""Estado S1 desde sensores, aislado del entrenamiento de S2."""
from __future__ import annotations

import zlib
import numpy as np
import pandas as pd
from scipy.special import gammaincc


def segment_slopes(series, visits, capacity):
    """Theil–Sen por segmento: no recorta diferencias diarias positivas."""
    series=series.copy().sort_values('fecha_hora')
    days=pd.to_datetime(series.fecha_hora).dt.normalize()
    visit_dates=pd.DatetimeIndex(pd.to_datetime(visits)).normalize().sort_values()
    series['segment']=np.searchsorted(visit_dates.asi8,days.astype('int64'),side='right')
    result=[]
    for _,g in series.groupby('segment'):
        g=g[g.nivel_pct.notna()&(g.nivel_pct<92)].copy()
        if len(g)<3:continue
        t=(pd.to_datetime(g.fecha_hora)-pd.to_datetime(g.fecha_hora).min()).dt.total_seconds().to_numpy()/86400
        y=g.nivel_pct.to_numpy()*capacity/100
        slopes=[(y[j]-y[i])/(t[j]-t[i]) for i in range(len(t)) for j in range(i+1,len(t)) if t[j]-t[i]>=2]
        if not slopes:continue
        slope=max(float(np.median(slopes)),0.)
        intercept=float(np.median(y-slope*t))
        residuals=y-(intercept+slope*t)
        result.append({'rate':slope,'n':len(g),'end':pd.to_datetime(g.fecha_hora).max(),
                       'noise_kg':max(capacity*.02,1.4826*float(np.median(np.abs(residuals-np.median(residuals)))))})
    return result


def build_sensor_states(inventory,history,sensors,fallback_states=None,target='2026-11-23 06:00'):
    target=pd.Timestamp(target); inv=inventory[inventory.tipo!='BASE'].copy()
    ss=sensors.copy();ss['fecha_hora']=pd.to_datetime(ss.fecha_hora);ss=ss[ss.fecha_hora<=target]
    # S2 puede pasar fallback solo para α de servicio común, nunca para estimar la tasa de S1.
    fallback={r['id']:r for r in (fallback_states or [])}
    segmented={};cohorts={}
    for row in inv.itertuples():
        v=history.loc[(history.id==row.id)&(pd.to_datetime(history.fecha)<target),'fecha']
        seg=segment_slopes(ss[ss.id==row.id],v,float(row.capacidad_kg));segmented[row.id]=seg
        for item in seg:cohorts.setdefault((row.tipo,row.ubicacion),[]).append(item['rate'])
    output=[]
    for row in inv.sort_values('id').itertuples():
        capacity=float(row.capacidad_kg);seg=segmented[row.id]
        if seg:
            recent=[s for s in seg if (target-s['end']).days<=28] or seg
            rates=np.array([s['rate'] for s in recent]);rate=max(float(np.median(rates)),.05)
            rate_sd=max(.20*rate,1.4826*float(np.median(np.abs(rates-np.median(rates)))))
            noise=max(.04*capacity,float(np.median([s['noise_kg'] for s in recent])))
        else:
            pool=cohorts.get((row.tipo,row.ubicacion)) or [s['rate'] for ident,sg in segmented.items() if ident.startswith(row.tipo) for s in sg]
            rate=max(float(np.median(pool)),.05) if pool else (8. if row.tipo=='TEX' else 3.)
            rate_sd=.4*rate;noise=.06*capacity
        theta=max(rate_sd**2/rate,.05)
        valid=ss[(ss.id==row.id)&ss.nivel_pct.notna()].sort_values('fecha_hora')
        if valid.empty:raise ValueError('No hay lectura previa para '+row.id)
        last=valid.iloc[-1];lag=(target-last.fecha_hora).total_seconds()/86400
        origin='medido' if lag==0 else 'reconstruido'
        rng=np.random.default_rng(20261123+zlib.crc32(row.id.encode()))
        samples=np.clip(rng.normal(float(last.nivel_pct)*capacity/100,noise,4096),0,capacity)
        # Si hubiese un vaciado conocido después de la lectura, se reinicia stock.
        visits=pd.to_datetime(history.loc[history.id==row.id,'fecha'])
        between=visits[(visits>last.fecha_hora.normalize())&(visits<=target.normalize())]
        if len(between):
            samples[:]=0;lag=(target-(between.max()+pd.Timedelta(hours=6))).total_seconds()/86400
        if lag>0:samples=np.minimum(capacity,samples+rng.gamma(max(rate*lag/theta,1e-8),theta,len(samples)))
        horizon=2+2/24 if row.tipo=='TEX' else 7+2/24
        # Condicional a estado actual, Gamma futuro; supervivencia promediada evita MC futuro ruidoso.
        pdefer=float(np.mean(gammaincc(max(rate*horizon/theta,1e-8),np.maximum(capacity-samples,0)/theta)))
        service=6 if row.tipo=='TEX' else 4
        economic_alpha=(21*(service+2.4)/60+(.42 if row.tipo=='TEX' else .26))/(30 if row.tipo=='TEX' else 20)
        alpha=float(fallback.get(row.id,{}).get('alpha',economic_alpha))
        output.append({'id':row.id,'tipo':row.tipo,'capacity_kg':capacity,'capacidad_kg':capacity,
                       'level_pct':float(samples.mean()/capacity*100),'measured_level_pct':float(last.nivel_pct),
                       'kg_expected':float(samples.mean()),'rate_kg_day':rate,'rate_sd':rate_sd,
                       'kg_p05':float(np.quantile(samples,.05)),'kg_p95':float(np.quantile(samples,.95)),
                       'p_current':float(np.mean(samples>=capacity)),'p_defer':pdefer,
                       'days_to_full':max((capacity-float(samples.mean()))/rate,0.),
                       'origin':origin,'last_valid_reading':str(last.fecha_hora),'last_valid_pct':float(last.nivel_pct),
                       'age_days':lag,'gamma_shape':float(samples.mean()/theta),'gamma_scale':theta,
                       'alpha':alpha,'horizon_days':horizon,'next_opportunity':str(target+pd.Timedelta(days=horizon)),
                       'emitted_at':str(target),'segments_used':len(seg),'measurement_noise_kg':noise,
                       'demand_expected':None,'model':'Theil–Sen segmentado; estado de medida recortada',
                       'uncertainty_note':'4 puntos nominales, colas robustas y propagación Gamma; no cota garantizada'})
    return output
