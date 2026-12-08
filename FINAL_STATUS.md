# FINAL_STATUS — fuente de cifras para fase 3

## Estado real

Proyecto técnico implementado en la plantilla original. Arquitectura Python modular src/madre_coraje + resultados precalculados + HTML5/CSS3/JavaScript estático local, sin Streamlit/Gradio/Dash. Sensores aislados de entrenamiento/predicción S2. La plantilla UAX está fuera del repositorio y no se ha modificado; presentación y guion pendientes de fase3. Por instrucción posterior del usuario, la auditoría final y limpieza quedan para el siguiente prompt. Publicación en GitHub y estudio de GitHub Pages pertenecen a la fase4; no hay despliegue ni publicación remota. Las pruebas técnicas de implementación ejecutadas se detallan abajo y no sustituyen esa auditoría posterior.

Modelo operativo: **baseline**. OOF interno: {'baseline': 20.23639598703884, 'gamma': 25.896360984007625}. Ambos modelos Gamma censurados con pooling; el avanzado tiene calendario integrado. Fórmulas y límites en docs/DOCUMENTACION_MATEMATICA.md. Estado de convergencia local en outputs/validation/metrics.json, no certificado de óptimo global.

## Cifras definitivas calculadas

| Residuo | Visitas | Kg registrados | Sin peso | % casi vacío | % desborde | Km reconstruidos | Horas estimadas | Coste € | €/kg registrado |
|---|---|---|---|---|---|---|---|---|---|
| ACE | 383 | 29,401.4000 | 15 | 4.1775 | 17.7546 | 1,308.6610 | 96.6298 | 3,729.4771 | 0.1268 |
| TEX | 1395 | 184,927.0000 | 51 | 6.6667 | 19.6416 | 3,312.4020 | 337.3294 | 16,695.1265 | 0.0903 |

| Modelo | Residuo | n peso no censurado | MAE kg | RMSE kg | Sesgo kg | TP | FP | FN | TN | Recall | Precision | F1 | Cobertura 90% proxy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | TEX | 244 | 23.9796 | 32.3725 | -8.7093 | 78 | 57 | 3 | 199 | 0.9630 | 0.5778 | 0.7222 | 0.8975 |
| baseline | ACE | 78 | 9.5464 | 12.5240 | 7.4949 | 10 | 17 | 0 | 63 | 1.0000 | 0.3704 | 0.5405 | 0.9103 |
| gamma | TEX | 244 | 21.0385 | 29.2536 | -1.8345 | 78 | 58 | 3 | 198 | 0.9630 | 0.5735 | 0.7189 | 0.8893 |
| gamma | ACE | 78 | 5.6169 | 7.5330 | -0.9988 | 10 | 5 | 0 | 75 | 1.0000 | 0.6667 | 0.8000 | 0.8846 |

| Solución | Servidos | Urgentes aplazados | Viajes | Kg esperados | Km | Fin descargado | Episodios nuevos esperados | Coste € |
|---|---|---|---|---|---|---|---|---|
| S2_TEX | 10 | 0 | 2 | 1,670.5479 | 31.8360 | 10:56:24 | 0.2376 | 82.2418 |
| S2_ACE | 7 | 0 | 2 | 635.3368 | 33.3880 | 10:18:08 | 0.0507 | 58.0411 |
| S1_TEX | 11 | 0 | 2 | 2,182.4733 | 39.2800 | 11:20:16 | 0.0226 | 87.2718 |
| S1_ACE | 4 | 0 | 1 | 396.0888 | 21.3140 | 09:22:09 | 0.0034 | 34.3640 |

Contraste independiente n=87, MAE=7.985257 puntos / 16.131806 kg equivalentes; RMSE=11.654684 puntos, sesgo=-4.675014. Son sensores ruidosos, no verdad física exacta. Tres nulos no entran en métricas.

| Política | Sensores | Km/año | Horas/año | Kg recuperados | Kg perdidos | Episodios | Operativo € | CAE sensores € | Total € |
|---|---|---|---|---|---|---|---|---|---|
| S2 | 0.0000 | 9,110.7480 | 708.9133 | 271,170.2097 | 537.9440 | 33.6667 | 19,330.9210 | 0.0000 | 19,330.9210 |
| PARCIAL_10 | 10.0000 | 9,010.6257 | 697.5528 | 270,912.9829 | 528.8696 | 34.3333 | 19,065.0844 | 546.0000 | 19,611.0844 |
| PARCIAL_30 | 30.0000 | 8,635.6097 | 669.9411 | 270,960.5532 | 514.8811 | 34.3333 | 18,353.4275 | 1,638.0000 | 19,991.4275 |
| PARCIAL_60 | 60.0000 | 8,327.5563 | 641.7967 | 270,766.8606 | 449.4972 | 30.6667 | 17,534.1306 | 3,276.0000 | 20,810.1306 |
| S1 | 90.0000 | 8,035.9293 | 619.3872 | 270,771.2563 | 217.0469 | 21.6667 | 16,685.8581 | 4,914.0000 | 21,599.8581 |

Ahorro operativo anual de 90 sensores: **2645.06 €**; ahorro neto tras CAE: **-2268.94 €**. No compensan en el escenario central simulado.

Menor coste entre conjuntos evaluados: S2 (0 sensores). No es una selección globalmente óptima: se evaluaron cinco conjuntos preseleccionados. Intervalo t 95% de ahorro operativo emparejado (solo variación Monte Carlo): [1808.7373576383375, 3481.3884023616506]. Réplicas: 3. Payback simple: 21.182122779058172 años (no definido si ahorro operativo <=1.944 €).

Precio de instalación de indiferencia **p*=38.9479 €/sensor**; cuota mensual de equilibrio **-0.3009 €**. Cruce positivo en el precio de instalación. G(p)=Δ−90(21,60+p/5). Sensibilidad contable con rutas fijas; no se atribuye al precio un cambio de ruta diario. Multiplicador de coste de episodios de equilibrio con políticas fijas: 7.806811360000019.


## Gráficos y archivos

Figuras PNG y SVG: outputs/figures/01_diagnostico_2025; 02_estacionalidad_registrada; 03_error_validacion; 04_predicciones_holdout; 05_confusion_alertas; 06_costes_anuales_simulados; 07_equilibrio_sensor; 08_contraste_sensores (añadir extensión .png o .svg). Capturas del front en outputs/frontend cuando la verificación de navegador las haya generado. Cuatro hojas en outputs/route_sheets, rutas y sellos en outputs/planning. Fuente única del front: frontend/data/app.json idéntica numéricamente a outputs/results.json. Toda cifra de este documento procede del pipeline, no de constantes de presentación.

## Verificación y entrega

Informe de QA realmente ejecutado: {"status": "PASS", "pytest_total": 54, "pytest_failures": 0, "browser": "PASS", "browser_external_requests": 0, "browser_js_exceptions": 0, "routes_valid": ["S2_TEX", "S2_ACE", "S1_TEX", "S1_ACE"], "original_hashes": {"data/raw/contenedores.csv": true, "data/raw/historico_recogidas.csv": true, "data/raw/lecturas_sensores.csv": true, "data/raw/matriz_distancias.csv": true, "docs/assignment/ENUNCIADO.pdf": true}, "s2_isolation": "CLI completo con acceso al sensor bloqueado, hashes invariantes; test_integration.py", "reproducibility": "Dos pipelines completos ejecutados; test CLI y semillas; no certificado de idénticos tiempos de ejecución", "pip_check": "No broken requirements found", "pending": ["Auditoría final y limpieza: siguiente prompt por instrucción del usuario", "GitHub y estudio de GitHub Pages: fase4, sin publicación actual", "Presentación/guion/ensayo: fase3", "Q6.01: cruce de precio teórico exigente; sin cambio moderado demostrado en riesgo/capacidad explorados", "Autorización de publicación pública de material docente no encontrada"], "requirements": {"Cumplido": 118, "Pendiente de Fase 3": 3, "Parcialmente cumplido": 2, "No aplicable (alcance sustituido/opcional)": 3}}

Rutas: las cuatro pasan validador independiente en outputs/route_validation.json. Los tests del modelo/rutas/integración se ejecutan con pytest; resultado final en outputs/pytest_result.txt y qa_report.json. No interpretar pruebas sintéticas como generalización ni import como comprobación de solver.

Git: repositorio local en esta carpeta, rama main; consultar `git log -1 --oneline` y `git status --short` para estado actual. No hay push ni remoto modificado. Material docente sin licencia explícita encontrado: queda local y excluido del commit preparado para publicación; conservar sus archivos para reproducir. ZIP técnico privado en ../entrega_final/Madre_Coraje_tecnico.zip, solo después de comprobar inventario en informe de entrega. No se presupone permiso de publicación pública del material docente.

## Comandos exactos desde el proyecto

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -X utf8 main.py --all
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe serve.py
```

Para solo visualizar con resultados incluidos: doble clic en iniciar_app.bat (o `python serve.py`). El servidor solo necesita biblioteca estándar y sirve frontend en127.0.0.1. No se entrena al abrir. `--cached` reutiliza exclusivamente artefacto propio; ejecución reproducible completa no lo necesita. `--s2-only` no lee sensores. No abrir index.html con file://.

## Qué defender y limitaciones

Censura frente a demanda exacta; ruido de báscula frente a stock; suma de medias diarias reales; elección baseline sin mirar holdout; qué etiqueta anticipan las alertas; priorización por horizonte y no solo porcentaje; reserva robusta y coste conservador; un vehículo y viajes secuenciales; episodios nuevos frente a costes hundidos; año común simulado y posibles sesgos de generador; CAE frente a flujo de payback; sensibilidad contable frente a reoptimización. No hay incertidumbre paramétrica completa, identificación causal de eventos ni certificado global de rutas/sensores. El reloj histórico no tiene hora observada. La recomendación puede cambiar con el generador/costes. La matriz de cumplimiento de126requisitos distingue fase3 y opcionales. No contiene guion de exposición.

## Sensibilidad adicional y alcance del cambio

La instalación tendría que bajar aproximadamente un 76.4% desde165€ para el cruce calculado: umbral teórico exigente, sin evidencia de oferta comercial a ese precio. La vida útil es5años; payback mayor que5no recupera dentro de esa vida útil. Coste horario de conductor de indiferencia contable: 46.34386761935734 €/h, manteniendo políticas. No es una cotización de mercado.

Sensibilidad de riesgo con reoptimización: No se observa cambio de decisión en factores 0,25–2 de la α interna; no se inventa un equilibrio.. Una semilla exploratoria, no intervalo estadístico del umbral.

Sensibilidad de capacidad con reoptimización: No se observa cambio de decisión entre 880 y 1400 kg TEX (4–6 reservas completas por viaje).. Capacidad robusta produce saltos discretos al cambiar el número de contenedores por viaje. Evidencia completa en outputs/risk_sensitivity.json y outputs/capacity_sensitivity.json; no interpolar discontinuidades.
