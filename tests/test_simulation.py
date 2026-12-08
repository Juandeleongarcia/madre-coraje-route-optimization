"""Regresiones independientes de información y contabilidad del año tipo."""
from pathlib import Path
import json,sys
import numpy as np
import pytest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from madre_coraje.simulation import simulate_policy
from madre_coraje.io_data import load_data
from madre_coraje.routing import PARAMS

def test_s2_never_uses_sensor_initial_rates():
    inv,history,dist=load_data();ids=inv.loc[inv.tipo!='BASE','id'].tolist()
    # Mismo proceso y creencias; variar solo una entrada que S2 no debe consultar.
    means=np.tile(np.where(inv.loc[inv.tipo!='BASE','tipo'].to_numpy()=='TEX',8.,2.),(365,1))
    settings={'theta_by_type':{'TEX':1.5,'ACE':.7},'alpha':{'TEX':.03,'ACE':.03},'sensor_ids':set(),'seed':123,'warmup':0}
    a=simulate_policy(inv,dist,means,initial_rates={i:.1 for i in ids},**settings)
    b=simulate_policy(inv,dist,means,initial_rates={i:1000 for i in ids},**settings)
    for key in ['km','hours','kg_collected','kg_lost','episodes','input_kg','total_cost']:
        assert a[key]==b[key],key
    assert abs(a['mass_balance_error'])<1e-6

def test_reoptimized_sensitivities_are_honest():
    for name in ['risk_sensitivity','capacity_sensitivity']:
        obj=json.loads((ROOT/'outputs'/f'{name}.json').read_text(encoding='utf-8'))
        assert obj['replicas']==1
        assert obj['grid']
        assert all(abs(r['max_balance_error'])<1e-6 for r in obj['grid'])
        if not obj['crossing_found']:
            assert obj['bracket'] is None
            signs={r['net_saving']>0 for r in obj['grid']}
            assert len(signs)==1
    assert PARAMS['TEX']['capacity']==1400

def test_driver_equilibrium_and_payback_life():
    a=json.loads((ROOT/'outputs/annual/summary.json').read_text(encoding='utf-8'))
    b=a['by_policy']['S2'];s=a['by_policy']['S1']
    sens=json.loads((ROOT/'outputs/sensitivity.json').read_text(encoding='utf-8'))
    hourly=sens['driver_hour_break_even']
    residual=(b['transport_cost']-s['transport_cost']+b['overflow_cost']-s['overflow_cost']+hourly*(b['hours']-s['hours'])-4914)
    assert abs(residual)<.01
    if a['payback_years'] is not None:
        assert a['pays_back_within_life']==(a['payback_years']<=5)
