"""Comparación bajo referencia común y sensibilidad contable, sin alterar S2."""
import numpy as np
from scipy.stats import norm
from .routing import PARAMS

def compare_sensors(states,sensors,routes):
    import pandas as pd
    at=sensors[sensors.fecha_hora==pd.Timestamp('2026-11-23 06:00')].set_index('id')
    rows=[]
    for s in states:
        if s['id'] not in at.index or not np.isfinite(at.loc[s['id'],'nivel_pct']):continue
        obs=float(at.loc[s['id'],'nivel_pct']);pred=float(s['level_pct'])
        a=s['id'] in routes['S1_'+s['tipo']].get('selected_ids',[])
        b=s['id'] in routes['S2_'+s['tipo']].get('selected_ids',[])
        rows.append({'id':s['id'],'tipo':s['tipo'],'observed_pct':obs,'predicted_pct':pred,
          'error_pct':pred-obs,'error_kg':(pred-obs)*s['capacity_kg']/100,'s1_served':a,'s2_served':b,
          'decision_differs':a!=b,'possible_urgent_omitted':a and not b,'possible_unnecessary':b and not a})
    def metrics(g):
        x=np.array([r['error_pct'] for r in g]);kg=np.array([r['error_kg'] for r in g])
        return {'n':len(g),'mae_pct':float(np.abs(x).mean()),'rmse_pct':float(np.sqrt((x*x).mean())),
                'bias_pct':float(x.mean()),'mae_kg':float(np.abs(kg).mean()),
                'rmse_kg':float(np.sqrt((kg*kg).mean())),'bias_kg':float(kg.mean())}
    return {**metrics(rows),'by_waste':{t:metrics([r for r in rows if r['tipo']==t]) for t in ['TEX','ACE']},
            'rows':rows,'largest_discrepancies':sorted(rows,key=lambda r:-abs(r['error_pct']))[:10],
            'different_decisions':sum(r['decision_differs'] for r in rows),
            'possible_urgent_omitted':sum(r['possible_urgent_omitted'] for r in rows),
            'possible_unnecessary':sum(r['possible_unnecessary'] for r in rows),
            'interpretation':'Diferencia entre políticas, no etiqueta causal de error; sensor ruidoso. Tres nulos excluidos.'}

def common_day_comparison(routes,sensor_states):
    """Evalúa ambas políticas con misma referencia S1 ruidosa y crecimiento admisible.

    Aproximación normal explícita para incrementos/tasa; costes previos hundidos excluidos.
    """
    ref={s['id']:s for s in sensor_states};out=[]
    for key,route in routes.items():
        arrivals={s['id']:s['arrival_min'] for t in route['trips'] for s in t['stops']}
        expected=0.;kg=0.;p=PARAMS[route['waste']]
        for row in route['containers']:
            s=ref[row['id']];C=s['capacity_kg'];m=s['kg_expected'];rate=s['rate_kg_day'];rs=max(s.get('rate_sd',rate*.25),.05)
            h=(2 if s['tipo']=='TEX' else 7)+2/24
            noise=max(.04*C,(s['kg_p95']-s['kg_p05'])/3.2897,float(s.get('measurement_noise_kg',0)))
            prob=lambda days,stock:float(norm.sf(C,loc=stock+rate*days,scale=np.sqrt(noise**2+(rs*days)**2+max(rate*days,0))))
            p0=prob(0,m)
            if s['id'] in arrivals:
                a=(120+arrivals[s['id']])/1440
                expected+=max(0,prob(a,m)-p0)+prob(max(0,h-a-p['service']/1440),0)
                mu=m+rate*a;sd=np.sqrt(noise**2+(rs*a)**2+max(rate*a,0))
                lo=(0-mu)/sd;hi=(C-mu)/sd
                kg+=mu*(norm.cdf(hi)-norm.cdf(lo))+sd*(norm.pdf(lo)-norm.pdf(hi))+C*norm.sf(hi)
            else:expected+=max(0,prob(h,m)-p0)
        summary=route['summary'];operating=summary['transport_cost']+summary['driver_cost']
        out.append({'solution':key,'scenario':route['scenario'],'waste':route['waste'],
          'kg_expected_common':kg,'expected_overflows_common':expected,
          'transport_cost':summary['transport_cost'],'driver_cost':summary['driver_cost'],
          'overflow_cost_common':p['overflow']*expected,'total_cost_common':operating+p['overflow']*expected,
          'own_total_cost':summary['total_cost'],'reference':'Estado S1 (87 medidas ruidosas y 3 reconstrucciones), idéntico para ambas rutas'})
    return {'routes':out,'reference':'Reevaluación aproximada común, distinta de expectativas propias; incertidumbre de medida y ritmo.'}

def sensitivity(annual):
    delta=float(annual['operating_saving']);pstar=5*(delta/90-21.6);monthly=(delta/90-33)/12
    a=annual['by_policy']['S1'];b=annual['by_policy']['S2']
    travel_diff=b['transport_cost']+b['driver_cost']-a['transport_cost']-a['driver_cost']
    overflow_diff=b['overflow_cost']-a['overflow_cost']
    multiplier=(4914-travel_diff)/overflow_diff if abs(overflow_diff)>1e-12 else None
    hour_diff=b['hours']-a['hours']
    fixed_diff=b['transport_cost']-a['transport_cost']+overflow_diff
    driver_star=(4914-fixed_diff)/hour_diff if abs(hour_diff)>1e-12 else None
    return {'operating_saving':delta,'break_even_installation':pstar,'break_even_monthly':monthly,
      'overflow_multiplier_break_even':multiplier,'equation':'G(p)=Δ−90·(21,60+p/5)',
      'driver_hour_break_even':driver_star,
      'driver_sensitivity_equation':'G(c)=Δtransporte+Δepisodios+c·Δhoras−4914',
      'residual_at_break_even':delta-90*(21.6+pstar/5),'fixed_policy':True,
      'price_grid':[{'price':float(p),'net_saving':delta-90*(21.6+p/5)} for p in np.linspace(0,max(330,pstar*1.15),41)],
      'interpretation':('Cruce positivo en el precio de instalación.' if pstar>=0 else 'Precio de instalación negativo: ni instalación gratis cubre el recurrente.'),
      'reasonable_price_crossing':82.5<=pstar<=247.5,
      'moderate_change_definition':'Precio ±50% del base; definición de exploración, no cotización de mercado',
      'limitations':'Sensibilidad contable a políticas fijas. El coste del sensor no altera la ruta una vez instalado; sí la elección de conjunto. Costes de episodio exigirían reoptimizar políticas para una nueva recomendación.'}
