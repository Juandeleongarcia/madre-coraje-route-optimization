"""Sensibilidad reoptimizada de carga útil TEX, manteniendo ACE y α constantes."""
from __future__ import annotations

from pathlib import Path
import time
import numpy as np
import pandas as pd

from .simulation import simulate_policy
from .routing import PARAMS
from .io_data import write_json


def run_capacity_sensitivity(inv,dist,result,sensor_states,root):
    root=Path(root);started=time.perf_counter();seed=20261123
    active=inv[inv.tipo!='BASE'];ids=active.id.tolist()
    dates=pd.date_range('2026-01-01',periods=365)
    truth=np.zeros_like(result['daily_rates']);models=result['models']['gamma']
    for waste in ['TEX','ACE']:
        ix=[i for i,t in enumerate(active.tipo) if t==waste]
        truth[:,ix]=models[waste].daily_mean([ids[i] for i in ix],dates)
    truth_theta={t:m.theta for t,m in models.items()}
    initial={s['id']:s['rate_kg_day'] for s in sensor_states}
    original=float(PARAMS['TEX']['capacity']);original_ace=float(PARAMS['ACE']['capacity'])
    rows=[];by_slots={};bracket=None
    try:
        for capacity in [1400.,1300.,1100.,1000.,880.]:
            slots=int((capacity+1e-8)//220)
            if slots in by_slots:
                # Todos los TEX reservan exactamente 220 kg. Con igual floor(Q/220)
                # las restricciones factibles y el objetivo son idénticos; reutilizar
                # no supone interpolar una solución de capacidad distinta en slots.
                row={**by_slots[slots],'capacity_tex_kg':capacity,'reused_identical_slot_constraint':True}
            else:
                PARAMS['TEX']['capacity']=capacity
                simulations={}
                for policy,sensors in [('S2',set()),('S1',set(ids))]:
                    print(f'  Sensibilidad capacidad TEX {capacity:g} kg · {policy}',flush=True)
                    simulations[policy]=simulate_policy(inv,dist,result['daily_rates'],result['theta'],
                        result['alpha'],sensors,initial,seed=seed,true_daily_means=truth,theta_truth=truth_theta)
                saving=simulations['S2']['operating_cost']-simulations['S1']['operating_cost']
                row={'capacity_tex_kg':capacity,'robust_slots_tex':slots,'capacity_ace_kg':original_ace,
                    'net_saving':float(saving-4914),'operating_saving':float(saving),
                    'S2_operating_cost':simulations['S2']['operating_cost'],
                    'S1_operating_cost':simulations['S1']['operating_cost'],
                    'S2_episodes':simulations['S2']['episodes'],'S1_episodes':simulations['S1']['episodes'],
                    'S2_kg_lost':simulations['S2']['kg_lost'],'S1_kg_lost':simulations['S1']['kg_lost'],
                    'max_balance_error':max(abs(simulations[p]['mass_balance_error']) for p in simulations),
                    'reused_identical_slot_constraint':False}
                by_slots[slots]=row
            rows.append(row)
            write_json(root/'outputs/capacity_sensitivity_progress.json',{'completed':rows})
            if len(rows)>1 and rows[-2]['net_saving']*row['net_saving']<0:
                prev=rows[-2];threshold=220*prev['robust_slots_tex']
                bracket={'capacity_lower_tested':capacity,'capacity_upper_tested':prev['capacity_tex_kg'],
                    'net_lower_tested':row['net_saving'],'net_upper_tested':prev['net_saving'],
                    'slot_threshold_kg':threshold,
                    'local_discontinuity_interval_kg':[threshold-1,threshold],
                    'justification':'La reserva robusta uniforme de 220 kg hace constantes restricciones/objetivo entre umbrales de slots; Q=umbral permite una parada adicional.',
                    'scope':'Cambio de signo observado con una réplica; no umbral universal de incertidumbre económica.'}
                break
    finally:
        PARAMS['TEX']['capacity']=original
    out={'parameter':'Capacidad útil del camión TEX (ACE fijo)',
         'grid':rows,'bracket':bracket,'crossing_found':bool(bracket),'seed':seed,'replicas':1,
         'base_alpha':result['alpha'],'reoptimized':True,
         'equation':'G(Q)=O_S2(Q)-O_S1(Q)-4914',
         'scope':'Una réplica exploratoria de año tipo; verdad Gamma estacional y ruido comunes a políticas; no datos observados.',
         'conclusion':('Cambio de signo observado al cruzar el umbral discreto de reserva indicado.' if bracket else
             'No se observa cambio de decisión entre 880 y 1400 kg TEX (4–6 reservas completas por viaje).'),
         'limitations':['Una semilla exploratoria, sin intervalo Monte Carlo del umbral.',
             'Restricción conservadora: reserva de capacidad completa por contenedor, no carga media.',
             'Capacidad y nivel de servicio deben compararse junto a episodios y pérdidas, no solo ahorro.',
             'No se afirma optimalidad global de las rutas ni de la elección de sensores.'],
         'capacity_restored':float(PARAMS['TEX']['capacity'])==original,
         'elapsed_seconds':time.perf_counter()-started}
    write_json(root/'outputs/capacity_sensitivity.json',out)
    return out
