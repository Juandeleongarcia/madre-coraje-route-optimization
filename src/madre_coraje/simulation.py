"""Año tipo emparejado. La verdad simulada está aislada de la información S2."""
import time
import numpy as np
import pandas as pd
from scipy.special import gammainc,gammaincc
from scipy.stats import norm
from .routing import solve_routes,PARAMS
from .io_data import write_json

def physical_mean(mean,theta,capacity):
    a=np.maximum(np.asarray(mean)/np.asarray(theta),1e-8)
    return mean*gammainc(a+1,capacity/theta)+capacity*gammaincc(a,capacity/theta)

def candidate_ranking(inv,states,comparison=None):
    errors={r['id']:abs(r['error_pct']) for r in (comparison or {}).get('rows',[])}
    rows=[]
    for r in states:
        uncertainty=max(float(r.get('rate_sd',1)),.01)*float(r.get('horizon_days',2 if r['tipo']=='TEX' else 7))
        score=PARAMS[r['tipo']]['overflow']*(float(r['p_defer'])*(1-float(r['p_defer']))+.05)*uncertainty/float(r['capacity_kg'])
        # El contraste es evaluación posterior, no entra en el predictor ni sus decisiones.
        rows.append({'id':r['id'],'tipo':r['tipo'],'score':score,'risk':r['p_defer'],
                     'uncertainty_kg':uncertainty,'contrast_abs_error_pct':errors.get(r['id']),
                     'criterion':'riesgo × incertidumbre × coste de error; ranking orientativo, no óptimo'})
    return sorted(rows,key=lambda x:(-x['score'],x['id']))

def simulate_policy(inv,distances,daily_means,theta_by_type,alpha,sensor_ids,initial_rates,
                    seed=20261123,warmup=56,stress=False,true_daily_means=None,theta_truth=None):
    """Devuelve desempeño. S2 recibe exclusivamente medias del modelo y vaciados propios.

    Depósito diario común repartido uniformemente 06:00–06:00; recogida a llegada,
    reinicio al final del servicio. No se infiere demanda diaria observada del histórico.
    """
    started=time.perf_counter(); active=inv[inv.tipo!='BASE'].copy().reset_index(drop=True)
    ids=active.id.tolist();index={s:i for i,s in enumerate(ids)};n=len(ids)
    cap=active.capacidad_kg.to_numpy();types=active.tipo.to_numpy();th=np.array([theta_by_type[t] for t in types])
    dates=pd.date_range('2026-01-01',periods=365)
    dates_full=pd.date_range(dates[0]-pd.Timedelta(days=warmup),periods=365+warmup)
    means=np.vstack([daily_means[-warmup:],daily_means])
    truth=daily_means if true_daily_means is None else true_daily_means
    truth=np.vstack([truth[-warmup:],truth])
    truth_scale=th if theta_truth is None else np.array([theta_truth[t] for t in types])
    # Idéntica semilla y shape en todas las políticas: ni rutas ni sensores alteran X.
    rng=np.random.default_rng(seed)
    deposited=rng.gamma(np.maximum(truth/truth_scale,1e-8),truth_scale)
    if stress:
        # Shocks semanales comunes y concentración de fin de semana (media semanal preservada).
        shock=rng.lognormal(-.5*.25**2,.25,size=((len(means)+6)//7,1))
        deposited*=np.repeat(shock,7,axis=0)[:len(means)]
        for start in range(0,len(means),7):
            block=deposited[start:start+7];days=dates_full[start:start+7]
            w=np.where(days.dayofweek>=5,1.8,.68).astype(float)
            old=block.sum(axis=0); weighted=block*w[:,None]
            deposited[start:start+7]=weighted*old/np.maximum(weighted.sum(axis=0),1e-12)
    # Ruido independiente de decisiones, idéntico entre conjuntos de sensores.
    noise=rng.standard_t(5,size=means.shape)*4/np.sqrt(5/3)
    missing=rng.random(means.shape)<.02
    b=np.zeros(n);belief=np.zeros(n);overflow_open=np.zeros(n,dtype=bool)
    rates=np.array([initial_rates.get(i,3 if t=='ACE' else 10) for i,t in zip(ids,types)])
    last_read=np.zeros(n);last_read_day=np.zeros(n,dtype=float)
    segments=[[] for _ in ids]
    sensor_mask=np.array([i in sensor_ids for i in ids])
    totals={'km':0.,'hours':0.,'kg_collected':0.,'kg_lost':0.,'episodes':0,
      'transport_cost':0.,'driver_cost':0.,'overflow_cost':0.,'trips':0,'visits':0,'active_vehicle_days':0,
      'planning_calls':0,'max_balance_error':0.}
    by_type={t:{'episodes':0,'km':0.,'hours':0.,'kg_collected':0.,'kg_lost':0.} for t in ['TEX','ACE']}
    start_stock=None;input_mass=0.;start_count=0;daily=[]
    for day,date in enumerate(dates_full):
        count=day>=warmup
        if day==warmup:start_stock=float(b.sum())
        if count:input_mass+=float(deposited[day].sum())
        measured=np.clip(100*b/cap+noise[day],0,100)
        day_rates=rates.copy()
        # Observaciones de sensores y pendientes robustas de su ciclo, sin verdad de depósito.
        for i in np.flatnonzero(sensor_mask):
            if not missing[day,i]:
                last_read[i]=measured[i]*cap[i]/100;last_read_day[i]=day
                if measured[i]<92:
                    segments[i].append((day,last_read[i]));segments[i]=segments[i][-12:]
                    seg=segments[i]
                    slopes=[(v1-v0)/(d1-d0) for j,(d0,v0) in enumerate(seg) for d1,v1 in seg[j+1:] if d1-d0>=2]
                    if slopes:rates[i]=max(.05,float(np.median(slopes)))
            day_rates[i]=rates[i]
        progress=np.zeros(n);picked=np.zeros(n,dtype=bool);picked_fraction=np.zeros(n)
        today_stats={'date':str(date.date()),'km':0.,'visits':0}
        def add_mass(i,amount):
            before=b[i];new=before+amount
            lost=max(0.,new-cap[i]);cross=(new>cap[i]+1e-9 and not overflow_open[i])
            b[i]=min(cap[i],new)
            if cross:overflow_open[i]=True
            if count:
                totals['kg_lost']+=lost;by_type[types[i]]['kg_lost']+=lost
                if cross:
                    totals['episodes']+=1;by_type[types[i]]['episodes']+=1
                    totals['overflow_cost']+=PARAMS[types[i]]['overflow']
        for waste in ['TEX','ACE']:
            opportunity=date.dayofweek in ([0,2,4] if waste=='TEX' else [0])
            if not opportunity:continue
            h=((2 if date.dayofweek in [0,2] else 3) if waste=='TEX' else 7)+2/24
            states=[]
            for i in np.flatnonzero(types==waste):
                rate=float(means[day,i]);shape=max(belief[i]/th[i],1e-8)
                kg=float(physical_mean(belief[i],th[i],cap[i]));p0=float(gammaincc(shape,cap[i]/th[i]))
                if sensor_mask[i]:
                    kg=float(np.clip(last_read[i]+rates[i]*(day-last_read_day[i]),0,cap[i]));rate=float(day_rates[i])
                    sd=cap[i]*.04+max(0,day-last_read_day[i])*max(rate*.25,.05)
                    p0=float(norm.sf(cap[i],loc=kg,scale=max(sd,.1)))
                    p=float(norm.sf(cap[i],loc=kg+rate*h,scale=np.sqrt(sd**2+th[i]*rate*h+(rate*.25*h)**2)))
                    origin='reconstruido' if missing[day,i] else 'medido'
                else:
                    whole=int(h);extra=h-whole
                    future=(float(means[day:day+whole,i].sum())+extra*float(means[min(day+whole,len(means)-1),i])) if day+whole<=len(means) else rate*h
                    p=float(gammaincc(max((belief[i]+future)/th[i],1e-8),cap[i]/th[i]))
                    sd=np.sqrt(th[i]*max(belief[i],.001));origin='estimado'
                states.append({'id':ids[i],'tipo':waste,'capacity_kg':float(cap[i]),'level_pct':float(100*kg/cap[i]),
                    'kg_expected':kg,'rate_kg_day':rate,'rate_sd':float(max(rate*.25,.05)),
                    'kg_p05':float(max(0,kg-1.645*sd)),'kg_p95':float(min(cap[i],kg+1.645*sd)),
                    'p_current':p0,'p_defer':p,'days_to_full':float(max(0,cap[i]-kg)/max(rate,.05)),
                    'origin':origin,'alpha':float(alpha[waste]),'horizon_days':h})
                states[-1]['gamma_scale']=float(th[i])
                if not sensor_mask[i]:states[-1]['gamma_shape']=float(shape)
            route=solve_routes(states,inv,distances,'ANUAL',waste,improve=False,fast=True)
            if count:totals['planning_calls']+=1
            summary=route['summary']
            if count:
                for key in ['km','driver_cost','transport_cost']:
                    totals[key]+=float(summary[key])
                totals['hours']+=float(summary['finish_min'])/60
                totals['trips']+=len(route['trips']);totals['visits']+=int(summary['containers'])
                totals['active_vehicle_days']+=int(bool(route['trips']))
                by_type[waste]['km']+=float(summary['km']);by_type[waste]['hours']+=float(summary['finish_min'])/60
                today_stats['km']+=summary['km'];today_stats['visits']+=summary['containers']
            for trip in route['trips']:
                for stop in trip['stops']:
                    i=index[stop['id']];frac=float((120+stop['service_end_min'])/1440)
                    add_mass(i,deposited[day,i]*frac)
                    removed=float(b[i]);b[i]=0;overflow_open[i]=False;segments[i]=[]
                    last_read[i]=0;last_read_day[i]=day+frac
                    picked[i]=True;picked_fraction[i]=frac;progress[i]=frac
                    if count:totals['kg_collected']+=removed;by_type[waste]['kg_collected']+=removed
        for i in range(n):add_mass(i,deposited[day,i]*(1-progress[i]))
        belief=np.where(picked,means[day]*(1-picked_fraction),belief+means[day])
        if count:daily.append(today_stats)
    totals['input_kg']=input_mass;totals['start_stock_kg']=start_stock;totals['end_stock_kg']=float(b.sum())
    totals['mass_balance_error']=float(start_stock+input_mass-totals['kg_collected']-totals['kg_lost']-b.sum())
    totals['max_balance_error']=abs(totals['mass_balance_error'])
    totals['operating_cost']=totals['transport_cost']+totals['driver_cost']+totals['overflow_cost']
    totals['sensor_cost']=len(sensor_ids)*54.6;totals['total_cost']=totals['operating_cost']+totals['sensor_cost']
    totals['cost_per_kg']=totals['total_cost']/totals['kg_collected'] if totals['kg_collected'] else None
    totals['driver_full_day_cost']=147*totals['active_vehicle_days']
    totals['full_day_total_cost']=totals['total_cost']-totals['driver_cost']+totals['driver_full_day_cost']
    totals['elapsed_seconds']=time.perf_counter()-started;totals['by_waste']=by_type
    totals['seed']=seed;totals['stress']=stress;totals['sensors']=len(sensor_ids)
    totals['daily']=daily
    return totals

def run_annual(inv,distances,model_result,sensor_states,ranking,root,replicas=3,stress=True):
    started=time.perf_counter();active=inv[inv.tipo!='BASE']; ids=active.id.tolist()
    rates={s['id']:s['rate_kg_day'] for s in sensor_states}
    true_rates=np.zeros_like(model_result['daily_rates']);dates=pd.date_range('2026-01-01',periods=365)
    truth_models=model_result['models']['gamma']
    for waste in ['TEX','ACE']:
        ix=[i for i,t in enumerate(active.tipo) if t==waste]
        true_rates[:,ix]=truth_models[waste].daily_mean([ids[i] for i in ix],dates)
    true_theta={t:m.theta for t,m in truth_models.items()}
    sets={'S2':set(),'PARCIAL_10':set(x['id'] for x in ranking[:10]),
        'PARCIAL_30':set(x['id'] for x in ranking[:30]),'PARCIAL_60':set(x['id'] for x in ranking[:60]),'S1':set(ids)}
    runs=[]
    for rep in range(replicas):
        for name,subset in sets.items():
            print(f'  Año tipo réplica {rep+1}/{replicas} · {name}',flush=True)
            result=simulate_policy(inv,distances,model_result['daily_rates'],model_result['theta'],model_result['alpha'],subset,rates,seed=20261123+rep,true_daily_means=true_rates,theta_truth=true_theta)
            result['policy']=name;result['replica']=rep+1;runs.append(result)
            write_json(root/'outputs/annual/progress.json',{'runs_completed':len(runs),'last':{k:v for k,v in result.items() if k!='daily'}})
    base=[r for r in runs if r['policy']=='S2'];sensor=[r for r in runs if r['policy']=='S1']
    delta=np.array([b['operating_cost']-s['operating_cost'] for b,s in zip(base,sensor)])
    policies=[]
    for name in sets:
        g=[r for r in runs if r['policy']==name];keys=[k for k,v in g[0].items() if isinstance(v,(int,float)) and k not in ['seed','replica']]
        row={k:float(np.mean([r[k] for r in g])) for k in keys};row['policy']=name;row['sensor_ids']=sorted(sets[name]);policies.append(row)
    best=min(policies,key=lambda x:x['total_cost'])
    mean=float(delta.mean());se=float(delta.std(ddof=1)/np.sqrt(len(delta))) if len(delta)>1 else None
    # Intervalo t para incertidumbre Monte Carlo emparejada, sin pretender cubrir error estructural.
    from scipy.stats import t
    half=float(t.ppf(.975,len(delta)-1)*se) if se is not None else None
    stress_results=[]
    if stress:
        for name in ['S2',best['policy'],'S1']:
            if name in [r['policy'] for r in stress_results]:continue
            print(f'  Estrés semanal/fin de semana · {name}',flush=True)
            r=simulate_policy(inv,distances,model_result['daily_rates'],model_result['theta'],model_result['alpha'],sets[name],rates,seed=20261223,stress=True,true_daily_means=true_rates,theta_truth=true_theta)
            r['policy']=name;stress_results.append({k:v for k,v in r.items() if k!='daily'})
    result={'label':'Año tipo 2026 simulado · red actual 90 puntos · no operación observada',
      'replicas':replicas,'warmup_days':56,'generator':'Gamma estacional entrenado hasta agosto; creencias S2 del modelo seleccionado, aisladas de demanda verdadera',
      'policies':policies,'by_policy':{p['policy']:p for p in policies},
      'ranking':ranking,'operating_saving':mean,'net_saving':mean-4914,
      'saving_mc95':[mean-half,mean+half] if half is not None else None,
      'payback_years':14850/(mean-1944) if mean>1944 else None,
      'investment':90*165,'sensor_annual_equivalent':90*(165/5+12*1.8),
      'pays_back_within_life':bool(mean>1944 and 14850/(mean-1944)<=5),
      'best_policy':best['policy'],'recommendation':f"Menor coste entre conjuntos evaluados: {best['policy']} ({int(best['sensors'])} sensores).",
      'full_sensors_recommendation':'Compensan en el escenario central simulado.' if mean>4914 else 'No compensan en el escenario central simulado.',
      'stress_results':stress_results,'elapsed_seconds':time.perf_counter()-started,
      'limitations':['Generador de la familia del predictor; posible ventaja estructural S2.',
        'Intervalos reflejan solo Monte Carlo, no incertidumbre paramétrica completa.',
        'Ranking orientativo; cinco conjuntos, sin optimización global de sensores.',
        'No se valida retrospectivamente el año: red actual activa y tendencias del modelo congeladas.']}
    write_json(root/'outputs/annual/summary.json',result)
    write_json(root/'outputs/annual/replicas.json',[{k:v for k,v in r.items() if k!='daily'} for r in runs])
    pd.DataFrame([{k:v for k,v in r.items() if not isinstance(v,(list,dict))} for r in runs]).to_csv(root/'outputs/annual/replicas.csv',index=False,encoding='utf-8-sig')
    return result
