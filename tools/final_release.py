"""Cierre editorial, limpieza acotada y ZIP de la versión final."""
from pathlib import Path
import json,os,shutil,hashlib,zipfile,sys
ROOT=Path(__file__).resolve().parents[1];DEST=ROOT.parent/'entrega_final'
REPO='https://github.com/Juandeleongarcia/madre-coraje-route-optimization';WEB='https://juandeleongarcia.github.io/madre-coraje-route-optimization/'
sys.path.insert(0,str(ROOT/'src'))
from madre_coraje.io_data import verify_originals,write_json

def main():
 app=json.loads((ROOT/'outputs/results.json').read_text(encoding='utf-8'));audit=json.loads((ROOT/'outputs/final_audit.json').read_text(encoding='utf-8'))
 readme=f'''# Madre Coraje: optimización de rutas de recogida

**Universidad Alfonso X el Sabio — 4.º de Ingeniería Matemática**  
Módulo: Rutas de recogida y logística inversa.  
**Equipo:** Juan de León, Juan Hevia y Alejandro Déniz.

[Aplicación HTML]({WEB}) · [Matemáticas](docs/DOCUMENTACION_MATEMATICA.md) · [Seis respuestas](docs/RESPUESTAS_ENUNCIADO.md) · [Estado definitivo](FINAL_STATUS.md)

Proyecto académico sobre una red sintética docente de 60 contenedores textiles y 30 de aceite en Jerez. Compara recogidas con sensores y estimación estadística sin sensores, con capacidad, ventanas horarias y viajes consecutivos de un único vehículo por residuo.

![Operaciones y rutas](outputs/frontend/operaciones.png)

## Metodología y resultados

Diagnóstico **observado en 2025**: 1.395 visitas textiles y 383 de aceite, con 274 y 68 desbordamientos. Los kilómetros son **reconstruidos** con visitas registradas y matriz original, sin reaplicar 1,35.

Predicción Gamma censurada, pooling y ruido de báscula. Selección en tres folds temporales internos, entrenamiento hasta 31/08/2026 y 427 visitas holdout. Se conserva el baseline operativo seleccionado internamente, aunque el avanzado mejore después en holdout.

| MAE en holdout, proxy físico no censurado | Textil | Aceite |
|---|---:|---:|
| Baseline censurado | 23,98 kg | 9,55 kg |
| Gamma estacional | 21,04 kg | 5,62 kg |

El operativo anticipa 88/91 episodios observados en visitas, con 74 falsas alarmas: recall 96,70%, precisión 54,32% y F1 69,57%. No se conoce el instante exacto del primer desborde. Cuatro planes del 23/11/2026 pasan validador independiente. La heurística reserva capacidad completa y no certifica optimalidad global.

**Año tipo simulado:** 19.330,92 € sin sensores frente a 21.599,86 € con 90 sensores, incluido CAE de 4.914 €. Se recomienda no instalarlos bajo el escenario central. Los conjuntos parciales evaluados tampoco mejoran el coste sin sensores. Precio teórico de equilibrio 38,95 €/sensor, reducción exigente del 76,4%. Umbrales contables alternativos: 46,34 €/h conductor o 7,81 veces el coste de episodio. La decisión resiste los rangos moderados analizados.

## Abrir la aplicación

La web es **HTML5/CSS3/JavaScript estático** con JSON/CSV precalculados, sin Python en el navegador.

Alternativa local con Python instalado: doble clic en `iniciar_app.bat` o desde esta carpeta:

```powershell
python serve.py
```

Abre `http://127.0.0.1:8765/` o el siguiente puerto libre. `Ctrl+C` cierra. Solo sirve `frontend/`. No entrena al abrir. Leaflet, Plotly y recursos locales permiten demo sin Internet. El mapa es geográfico esquemático, sin itinerarios por calles.

## Instalar, reproducir y probar

Python 3.13 de 64 bits es la versión comprobada. Para recalcular, incorporar los originales del canal docente, con SHA256 definidos en `config/original_hashes.json`.

```powershell
python -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements-lock.txt
.\\.venv\\Scripts\\python.exe -X utf8 main.py --all
.\\.venv\\Scripts\\python.exe -m pytest -q
```

`--all` ajusta, valida, calcula rutas y simula el año. `--s2-only` no abre sensores. `--cached` reutiliza exclusivamente el pickle propio. El test opcional `tests/browser_smoke.py` requiere Chrome y websocket-client. Hay 54 pruebas Python superadas y verificación real de Chrome local sin red externa.

## Estructura

| Ruta | Contenido |
|---|---|
| `src/madre_coraje/` | Contratos, modelos, validación, rutas, economía y simulación |
| `config/`, `models/` | Parámetros, hashes y modelos congelados |
| `outputs/` | Métricas, rutas, hojas, año simulado y figuras |
| `frontend/` | Aplicación estática, resultados y bibliotecas con licencias |
| `tests/` | Pruebas numéricas, de restricciones e independencia |
| `docs/` | Matemáticas, seis respuestas, matriz y auditoría final |

## Origen y limitaciones

La profesora proporcionó la plantilla inicial `sim-madre-coraje-route-optimization-main`, los cuatro CSV y el PDF del caso UAX de noviembre de 2026. No se encontró autorización explícita de republicación pública de los originales: permanecen locales, excluidos de Git. Un clon puede visualizar resultados; para recalcular, incorporar archivos recibidos por canal docente. [Publicación y atribuciones](docs/PUBLICACION.md).

Los datos son sintéticos y no representan la operación real de la Fundación. Báscula, demanda latente y stock físico son distintos. El reloj histórico 06:00 es una convención. Los intervalos son condicionales, sin toda incertidumbre paramétrica. El año simulado usa demanda común y estados por política; su recomendación depende del generador. El ranking y las rutas heurísticas no son óptimos globales certificados.

Para escalar a 20 naves y 1.512 contenedores: partición por depósito/residuo, modelo jerárquico e integración de vaciados y tiempos reales. Esta instancia docente no acredita ese rendimiento operativo.
'''
 (ROOT/'README.md').write_text(readme,encoding='utf-8')
 (ROOT/'docs/PUBLICACION.md').write_text(f'''# Publicación y atribuciones

Repositorio del equipo: {REPO}\n\nAplicación HTML: {WEB}

El enunciado, cuatro CSV y README docente proceden de la plantilla original facilitada por la profesora. No se encontró licencia explícita de republicación pública. Se conservan localmente con hashes y quedan excluidos de Git. Los resultados docentes son sintéticos, sin datos personales ni credenciales detectados. La publicación autorizada incluye código propio y resultados necesarios para evaluar y visualizar el proyecto. El workflow sube exclusivamente frontend a Pages, con licencias de Leaflet/Plotly conservadas.

El ZIP académico privado incluye originales para reproducir, sin conceder una autorización de redistribución pública de esos materiales. El PowerPoint original UAX queda fuera del repositorio y no se modifica. La presentación elaborada sobre la plantilla se entrega por separado para la exposición.
''',encoding='utf-8')
 # Mejora la respuesta explícita de sensorización parcial, sin alterar ranking ni modelos.
 ranking=app['annual']['ranking'];partial='\n\n## Sensorización parcial: respuesta concreta\n\nSi se decidiera un piloto por motivos de servicio, no de rentabilidad demostrada, priorizaríamos: '+', '.join(r['id'] for r in ranking[:10])+'. El score es λ·[p(1−p)+0,05]·(sd_tasa·h)/C: combina coste de error, riesgo e incertidumbre. No contiene lecturas usadas para entrenar S2 ni certifica optimalidad global de instalación. Se evaluaron conjuntos anidados de10/30/60/90 con demanda común; ninguno supera a0sensores en coste total. La información compartida por rutas impide interpretar el score como ahorro marginal independiente.\n\n'
 partial+='|Sensores|Coste anual simulado €|\n|---|---:|\n'+'\n'.join(f"|{int(r['sensors'])}|{r['total_cost']:.2f}|" for r in app['annual']['policies'])
 for name in ['RESPUESTAS_ENUNCIADO.md','DOCUMENTACION_MATEMATICA.md']:
  p=ROOT/'docs'/name;t=p.read_text(encoding='utf-8').split('\n\n## Auditoría final de sensibilidad')[0]
  t+='\n\n## Auditoría final de sensibilidad\n\n'+app['sensitivity']['final_conclusion']+' Los análisis reoptimizados de riesgo/capacidad previos permanecen válidos. No se reentrena ni resimula sin motivo.\n'+partial
  p.write_text(t,encoding='utf-8')
 p=ROOT/'docs/MATRIZ_REQUISITOS.md';t=p.read_text(encoding='utf-8')
 t=t.replace('Parcialmente cumplido | outputs/sensitivity.json','Cumplido (robustez y umbrales explícitos) | outputs/sensitivity.json')
 t=t.replace('Pendiente de Fase 3 | frontend','Cumplido documentalmente; ensayo humano pendiente | frontend')
 t+='\n\n## Cierre final solicitado\n\nQ6.01: revisado conforme a la instrucción final que admite robustez en los rangos moderados y umbral teórico si no aparece un cruce. No se fuerza un cambio moderado inexistente. Exposición de tres personas según instrucción del equipo, aunque el enunciado menciona dos. Se entregan9diapositivas y guion de10min; falta únicamente el ensayo humano, que no puede acreditarse por contar palabras. X01 sigue parcial como mejora opcional: no hay bootstrap paramétrico completo.\n'
 p.write_text(t,encoding='utf-8')
 # Limpieza: objetivos resueltos solo bajo ROOT; no toca .venv, .git ni originales.
 removed=[]
 for parent,dirs,files in os.walk(ROOT):
  dirs[:]=[d for d in dirs if d not in ['.venv','.git']]
  for d in list(dirs):
   if d in ['__pycache__','.pytest_cache','.ruff_cache']:
    target=(Path(parent)/d).resolve();assert target.is_relative_to(ROOT.resolve());shutil.rmtree(target);dirs.remove(d);removed.append(str(target.relative_to(ROOT)))
 for name in ['outputs/pipeline.log','outputs/revision_pdf.txt','outputs/delivery_result.txt','outputs/risk_sensitivity_progress.json','outputs/capacity_sensitivity_progress.json','outputs/annual/progress.json','outputs/frontend/browser_smoke_console.txt','outputs/frontend/smoke_log.txt','tools/finalize_delivery.py']:
  target=(ROOT/name).resolve();assert target.is_relative_to(ROOT.resolve())
  if target.exists():target.unlink();removed.append(name)
 verify_originals();write_json(ROOT/'outputs/release_metadata.json',{'repo':REPO,'web':WEB,'removed':removed,'team':['Juan de León','Juan Hevia','Alejandro Déniz'],'slides':9,'speech_seconds':600,'speech_distribution_seconds':[150,210,240],'original_hashes':verify_originals()})
 print('README/documentos actualizados y limpieza acotada:',len(removed))
if __name__=='__main__':main()
