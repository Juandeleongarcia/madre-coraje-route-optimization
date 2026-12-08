"""Independent route replay: deliberately does not import the route constructor.

Validate the exported plan against inventory and the original distance matrix.
An invalid arrival/return/load/total is rejected even if the constructor claims it
is feasible. All capacities are physical full-container reserves.
"""
from __future__ import annotations

from math import isfinite
from typing import Any
import pandas as pd


def validate_route(result: dict, inventory: pd.DataFrame, distances: pd.DataFrame,
                   raise_on_error: bool = False) -> dict:
    waste = result.get('waste')
    # Independent transcription from the assignment, not a call into routing.py.
    data = {'TEX': (1400., 220., .42, 6., 20., 30.),
            'ACE': (600., 130., .26, 4., 15., 20.)}
    errors = []
    if waste not in data:
        return {'valid': False, 'errors': ['Residuo desconocido'], 'checks': 0}
    capacity, unit, km_cost, service, unload, overflow = data[waste]
    inv = inventory.set_index('id') if 'id' in inventory.columns else inventory
    allowed = set(inv.index[inv.tipo == waste])
    total_km = 0.
    time = 0.
    seen = []
    expected_kg = 0.
    reserves = 0.
    count_checks = 0
    def close(actual: Any, expected: float, name: str, tol: float = 1e-6):
        nonlocal count_checks
        count_checks += 1
        try:
            ok = isfinite(float(actual)) and abs(float(actual)-expected) <= tol
        except (ValueError, TypeError):
            ok = False
        if not ok:
            errors.append(f'{name}: recibido {actual!r}, recalculado {expected:.9f}')
    records = result.get('containers', [])
    record_by_id = {r.get('id'): r for r in records}
    if len(record_by_id) != len(records):
        errors.append('IDs duplicados en tabla de contenedores')
    if set(record_by_id) != allowed:
        errors.append('La tabla de contenedores no cubre exactamente el residuo')
    for k, trip in enumerate(result.get('trips', []), 1):
        close(trip.get('index'), k, 'Índice de viaje')
        close(trip.get('start_min'), time, f'Viaje {k}: salida tras descarga anterior')
        stops = trip.get('stops', [])
        if not stops:
            errors.append(f'Viaje {k} vacío')
        trip_km = 0.
        trip_expected = 0.
        trip_reserved = 0.
        previous = 'BASE'
        sequence = ['BASE']
        for n, stop in enumerate(stops, 1):
            i = stop.get('id')
            if i not in allowed:
                errors.append(f'ID {i} ajeno a {waste}')
                continue
            if i in seen:
                errors.append(f'Visita duplicada: {i}')
            seen.append(i); sequence.append(i)
            close(stop.get('order'), n, f'{i}: orden')
            arc = float(distances.loc[previous, i])
            if arc < 0 or not isfinite(arc):
                errors.append(f'Arco inválido {previous}/{i}')
            trip_km += arc
            time += 60.*arc/25.
            close(stop.get('arc_km'), arc, f'{i}: arco km')
            close(stop.get('arrival_min'), time, f'{i}: llegada', tol=1./60.)
            close(stop.get('service_start_min'), time, f'{i}: inicio de servicio', tol=1./60.)
            time += service
            close(stop.get('service_end_min'), time, f'{i}: final de servicio', tol=1./60.)
            if str(inv.loc[i, 'zona_restringida']).lower() == 'si' and time > 180.+1e-8:
                errors.append(f'{i}: termina fuera de ventana del Centro')
            reserve = float(inv.loc[i, 'capacidad_kg'])
            close(stop.get('kg_reserved'), reserve, f'{i}: reserva física completa')
            load = stop.get('kg_expected')
            if not isinstance(load, (int, float)) or not isfinite(float(load)) or not 0 <= load <= reserve+1e-6:
                errors.append(f'{i}: carga esperada no física')
                load = 0.
            trip_expected += float(load)
            trip_reserved += reserve
            close(stop.get('cumulative_kg_expected'), trip_expected, f'{i}: acumulado esperado')
            close(stop.get('cumulative_kg_reserved'), trip_reserved, f'{i}: acumulado reserva')
            previous = i
        arc = float(distances.loc[previous, 'BASE'])
        trip_km += arc
        time += 60.*arc/25.
        close(trip.get('last_arc_km'), arc, f'Viaje {k}: arco de regreso')
        close(trip.get('return_min'), time, f'Viaje {k}: regreso', tol=1./60.)
        close(trip.get('unload_start_min'), time, f'Viaje {k}: inicio descarga', tol=1./60.)
        time += unload
        close(trip.get('end_min'), time, f'Viaje {k}: descarga final', tol=1./60.)
        close(trip.get('km'), trip_km, f'Viaje {k}: km')
        close(trip.get('kg_expected'), trip_expected, f'Viaje {k}: carga esperada')
        close(trip.get('kg_reserved'), trip_reserved, f'Viaje {k}: carga reservada')
        if trip_reserved > capacity+1e-6:
            errors.append(f'Viaje {k}: capacidad robusta excedida ({trip_reserved}>{capacity})')
        if trip_expected > trip_reserved+1e-6:
            errors.append(f'Viaje {k}: esperado excede reserva')
        sequence.append('BASE')
        if trip.get('sequence') != sequence:
            errors.append(f'Viaje {k}: secuencia BASE-paradas-BASE incoherente')
        total_km += trip_km; expected_kg += trip_expected; reserves += trip_reserved
    if time >= 420.:
        errors.append('Regreso y descarga no terminan antes de las 15:00')
    selected = set(result.get('selected_ids', []))
    deferred = set(result.get('deferred_ids', []))
    if selected != set(seen):
        errors.append('Selección no coincide con visitas efectivas')
    if selected & deferred or selected | deferred != allowed:
        errors.append('Servidos/aplazados no forman partición exhaustiva')
    for i, record in record_by_id.items():
        if bool(record.get('served')) != (i in selected):
            errors.append(f'{i}: flag served incoherente')
        if i not in selected and not record.get('defer_reason'):
            errors.append(f'{i}: aplazado sin motivo')
        for key in ['p_defer', 'p_current']:
            value = record.get(key)
            if not isinstance(value, (int, float)) or not 0 <= value <= 1:
                errors.append(f'{i}: probabilidad {key} inválida')
    summary = result.get('summary', {})
    close(summary.get('containers'), len(seen), 'Resumen contenedores')
    close(summary.get('trips'), len(result.get('trips', [])), 'Resumen viajes')
    close(summary.get('kg_expected'), expected_kg, 'Resumen kg esperado')
    close(summary.get('kg_reserved'), reserves, 'Resumen kg reservado')
    close(summary.get('km'), total_km, 'Resumen kilómetros')
    close(summary.get('finish_min'), time, 'Resumen final', tol=1./60.)
    close(summary.get('transport_cost'), total_km*km_cost, 'Coste transporte', tol=.01)
    close(summary.get('driver_cost'), 21.*time/60., 'Coste conductor', tol=.01)
    expected_events = 0.
    for record in records:
        if record.get('served'):
            expected_events += max(0., float(record.get('p_pre', 0.))-float(record.get('p_current', 0.)))+float(record.get('p_post', 0.))
        else:
            expected_events += max(0., float(record.get('p_defer', 0.))-float(record.get('p_current', 0.)))
    close(summary.get('expected_overflows'), expected_events, 'Episodios incrementales')
    close(summary.get('overflow_cost'), overflow*expected_events, 'Coste episodios', tol=.01)
    total = total_km*km_cost+21.*time/60.+overflow*expected_events
    close(summary.get('total_cost'), total, 'Coste total', tol=.01)
    if expected_kg:
        close(summary.get('cost_per_kg'), total/expected_kg, 'Coste por kg')
    elif summary.get('cost_per_kg') is not None:
        errors.append('Coste/kg debe ser null si no hay recogida')
    report = {'valid': not errors, 'errors': errors, 'checks': count_checks,
              'recalculated': {'km': total_km, 'finish_min': time, 'kg_expected': expected_kg,
                               'kg_reserved': reserves, 'expected_overflows': expected_events,
                               'total_cost': total}}
    if raise_on_error and errors:
        raise ValueError('Ruta inválida: '+'; '.join(errors))
    return report
