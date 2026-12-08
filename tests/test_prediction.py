"""Contratos probabilísticos y prueba de aislamiento con acceso a sensores prohibido."""
from pathlib import Path
import builtins
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))

import numpy as np
import pandas as pd
import pytest
from scipy.special import gammainc,gammaincc

from madre_coraje.accumulation import GammaModel,physical_mean,censored_loglik
from madre_coraje.prediction import target_states
from madre_coraje.sensor_state import segment_slopes,build_sensor_states

ROOT=Path(__file__).resolve().parents[1]


def load_selected():
    summary=json.loads((ROOT/'outputs/validation/metrics.json').read_text(encoding='utf-8'))
    data=json.loads((ROOT/'models'/f"{summary['selected_model']}.json").read_text(encoding='utf-8'))
    return summary,{t:GammaModel.restore(v) for t,v in data.items()}


@pytest.mark.parametrize('mean,scale,capacity',[(0,1,220),(20,2,130),(1000,4,220),(.01,.5,130)])
def test_physical_mean_bounded(mean,scale,capacity):
    actual=float(physical_mean(mean,scale,capacity))
    assert 0<=actual<=capacity
    assert actual<=mean+1e-8


def test_censorship_probability_and_missing_weight():
    # La contribución depende de la capacidad, no de un peso inexistente/ruidoso.
    low=float(censored_loglik(80,4,220));high=float(censored_loglik(240,4,220))
    assert high>low
    assert np.isclose(np.exp(high),gammaincc(60,55))


def test_integrated_mean_additive_and_new_pooling():
    _,models=load_selected();model=models['TEX']
    one=model.cumulative_mean(['TEX-021'],['2026-11-01'],['2026-11-11'])[0]
    a=model.cumulative_mean(['TEX-021'],['2026-11-01'],['2026-11-06'])[0]
    b=model.cumulative_mean(['TEX-021'],['2026-11-06'],['2026-11-11'])[0]
    assert np.isclose(one,a+b)
    assert 'TEX-021' not in model.ids and 'TEX-060' not in model.ids
    assert one>0


def test_training_and_internal_cutoffs():
    summary,models=load_selected()
    assert summary['train_n']==3262 and summary['holdout_n']==427
    for family in summary['final_fits'].values():
        for fit in family.values():
            assert fit['cutoff']<='2026-08-31'
            assert fit['success'] and np.isfinite(fit['objective'])
    for fold in summary['folds']:
        assert fold['fold_cutoff']<fold['fold_end']<='2026-08-31'


def test_selected_only_from_internal_scores():
    summary,_=load_selected()
    assert summary['selected_model']==min(summary['internal_mae'],key=summary['internal_mae'].get)


def test_holdout_confusion_and_effective_denominators():
    summary,_=load_selected()
    for family in summary['metrics'].values():
        assert sum(x['n_visits'] for x in family.values())==427
        assert sum(x['n_missing_weight'] for x in family.values())==17
        assert sum(x['alerts']['actual_overflows'] for x in family.values())==91
        for x in family.values():
            cf=x['alerts'];assert sum(cf[k] for k in ['tp','fp','fn','tn'])==x['n_visits']
            assert x['physical_non_censored']['n']<x['physical_all_known_proxy']['n']


def test_s2_independent_when_sensor_file_blocked(monkeypatch):
    summary,models=load_selected()
    inv=pd.read_csv(ROOT/'data/raw/contenedores.csv',parse_dates=['fecha_alta'])
    hist=pd.read_csv(ROOT/'data/raw/historico_recogidas.csv',parse_dates=['fecha'])
    expected=target_states(models,inv,hist,summary['alpha'])
    original=builtins.open
    def blocked(file,*args,**kwargs):
        if 'lecturas_sensores' in str(file):raise PermissionError('Sensor intentionally blocked')
        return original(file,*args,**kwargs)
    monkeypatch.setattr(builtins,'open',blocked)
    actual=target_states(models,inv,hist,summary['alpha'])
    assert json.dumps(expected,sort_keys=True)==json.dumps(actual,sort_keys=True)
    assert all(0<=r['kg_expected']<=r['capacity_kg'] for r in actual)
    assert all(0<=r['p_current']<=r['p_defer']<=1 for r in actual)
    assert all(r['kg_p05']<=r['kg_p95'] for r in actual)


def test_segment_slopes_do_not_connect_reset():
    s=pd.DataFrame({'fecha_hora':pd.date_range('2026-10-01 06:00',periods=7),
                    'nivel_pct':[10,20,30,0,10,20,30]})
    slopes=segment_slopes(s,pd.to_datetime(['2026-10-04']),220)
    assert len(slopes)==2
    assert all(np.isclose(r['rate'],22) for r in slopes)


def test_three_missing_sensor_readings_propagated():
    summary,models=load_selected()
    inv=pd.read_csv(ROOT/'data/raw/contenedores.csv',parse_dates=['fecha_alta'])
    hist=pd.read_csv(ROOT/'data/raw/historico_recogidas.csv',parse_dates=['fecha'])
    sensor=pd.read_csv(ROOT/'data/raw/lecturas_sensores.csv',parse_dates=['fecha_hora'])
    fallback=target_states(models,inv,hist,summary['alpha'])
    rows=build_sensor_states(inv,hist,sensor,fallback)
    missing={r['id']:r for r in rows if r['origin']=='reconstruido'}
    assert set(missing)=={'ACE-012','ACE-013','TEX-022'}
    assert missing['ACE-012']['age_days']==2
    assert missing['ACE-013']['age_days']==missing['TEX-022']['age_days']==1
    again=build_sensor_states(inv,hist,sensor,fallback)
    assert rows==again
