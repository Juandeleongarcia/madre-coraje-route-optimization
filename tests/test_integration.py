"""Checks against the real, regenerated delivery outputs (no fabricated metrics).

Run the complete pipeline first. The S2 isolation test regenerates only the two
S2 plans from the project's frozen cache and blocks every sensor-file open.
It never renames or modifies any original input.
"""
from __future__ import annotations

import builtins
import csv
import hashlib
import io
import json
from math import isfinite
from pathlib import Path
import runpy
import sys

import pandas as pd
import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from madre_coraje.io_data import load_data
from madre_coraje.route_validator import validate_route


def read_json(path):
    def reject_constant(value):
        raise ValueError(f'JSON no finito: {value}')
    return json.loads((ROOT/path).read_text(encoding='utf-8'),parse_constant=reject_constant)


def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()


@pytest.fixture(scope='module')
def originals():
    return load_data()


@pytest.fixture(scope='module')
def app():
    return read_json('outputs/results.json')


@pytest.mark.parametrize('relative',[
    'data/raw/contenedores.csv','data/raw/historico_recogidas.csv',
    'data/raw/lecturas_sensores.csv','data/raw/matriz_distancias.csv',
    'docs/assignment/ENUNCIADO.pdf'])
def test_five_original_hashes(relative):
    expected=read_json('config/original_hashes.json')
    assert len(expected)==5
    assert sha(relative)==expected[relative]


@pytest.mark.parametrize('key',['S1_TEX','S1_ACE','S2_TEX','S2_ACE'])
def test_four_exported_routes_independent_replay(originals,app,key):
    inv,_,distances=originals
    route=read_json(f'outputs/planning/{key}.json')
    report=validate_route(route,inv,distances)
    assert report['valid'],report['errors']
    assert app['routes'][key]==route
    s=route['summary']
    assert s['finish_min']<420.
    assert s['total_cost']==pytest.approx(s['transport_cost']+s['driver_cost']+s['overflow_cost'])
    assert set(route['selected_ids']).isdisjoint(route['deferred_ids'])
    assert len(route['containers'])==(60 if route['waste']=='TEX' else 30)


def test_json_outputs_are_strictly_finite():
    checked=[]
    for folder in ['outputs','frontend/data','config','models']:
        for path in (ROOT/folder).rglob('*.json'):
            data=read_json(path.relative_to(ROOT))
            def walk(value):
                if isinstance(value,dict):
                    for child in value.values():walk(child)
                elif isinstance(value,list):
                    for child in value:walk(child)
                elif isinstance(value,float):assert isfinite(value),str(path)
            walk(data);checked.append(path)
    assert len(checked)>=15


def test_frontend_uses_identical_calculated_data(app):
    assert read_json('frontend/data/app.json')==app
    assert (ROOT/'frontend/data/app.json').read_bytes()==(ROOT/'outputs/results.json').read_bytes()
    for key in ['S1_TEX','S1_ACE','S2_TEX','S2_ACE']:
        source=ROOT/f'outputs/route_sheets/{key}.csv'
        delivered=ROOT/f'frontend/data/{key}.csv'
        assert source.read_bytes()==delivered.read_bytes()


@pytest.mark.parametrize('key',['S1_TEX','S1_ACE','S2_TEX','S2_ACE'])
def test_csv_driver_sheet_matches_routes(key):
    route=read_json(f'outputs/planning/{key}.json')
    with (ROOT/f'outputs/route_sheets/{key}.csv').open(encoding='utf-8-sig',newline='') as stream:
        rows=list(csv.DictReader(stream))
    actual=[r['id'] for r in rows if r['evento']=='RECOGIDA']
    planned=[s['id'] for t in route['trips'] for s in t['stops']]
    assert actual==planned
    deferred=[r for r in rows if r['evento']=='APLAZADO']
    assert {r['id'] for r in deferred}==set(route['deferred_ids'])
    assert all(r['motivo'] for r in deferred)
    assert sum(r['evento']=='SALIDA BASE' for r in rows)==len(route['trips'])
    assert sum(r['evento']=='RETORNO Y DESCARGA' for r in rows)==len(route['trips'])


def test_validation_dataset_and_independent_sensor_contrast(app):
    v=read_json('outputs/validation/metrics.json')
    assert v['train_n']==3262 and v['holdout_n']==427
    assert v['train_cutoff']=='2026-08-31'
    for fold in v['folds']:
        assert fold['fold_cutoff']<'2026-09-01'
        assert fold['fold_end']<='2026-08-31'
        assert fold['fold_cutoff']<fold['fold_end']
    contrast=read_json('outputs/comparison_sensor.json')
    assert contrast['n']==87
    assert not {'ACE-012','ACE-013','TEX-022'} & {r['id'] for r in contrast['rows']}
    assert sum(x['n'] for x in contrast['by_waste'].values())==87
    assert contrast==app['predictive']['sensor_comparison']


def test_s2_seal_matches_files_and_model_cutoff():
    frozen=read_json('outputs/planning/S2_frozen.json')
    assert frozen['cutoff']=='2026-08-31'
    assert frozen['sensors_read'] is False
    assert len(frozen['hashes'])==5
    for name,digest in frozen['hashes'].items():assert sha(name)==digest


def test_annual_replica_ledgers_balance_and_costs():
    replicas=read_json('outputs/annual/replicas.json')
    assert len(replicas)>=5
    for row in replicas:
        residual=row['start_stock_kg']+row['input_kg']-row['kg_collected']-row['kg_lost']-row['end_stock_kg']
        assert abs(residual)<1e-6
        assert abs(row['mass_balance_error'])<1e-6
        assert row['kg_collected']>=0 and row['kg_lost']>=0 and row['episodes']>=0
        assert row['planning_calls']==208
        assert row['transport_cost']==pytest.approx(.42*row['by_waste']['TEX']['km']+.26*row['by_waste']['ACE']['km'])
        assert row['driver_cost']==pytest.approx(21*row['hours'])
        assert row['overflow_cost']==pytest.approx(30*row['by_waste']['TEX']['episodes']+20*row['by_waste']['ACE']['episodes'])
        assert row['operating_cost']==pytest.approx(row['transport_cost']+row['driver_cost']+row['overflow_cost'])
        assert row['sensor_cost']==pytest.approx(54.6*row['sensors'])
        assert row['total_cost']==pytest.approx(row['operating_cost']+row['sensor_cost'])
        assert row['cost_per_kg']==pytest.approx(row['total_cost']/row['kg_collected'])
        assert row['driver_full_day_cost']==pytest.approx(147*row['active_vehicle_days'])
    # Exactly common exogenous demand across policies within a paired replication.
    groups={}
    for row in replicas:groups.setdefault(row['replica'],[]).append(row)
    for group in groups.values():
        assert len({r['policy'] for r in group})==5
        assert len({r['seed'] for r in group})==1
        assert max(r['input_kg'] for r in group)-min(r['input_kg'] for r in group)<1e-8


def test_annual_summaries_and_sensor_accounting(app):
    annual=read_json('outputs/annual/summary.json')
    replicas=read_json('outputs/annual/replicas.json')
    assert annual==app['annual']
    assert len(annual['ranking'])==90
    assert len({r['id'] for r in annual['ranking']})==90
    for policy,row in annual['by_policy'].items():
        group=[r for r in replicas if r['policy']==policy]
        assert len(group)==annual['replicas']
        for key in ['operating_cost','total_cost','km','kg_collected','episodes','driver_cost','overflow_cost']:
            assert row[key]==pytest.approx(sum(r[key] for r in group)/len(group))
        assert len(row['sensor_ids'])==round(row['sensors'])
    delta=annual['by_policy']['S2']['operating_cost']-annual['by_policy']['S1']['operating_cost']
    assert annual['operating_saving']==pytest.approx(delta)
    assert annual['net_saving']==pytest.approx(delta-4914)
    assert annual['best_policy']==min(annual['policies'],key=lambda x:x['total_cost'])['policy']
    if delta>1944:assert annual['payback_years']==pytest.approx(14850/(delta-1944))
    else:assert annual['payback_years'] is None


def test_break_even_formula_and_substitution(app):
    annual=read_json('outputs/annual/summary.json');sens=read_json('outputs/sensitivity.json')
    delta=annual['operating_saving'];price=sens['break_even_installation']
    assert price==pytest.approx(5*(delta/90-21.6))
    assert abs(delta-90*(21.6+price/5))<1e-8
    assert abs(sens['residual_at_break_even'])<1e-8
    assert sens==app['sensitivity']
    for row in sens['price_grid']:
        assert row['net_saving']==pytest.approx(delta-90*(21.6+row['price']/5))


def test_historical_totals_match_export(app):
    hist=read_json('outputs/historical_2025.json')
    assert hist==app['historical']
    assert hist['by_waste']['TEX']['visits']==1395
    assert hist['by_waste']['ACE']['visits']==383
    assert hist['total_observed_overflow_cost']==9580
    for row in hist['by_waste'].values():
        assert row['total_cost']==pytest.approx(row['transport_cost']+row['driver_cost']+row['overflow_cost'])
        assert row['cost_per_kg_registered']==pytest.approx(row['total_cost']/row['kg_raw'])
        assert row['cost_per_kg_physical_estimated']==pytest.approx(row['total_cost']/row['kg_physical_estimated'])


def test_s2_cli_invariance_with_sensor_file_access_forbidden(monkeypatch):
    """Exercise the actual CLI and fail any attempted sensor access, no renaming."""
    paths=['outputs/planning/S2_TEX.json','outputs/planning/S2_ACE.json',
           'outputs/planning/S2_predictions.json','models/baseline.json','models/gamma.json']
    # Regenerate current-code plans first; old outputs may predate a code fix.
    with monkeypatch.context() as context:
        context.setattr(sys,'argv',[str(ROOT/'main.py'),'--s2-only','--cached'])
        runpy.run_path(str(ROOT/'main.py'),run_name='__main__')
    before={name:sha(name) for name in paths}
    raw_hash=sha('data/raw/lecturas_sensores.csv')
    opened=[]
    original_builtin=builtins.open;original_io=io.open;original_path=Path.open
    def forbidden(file):
        try:return Path(file).name.lower()=='lecturas_sensores.csv'
        except TypeError:return False
    def guard_builtin(file,*args,**kwargs):
        if forbidden(file):opened.append(str(file));raise PermissionError('Sensor intentionally blocked')
        return original_builtin(file,*args,**kwargs)
    def guard_io(file,*args,**kwargs):
        if forbidden(file):opened.append(str(file));raise PermissionError('Sensor intentionally blocked')
        return original_io(file,*args,**kwargs)
    def guard_path(self,*args,**kwargs):
        if forbidden(self):opened.append(str(self));raise PermissionError('Sensor intentionally blocked')
        return original_path(self,*args,**kwargs)
    with monkeypatch.context() as context:
        context.setattr(builtins,'open',guard_builtin)
        context.setattr(io,'open',guard_io)
        context.setattr(Path,'open',guard_path)
        with pytest.raises(PermissionError):
            builtins.open(ROOT/'data/raw/lecturas_sensores.csv')
        opened.clear()
        context.setattr(sys,'argv',[str(ROOT/'main.py'),'--s2-only','--cached'])
        runpy.run_path(str(ROOT/'main.py'),run_name='__main__')
    assert not opened,'S2 attempted sensor access'
    assert before=={name:sha(name) for name in paths}
    assert raw_hash==sha('data/raw/lecturas_sensores.csv')
    # A CLI regeneration must not leave the delivered frontend describing older
    # decisions. This catches a stale app export after a route-code correction.
    delivered=read_json('frontend/data/app.json')
    for key in ['S2_TEX','S2_ACE']:
        assert delivered['routes'][key]==read_json(f'outputs/planning/{key}.json'),(
            'Reexportar producto completo con --cached --skip-annual tras cambiar rutas')
