from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import json
import sys

import pandas as pd
import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from madre_coraje.routing import solve_routes, exact_small_tour, arrival_risk
from madre_coraje.route_validator import validate_route
from madre_coraje.history import historical_diagnosis


@pytest.fixture(scope='module')
def data():
    raw=ROOT/'data/raw'
    inv=pd.read_csv(raw/'contenedores.csv')
    h=pd.read_csv(raw/'historico_recogidas.csv',parse_dates=['fecha'])
    d=pd.read_csv(raw/'matriz_distancias.csv',index_col=0)
    return inv,h,d


def states(inv,waste,urgent=10):
    result=[]
    for k,row in enumerate(inv[inv.tipo==waste].to_dict('records')):
        high=k<urgent;c=row['capacidad_kg']
        result.append({'id':row['id'],'tipo':waste,'capacity_kg':c,
                       'level_pct':98. if high else 10.,'kg_expected':.98*c if high else .1*c,
                       'rate_kg_day':10. if waste=='TEX' else 3.,'rate_sd':2.,
                       'kg_p05':.9*c if high else 0.,'kg_p95':c if high else .2*c,
                       'p_current':.7 if high else 0.,'p_defer':.99 if high else .01,
                       'days_to_full':.1 if high else 50.,'origin':'medido','alpha':.15})
    return result


@pytest.mark.parametrize('waste',['TEX','ACE'])
def test_real_network_plan_validates_independently(data,waste):
    inv,_,d=data
    result=solve_routes(states(inv,waste),inv,d,'TEST',waste)
    report=validate_route(result,inv,d)
    assert report['valid'],report['errors']
    assert result['summary']['containers']==10
    assert result['summary']['kg_reserved']>=result['summary']['kg_expected']
    assert result['summary']['finish_min']<420
    assert all(t['kg_reserved']<= (1400 if waste=='TEX' else 600) for t in result['trips'])


@pytest.mark.parametrize('waste',['TEX','ACE'])
def test_empty_selection_cost_per_kg_is_null(data,waste):
    inv,_,d=data
    result=solve_routes(states(inv,waste,urgent=0),inv,d,'TEST',waste)
    assert result['trips']==[]
    assert result['summary']['driver_cost']==0.
    assert result['summary']['cost_per_kg'] is None
    assert validate_route(result,inv,d)['valid']


def test_capacity_pressure_does_not_invent_concurrent_trucks(data):
    inv,_,d=data
    result=solve_routes(states(inv,'TEX',60),inv,d,'TEST','TEX',fast=True)
    assert result['summary']['containers']<60
    assert result['summary']['urgent_deferred']>0
    assert validate_route(result,inv,d)['valid']
    for a,b in zip(result['trips'],result['trips'][1:]):
        assert b['start_min']==a['end_min']
    assert all(r['defer_reason'] for r in result['containers'] if not r['served'])


@pytest.mark.parametrize('mutation',['distance','unload','load','arrival','duplicate','cost','partition'])
def test_validator_rejects_mutated_plans(data,mutation):
    inv,_,d=data
    result=solve_routes(states(inv,'TEX',7),inv,d,'TEST','TEX',improve=False)
    bad=deepcopy(result)
    if mutation=='distance':bad['summary']['km']+=1.
    elif mutation=='unload':bad['trips'][0]['end_min']-=20.
    elif mutation=='load':bad['trips'][0]['stops'][0]['kg_reserved']=0.
    elif mutation=='arrival':bad['trips'][0]['stops'][0]['arrival_min']+=2.
    elif mutation=='duplicate':bad['trips'][0]['stops'].append(deepcopy(bad['trips'][0]['stops'][0]))
    elif mutation=='cost':bad['summary']['overflow_cost']+=1.
    elif mutation=='partition':bad['deferred_ids'].append(bad['selected_ids'][0])
    assert not validate_route(bad,inv,d)['valid']


def test_centre_service_completion_not_arrival_is_constraint():
    inv=pd.DataFrame([{'id':'BASE','tipo':'BASE','capacidad_kg':None,'zona_restringida':'no','barrio':'Base','lat':0.,'lon':0.},
                      {'id':'TEX-001','tipo':'TEX','capacidad_kg':220.,'zona_restringida':'si','barrio':'Centro','lat':0.,'lon':1.}])
    distance=(180.-6.)/2.4
    d=pd.DataFrame([[0.,distance],[distance,0.]],index=['BASE','TEX-001'],columns=['BASE','TEX-001'])
    result=solve_routes(states(inv,'TEX',1),inv,d,'TEST','TEX')
    assert result['summary']['containers']==1
    assert result['trips'][0]['stops'][0]['service_end_min']==pytest.approx(180.)
    assert validate_route(result,inv,d)['valid']
    d.loc['BASE','TEX-001']+=.01;d.loc['TEX-001','BASE']+=.01
    late=solve_routes(states(inv,'TEX',1),inv,d,'TEST','TEX')
    assert late['summary']['containers']==0


def test_reproducible_tie_breaks(data):
    inv,_,d=data
    rows=states(inv,'ACE',8)
    a=solve_routes(rows,inv,d,'TEST','ACE')
    b=solve_routes(rows,inv,d,'TEST','ACE')
    assert json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True)


def test_existing_episode_not_charged_again():
    row={'capacity_kg':220.,'kg_expected':220.,'kg_p05':215.,'kg_p95':220.,
         'rate_kg_day':.01,'rate_sd':.01,'p_current':1.,'p_defer':1.,'origin':'medido'}
    risk=arrival_risk(row,10.,'TEX')
    assert risk['p_pre']==1.
    assert risk['p_pre_new']==0.
    assert risk['expected_episodes_deferred']==0.
    assert risk['expected_episodes_served']<1e-6


def test_exact_benchmark_fixed_small_subset(data):
    _,_,d=data
    result=exact_small_tour(['TEX-001','TEX-002','TEX-003'],d)
    assert set(result['order'])=={'TEX-001','TEX-002','TEX-003'}
    assert result['km']>0
    with pytest.raises(ValueError):exact_small_tour(list(d.index[1:10]),d)


def test_diagnosis_uses_2025_and_preserves_every_visit(data):
    inv,h,d=data
    result=historical_diagnosis(inv,h,d)
    assert result['by_waste']['TEX']['visits']==1395
    assert result['by_waste']['ACE']['visits']==383
    assert result['by_waste']['TEX']['kg_raw']==pytest.approx(184927.)
    assert result['by_waste']['ACE']['kg_raw']==pytest.approx(29401.4)
    assert result['total_observed_overflow_cost']==9580.
    actual=sum(len(t['stops']) for day in result['reconstructed_days'] for t in day['trips'])
    assert actual==1778
    assert sum(r['missing_weights'] for r in result['by_waste'].values())==66
    assert all(day['date'].startswith('2025-') for day in result['reconstructed_days'])
