# Documentación matemática del código implementado

## Acumulación y observación

µ_id=exp(x_id β + b_i), X_id~Gamma(µ_id/θ_r,θ_r). Para un intervalo real, M=Σ_d µ_id, A~Gamma(M/θ_r,θ_r), E[A]=M, Var(A)=θ_r M. Stock físico B=min(A,C), E[B]=M F_Gamma(C;a+1,θ)+C S_Gamma(C;a,θ), a=M/θ.

Likelihood: desbordado, con o sin peso, log S_Gamma(C); no desbordado con peso, log integral_0^C f_Gamma(x) Normal(Y−x;0,σ_w²C²) dx; no desbordado sin peso, log F_Gamma(C). Así se utiliza la información binaria fiable sin inventar umbrales ordinales 25/75. NLL penalizada con efectos de ubicación/ID y calendario. Código `accumulation.py` implementa cuadratura32 y gradiente vectorizado, `validation.py` separa temporalmente la evaluación. No se reemplaza demanda censurada por Y ni por C como valor exacto.


Regularización cuadrática fija a priori:6 en ID/ubicación y3 en calendario, sin penalizar intercepto o logθ. Dos armónicos, tendencia, colegio×verano (julio/agosto) y enero ACE; no coeficientes libres de barrio, fin de semana o eventos breves. σ de báscula se estima robustamente solo en censurados de cada train; piso0,008. Gauss–Legendre32 en ventana Y±8σC y gradiente vectorizado; terminación local L-BFGS-B, no óptimo global. MAE usa media física por coherencia con kg esperados, no mediana. Un peso nulo no desbordado aporta F(C), sin imponer bandas ordinales no definidas.

Folds: hasta31/08/2025→sept–dic2025; hasta31/12/2025→ene–abr2026; hasta30/04/2026→may–ago2026. Selección baseline/Gamma por MAE no censurado OOF. Riesgo α elegido por proxy coste marginal*alertas+λFN y FN no peores que baseline económico, únicamente OOF. Punto de indiferencia local c_marginal/λ; marginal compartido de1km+2,4min+servicio. Ajuste final hasta31/08/2026, ambas familias se evalúan sin modificar elección en427visitas holdout. Alertas solo L/X/V TEX y L ACE, >=1día antes de visita; horizonte nominal14/28 desde vaciado previo, después próxima oportunidad si la ronda nominal ya pasó. No se conoce inicio exacto de desborde.

S1: Theil–Sen por segmentos con >=3puntos <92% y pares >=2días; mediana reciente, fallback por ubicación/residuo.4096muestras reproducibles del estado recortado y propagación Gamma para nulos; ruido mínimo nominal4puntos y residuos robustos, no cota dura. No utiliza pendientes positivas diarias recortadas. El reloj histórico06:00 es convención; no se altera ninguna lectura.


## Rutas: formulación de referencia y algoritmo real

I son contenedores de un residuo, 0 BASE, K viajes; d_ij matriz km y τ_ij=2,4d_ij minutos. Referencia binaria x_ijk (arco), y_ik (visita), z_i=Σ_k y_ik<=1 y w_k (viaje). Flujo entrante=saliente=y; salidas y retornos de BASE=w; Σ_i C_i y_ik<=Q w_k. Tiempo t_j>=t_i+s+τ_ij si x_ij=1; retorno A_k>=t_ultimo+s+τ_ultimo0; fin F_k=A_k+δ; S_1=0, S_k+1>=F_k y F_ultimo<420. Para Centro t_i+s<=180. Un orden MTZ creciente puede eliminar subtours. Estas ecuaciones describen el problema, **no se usa un solver MILP en el motor entregado**.

La implementación `routing.py` construye listas BASE–paradas–BASE: prioridad de llenos actuales, exceso de riesgo y tiempo a capacidad; inserción en viajes existentes/nuevos con reprogramación completa; 2-opt, relocate, swap y reparación de aplazados. Comparación lexicográfica primero servicio, después coste y desempates por IDs. Reserva C garantiza físicamente Q incluso con incertidumbre. Validador externo vuelve a sumar arcos, horarios, descarga, capacidad y costes sin utilizar la función privada del constructor.

p0=probabilidad de episodio ya ocurrido; pD=probabilidad antes de próxima oportunidad si se aplaza; ppre(a) antes de llegar; ppost(a) de nuevo ciclo tras vaciar. Episodios nuevos esperados al aplazar=max(0,pD−p0); al recoger=max(0,ppre−p0)+ppost. Coste= c_km Σd+21 F_ultimo/60+λ Σepisodios_nuevos. Son dos ciclos posibles si se recoge: no sumar otra penalización monetaria de urgencia. Riesgo unión aproximado bajo incrementos posteriores independientes condicionalmente a tasas: ppre_nuevo+ppost−ppre_nuevo·ppost. No garantiza cero desbordamientos.

Motor rápido anual: mismas restricciones, inserción sin multiarranque ni mejora intensiva; se restringe búsqueda a viajes recientes para coste computacional. Los valores del día objetivo usan el motor completo. La referencia exacta de seis puntos en outputs/exact_small_benchmark.json solo minimiza distancia del subconjunto; no certifica el problema completo.

## Economía, simulación y sensibilidad

Cada contenedor lleva stock, indicador episodio abierto y vaciado. B'=min(C,B+X), pérdida=max(0,B+X−C); primer cruce abre episodio y vaciado lo cierra. Los depósitos diarios se reparten por fracción de día; retiro al fin del servicio. Misma realización de X y ruido de sensores para todas las políticas mediante seeds independientes de sus visitas. Balance inicial+depósito=recogida+pérdida+stockfinal. S2 mantiene acumulación de medias desde sus propios vaciados; jamás recibe B o X verdaderos.

Generador Gamma estacional y θ se ajustan solo a train. La política seleccionada por OOF puede ser baseline; se separan generador y creencias operativas. La conclusión es condicional a ese generador. Estrés con factor semanal lognormal y concentración fin de semana mantiene depósitos semanales para estudiar no uniformidad. No se usa un lunes ×365 ni replay de sensores históricos. Red actual siempre activa en año tipo, no histórico real de altas.

CAE=N(165/5+12·1,80)=N·54,60 €/año; para90,4.914. Δ=O_S2−O_S1; neto=Δ−4.914; payback=14.850/(Δ−1.944) si denominador>0. Coste/kg usa masa recuperada. Coste salarial alternativo147€/jornadaactiva consta en resultados; no se suma al tiempo activo. G(p)=Δ−90(21,60+p/5), p*=5(Δ/90−21,60). Cruces son contables a políticas fijas. El ranking no es aditivo por compartir rutas y no se afirma óptimo global de sensorización.

## Decisiones frente a la fase 1 y límites

Entrega dentro de la plantilla original (nueva instrucción del usuario). Penalizaciones fijadas a priori y selección de complejidad por folds; no búsqueda masiva. Sin bootstrap de parámetros ni efectos libres de barrio/eventos cortos no identificables. Intervalos de proceso condicionales, cold start con efecto ID cero de grupo, cobertura proxy. Se conserva baseline operativo si gana selección interna aunque Gamma gane holdout. Ambigüedad de reloj: vaciado histórico a las06:00 de su fecha como convención; no se desplazan sensores para mejorar contraste. El salario variable es principal y jornada completa es sensibilidad contable. Los originales se preservan mediante hashes.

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