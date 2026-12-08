# Respuestas al enunciado — resultados calculados

## 1. Diagnóstico del sistema tradicional (2025)

| Residuo | Visitas | Kg registrados | Sin peso | % casi vacío | % desborde | Km reconstruidos | Horas estimadas | Coste € | €/kg registrado |
|---|---|---|---|---|---|---|---|---|---|
| ACE | 383 | 29,401.4000 | 15 | 4.1775 | 17.7546 | 1,308.6610 | 96.6298 | 3,729.4771 | 0.1268 |
| TEX | 1395 | 184,927.0000 | 51 | 6.6667 | 19.6416 | 3,312.4020 | 337.3294 | 16,695.1265 | 0.0903 |

Los kg registrados excluyen pesos ausentes. Masa física estimada TEX=191998.6 kg y ACE=30715.3 kg: desbordado=C, resto min(Y,C), ausentes mediana 2025 por residuo/estado. Son estimaciones, no pesos observados. Coste de episodios: 8.220+1.360=9.580 €. Transporte y conductor derivan de rutas reconstruidas por fecha/residuo/sector (NN y 2-opt, capacidad y retornos), no de itinerarios observados. Se contabilizan todas las visitas existentes, sin añadir ni eliminar puntos. La variante ausentes=C produce 3463.190 km TEX y 1323.428 km ACE.

En la misma política hay visitas casi vacías (93 TEX, 16 ACE) y desbordadas (274 TEX, 68 ACE). Las tasas individuales y ubicaciones son heterogéneas; un intervalo fijo 14/28 días excede el tiempo a capacidad de unos puntos y es prematuro para otros. Véanse figuras 01 y 02 y `outputs/historical_2025.json`.

## 2. Escenario 1: regla y rutas con sensores

Tasas Theil–Sen por segmentos entre vaciados, medidas <92%, pares separados >=2 días; no se recortan diferencias positivas. Estado ruidoso y tres ausentes propagados. Selección por riesgo hasta 25/11 TEX o 30/11 ACE y prioridad de llenos/urgencia. α común por residuo se elige con costes solo en folds internos del histórico. Motor de inserción factible con mejora local, reserva completa de C por parada (6 TEX/4 ACE máximo), una secuencia por vehículo, Centro termina antes de 11:00 y retorno+descarga antes de 15:00. No se certifica óptimo global.

| Solución | Servidos | Urgentes aplazados | Viajes | Kg esperados | Km | Fin descargado | Episodios nuevos esperados | Coste € |
|---|---|---|---|---|---|---|---|---|
| S2_TEX | 10 | 0 | 2 | 1,670.5479 | 31.8360 | 10:56:24 | 0.2376 | 82.2418 |
| S2_ACE | 7 | 0 | 2 | 635.3368 | 33.3880 | 10:18:08 | 0.0507 | 58.0411 |
| S1_TEX | 11 | 0 | 2 | 2,182.4733 | 39.2800 | 11:20:16 | 0.0226 | 87.2718 |
| S1_ACE | 4 | 0 | 1 | 396.0888 | 21.3140 | 09:22:09 | 0.0034 | 34.3640 |

La tabla incluye las cuatro soluciones para comparación. Detalle de paradas y aplazados en `outputs/planning/*.json` y cuatro CSV de `outputs/route_sheets/`. Las probabilidades previas a t0 son hundidas; el coste esperado usa episodios nuevos antes de llegada más los posteriores al vaciado, sin volver a cobrar los anteriores. Los aplazamientos críticos se indican, no se ocultan.

## 3. Escenario 2: estimación y validación

Gamma con medias diarias positivas integradas, censura survival en C, ruido de báscula por cuadratura y pooling. Baseline conserva censura y regularización pero omite calendario. Se seleccionó **baseline** por MAE no censurado en tres folds internos: {'baseline': 20.23639598703884, 'gamma': 25.896360984007625}. Que otro modelo mejore después en holdout no autoriza cambiar esta selección. α={'TEX': 0.030014846819238897, 'ACE': 0.028286911853848032}; costes marginales y restricción de servicio constan en `outputs/validation/metrics.json`. Las dos rutas S2 se sellan antes de abrir sensores.

Train 3.262 visitas hasta 31/08/2026; holdout 427 posteriores, 91 episodios observados y 17 pesos nulos. Métrica de masa: E[min(A,C)] contra clip(Y,0,C) en no censurados con peso; no es error de demanda latente censurada. Alertas cuentan un episodio/ciclo y al menos un día de margen respecto de visita; no se conoce cuándo empezó realmente el desborde.

| Modelo | Residuo | n peso no censurado | MAE kg | RMSE kg | Sesgo kg | TP | FP | FN | TN | Recall | Precision | F1 | Cobertura 90% proxy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | TEX | 244 | 23.9796 | 32.3725 | -8.7093 | 78 | 57 | 3 | 199 | 0.9630 | 0.5778 | 0.7222 | 0.8975 |
| baseline | ACE | 78 | 9.5464 | 12.5240 | 7.4949 | 10 | 17 | 0 | 63 | 1.0000 | 0.3704 | 0.5405 | 0.9103 |
| gamma | TEX | 244 | 21.0385 | 29.2536 | -1.8345 | 78 | 58 | 3 | 198 | 0.9630 | 0.5735 | 0.7189 | 0.8893 |
| gamma | ACE | 78 | 5.6169 | 7.5330 | -0.9988 | 10 | 5 | 0 | 75 | 1.0000 | 0.6667 | 0.8000 | 0.8846 |

Intervalos son de proceso condicionales, no cubren toda la incertidumbre de parámetros/cold start. Cobertura se evalúa sobre proxy físico no censurado. Brier/calibración y márgenes están en JSON; datos para figuras en CSV. Fin de semana no identificable con casi constante fracción 2/7; eventos cortos y único bar censurado no permiten efectos causales fiables.

## 4. Sensores sí o no: comparación diaria y anual

Contraste independiente con **87** medidas del 23: MAE 7.9853 puntos porcentuales y 16.1318 kg equivalentes, RMSE 11.6547 puntos, sesgo -4.6750 puntos. Se excluyen los tres sensores nulos de la verdad observada. 14 decisiones difieren entre políticas en puntos medidos; no son por sí solas errores causales. Reevaluación de rutas con referencia común en `outputs/comparison_day.json`, separada de expectativas propias.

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


Año tipo simulado de 365 días, red actual, 56 de calentamiento; misma demanda Gamma estacional entrenada solo con pasado, estados independientes. S2 observa únicamente sus vaciados y creencias del modelo seleccionado. S1 recibe medidas ruidosas con 2% de ausencia y aprende pendientes de su propio ciclo. Hay estrés adicional de shocks semanales/fin de semana. No se reutilizan niveles históricos bajo otra política. Balance de masa y episodios por ciclo comprobables en réplicas. Recomendación condicional al generador; no prueba de ahorro real en Fundación. Ranking orientativo en `outputs/annual/summary.json`; primeros candidatos: ACE-014, TEX-008, TEX-059, TEX-007, TEX-040, TEX-044, ACE-019, ACE-029, ACE-022, TEX-020.

## 5. Producto y adaptación

`iniciar_app.bat` abre el front local: Operaciones, Diagnóstico, Modelo y Dirección. Conductor: hoja ordenada por viaje con BASE/descargas/aplazados, CSV y vista imprimible. Delegada: servicio, costes y comparación económica. Leaflet/Plotly locales; mapa geográfico esquemático con barrios, base, rutas y popups sin Internet. Las líneas no son itinerarios por calles; los km proceden de matriz. La demo de unos tres minutos recorre operaciones y selectores, diagnóstico, modelo y dirección, sin redactar aún guion.

Para 20 naves/1.512 contenedores: incorporar depot_id, asignación territorial/vehículos por residuo, jerarquía por delegación, procesamiento por lotes y registro real de vaciados/horarios. Revisar tiempos de calles/accesos, cargas, contratos e integraciones. Backend y autenticación solo cuando haya operación multiusuario; la instancia docente no acredita rendimiento de toda esa red.

## 6. Sensibilidad

Ahorro operativo anual de 90 sensores: **2645.06 €**; ahorro neto tras CAE: **-2268.94 €**. No compensan en el escenario central simulado.

Menor coste entre conjuntos evaluados: S2 (0 sensores). No es una selección globalmente óptima: se evaluaron cinco conjuntos preseleccionados. Intervalo t 95% de ahorro operativo emparejado (solo variación Monte Carlo): [1808.7373576383375, 3481.3884023616506]. Réplicas: 3. Payback simple: 21.182122779058172 años (no definido si ahorro operativo <=1.944 €).

Precio de instalación de indiferencia **p*=38.9479 €/sensor**; cuota mensual de equilibrio **-0.3009 €**. Cruce positivo en el precio de instalación. G(p)=Δ−90(21,60+p/5). Sensibilidad contable con rutas fijas; no se atribuye al precio un cambio de ruta diario. Multiplicador de coste de episodios de equilibrio con políticas fijas: 7.806811360000019.


Figura `outputs/figures/07_equilibrio_sensor.png`, ecuación y grid numérico en `outputs/sensitivity.json`. Si el cruce de precio no está en [0,330], se informa también mensualidad y multiplicador de episodios; no se inventa un precio positivo. Cambiar coste de episodios o capacidad puede cambiar rutas y requerir otra reoptimización: el cruce contable no demuestra ese resultado.

## Sensibilidad adicional y alcance del cambio

La instalación tendría que bajar aproximadamente un 76.4% desde165€ para el cruce calculado: umbral teórico exigente, sin evidencia de oferta comercial a ese precio. La vida útil es5años; payback mayor que5no recupera dentro de esa vida útil. Coste horario de conductor de indiferencia contable: 46.34386761935734 €/h, manteniendo políticas. No es una cotización de mercado.

Sensibilidad de riesgo con reoptimización: No se observa cambio de decisión en factores 0,25–2 de la α interna; no se inventa un equilibrio.. Una semilla exploratoria, no intervalo estadístico del umbral.

Sensibilidad de capacidad con reoptimización: No se observa cambio de decisión entre 880 y 1400 kg TEX (4–6 reservas completas por viaje).. Capacidad robusta produce saltos discretos al cambiar el número de contenedores por viaje. Evidencia completa en outputs/risk_sensitivity.json y outputs/capacity_sensitivity.json; no interpolar discontinuidades.


## Auditoría final de sensibilidad

Robusta en coste horario15–35€/h, coste de episodio0,5–3×base y cuota mensual0–3,60€. Umbrales teóricos: instalación38,95€, conductor46,34€/h o episodios7,81×base. Políticas fijas; no son ofertas de mercado. Los análisis reoptimizados de riesgo/capacidad previos permanecen válidos. No se reentrena ni resimula sin motivo.


## Sensorización parcial: respuesta concreta

Si se decidiera un piloto por motivos de servicio, no de rentabilidad demostrada, priorizaríamos: ACE-014, TEX-008, TEX-059, TEX-007, TEX-040, TEX-044, ACE-019, ACE-029, ACE-022, TEX-020. El score es λ·[p(1−p)+0,05]·(sd_tasa·h)/C: combina coste de error, riesgo e incertidumbre. No contiene lecturas usadas para entrenar S2 ni certifica optimalidad global de instalación. Se evaluaron conjuntos anidados de10/30/60/90 con demanda común; ninguno supera a0sensores en coste total. La información compartida por rutas impide interpretar el score como ahorro marginal independiente.

|Sensores|Coste anual simulado €|
|---|---:|
|0|19330.92|
|10|19611.08|
|30|19991.43|
|60|20810.13|
|90|21599.86|