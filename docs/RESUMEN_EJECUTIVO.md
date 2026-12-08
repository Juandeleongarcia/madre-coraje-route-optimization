# Resumen ejecutivo

Proyecto académico local, basado en datos sintéticos docentes.

| Residuo | Visitas | Kg registrados | Sin peso | % casi vacío | % desborde | Km reconstruidos | Horas estimadas | Coste € | €/kg registrado |
|---|---|---|---|---|---|---|---|---|---|
| ACE | 383 | 29,401.4000 | 15 | 4.1775 | 17.7546 | 1,308.6610 | 96.6298 | 3,729.4771 | 0.1268 |
| TEX | 1395 | 184,927.0000 | 51 | 6.6667 | 19.6416 | 3,312.4020 | 337.3294 | 16,695.1265 | 0.0903 |

Modelo operativo **baseline**, elegido dentro de entrenamiento.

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


La recomendación anual es condicional y no demuestra ahorro real; revisar incertidumbre y estrés. Mapa local, hojas CSV, cuatro vistas y pruebas de contratos. Escalado: partición por nave/residuo, modelo jerárquico e integración de vaciados reales; no se ha simulado toda la red de20naves/1.512puntos.

## Sensibilidad adicional y alcance del cambio

La instalación tendría que bajar aproximadamente un 76.4% desde165€ para el cruce calculado: umbral teórico exigente, sin evidencia de oferta comercial a ese precio. La vida útil es5años; payback mayor que5no recupera dentro de esa vida útil. Coste horario de conductor de indiferencia contable: 46.34386761935734 €/h, manteniendo políticas. No es una cotización de mercado.

Sensibilidad de riesgo con reoptimización: No se observa cambio de decisión en factores 0,25–2 de la α interna; no se inventa un equilibrio.. Una semilla exploratoria, no intervalo estadístico del umbral.

Sensibilidad de capacidad con reoptimización: No se observa cambio de decisión entre 880 y 1400 kg TEX (4–6 reservas completas por viaje).. Capacidad robusta produce saltos discretos al cambiar el número de contenedores por viaje. Evidencia completa en outputs/risk_sensitivity.json y outputs/capacity_sensitivity.json; no interpolar discontinuidades.
