# FINAL_STATUS — entrega final

Fecha de cierre: 8 de diciembre de 2026. Equipo: Juan de León, Juan Hevia y Alejandro Déniz (4.º de Ingeniería Matemática, UAX).

## Estado definitivo

Implementación, auditoría técnica, limpieza acotada, presentación y publicación completadas. Aplicación íntegramente HTML5, CSS3 y JavaScript, con resultados precalculados por Python modular. Modelo operativo baseline elegido en validación temporal interna, sin seleccionar con el holdout. Los sensores no entrenan S2. La plantilla UAX y los originales docentes permanecen conservados; CSV/PDF/README docente excluidos del repositorio público. Solo frontend se despliega en Pages.

- Repositorio: https://github.com/Juandeleongarcia/madre-coraje-route-optimization
- Aplicación: https://juandeleongarcia.github.io/madre-coraje-route-optimization/
- Presentación editable: ../entrega_final/Madre_Coraje_Presentacion_Final.pptx, 9 diapositivas; PDF de 9 páginas.
- Guion íntegro: DOCX y PDF de 6 páginas; 7 minutos de explicación y 3 de demo.
- Reparto: Juan de León 00:00–02:30; Juan Hevia 02:30–06:00; Alejandro Déniz 06:00–10:00.
- Defensa: PDF con 20 preguntas, 2 páginas. Enlaces: PDF de 1 página.
- Paquete académico privado: ../entrega_final/Madre_Coraje_Proyecto_Final.zip.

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

## Pruebas ejecutadas y evidencias

54 pruebas Python superadas en 15,46 s; informe JUnit y salida en outputs/pytest.xml y outputs/pytest_result.txt. Cuatro rutas comprobadas por validador independiente y cinco hashes originales intactos, en outputs/final_audit.json. Pruebas reales de Chrome local sin red externa y en Pages: cuatro combinaciones escenario/residuo, navegación, mapa, KPIs, gráficos, cuatro descargas CSV, impresión y ancho móvil; sin excepciones JavaScript. Evidencia en outputs/frontend/ y outputs/frontend_online/.

PPTX con 9 notas de ponente y 6 tablas nativas editables. Todos los documentos exportados mediante Office y todas sus páginas renderizadas e inspeccionadas; enlaces PDF comprobados. QA consolidado en outputs/qa_report.json. ZIP verificado mediante CRC, extracción nueva en ruta con espacios y ñ, hashes y apertura HTTP; recibo local en ../final_work/package_receipt.json. La fase final no repite entrenamiento ni simulación anual válidos de fase 2.

## Cómo abrir exactamente la aplicación

Opción online: abrir https://juandeleongarcia.github.io/madre-coraje-route-optimization/

Opción local: descomprimir Madre_Coraje_Proyecto_Final.zip; entrar en sim-madre-coraje-route-optimization-main y hacer doble clic en iniciar_app.bat. Requiere Python instalado; no requiere instalar paquetes ni entrenar para visualizar. Alternativa desde esa carpeta:

```powershell
python serve.py
```

Abrir http://127.0.0.1:8765/ (o el siguiente puerto libre que indique la consola). Ctrl+C cierra el servidor. Solo se sirve frontend/. Bibliotecas, resultados y mapa esquemático locales; demo disponible sin Internet. No abrir index.html con file://.

Para reproducir el análisis completo con los originales incluidos únicamente en el ZIP privado:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -X utf8 main.py --all
.\.venv\Scripts\python.exe -m pytest -q
```

Python 3.13 de 64 bits comprobado. Un clon público permite visualizar; para recalcular, recuperar los originales por el canal docente. --s2-only no abre sensores. Consultar git log -1 --oneline y git status --short para la revisión actual.

## Requisitos pendientes y límites

No queda ningún entregable obligatorio de esta fase pendiente. El ensayo humano con cronómetro debe realizarlo el equipo: los tiempos del guion son planificación, no un ensayo acreditado. X01 conserva la mejora opcional de bootstrap paramétrico completo como parcial.

La instrucción final admite demostrar robustez y explicitar un umbral teórico si no existe un cruce moderado. Q6.01 queda cubierto así: instalación 38,9479 €/sensor frente a 165 € (reducción 76,4%); conductor 46,3439 €/h o episodios 7,8068× base, con políticas fijas. No hay cambio en rangos moderados contables ni en la exploración reoptimizada de riesgo/capacidad. No se afirma una oferta comercial a ese precio ni que el cambio sea pequeño.

La simulación anual central tiene tres réplicas emparejadas y depende del generador. Intervalos condicionales sin toda incertidumbre de parámetros. Alertas anticipan la etiqueta observada en visita, no el inicio exacto de desborde. Ranking y rutas sin certificado global de optimalidad. Los kilómetros históricos son reconstruidos. El escalado propuesto a 20 naves y 1.512 puntos no es una prueba de rendimiento a esa escala. Material docente sintético; no describe operaciones reales de la Fundación.
