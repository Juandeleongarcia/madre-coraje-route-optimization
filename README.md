# Madre Coraje: optimización de rutas de recogida

**Universidad Alfonso X el Sabio — 4.º de Ingeniería Matemática**  
Módulo: Rutas de recogida y logística inversa.  
**Equipo:** Juan de León, Juan Hevia y Alejandro Déniz.

[Aplicación HTML](https://juandeleongarcia.github.io/madre-coraje-route-optimization/) · [Matemáticas](docs/DOCUMENTACION_MATEMATICA.md) · [Seis respuestas](docs/RESPUESTAS_ENUNCIADO.md) · [Estado definitivo](FINAL_STATUS.md)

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
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -X utf8 main.py --all
.\.venv\Scripts\python.exe -m pytest -q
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
