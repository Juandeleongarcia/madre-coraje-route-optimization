"""Sensibilidad reoptimizada del nivel de riesgo; exploración de una réplica.

No modifica modelos ni calibra α con sensores: escala de forma explícita la α ya
elegida dentro de entrenamiento y aplica la misma política de servicio a S1/S2.
"""
from __future__ import annotations

from pathlib import Path
import time
import numpy as np
import pandas as pd

from .simulation import simulate_policy
from .io_data import write_json


def run_risk_sensitivity(inv,dist,result,sensor_states,root):
    root=Path(root);started=time.perf_counter();seed=20261123
    active=inv[inv.tipo!='BASE'];ids=active.id.tolist()
    dates=pd.date_range('2026-01-01',periods=365)
    true_rates=np.zeros_like(result['daily_rates'])
    truth_models=result['models']['gamma']
    for waste in ['TEX','ACE']:
        ix=[i for i,t in enumerate(active.tipo) if t==waste]
        true_rates[:,ix]=truth_models[waste].daily_mean([ids[i] for i in ix],dates)
    true_theta={t:m.theta for t,m in truth_models.items()}
    initial={s['id']:s['rate_kg_day'] for s in sensor_states}
    memo={};base_alpha=result['alpha']

    def evaluate(factor):
        factor=float(factor)
        if factor in memo:return memo[factor]
        alpha={t:min(max(float(a)*factor,0),1) for t,a in base_alpha.items()}
        simulations={}
        for policy,sensors in [('S2',set()),('S1',set(ids))]:
            print(f'  Sensibilidad riesgo factor {factor:.4f} · {policy}',flush=True)
            simulations[policy]=simulate_policy(inv,dist,result['daily_rates'],result['theta'],alpha,
                sensors,initial,seed=seed,true_daily_means=true_rates,theta_truth=true_theta)
        delta=simulations['S2']['operating_cost']-simulations['S1']['operating_cost']
        row={'factor':factor,'alpha_tex':alpha['TEX'],'alpha_ace':alpha['ACE'],
             'operating_saving':float(delta),'net_saving':float(delta-4914),
             'S2_operating_cost':simulations['S2']['operating_cost'],
             'S1_operating_cost':simulations['S1']['operating_cost'],
             'S2_episodes':simulations['S2']['episodes'],'S1_episodes':simulations['S1']['episodes'],
             'S2_kg_lost':simulations['S2']['kg_lost'],'S1_kg_lost':simulations['S1']['kg_lost'],
             'max_balance_error':max(abs(simulations[p]['mass_balance_error']) for p in simulations)}
        memo[factor]=row
        write_json(root/'outputs/risk_sensitivity_progress.json',{'completed':sorted(memo.values(),key=lambda x:x['factor'])})
        return row

    grid=[evaluate(f) for f in [.25,.5,1.,1.5,2.]]
    brackets=[]
    for left,right in zip(grid[:-1],grid[1:]):
        if left['net_saving']*right['net_saving']<0:brackets.append((left['factor'],right['factor']))
    final_bracket=None
    if brackets:
        # Resolver el cruce más próximo al factor original, presupuesto acotado.
        left,right=min(brackets,key=lambda ab:min(abs(ab[0]-1),abs(ab[1]-1)))
        for _ in range(8):
            if right-left<=.01:break
            mid=(left+right)/2;value=evaluate(mid)
            if evaluate(left)['net_saving']*value['net_saving']<=0:right=mid
            else:left=mid
        lo=evaluate(left);hi=evaluate(right)
        final_bracket={'factor_low':left,'factor_high':right,'alpha_tex_low':lo['alpha_tex'],
            'alpha_tex_high':hi['alpha_tex'],'alpha_ace_low':lo['alpha_ace'],'alpha_ace_high':hi['alpha_ace'],
            'net_saving_low':lo['net_saving'],'net_saving_high':hi['net_saving'],
            'tolerance_factor':.01,'interpretation':'Intervalo de cambio de signo observado; rutas discretas, sin raíz continua certificada.'}
    out={'parameter':'factor común de α de servicio frente a calibración temporal interna',
         'base_alpha':base_alpha,'seed':seed,'replicas':1,'reoptimized':True,
         'grid':grid,'evaluations':sorted(memo.values(),key=lambda x:x['factor']),
         'bracket':final_bracket,'crossing_found':bool(final_bracket),
         'equation':'G(f)=O_S2(f)-O_S1(f)-4914, rutas y recogidas recalculadas para cada f',
         'scope':'Exploración de una réplica con demanda y ruido emparejados; no prueba de robustez estadística.',
         'conclusion':('Se observa un cambio de decisión en el intervalo indicado al variar el máximo de riesgo aceptado.' if final_bracket else
                       'No se observa cambio de decisión en factores 0,25–2 de la α interna; no se inventa un equilibrio.'),
         'limitations':['Decisiones discretas y heurísticas: no se afirma monotonicidad global ni un punto exacto continuo.',
             'Una semilla exploratoria, sin intervalo Monte Carlo para el umbral.',
             'Cambiar α es una decisión de nivel de servicio; comparar también episodios y pérdidas, no solo euros.',
             'El modelo predictivo permanece congelado y no se vuelve a ajustar.'],
         'elapsed_seconds':time.perf_counter()-started}
    write_json(root/'outputs/risk_sensitivity.json',out)
    return out
