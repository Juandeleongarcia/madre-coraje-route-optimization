# Matriz de requisitos y trazabilidad

Fuentes: **PDF** = las seis páginas de `Caso MADRE CORAJE.pdf` (idéntico al PDF del repositorio); **U** = solicitud adjunta del usuario; **R** = README original. Carácter: **O** obligatorio del profesor; **OU** obligatorio del usuario; **C** contexto que debe interpretarse correctamente; **P2/P3** mejora opcional, nunca sustituto de un requisito O.

Documentos de método: **A**=[Auditoría](RESUMEN_EJECUTIVO.md), **M**=[Diseño matemático](DOCUMENTACION_MATEMATICA.md), **P**=[Plan](../README.md). Las referencias § identifican sus secciones. «Resultado» nombra el entregable que tendrá que existir en fase 2 o 3. **Estado actualizado: entrega final; consultar cierre final y AUDITORIA_FINAL.md. Las columnas de fase 2 conservan trazabilidad histórica.** La última sección distingue la evidencia realmente ejecutada en fase 1.

## Contexto y datos

| ID | Requisito individual | Fuente, página y apartado | Carácter | Método | Resultado exigible | Comprobación | Error penalizable | Estado fase 2 | Evidencia real |
|---|---|---|---|---|---|---|---|---|---|
| C01 | Entender finalidad social, reciclaje/ropa y aceite | PDF p.1–2, Madre Coraje/contexto | C | A§2 | Contexto breve fiel al caso | Cotejar documento | Confundir objetivo con beneficio comercial inventado | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| C02 | Separar red ficticia de cifras reales 20 naves/1.512 puntos | PDF p.1–2, tablas/problema | C/O | A§1–2, P§6 | Datos docentes rotulados y propuesta de escala | Revisar etiquetas y respuesta 5 | Presentar CSV como datos reales de la entidad | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| C03 | Equipo de dos, una semana, código el día de exposición | PDF p.1, introducción | O | P§8 | Entrega ejecutable y reparto defendible | Lista de entrega | Sustituir código por memoria | Cumplido en preparación; equipo de tres por instrucción final | outputs/release_metadata.json; FINAL_STATUS.md; tests; docs; config/original_hashes.json |
| D01 | 60 TEX, 30 ACE, una BASE en Guadalcacín | PDF p.2–3, red/ficheros | O | A§4, P§7 | Inventario validado | Conteo y joins | Contar BASE como contenedor | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| D02 | 14 barrios y características de ubicación/coordenadas | PDF p.2–3, red/inventario | O | A§4, M§4 | Tabla de red y features justificadas | Cardinalidades y mapa | Inventar barrios o inferir tasas de ubicación sin muestra | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| D03 | Capacidad y zona/sector/alta por contenedor | PDF p.3, ficheros | O | A§4, P§4 | Contrato de inventario | Nulos BASE frente a activos | Imputar sector/capacidad de BASE | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| D04 | Histórico 3.689 visitas 4/11/24–20/11/26 | PDF p.3, ficheros | O | A§5 | Dataset completo de visitas | Recuento, fechas, claves | Eliminar filas difíciles sin justificar | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| D05 | Vaciado inicial 1/11/24 y altas posteriores | PDF p.3–4, ficheros/trampas | O | M§1,§4 | Inicio de cada ciclo | Recalcular intervalos | Suponer lleno inicial o historia anterior al alta | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| D06 | Tratar aproximadamente 4% sin peso | PDF p.4, trampas | O | M§4, A§5 | Observación parcial, no cero | Nulos y contribución al ajuste | Imputación cero o MAE sobre valor inventado | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| D07 | Desbordados son censura de demanda, no demanda exacta | PDF p.4, trampas | O | M§4 | Likelihood de supervivencia en C | Tests de censura | Ajustar Y o C como demanda exacta | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| D08 | Usar intervalos irregulares/festivos/cancelaciones | PDF p.4, trampas | O | M§2,§4–5 | Ciclos con días reales | `dias_desde_ultima` contra fechas | Forzar todos a 14/28 | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| D09 | Tres TEX nuevos en 2026 con poca historia | PDF p.4, trampas | O | M§4 | Pooling y resultado por nuevos | TEX-021/032/060, n de train | Aprender efectos nuevos con holdout | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| D10 | Sensores diarios a las 06:00, 28/9–23/11/26 | PDF p.4, ficheros/S1 | O | A§6, M§3 | Series admisibles para S1 | Timestamps y límite de emisión | Usar lectura posterior | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| D11 | Precisión nominal ±4 puntos y 2% de ausencia | PDF p.3, operación | O | A§6, M§3 | Modelo de medida y fallback | Nulos y residuos reales | Tratar nulo como vacío; cota ±4 contradicha sin aviso | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| D12 | Matriz incluye todos los puntos y BASE, en km | PDF p.3–4, distancias/ficheros | O | A§7, P§7 | Matriz reindexada por ID | 91×91, diagonal, simetría | Desalinear posiciones de CSV | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| D13 | No reaplicar factor 1,35 | PDF p.3, operación | O | M§1 | Km originales | Suma de arcos contra matriz | Doble corrección de distancia | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| D14 | Conservar originales y procesar reproduciblemente | R§5.5; U§1/16 | OU | A§1, P§5 | Hashes y pipeline de derivados | Manifiesto antes/después | Sobrescribir CSV/README docente | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |

## Parámetros operativos y calendario

| ID | Requisito individual | Fuente, página y apartado | Carácter | Método | Resultado exigible | Comprobación | Error penalizable | Estado fase 2 | Evidencia real |
|---|---|---|---|---|---|---|---|---|---|
| O01 | TEX C_i=220 kg y camión Q=1.400 kg | PDF p.3, operación; p.4 R1 | O | M§6 | Reserva/carga por viaje | Suma robusta y esperada | Media como garantía física | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O02 | ACE C_i=130 kg y furgoneta Q=600 kg | PDF p.3, operación; p.4 R1 | O | M§6 | Reserva/carga por viaje | Suma robusta y esperada | Mezclar capacidad de residuos | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O03 | Transporte TEX 0,42 €/km, ACE 0,26 €/km | PDF p.3, operación | O | M§2,§6–7 | Coste desglosado | Multiplicar km correctos | Coste redondeado antes de sumar | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O04 | Un conductor 21 €/h; acompañante voluntario | PDF p.3, operación | O | M§1–2 | Coste tiempo/convención salario | Minutos/60, esperas y descargas | Dos salarios o mezclar coste fijo y variable | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O05 | Velocidad media 25 km/h | PDF p.3, operación | O | M§6 | Horas por arco | τ=2,4d minutos | Confundir minutos con horas | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O06 | Vaciado TEX 6 min, ACE 4 min | PDF p.3, operación | O | M§6 | Inicio y fin de cada servicio | Recalcular secuencia | Contar solo desplazamiento | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O07 | Descargar cada viaje: TEX 20 min, ACE 15 min | PDF p.3, operación | O | M§6 | Retornos/descargas explícitos | F_k=A_k+δ | Omitir última descarga | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O08 | Coste episodio TEX 30 €, ACE 20 € | PDF p.3, operación | O | M§3,§7 | Eventos y coste esperado | Evento/ciclo, sin doble conteo | Cobrar cada día saturado o penalizar dos veces | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O09 | Salida 08:00 desde Guadalcacín | PDF p.4, R2 | O | M§6 | Primera parada BASE y reloj | Validador independiente | Salir desde primer contenedor | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O10 | Regreso y descarga antes de 15:00 | PDF p.4, R2 | O | M§6 | Hora final descargado | <=14:59:59 conservador | Llegar antes de 15 pero descargar después | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O11 | Único camión TEX y única furgoneta ACE | PDF p.3–4, operación/R2 | O | M§6 | Una secuencia por residuo | No solape de viajes | Vehículos virtuales simultáneos | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O12 | Varios viajes posibles, cada uno BASE–BASE | PDF p.4 R1; p.5 P2 | O | M§6 | Viajes consecutivos | Inicio/retorno/base/descarga | Modelo de ruta única o camiones extra | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O13 | Centro, 11 puntos, acceso 08:00–11:00 | PDF p.4, R3 | O | M§6 | Servicios terminados antes de 11 | Flag, llegada y fin | Llegar 10:59 y acabar fuera | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O14 | Minimizar desborde antes de próxima oportunidad | PDF p.4, R4 | O | M§3–4,§6 | Riesgo horizonte y servicio residual | Probabilidades y aplazados | Solo umbral de llenado actual | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O15 | En S2 fijar riesgo máximo y justificar con costes | PDF p.4, R4 | O | M§3 | α calibrado solo en train | Coste/beneficio y folds internos | Porcentaje arbitrario o elegido en holdout | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O16 | Si no cabe todo, aplazar los menos urgentes | PDF p.5, R5 | O | M§3,§6 | Lista priorizada y motivos | Partición exhaustiva y prioridad | Silenciar contenedores omitidos | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O17 | TEX fijo: sectores L1/X1/V1/L2/X2/V2, 14 días | PDF p.2, problema | O | M§2 | Reconstrucción 2025 | Fecha/tipo/sector observado | Usar calendario dinámico en histórico | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O18 | ACE fijo A/B/C/D, miércoles, 28 días | PDF p.2, problema | O | M§2 | Reconstrucción 2025 ACE | Fechas observadas y sectores | Suponer lunes históricos | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| O19 | TEX dinámico lunes/miércoles/viernes; ACE lunes | PDF p.2, problema | O | M§3,§7 | Calendario de política/año | Fechas por residuo | Multiplicar un lunes por 365 | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |

## Pregunta 1 — diagnóstico de 2025

| ID | Requisito individual | Fuente, página y apartado | Carácter | Método | Resultado exigible | Comprobación | Error penalizable | Estado fase 2 | Evidencia real |
| Q1.01 | Usar exclusivamente visitas de 2025 para diagnóstico | PDF p.5, P1 | O | M§2 | Tabla 2025 por residuo | Filtro de año | Mezclar 2024/2026 o sensores | Cumplido | outputs/historical_2025.json; figures/01–02 |
| Q1.02 | Número de visitas TEX/ACE | PDF p.5, P1 | O | M§2 | 1.395 / 383 auditadas | Conteo todas las filas | Excluir pesos nulos | Cumplido | outputs/historical_2025.json; figures/01–02 |
| Q1.03 | Kg recogidos TEX/ACE | PDF p.5, P1 | O | M§2 | Raw 184.927/29.401,4 kg; cobertura y estimación aparte | Suma conocida y n ausentes | Total imputado como observado | Cumplido | outputs/historical_2025.json; figures/01–02 |
| Q1.04 | Porcentaje casi vacíos | PDF p.5, P1 | O | M§2 | 93/1.395 y 16/383 | Estado literal y denominador | Reetiquetar según kg disponibles | Cumplido | outputs/historical_2025.json; figures/01–02 |
| Q1.05 | Porcentaje desbordamientos | PDF p.5, P1 | O | M§2 | 274/1.395 y 68/383 | Contar incluso sin peso | Identificar evento por Y>=C | Cumplido | outputs/historical_2025.json; figures/01–02 |
| Q1.06 | Km aproximados rutas fijas | PDF p.5, P1 | O | M§2 | Km reconstruidos, viajes y rango | Rehacer arcos matriz | Llamarlos km observados | Cumplido | outputs/historical_2025.json; figures/01–02 |
| Q1.07 | Coste/kg por residuo | PDF p.5, P1 | O | M§2 | Transporte+conductor+episodios / kg explícitos | Conciliar componentes | Denominador incompleto sin aviso | Cumplido | outputs/historical_2025.json; figures/01–02 |
| Q1.08 | Explicar coexistencia de vacíos y desbordes | PDF p.5, P1 | O | A§5, M§2 | Evidencia por ID/ubicación/calendario | Gráficos y tamaños | Explicación genérica sin cifras | Cumplido | outputs/historical_2025.json; figures/01–02 |

## Pregunta 2 — sensores y formulación de rutas

| ID | Requisito individual | Fuente, página y apartado | Carácter | Método | Resultado exigible | Comprobación | Error penalizable | Estado fase 2 | Evidencia real |
| Q2.01 | Planificar lunes 23/11/26 con lecturas 06:00 | PDF p.4 S1; p.5 P2 | O | M§3 | Estados S1 con timestamp | Límite de información | Otra fecha u hora futura | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| Q2.02 | Lecturas previas para tasa de llenado | PDF p.4 S1 | O | M§3 | Pendientes robustas, dispersión | Segmentos/vaciados/saturación | Tasa negativa o recorte sesgado | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| Q2.03 | Decidir recoger o esperar | PDF p.4 S1; p.5 P2 | O | M§3 | Selección y razón por ID | Riesgo/servicio/coste | Copiar todos o umbral fijo sin horizonte | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| Q2.04 | Horizonte TEX 25/11, ACE 30/11 | PDF p.4, siguiente ruta | O | M§3 | Riesgos a horizontes distintos | Fechas y horas asumidas | Usar dos días también para ACE | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| Q2.05 | Variables de decisión bien definidas | PDF p.5, P2 | O | M§6 | x,y,z,w,carga,tiempo | Dominios/índices | Fórmulas sin interpretación | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| Q2.06 | Función objetivo económica/servicio | PDF p.5, P2 | O | M§6 | Lexicográfico y coste sin duplicados | Unidades y episodios | Solo distancia ignorando servicio | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| Q2.07 | Capacidad en formulación | PDF p.4 R1; p.5 P2 | O | M§6 | Restricciones Q | Contraejemplo sobrecarga | Cumplimiento solo por media | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| Q2.08 | Varios viajes y vehículo secuencial en formulación | PDF p.4 R1–2; p.5 P2 | O | M§6 | Flujo/base/reset/cadena temporal | Solape imposible | Viajes como vehículos libres | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| Q2.09 | Jornada y ventana Centro en formulación | PDF p.4 R2–3; p.5 P2 | O | M§6 | Ventanas servicio y cierre | Validador independiente | Restricción verbal sin modelo | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| Q2.10 | Explicar exacto o heurístico y por qué | PDF p.5, P2 | O | M§6 | Método elegido y límites | Comparación/cota pequeña | Afirmar óptimo global sin prueba | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| Q2.11 | Ruta TEX con sensores | PDF p.5, entregable/P2 | O | M§6 | Contenedores, viajes, km, fin, kg, coste | `S1_TEX` validado | Falta una salida o descarga | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |
| Q2.12 | Ruta ACE con sensores | PDF p.5, entregable/P2 | O | M§6 | Mismos indicadores | `S1_ACE` validado | Mezclar resultados de residuos | Cumplido | outputs/planning; route_validation.json; tests/test_routes.py |

## Pregunta 3 — estimación y validación sin sensores

| ID | Requisito individual | Fuente, página y apartado | Carácter | Método | Resultado exigible | Comprobación | Error penalizable | Estado fase 2 | Evidencia real |
| Q3.01 | Estimar cuánto hay y cuándo se llenará | PDF p.4 S2; p.5 P3 | O | M§4 | Nivel, kg, distribución y tiempo a C | Coherencia física | Confundir demanda perdida y stock | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.02 | Prohibición de sensores para estimar/ajustar S2 | PDF p.4 S2 | O | M§4–5, P§4 | Pipeline S2 aislado | Bloquear archivo sensores y repetir | Features/tuning/calibración con sensores | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.03 | Estacionalidad textil primavera/otoño/agosto | PDF p.4, llenado; p.5 P3 | O | A§5, M§4 | Exposición integral y armónicos | Solo train y contraste interno | Mes final como único calendario | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.04 | Vacaciones escolares y ubicación | PDF p.4, llenado | O | A§5, M§4 | Efectos regulares/proxy explícito | Fuente y tamaños de colegio | Afirmar calendario exacto no disponible | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.05 | Aceite Navidad/Semana Santa/Feria y bares | PDF p.4, llenado | O | A§5, M§4 | Evidencia, límites y variables contrastadas | Exposición y pocos ciclos | Efectos causales identificados con un bar | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.06 | Fines de semana | PDF p.4, llenado | O | A§5, M§4 | No identificabilidad y sensibilidad | Fracción casi constante 2/7 | Coeficiente libre pretendidamente exacto | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.07 | Tendencia anual | PDF p.4, llenado; p.5 P3 | O | A§5, M§4 | Tendencia centrada/regularizada | Pares por mes, folds | Total parcial anual como tendencia | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.08 | Datos censurados | PDF p.4, trampas; p.5 P3 | O | M§4 | Supervivencia Gamma en C | Tests logsf | Eliminar todo desborde | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.09 | Nuevos y poca historia | PDF p.4, trampas; p.5 P3 | O | M§4 | Pooling y caso frío | Cero train de dos IDs | Media individual inexistente | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.10 | Incertidumbre y riesgo | PDF p.4 R4; p.5 P3 | O | M§4 | Distribución, intervalos y riesgo | Calibración admisible | Solo punto sin justificar decisión | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.11 | Train hasta 31/08/26 inclusive | PDF p.5, P3 | O | M§5 | Modelo congelado train=3.262 | Metadatos de ajuste | Split aleatorio o fecha incorrecta | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.12 | Predecir recogidas posteriores | PDF p.5, P3 | O | M§5 | Holdout=427, estados cronológicos | Emisión antes de etiqueta | Reajustar con resultados holdout | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.13 | Error medio en kg | PDF p.5, P3 | O | M§5 | MAE por residuo, n y benchmark | Pesos conocidos/no censura vs físico | MAE sobre demanda latente desconocida | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.14 | Desbordes reales anticipados | PDF p.5, P3 | O | M§5 | TP/FN, recall, margen y alcance etiqueta | Un episodio por ciclo | TP repetidos o alerta el mismo día | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.15 | Falsas alarmas | PDF p.5, P3 | O | M§5 | FP/TN/precision/F1/confusión | Universo y horizonte explícitos | Omitir FP para mostrar solo recall | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.16 | Ruta TEX sin sensores | PDF p.5, entregable/P3 | O | M§6 | Contenedores/viajes/km/fin/kg/coste | `S2_TEX`, hash previo a contraste | Elegir puntos mirando sensor | Cumplido | models; outputs/validation; pytest; S2_frozen.json |
| Q3.17 | Ruta ACE sin sensores | PDF p.5, entregable/P3 | O | M§6 | Mismos indicadores | `S2_ACE` validado | Falta una de las cuatro soluciones | Cumplido | models; outputs/validation; pytest; S2_frozen.json |

## Pregunta 4 — sensores sí/no y economía

| ID | Requisito individual | Fuente, página y apartado | Carácter | Método | Resultado exigible | Comprobación | Error penalizable | Estado fase 2 | Evidencia real |
| Q4.01 | Comparar escenarios el mismo día | PDF p.5, P4 | O | M§7 | Tabla de desempeño y servicio | Referencia común y costes | Confundir creencias con desempeño causal | Cumplido | outputs/annual; comparison_day.json; comparison_sensor.json |
| Q4.02 | Llevar comparación a un año | PDF p.5, P4 | O | M§7 | Año tipo completo simulado | Calendario y demanda emparejados | Lunes ×365 o replay de sensores | Cumplido | outputs/annual; comparison_day.json; comparison_sensor.json |
| Q4.03 | Costes anuales de rutas/personal | PDF p.3 y p.5 P4 | O | M§7 | Km, horas, costes separados | Suma jornadas y convención | Ahorro de tiempo como ahorro salarial automático | Cumplido | outputs/annual; comparison_day.json; comparison_sensor.json |
| Q4.04 | Desbordes esperados y su coste | PDF p.5, P4 | O | M§7 | Episodios/días saturados/pérdidas diferenciados | Balance y primer cruce | Cobrar cada día o contar dos veces | Cumplido | outputs/annual; comparison_day.json; comparison_sensor.json |
| Q4.05 | Instalación 165 €/sensor | PDF p.3, operación | O | M§7 | Inversión 14.850 € para 90 | Multiplicación | Omitir coste inicial | Cumplido | outputs/annual; comparison_day.json; comparison_sensor.json |
| Q4.06 | Mensual 1,80 € y vida útil 5 años | PDF p.3, operación | O | M§7 | Recurrente 1.944; CAE 4.914 €/año | Fórmula y unidades | Inversión+amortización duplicadas | Cumplido | outputs/annual; comparison_day.json; comparison_sensor.json |
| Q4.07 | Decidir si compensan 90 sensores | PDF p.5, P4 | O | M§7 | Ahorro neto/recomendación condicionada | Incertidumbre y servicio igual | Recomendación fijada de antemano | Cumplido | outputs/annual; comparison_day.json; comparison_sensor.json |
| Q4.08 | Elegir parte de los contenedores con criterio | PDF p.5, P4 | O | M§7 | Ranking y conjuntos parciales | Marginales/coste sensor | Solo mayor llenado o aditividad falsa | Cumplido | outputs/annual; comparison_day.json; comparison_sensor.json |
| Q4.09 | Usar lectura real del 23 para comprobar algoritmo | PDF p.4 S2; p.5 P4 | O | M§5 | Contraste 87 pares y 3 ausentes | Hash previo y n de comparación | Ajustar después y reportar como independiente | Cumplido | outputs/annual; comparison_day.json; comparison_sensor.json |

## Pregunta 5 — producto, entrega y exposición

| ID | Requisito individual | Fuente, página y apartado | Carácter | Método | Resultado exigible | Comprobación | Error penalizable | Estado fase 2 | Evidencia real |
| Q5.01 | Código que optimiza ambos escenarios y front usable | PDF p.5, entregable | O | P§3–6 | Pipeline y app local | Instalación/arranque limpio | Solo informe o mockup sin cálculo | Cumplido | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.02 | Mapa de contenedores coloreados por nivel | PDF p.5, front | O | P§6 | Mapa medido/estimado y leyenda | IDs, niveles y nulos | Nulos en verde como vacíos | Cumplido | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.03 | Rutas dibujadas diferenciadas por viajes | PDF p.5, front | O | P§6 | Polilíneas y BASE | Orden contra JSON | Rectas como carreteras reales | Cumplido | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.04 | Indicador de contenedores del día | PDF p.5, front | O | P§6 | Servidos/seleccionados/aplazados | Conteo de partición | Contar todo como recogido | Cumplido | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.05 | Indicadores kg/km/fin/coste | PDF p.5, front | O | P§6 | Tarjetas y desglose | Comparación contra Python | Cálculo paralelo incoherente en JS | Cumplido | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.06 | Indicador de desbordes esperados | PDF p.5, front | O | M§3, P§6 | Riesgo/episodios y horizonte explícitos | Mismo criterio de economía | Un porcentaje sin definir horizonte | Cumplido | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.07 | Selector de escenario | PDF p.5, front | O | P§6 | S1/S2 sincronizado | Mapa, tarjetas y hoja a la vez | Selector solo cambia título | Cumplido | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.08 | Selector de residuo | PDF p.5, front | O | P§6 | TEX/ACE sincronizado | Cuatro combinaciones | Mezclar puntos o capacidad | Cumplido | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.09 | Hoja de ruta descargable | PDF p.5, front | O | P§6 | CSV e impresión | Abrir fichero descargado | Botón que no descarga datos reales | Cumplido | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.10 | Hoja: orden, ID, barrio, llegada, kg | PDF p.5, front | O | P§6 | Columnas obligatorias y viajes/base | Comparar fila a fila | Falta horario o orden | Cumplido | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.11 | Indicar aplazados en hoja | PDF p.5, R5 | O | M§6, P§6 | Anexo de aplazados y motivo | Exhaustividad | Omisiones invisibles al conductor | Cumplido | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.12 | README ejecuta con un solo comando | PDF p.5, README | O | P§5 | Lanzador e instrucciones | Seguir README desde carpeta limpia | Pasos manuales ocultos | Cumplido | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.13 | README explica supuestos | PDF p.5, README | O | M§1, P§5 | Reloj, censura, costes, distancias, simulación | Checklist de supuestos | Resultados con hipótesis escondidas | Cumplido | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.14 | Mostrar conductor y delegada | PDF p.5, P5 | O | P§6 | Hoja operativa y vista dirección | Demo de dos necesidades | Pantalla solo técnica | Cumplido | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.15 | Explicar adaptación a 20 naves/1.512 contenedores | PDF p.5, P5 | O | P§6 | Arquitectura por depósito | Limitaciones y datos necesarios | Prometer escalado sin rediseño/benchmark | Cumplido | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.16 | Exposición total 10 minutos | PDF p.1 y p.5, exposición | O | P§8 | Preparación en fase 3 | Ensayo cronometrado futuro | Sobrepasar duración | Cumplido documentalmente; ensayo humano pendiente | frontend; outputs/frontend/browser_smoke.json; README |
| Q5.17 | Unos 3 minutos de demostración, resto justificación | PDF p.5, exposición | O | P§6 | Flujo de cuatro secciones | Ensayo offline fase 3 | Demo ocupa toda defensa | Cumplido documentalmente; ensayo humano pendiente | frontend; outputs/frontend/browser_smoke.json; README |

## Pregunta 6 — sensibilidad

| ID | Requisito individual | Fuente, página y apartado | Carácter | Método | Resultado exigible | Comprobación | Error penalizable | Estado fase 2 | Evidencia real |
| Q6.01 | Parámetro con cambio razonable que cambie decisión | PDF p.6, P6 | O | M§8 | Curva económica y rango | Existe cruce en rango justificado o alternativa | Elegir parámetro sin cambio y ocultarlo | Cumplido (robustez y umbrales explícitos) | outputs/sensitivity.json; risk_sensitivity.json; capacity_sensitivity.json |
| Q6.02 | Valor preciso del cambio | PDF p.6, P6 | O | M§8 | p* analítico o intervalo si salto | Sustitución/residuo/semillas | Precisión falsa de gráfico/reoptimización | Cumplido | outputs/sensitivity.json; risk_sensitivity.json; capacity_sensitivity.json |

## Condiciones adicionales del usuario y control de fase

Estas condiciones no se atribuyen al profesor. Se añaden para que el proyecto posterior respete todo el encargo sin ampliar indebidamente esta fase.

| ID | Requisito individual | Fuente | Carácter | Método | Resultado exigible | Comprobación | Error penalizable | Estado fase 2 | Evidencia real |
|---|---|---|---|---|---|---|---|---|---|
| U01 | Solo fase 1; no predictor/optimizador/front/PPT definitivos | U§1/16 | OU | A§1, P§1 | Auditoría y diseño, código solo exploratorio | Revisar archivos generados | Empezar fase 2 sin encargo | No aplicable (alcance sustituido/opcional) | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U02 | Sin datos alternativos ni artificiales para sustituir originales | U§1/16 | OU | A§1, M§7 | Datos originales; simulación rotulada | Hash y linaje | Resultados ficticios como reales | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U03 | Sin push, publicación o despliegue online | U§1/11/16 | OU | P§1 | Trabajo local | Registro de acciones | Publicar antes de autorización | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U04 | Cinco documentos de auditoría en carpeta nueva | U§15 | OU | Este directorio | A/M/P/matriz/resumen | Existencia y contenido | Solo propuesta por chat | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U05 | HTML/CSS/JS, Leaflet y gráficos; sin Streamlit/Gradio/Dash | U§11 | OU | P§6 | Front local empresarial | Dependencias efectivas | Usar tecnología prohibida | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U06 | Backend solo si ventaja; preferir estático si suficiente | U§11 | OU | P§1,§6 | JSON precalculado y HTTP stdlib | Funcionalidad real | Backend innecesario o archivo file:// que falla | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U07 | Cuatro vistas y operaciones como principal; español | U§11 | OU | P§6 | Navegación y datos completos | Demo de cuatro vistas | Dashboard genérico o en inglés | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U08 | Empresa: blanco, menú lateral, tarjetas, mapas, responsive | U§11.1 | OU | P§6 | Tokens/maquetación accesible | Pantallas 1440/900/390 px | Sobrecarga, exceso de colores | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U09 | Sin Internet para bibliotecas y respaldo cartográfico | U§11.3 | OU | P§6 | vendor y mapa geográfico local | Red/caché desconectadas | Mapa/descarga en blanco offline | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U10 | No km de líneas del mapa; conexiones esquemáticas rotuladas | U§11.2 | OU | P§6 | Etiquetas y km matriz | Comparar export | Inventar itinerarios por calles | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U11 | Baseline y separación interna para tuning/calibración | U§6–7 | OU | M§4–5 | Folds anteriores al corte | Metadatos por fold | Optimizar en holdout | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U12 | RMSE/sesgo/confusión/precision/recall/F1/calibración/intervalos | U§7 | OU | M§5 | Métricas con universo/n | Recalcular etiquetas/pesos | Cobertura latente censurada inventada | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U13 | Riesgo antes de llegar y residual después de vaciar | U§5–6 | OU | M§3 | p_pre/post y episodios sin duplicar | Trayectorias y horas finales | Riesgo recogido=0 automáticamente | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U14 | Formulación con selección, subtours, carga, tiempo y descargas | U§8 | OU | M§6 | Modelo y método compatibles | Comprobar cada índice/cota | Ecuaciones no implementables | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U15 | Validador de rutas independiente | U§8/13 | OU | M§6, P§7 | Informe de validación por ruta | Mutaciones adversas rechazadas | Reutilizar misma función con mismo bug | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U16 | Economía: CAE/ahorro neto/payback/coste/kg | U§9 | OU | M§7 | Desglose reconciliado | Fórmulas con signo/denominador | Payback con amortización en flujo | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U17 | Año común, sensorización parcial y sensibilidad reproducibles | U§9–10 | OU | M§7–8 | Simulación emparejada y ranking marginal | Seeds/mismo depósito/balance | Mezclar estados de distintas políticas | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U18 | Verificar tecnologías sin instalaciones pesadas | U§12 | OU | P§2 | Inventario de entorno/smoke tests | Logs y versiones | Declarar solver operativo por import | No aplicable (alcance sustituido/opcional) | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U19 | Arquitectura modular, rutas relativas y README propio | U§12 | OU | P§3–5 | Estructura y contratos estables | Ejecución desde ruta con espacios | Paths personales en entrega | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U20 | Plan de pruebas y criterios objetivos | U§13 | OU | P§7 | Tests de contratos y producto | Ejecutar en fase 2, sin falsos aprobados | Checklist marcado sin ejecución | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U21 | Prioridades con plazo y respaldos concretos | U§14 | OU | P§8–9 | Secuencia completa antes de mejoras | Revisión de seis respuestas | Sobreingeniería que impida entrega | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| U22 | Revisión final de seis páginas y once/doce puntos de resumen | U§16 | OU | A/M/P + resumen | Auditoría cerrada y resumen por chat | Checklist final de cobertura | Faltan economía/sensibilidad o límites | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| X01 | Bootstrap y shocks estructurales amplios | U§6/9, mejora de método | P2 | M§4,§7 | Bandas y robustez | Distinguir incertidumbres | Presentar Monte Carlo como incertidumbre total | Parcialmente cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| X02 | Solver exacto pequeño y referencia de calidad | U§8, mejora de método | P2 | M§6 | Benchmark acotado | Mismo conjunto/restricciones | Certificar problema completo desde subcaso | Cumplido | outputs/qa_report.json; tests; docs; config/original_hashes.json |
| X03 | ML tabular adicional, backend recálculo y mapa de calles local | U§6/11, opcional | P3 | P§8 | Solo si aporta y hay tiempo | No compromete O | Añadir dependencias sin beneficio | No aplicable (alcance sustituido/opcional) | outputs/qa_report.json; tests; docs; config/original_hashes.json |

## Evidencia de origen (fase 1, conservada para trazabilidad)

- Lectura de seis páginas, cotejo PDF idéntico y documentos del repositorio: realizada.
- EDA de los cuatro CSV completos, joins/intervalos, perfiles, estados, geografía, cobertura temporal y patrones de train: ejecutada; tablas en `evidencias/`.
- Entorno: imports de paquetes; SciPy minimize/MILP y CP-SAT sobre problemas elementales, supervivencia y costes de sensores: ejecutados. No son pruebas de las rutas ni del predictor.
- Cuadratura de la observación Gamma/báscula: cinco casos de parámetros fijos dentro de tolerancia 1e−3; conteos y sumas 2025 recalculados con CSV estándar/Decimal; nueve hashes y enlaces locales de documentos comprobados. Informe en `evidencias/verificacion_cierre.json`.
- Modelos, α de riesgo, cuatro rutas, costes de conductor/km definitivos, métricas de precisión, año simulado, ranking/punto de equilibrio numéricos y front: **pendientes de fase 2**.
- PowerPoint, plantilla UAX y ensayo de 10 minutos: **pendientes de fase 3**. La plantilla no está en los materiales inspeccionados.

Revisión de cobertura: Q1.01–08 responde diagnóstico; Q2.01–12 sensores/formulación; Q3.01–17 predicción/validación/rutas; Q4.01–09 economía y sensor parcial; Q5.01–17 producto/entrega/exposición; Q6.01–02 sensibilidad. Los parámetros O01–O19 y las condiciones D01–D14 son transversales. Ninguna mejora opcional compensa dejar un requisito O sin resultado.

## Antecedente histórico: cierre de fase 2 (sustituido por el cierre final)

La tabla conserva las126filas de la auditoría y añade evidencia. Las descripciones de fase1 se conservan como origen histórico; el estado de fase2 prevalece en las columnas nuevas. Reporte de pytest y navegador real en outputs/qa_report.json. Código, cuatro rutas, validación, economía anual, app y descargas ejecutados. C03/Q5.16–17 requieren exposición/ensayo en fase3; la aplicación y flujo de demo ya existen.

Q6.01 es parcial de forma deliberada: hay equilibrio numérico y gráfica, pero requiere una reducción grande del precio instalado. No se halló un cambio en el riesgo o capacidad explorados y no se presume una oferta real de sensores a39€. Se ofrece el umbral contable de coste horario y no se afirma que un cambio pequeño/moderado esté demostrado. Esto es una limitación académica del requisito, no un número pendiente de calcular. X01 es parcial por no realizar bootstrap de parámetros completo; sí réplicas emparejadas y estrés. Las opciones P3 no son requisitos del profesor.

Datos/PDF/README docente permanecen locales; no existe autorización explícita encontrada de republicación pública y se excluyen del commit para ese fin. La plantilla UAX está fuera del repositorio y no se modifica.


## Cierre final solicitado

Q6.01: revisado conforme a la instrucción final que admite robustez en los rangos moderados y umbral teórico si no aparece un cruce. No se fuerza un cambio moderado inexistente. Exposición de tres personas según instrucción del equipo, aunque el enunciado menciona dos. Se entregan 9 diapositivas y guion de 10 min; falta únicamente el ensayo humano, que no puede acreditarse por contar palabras. X01 sigue parcial como mejora opcional: no hay bootstrap paramétrico completo.
