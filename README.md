# Madre Coraje · operaciones y logística inversa

Proyecto académico UAX. Planifica recogidas de textil y aceite con sensores o con estimación estadística, compara costes y presenta resultados en una aplicación HTML local. Los datos son sintéticos docentes; no es una aplicación oficial de la Fundación.

## Abrir la aplicación

Con Python 3.13 instalado, **doble clic en `iniciar_app.bat`** o:

```powershell
python serve.py
```

Se abre el navegador en `http://127.0.0.1:8765/` (siguiente puerto libre si está ocupado). Solo se sirve `frontend/`, en loopback. `Ctrl+C` cierra. Los resultados están incluidos: abrir la interfaz no entrena, no instala ni requiere Internet. No abrir `index.html` con `file://`.

## Instalación y reproducción completa

Desde **esta carpeta**, PowerShell en Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -X utf8 main.py --all
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe serve.py
```

Python 3.13 de 64 bits es la versión comprobada. `requirements.txt` fija las dependencias directas; el lock incluye transitivas de la instalación probada. `pip check` comprueba compatibilidad. La instalación inicial necesita acceso al índice de paquetes; **la demo posterior funciona sin red**.

`main.py --all` es el único comando del pipeline: valida hashes, ajusta ambos modelos y folds temporales, produce cuatro rutas, congela S2 antes del contraste, reconstruye 2025, simula el año y exporta figuras, documentación y datos del front. `--replicas 3` es el valor principal. `--cached` reutiliza exclusivamente el pickle generado localmente por este código; no cargar pickles de procedencia desconocida. `--skip-annual` permite trabajar sobre el año ya calculado sin regenerarlo; el cierre se hace con `--all`. `--s2-only` ejecuta modelos y rutas S2 sin leer el archivo de sensores.

## Datos y publicación

Se necesitan los cuatro CSV originales en `data/raw/` y el PDF docente en `docs/assignment/`. `config/original_hashes.json` fija sus SHA256 y el pipeline rechaza modificaciones. No sustituirlos por datos generados. El ZIP de entrega local incluye material para el uso académico privado solicitado.

No se encontró una licencia explícita de republicación del material docente. Los originales se conservan **localmente**, pero `data/raw/`, el PDF y el README docente están excluidos del commit preparado para publicación. Un clon de ese commit necesitará recibir los originales por el canal docente autorizado antes de regenerar. No se ha hecho push ni creado un remoto. Ver [política de publicación](docs/PUBLICACION.md). El README docente se conserva en [docs/README_DOCENTE.md](docs/README_DOCENTE.md), con enlaces adaptados a su nueva ubicación.

## Estructura y resultados

| Ruta | Responsabilidad |
|---|---|
| `src/madre_coraje/` | Contratos, Gamma/baseline, sensores, validación, rutas, simulación y economía |
| `config/` | Parámetros de referencia y hashes inmutables |
| `models/` | Parámetros y metadatos de modelos congelados |
| `outputs/validation/` | Métricas y predicciones temporales, alertas y selección interna |
| `outputs/planning/` | Cuatro planes, predicciones y sello de independencia S2 |
| `outputs/route_sheets/` | Cuatro hojas CSV UTF-8 BOM con visitas, BASE/descargas y aplazados |
| `outputs/annual/` | Año tipo, réplicas emparejadas, ranking y estrés |
| `outputs/figures/` | PNG y SVG para la futura presentación |
| `frontend/` | HTML/CSS/JS, Leaflet/Plotly locales con licencias y resultados precalculados |
| `tests/` | Pruebas de contratos, censura, independencia, rutas y coherencia |
| `FINAL_STATUS.md` | Cifras definitivas y estado real para preparar fase 3 |

La documentación principal es [respuestas a las seis preguntas](docs/RESPUESTAS_ENUNCIADO.md), [matemáticas implementadas](docs/DOCUMENTACION_MATEMATICA.md), [resumen ejecutivo](docs/RESUMEN_EJECUTIVO.md) y [matriz de cumplimiento](docs/MATRIZ_REQUISITOS.md).

## Supuestos y límites relevantes

- Entrenamiento hasta 31/08/2026; 427 visitas posteriores reservadas para holdout. Elegir baseline/Gamma y riesgo únicamente con tres folds internos. Si baseline gana selección, no cambiarlo porque Gamma mejore después en holdout.
- Demanda latente Gamma no negativa; masa física `min(A,C)` y báscula ruidosa son distintas. Desbordado aporta supervivencia en C, no demanda exacta. Peso nulo conserva estado y vaciado.
- Reloj diario histórico: vaciado a las 06:00 de su fecha como convención; no es hora observada ni se desplazan sensores para mejorar el contraste. ±4 puntos es precisión nominal, no cota garantizada.
- Heurística de inserción/mejora local, sin certificado de optimalidad global. Reserva C completa por contenedor, máximo seis TEX/cuatro ACE por viaje; un vehículo y viajes consecutivos, servicio Centro acabado antes de 11:00 y retorno+descarga antes de 15:00.
- Conductor: tiempo activo a 21 €/h; jornada completa pagada es alternativa contable separada. Descarga final incluida. Costes de episodios ocurridos antes de decidir se separan de episodios nuevos.
- Km del histórico reconstruidos, no observados; distancias siempre de la matriz original, que ya incorpora 1,35. Líneas del mapa esquemáticas, sin calles ni teselas descargadas.
- Año tipo simulado y emparejado, no operación anual observada. Generador Gamma estacional de train separado de creencias S2; estrés de shocks/fin de semana. Incertidumbre Monte Carlo no incluye todo error paramétrico/estructural. Contar un episodio hasta vaciado, no por día saturado.
- Intervalos predictivos son condicionales de proceso; métricas de peso físico son contra proxy de báscula no censurado. Un único bar censurado, dos IDs nuevos sin train y calendario agregado limitan identificación. Ninguna conclusión causal o ahorro real garantizado.

## Comprobación opcional del navegador

`tests/browser_smoke.py` usa Chrome headless con perfil temporal, sin cuentas, y bloquea peticiones externas. Requiere `websocket-client` como dependencia opcional de desarrollo; no es necesaria para abrir la app. Genera evidencia en `outputs/frontend/`: cuatro combinaciones, navegación, CSV, consola, móvil y capturas. Los tests principales se ejecutan con pytest. La plantilla PowerPoint está fuera del repositorio y no se modifica en esta fase.
