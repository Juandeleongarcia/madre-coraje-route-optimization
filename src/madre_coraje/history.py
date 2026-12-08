"""2025-only observed diagnosis and explicitly reconstructed fixed-sector tours."""
from __future__ import annotations

import numpy as np
import pandas as pd

_P = {'TEX': {'capacity': 1400., 'km_cost': .42, 'service': 6., 'unload': 20., 'overflow': 30.},
      'ACE': {'capacity': 600., 'km_cost': .26, 'service': 4., 'unload': 15., 'overflow': 20.}}


class _DistanceLookup:
    """Immutable indexed matrix: avoid repeated pandas indexing in 2-opt loops."""
    def __init__(self,frame):
        self.matrix=frame.to_numpy(float)
        self.index={i:k for k,i in enumerate(frame.index)}
        self.columns={i:k for k,i in enumerate(frame.columns)}
        self.loc=self

    def __getitem__(self,pair):
        a,b=pair
        return self.matrix[self.index[a],self.columns[b]]


def _tour_length(route: list[str], distances: pd.DataFrame) -> float:
    seq = ['BASE']+route+['BASE']
    return sum(float(distances.loc[a,b]) for a,b in zip(seq,seq[1:]))


def _fixed_day(groups: list[pd.DataFrame], distances: pd.DataFrame, waste: str,
               missing_upper: bool = False) -> dict:
    """Use recorded sector groups, no invented visits; capacities and reloads.

    Nearest-neighbour prioritizes the restricted subset before unrestricted
    points. 2-opt candidates are accepted only if all Centre service completions
    still fit before 11:00. If historical reconstruction is infeasible it is
    reported, never repaired by silently dropping a recorded visit.
    """
    p = _P[waste]
    time = 0.
    total_km = 0.
    trips = []
    violations = []
    for group in groups:
        info = group.set_index('id').to_dict('index')
        pending = set(info)
        while pending:
            route = []
            load = 0.
            previous = 'BASE'
            while pending:
                allowed = [i for i in pending if load+(info[i]['capacity_kg'] if missing_upper and info[i]['weight_missing'] else info[i]['kg_physical_estimated']) <= p['capacity']+1e-8]
                if not allowed:
                    break
                restricted = [i for i in allowed if str(info[i]['zona_restringida']).lower() == 'si']
                pool = restricted or allowed
                i = min(pool, key=lambda x:(float(distances.loc[previous,x]),x))
                route.append(i); pending.remove(i)
                load += info[i]['capacity_kg'] if missing_upper and info[i]['weight_missing'] else info[i]['kg_physical_estimated']
                previous = i
            if not route:
                raise ValueError('Historical physical unit exceeds vehicle capacity')
            def window_ok(order):
                t = time; prev = 'BASE'
                for j in order:
                    t += 2.4*float(distances.loc[prev,j])+p['service']
                    if str(info[j]['zona_restringida']).lower() == 'si' and t>180.+1e-8:
                        return False
                    prev = j
                return True
            for _ in range(10):
                old = _tour_length(route,distances)
                best = route; length = old
                for a in range(len(route)-1):
                    for b in range(a+2,len(route)+1):
                        q = route[:a]+list(reversed(route[a:b]))+route[b:]
                        dist = _tour_length(q,distances)
                        if dist < length-1e-9 and window_ok(q):
                            best,length = q,dist
                if length >= old-1e-9:
                    break
                route=best
            start = time; stops=[];previous='BASE'
            for n,i in enumerate(route,1):
                arc=float(distances.loc[previous,i]); time +=2.4*arc
                arrival=time; time +=p['service']
                if str(info[i]['zona_restringida']).lower()=='si' and time>180.+1e-8:
                    violations.append(f'{i}: Centro después de 11:00 en reconstrucción')
                stops.append({'id':i,'order':n,'arrival_min':arrival,'service_end_min':time,
                              'kg_physical_estimated':float(info[i]['kg_physical_estimated']),
                              'weight_missing':bool(info[i]['weight_missing'])})
                previous=i
            time +=2.4*float(distances.loc[previous,'BASE']); returned=time;time +=p['unload']
            km=_tour_length(route,distances);total_km+=km
            trips.append({'sector':str(group.sector_actual.iloc[0]),'index':len(trips)+1,
                          'sequence':['BASE']+route+['BASE'],'start_min':start,'return_min':returned,
                          'end_min':time,'kg_physical_estimated':float(load),'km':km,'stops':stops})
    if time>=420.:
        violations.append('Jornada reconstruida excede fin de 15:00')
    return {'km':total_km,'minutes':time,'trips':trips,'violations':violations,
            'feasible_reconstruction':not violations}


def historical_diagnosis(inventory: pd.DataFrame, history: pd.DataFrame,
                         distances: pd.DataFrame) -> dict:
    distances=_DistanceLookup(distances)
    h=history.copy()
    h['fecha']=pd.to_datetime(h.fecha)
    h=h[(h.fecha>='2025-01-01')&(h.fecha<='2025-12-31')].copy()
    required=['capacidad_kg','zona_restringida','sector_actual','barrio','ubicacion']
    if not set(required).issubset(h.columns):
        inv=inventory.reset_index() if 'id' not in inventory.columns else inventory
        h=h.merge(inv[['id']+[v for v in required if v not in h.columns]],on='id',how='left',validate='many_to_one')
    h['capacity_kg']=h.capacidad_kg.astype(float)
    h['weight_missing']=h.kg_recogidos.isna()
    h['kg_physical_estimated']=np.minimum(h.kg_recogidos,h.capacity_kg)
    # Desbordado means the physical unit is at C despite measurement noise.
    h.loc[h.estado_observado=='desbordado','kg_physical_estimated']=h.loc[h.estado_observado=='desbordado','capacity_kg']
    medians=h.groupby(['tipo','estado_observado']).kg_physical_estimated.median()
    fallback={'casi vacío':.125,'medio':.5,'lleno':.875,'desbordado':1.}
    for idx,row in h[h.weight_missing].iterrows():
        value=medians.get((row.tipo,row.estado_observado),np.nan)
        if pd.isna(value):value=fallback[row.estado_observado]*row.capacity_kg
        h.loc[idx,'kg_physical_estimated']=float(value)
    h['kg_physical_estimated']=h.kg_physical_estimated.clip(lower=0)
    h['month']=h.fecha.dt.strftime('%Y-%m')
    all_days=[];by_waste={}
    for waste,g in h.groupby('tipo',sort=True):
        days=[]
        for date,dg in g.groupby('fecha',sort=True):
            # Centre-bearing sectors first, preserving each recorded sector.
            groups=[x for _,x in dg.groupby('sector_actual',sort=True)]
            groups.sort(key=lambda x:(not x.zona_restringida.eq('si').any(),str(x.sector_actual.iloc[0])))
            day=_fixed_day(groups,distances,waste)
            upper=_fixed_day(groups,distances,waste,missing_upper=True)
            day.update({'date':str(date.date()),'waste':waste,'visits':len(dg),
                        'km_missing_upper':upper['km'],'minutes_missing_upper':upper['minutes']})
            days.append(day);all_days.append(day)
        n=len(g); known=int(g.kg_recogidos.notna().sum());kg_raw=float(g.kg_recogidos.sum())
        kg_est=float(g.kg_physical_estimated.sum())
        over=int(g.estado_observado.eq('desbordado').sum());empty=int(g.estado_observado.eq('casi vacío').sum())
        km=sum(d['km'] for d in days);hours=sum(d['minutes'] for d in days)/60.
        transport=km*_P[waste]['km_cost'];driver=hours*21.;overflow=over*_P[waste]['overflow'];total=transport+driver+overflow
        by_waste[waste]={'visits':n,'kg_raw':kg_raw,'kg_registered':kg_raw,'known_weights':known,
                         'missing_weights':n-known,'weight_coverage':known/n,'kg_physical_estimated':kg_est,
                         'empty_visits':empty,'empty_pct':100*empty/n,'overflows':over,'overflow_pct':100*over/n,
                         'km_reconstructed':km,'km_missing_upper':sum(d['km_missing_upper'] for d in days),
                         'active_hours_estimated':hours,'hours_missing_upper':sum(d['minutes_missing_upper'] for d in days)/60.,
                         'operating_days':len(days),'trips':sum(len(d['trips']) for d in days),
                         'transport_cost':transport,'driver_cost':driver,'overflow_cost':overflow,'total_cost':total,
                         'cost_per_kg_registered':total/kg_raw,'cost_per_kg_physical_estimated':total/kg_est,
                         'driver_cost_full_shift':147.*len(days),
                         'infeasible_reconstructed_days':sum(not d['feasible_reconstruction'] for d in days),
                         'kg_physical_low_missing':float(g.loc[~g.weight_missing,'kg_physical_estimated'].sum()),
                         'kg_physical_upper_missing':float(g.loc[~g.weight_missing,'kg_physical_estimated'].sum()+g.loc[g.weight_missing,'capacity_kg'].sum())}
    monthly=[]
    for (month,waste),g in h.groupby(['month','tipo']):
        monthly.append({'month':month,'waste':waste,'visits':len(g),'kg_raw':float(g.kg_recogidos.sum()),
                        'kg_physical_estimated':float(g.kg_physical_estimated.sum()),
                        'overflows':int(g.estado_observado.eq('desbordado').sum()),
                        'empty':int(g.estado_observado.eq('casi vacío').sum())})
    heterogeneity=[]
    for (i,waste),g in h.groupby(['id','tipo']):
        heterogeneity.append({'id':i,'waste':waste,'barrio':str(g.barrio.iloc[0]),'ubicacion':str(g.ubicacion.iloc[0]),
                              'visits':len(g),'kg_registered':float(g.kg_recogidos.sum()),
                              'rate_median_kg_day':float((g.kg_physical_estimated/g.dias_desde_ultima).median()),
                              'empty_pct':100*float(g.estado_observado.eq('casi vacío').mean()),
                              'overflow_pct':100*float(g.estado_observado.eq('desbordado').mean())})
    return {'year':2025,'source':'Solo visitas registradas en 2025',
            'reconstruction':'Vecino más cercano y 2-opt por fecha/residuo/sector; orden y km reconstruidos, no observados',
            'weight_method':'Raw preservado; desbordado físico=C; otros min(raw,C); ausentes mediana 2025 residuo/estado',
            'by_waste':by_waste,'monthly':monthly,'heterogeneity':heterogeneity,'reconstructed_days':all_days,
            'total_observed_overflow_cost':sum(r['overflow_cost'] for r in by_waste.values())}
