"""Deterministic feasible multi-trip routing for one physical vehicle per waste.

This module constructs heuristics, not globally certified optima. Every trip is
scheduled after the preceding trip's return AND unloading. Loads are reserved at
the full physical capacity of each container, independently of predicted kg.
"""
from __future__ import annotations

from copy import deepcopy
from itertools import permutations
from math import ceil, isfinite, sqrt
from typing import Any

import numpy as np
import pandas as pd
from scipy.special import gammainc, gammaincc
from scipy.stats import norm

PARAMS = {
    'TEX': {'capacity': 1400., 'container': 220., 'km_cost': .42,
            'service': 6., 'unload': 20., 'overflow': 30.},
    'ACE': {'capacity': 600., 'container': 130., 'km_cost': .26,
            'service': 4., 'unload': 15., 'overflow': 20.},
}
HORIZON_MIN = 420. - 1. / 60.
SPEED_KMH = 25.
DRIVER_EUR_HOUR = 21.


def clock(minutes: float) -> str:
    """Display clock only. Numeric feasibility never uses a rounded clock."""
    seconds = int(round(8 * 3600 + minutes * 60))
    return f'{seconds // 3600:02d}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}'


def _finite(value: Any, default: float = 0.) -> float:
    try:
        value = float(value)
    except (ValueError, TypeError):
        return default
    return value if isfinite(value) else default


def _prob(value: Any) -> float:
    return float(np.clip(_finite(value), 0., 1.))


def _gamma_mean_capped(shape: float, scale: float, capacity: float) -> float:
    if shape <= 1e-12:
        return 0.
    return float(shape * scale * gammainc(shape + 1., capacity / scale)
                 + capacity * gammaincc(shape, capacity / scale))


def arrival_risk(state: dict, arrival_min: float, waste: str) -> dict:
    """Moment-based risks at the actual arrival; no sunk overflow is charged twice.

    S2 Gamma states use exact Gamma marginal accumulation when shape/scale exist.
    S1 uses a normal moment approximation for the uncertain current sensor state,
    bounded monotonically by its supplied current/defer risks. New increments and
    the fresh post-emptying cycle have a Gamma model with common daily scale.
    These are expected episodes, not an assertion of independence of all bins.
    """
    c = _finite(state.get('capacity_kg'), PARAMS[waste]['container'])
    rate = max(_finite(state.get('rate_kg_day')), 1e-6)
    daily_sd = max(_finite(state.get('rate_sd'), .35 * rate), .01)
    theta = max(_finite(state.get('gamma_scale'), daily_sd ** 2 / rate), .01)
    elapsed = (120. + arrival_min) / 1440.
    horizon = max(_finite(state.get('horizon_days'),
                          (2. if waste == 'TEX' else 7.) + 2. / 24.), elapsed)
    post_days = max(horizon - elapsed - PARAMS[waste]['service'] / 1440., 0.)
    p0 = _prob(state.get('p_current'))
    pdfr = max(p0, _prob(state.get('p_defer')))
    shape = _finite(state.get('gamma_shape'), -1.)
    if shape >= 0. and state.get('origin') == 'estimado':
        a = shape + rate * elapsed / theta
        pre = float(gammaincc(max(a, 1e-10), c / theta))
        expected = _gamma_mean_capped(a, theta, c)
    else:
        current = np.clip(_finite(state.get('kg_expected')), 0., c)
        sd_current = max((_finite(state.get('kg_p95'), current + .04*c)
                          - _finite(state.get('kg_p05'), current - .04*c))/3.2897, .02*c)
        mu = current + rate * elapsed
        sd = sqrt(sd_current**2 + theta*rate*elapsed)
        pre = float(norm.sf((c-mu)/max(sd, 1e-9)))
        # E[min(C,X)] from the normal marginal; lower bound clips to physical zero.
        zz = (c-mu)/max(sd, 1e-9)
        expected = float(np.clip(mu*norm.cdf(zz)-sd*norm.pdf(zz)+c*norm.sf(zz), 0., c))
    pre = min(pdfr, max(p0, pre))
    post_shape = rate * post_days / theta
    post = float(gammaincc(max(post_shape, 1e-10), c/theta)) if post_days else 0.
    new_pre = max(0., pre-p0)
    return {'p_pre': pre, 'p_post': post, 'p_pre_new': new_pre,
            'expected_episodes_served': new_pre+post,
            'expected_episodes_deferred': max(0., pdfr-p0),
            'p_any_new_if_served': new_pre+post-new_pre*post,
            'kg_expected_at_arrival': expected}


class _Network:
    def __init__(self, inventory: pd.DataFrame, distances: pd.DataFrame, waste: str,
                 states: list[dict]):
        self.waste = waste
        self.params = PARAMS[waste]
        self.inv = inventory.set_index('id') if 'id' in inventory.columns else inventory
        self.ids = distances.index.tolist()
        self.lookup = {v: i for i, v in enumerate(self.ids)}
        self.matrix = distances.to_numpy(float)
        self.states = {row['id']: row for row in states}
        self.restricted = {i: str(self.inv.loc[i, 'zona_restringida']).lower() == 'si'
                           for i in self.states}
        self.reserved = {i: float(self.inv.loc[i, 'capacidad_kg']) for i in self.states}

    def distance(self, a: str, b: str) -> float:
        return float(self.matrix[self.lookup[a], self.lookup[b]])

    def layout(self, trips: list[list[str]], strict: bool = True) -> dict | None:
        """Geometry/time evaluator private to the constructor, never the validator."""
        time = 0.
        km = 0.
        details = []
        for route in trips:
            if not route:
                continue
            reserve = sum(self.reserved[i] for i in route)
            if reserve > self.params['capacity'] + 1e-8:
                return None
            start = time
            trip_km = 0.
            previous = 'BASE'
            arrivals = []
            for i in route:
                arc = self.distance(previous, i)
                trip_km += arc
                time += arc * 60. / SPEED_KMH
                arrivals.append(time)
                time += self.params['service']
                if strict and self.restricted[i] and time > 180. + 1e-9:
                    return None
                previous = i
            arc = self.distance(previous, 'BASE')
            trip_km += arc
            time += arc * 60. / SPEED_KMH
            returned = time
            time += self.params['unload']
            if strict and time > HORIZON_MIN + 1e-9:
                return None
            km += trip_km
            details.append({'ids': list(route), 'arrivals': arrivals, 'start': start,
                            'return': returned, 'end': time, 'km': trip_km,
                            'reserved': reserve})
        return {'km': km, 'finish': time, 'trips': details,
                'movement_cost': km*self.params['km_cost']+DRIVER_EUR_HOUR*time/60.}


def _priority(row: dict, restricted: bool = False) -> tuple:
    full = _finite(row.get('level_pct')) >= 96. or _prob(row.get('p_current')) >= .5
    days = max(_finite(row.get('days_to_full'), 999.), 0.)
    excess = max(_prob(row.get('p_defer'))-_prob(row.get('alpha', .2)), 0.)
    # Full/urgent status first; restricted access is handled by feasibility rather
    # than by an invented monetary premium.
    return (not full, days, -excess, -_prob(row.get('p_defer')), row['id'])


def _candidate(row: dict) -> bool:
    return (_prob(row.get('p_defer')) > _prob(row.get('alpha', .2))
            or _finite(row.get('level_pct')) >= 96.
            or _prob(row.get('p_current')) >= .5
            or _finite(row.get('days_to_full'), 999.) < 2./24.)


def _service_tuple(trips: list[list[str]], states: dict[str, dict], candidates: list[str],
                   network: _Network) -> tuple:
    served = {i for trip in trips for i in trip}
    missing = [states[i] for i in candidates if i not in served]
    full_missed = sum(_finite(r.get('level_pct')) >= 96. or _prob(r.get('p_current')) >= .5
                      for r in missing)
    excess = sum(max(_prob(r.get('p_defer'))-_prob(r.get('alpha', .2)), 0.) for r in missing)
    layout = network.layout(trips)
    if layout is None:
        return (float('inf'),)*4
    return full_missed, round(excess, 12), len(missing), layout['movement_cost']


def _insert(network: _Network, trips: list[list[str]], node: str) -> list[list[str]] | None:
    best = None
    best_key = None
    for k in range(len(trips)+1):
        if k == len(trips):
            proposals = [trips+[[node]]]
        else:
            proposals = []
            if sum(network.reserved[i] for i in trips[k])+network.reserved[node] <= network.params['capacity']+1e-9:
                for pos in range(len(trips[k])+1):
                    q = [list(t) for t in trips]
                    q[k].insert(pos, node)
                    proposals.append(q)
        for proposal in proposals:
            layout = network.layout(proposal)
            if layout is None:
                continue
            key = (layout['movement_cost'], layout['km'], tuple(tuple(t) for t in proposal))
            if best_key is None or key < best_key:
                best_key, best = key, proposal
    return best


def _fast_construct(network: _Network, order: list[str]) -> list[list[str]]:
    """Bounded linear-size insertion variant for paired annual replications."""
    trips: list[list[str]] = []
    for node in order:
        best = None
        key = None
        # Trying all positions in the last two trips is sufficient for the fast
        # simulation policy; exact full mode also inserts into every earlier trip.
        for k in range(max(0, len(trips)-2), len(trips)+1):
            if k == len(trips):
                options = [trips+[[node]]]
            elif sum(network.reserved[i] for i in trips[k])+network.reserved[node] <= network.params['capacity']+1e-9:
                options = []
                for pos in range(len(trips[k])+1):
                    q = [list(t) for t in trips]; q[k].insert(pos, node); options.append(q)
            else:
                options = []
            for q in options:
                evaluated = network.layout(q)
                if evaluated is not None:
                    kk = evaluated['movement_cost'], tuple(tuple(t) for t in q)
                    if key is None or kk < key:
                        best, key = q, kk
        if best is not None:
            trips = best
    return trips


def _construct(network: _Network, order: list[str]) -> list[list[str]]:
    trips: list[list[str]] = []
    # A Centre-first alternative changes construction order, not actual urgency.
    # Eviction must use the original service priority, otherwise every earlier
    # insertion would be considered more urgent merely because it was tried first.
    priority_order = sorted(order, key=lambda i: _priority(network.states[i]))
    rank = {node: k for k, node in enumerate(priority_order)}
    for node in order:
        inserted = _insert(network, trips, node)
        if inserted is not None:
            trips = inserted
            continue
        # Repair a deadline conflict by evicting only lower-priority points.
        # This matters in alternative starts placing Centre early.
        others = [i for t in trips for i in t if rank[i] > rank[node]]
        for victim in reversed(sorted(others, key=lambda i: rank[i])):
            reduced = [[i for i in t if i != victim] for t in trips]
            reduced = [t for t in reduced if t]
            q = _insert(network, reduced, node)
            if q is not None:
                trips = _insert(network, q, victim) or q
                break
    return trips


def _local_improve(network: _Network, trips: list[list[str]]) -> tuple[list[list[str]], dict]:
    counts = {'two_opt': 0, 'relocate': 0, 'swap': 0, 'trip_swap': 0}
    current = [list(t) for t in trips]
    current_layout = network.layout(current)
    assert current_layout is not None
    # For a fixed served set the service lexicographic component is invariant.
    # The acceptance cost includes expected new episodes, evaluated at arrivals.
    cache: dict[tuple[str, float], float] = {}
    deferred = set(network.states)-{i for t in trips for i in t}
    deferred_events = sum(max(0., _prob(network.states[i].get('p_defer'))-
                             _prob(network.states[i].get('p_current'))) for i in deferred)
    def monetary(layout):
        events = deferred_events
        for t in layout['trips']:
            for i, arrival in zip(t['ids'], t['arrivals']):
                key = i, round(arrival, 8)
                if key not in cache:
                    cache[key] = arrival_risk(network.states[i], arrival, network.waste)['expected_episodes_served']
                events += cache[key]
        return layout['movement_cost']+network.params['overflow']*events
    current_cost = monetary(current_layout)
    for _ in range(3):
        improved = False
        candidates: list[tuple[str, list[list[str]]]] = []
        for k, t in enumerate(current):
            for a in range(len(t)-1):
                for b in range(a+2, len(t)+1):
                    q = [list(v) for v in current]; q[k][a:b] = reversed(q[k][a:b])
                    candidates.append(('two_opt', q))
        for k, t in enumerate(current):
            for pos, node in enumerate(t):
                for l, dest in enumerate(current):
                    if k == l:
                        continue
                    if sum(network.reserved[i] for i in dest)+network.reserved[node] > network.params['capacity']+1e-9:
                        continue
                    for ins in range(len(dest)+1):
                        q = [list(v) for v in current]; q[k].pop(pos); q[l].insert(ins, node)
                        candidates.append(('relocate', [v for v in q if v]))
        # Adjacent-trip exchanges contain the useful geographical cross-trip
        # improvements without an unbounded all-pairs neighbourhood.
        for k in range(len(current)-1):
            for a in range(len(current[k])):
                for b in range(len(current[k+1])):
                    q = [list(v) for v in current]
                    q[k][a], q[k+1][b] = q[k+1][b], q[k][a]
                    candidates.append(('swap', q))
            q = [list(v) for v in current]; q[k], q[k+1] = q[k+1], q[k]
            candidates.append(('trip_swap', q))
        best = None
        best_cost = current_cost
        best_kind = None
        for kind, q in candidates:
            layout = network.layout(q)
            if layout is None:
                continue
            # Avoid a costly risk evaluation when even its maximum possible
            # benefit could not offset extra movement cost.
            cost = monetary(layout)
            if cost < best_cost-1e-8:
                best, best_cost, best_kind = q, cost, kind
        if best is not None:
            current, current_cost = best, best_cost
            counts[best_kind] += 1
            improved = True
        if not improved:
            break
    return current, counts


def solve_routes(states: list[dict], inventory: pd.DataFrame, distances: pd.DataFrame,
                 scenario: str, waste: str, improve: bool = True, fast: bool = False) -> dict:
    """Return a JSON-ready feasible plan including every served/deferred point."""
    if waste not in PARAMS:
        raise ValueError(f'Unknown waste {waste!r}')
    inv = inventory.set_index('id') if 'id' in inventory.columns else inventory
    chosen = []
    for row in states:
        if row.get('tipo') == waste:
            r = deepcopy(row)
            r['capacity_kg'] = float(inv.loc[r['id'], 'capacidad_kg'])
            r['kg_expected'] = float(np.clip(_finite(r.get('kg_expected')), 0., r['capacity_kg']))
            r['alpha'] = _prob(r.get('alpha', .2))
            r['p_current'] = _prob(r.get('p_current'))
            r['p_defer'] = max(r['p_current'], _prob(r.get('p_defer')))
            r['candidate'] = _candidate(r)
            chosen.append(r)
    if len({r['id'] for r in chosen}) != len(chosen):
        raise ValueError('Duplicate container states')
    network = _Network(inventory, distances, waste, chosen)
    rows = network.states
    candidates = sorted((r['id'] for r in chosen if r['candidate']), key=lambda i: _priority(rows[i]))
    first = _fast_construct(network, candidates) if fast else _construct(network, candidates)
    initial = network.layout(first)
    assert initial is not None
    trips = first
    moves = {}
    if improve and not fast and candidates:
        # Alternative deterministic order can make scarce Centre windows usable.
        centre_first = sorted(candidates, key=lambda i: (not network.restricted[i], _priority(rows[i])))
        alternatives = [first, _construct(network, centre_first)]
        trips = min(alternatives, key=lambda t: _service_tuple(t, rows, candidates, network))
        trips, moves = _local_improve(network, trips)
        # Try all omitted urgent points once more after local route shortening.
        for node in candidates:
            if all(node not in t for t in trips):
                proposal = _insert(network, trips, node)
                if proposal is not None:
                    trips = proposal
    final = network.layout(trips)
    assert final is not None
    served = {i for t in trips for i in t}
    risk_map = {}
    results = []
    for k, t in enumerate(final['trips'], 1):
        stops = []
        expected = 0.
        reserved = 0.
        previous = 'BASE'
        for order, (i, arrival) in enumerate(zip(t['ids'], t['arrivals']), 1):
            risk = arrival_risk(rows[i], arrival, waste)
            risk_map[i] = risk
            load = risk['kg_expected_at_arrival']
            expected += load
            reserved += network.reserved[i]
            stops.append({'id': i, 'order': order, 'barrio': str(inv.loc[i, 'barrio']),
                          'arrival_min': arrival, 'service_start_min': arrival,
                          'service_end_min': arrival+PARAMS[waste]['service'],
                          'arrival': clock(arrival), 'service_end': clock(arrival+PARAMS[waste]['service']),
                          'kg_expected': load, 'kg_reserved': network.reserved[i],
                          'cumulative_kg_expected': expected, 'cumulative_kg_reserved': reserved,
                          'arc_km': network.distance(previous, i), **risk})
            previous = i
        results.append({'index': k, 'start_min': t['start'], 'return_min': t['return'],
                        'unload_start_min': t['return'], 'end_min': t['end'],
                        'start': clock(t['start']), 'return': clock(t['return']), 'end': clock(t['end']),
                        'km': t['km'], 'kg_expected': expected, 'kg_reserved': reserved,
                        'sequence': ['BASE']+t['ids']+['BASE'], 'stops': stops,
                        'last_arc_km': network.distance(previous, 'BASE')})
    container_rows = []
    events = 0.
    for i in sorted(rows):
        r = rows[i]
        r['served'] = i in served
        r['selected'] = i in served
        r['kg_reserved'] = network.reserved[i] if r['served'] else 0.
        r['barrio'] = str(inv.loc[i, 'barrio'])
        r['lat'] = float(inv.loc[i, 'lat']); r['lon'] = float(inv.loc[i, 'lon'])
        r['restricted'] = network.restricted[i]
        r['priority'] = candidates.index(i)+1 if i in candidates else None
        if i in served:
            r.update(risk_map[i]); r['defer_reason'] = None
            event = r['expected_episodes_served']
            r['trip'] = next(t['index'] for t in results if i in t['sequence'])
        else:
            r['defer_reason'] = ('ventana_centro_o_jornada' if network.restricted[i] else 'capacidad_y_jornada') if r['candidate'] else 'riesgo_inferior_umbral'
            event = max(0., r['p_defer']-r['p_current'])
            r['expected_episodes_deferred'] = event
            r['trip'] = None
        events += event
        r['service_risk_excess'] = max(0., (r.get('p_any_new_if_served', r['p_defer']))-r['alpha'])
        container_rows.append(r)
    transport = final['km']*PARAMS[waste]['km_cost']
    driver = final['finish']*DRIVER_EUR_HOUR/60.
    overflow_cost = PARAMS[waste]['overflow']*events
    kg = sum(t['kg_expected'] for t in results)
    total = transport+driver+overflow_cost
    summary = {'containers': len(served), 'candidates': len(candidates), 'deferred': len(rows)-len(served),
               'urgent_deferred': sum(i not in served for i in candidates),
               'trips': len(results), 'kg_expected': kg, 'kg_reserved': sum(t['kg_reserved'] for t in results),
               'km': final['km'], 'finish_min': final['finish'], 'finish': clock(final['finish']),
               'active_hours': final['finish']/60., 'transport_cost': transport, 'driver_cost': driver,
               'expected_overflows': events, 'existing_overflows_probability_sum': sum(r['p_current'] for r in chosen),
               'overflow_cost': overflow_cost, 'total_cost': total, 'cost_per_kg': total/kg if kg else None,
               'service_risk_excess_sum': sum(r['service_risk_excess'] for r in container_rows)}
    return {'scenario': scenario, 'waste': waste, 'date': '2026-11-23',
            'method': 'Inserción factible y mejora local; sin certificado de optimalidad global',
            'risk_method': 'Gamma para S2; aproximación de momentos para sensor; episodios nuevos desde 06:00',
            'capacity_policy': 'Reserva de capacidad física completa por contenedor',
            'selected_ids': sorted(served), 'deferred_ids': sorted(set(rows)-served),
            'containers': container_rows, 'trips': results, 'summary': summary,
            'benchmark': {'initial_km': initial['km'], 'initial_finish_min': initial['finish'],
                          'initial_served': sum(map(len, first)), 'initial_movement_cost': initial['movement_cost'],
                          'final_km': final['km'], 'final_served': len(served),
                          'final_movement_cost': final['movement_cost'], 'accepted_moves': moves,
                          'fast_simulation_mode': fast}}


def exact_small_tour(ids: list[str], distances: pd.DataFrame) -> dict:
    """Exact distance reference for a fixed subset, not the complete routing case."""
    if len(ids) > 8:
        raise ValueError('Exhaustive benchmark is limited to eight points')
    best = None
    for order in permutations(sorted(ids)):
        seq = ('BASE',)+order+('BASE',)
        length = sum(float(distances.loc[a,b]) for a,b in zip(seq,seq[1:]))
        key = length, order
        if best is None or key < best:
            best = key
    return {'ids': ids, 'km': best[0] if best else 0., 'order': list(best[1]) if best else [],
            'scope': 'Distancia exacta de un subconjunto fijo, sin extrapolar optimalidad al caso completo'}
