"""Contratos de entrada. Los sensores se abren únicamente por petición explícita."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

def load_data(root=None, sensors=False):
    root = Path(root or ROOT)
    raw = root/'data/raw'
    inventory = pd.read_csv(raw/'contenedores.csv')
    history = pd.read_csv(raw/'historico_recogidas.csv', parse_dates=['fecha'])
    inventory['fecha_alta'] = pd.to_datetime(inventory.fecha_alta)
    distances = pd.read_csv(raw/'matriz_distancias.csv',index_col=0)
    ids = inventory.id.tolist()
    if len(ids)!=91 or inventory.id.duplicated().any(): raise ValueError('Inventario inválido')
    if set(distances.index)!=set(ids) or set(distances.columns)!=set(ids): raise ValueError('IDs matriz')
    distances=distances.loc[ids,ids]
    if not np.isfinite(distances.values).all() or (distances.values<0).any():raise ValueError('Distancias inválidas')
    if not np.allclose(distances.values,distances.values.T,atol=1e-9) or np.any(np.diag(distances.values)!=0):raise ValueError('Simetría/diagonal')
    if history.duplicated(['id','fecha']).any() or not set(history.id)<=set(ids):raise ValueError('Claves histórico')
    if (history.dias_desde_ultima<=0).any():raise ValueError('Intervalo no positivo')
    ordered=history.sort_values(['id','fecha']);prev=ordered.groupby('id').fecha.shift()
    starts=prev.fillna(ordered.id.map(inventory.set_index('id').fecha_alta))
    if not ((ordered.fecha-starts).dt.days==ordered.dias_desde_ultima).all():raise ValueError('Intervalos incoherentes')
    if sensors:
        readings=pd.read_csv(raw/'lecturas_sensores.csv',parse_dates=['fecha_hora'])
        return inventory,history,distances,readings
    return inventory,history,distances

def json_safe(value):
    if isinstance(value,dict):return {str(k):json_safe(v) for k,v in value.items()}
    if isinstance(value,(list,tuple,np.ndarray)):return [json_safe(v) for v in value]
    if isinstance(value,(np.bool_,bool)):return bool(value)
    if isinstance(value,(np.integer,)):return int(value)
    if isinstance(value,(float,np.floating)):return float(value) if np.isfinite(value) else None
    if isinstance(value,(pd.Timestamp,Path)):return str(value)
    if value is pd.NA or value is pd.NaT:return None
    return value

def write_json(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    text=json.dumps(json_safe(value),ensure_ascii=False,indent=2,allow_nan=False)
    temp=path.with_suffix(path.suffix+'.tmp');temp.write_text(text,encoding='utf-8');temp.replace(path)

def records(df):return json.loads(df.to_json(orient='records',date_format='iso',force_ascii=False))

def sha256(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def verify_originals(root=None,include_sensors=True):
    root=Path(root or ROOT)
    expected=json.loads((root/'config/original_hashes.json').read_text(encoding='utf-8'))
    result={name:sha256(root/name)==digest for name,digest in expected.items() if include_sensors or 'sensores' not in name}
    if not all(result.values()):raise ValueError('Original modificado: '+str(result))
    return result

def data_quality(inv,hist,dist):
    cap=hist.id.map(inv.set_index('id').capacidad_kg)
    return {'containers':int((inv.tipo!='BASE').sum()),'restricted':int((inv.zona_restringida=='si').sum()),
        'visits':len(hist),'missing_weights':int(hist.kg_recogidos.isna().sum()),
        'overflows':int((hist.estado_observado=='desbordado').sum()),
        'above_capacity':int((hist.kg_recogidos>cap).sum()),'distance_shape':list(dist.shape),
        'train':int((hist.fecha<='2026-08-31').sum()),'holdout':int((hist.fecha>'2026-08-31').sum())}
