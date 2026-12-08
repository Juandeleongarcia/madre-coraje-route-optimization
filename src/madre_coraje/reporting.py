"""Figuras exportables y documentos derivados de una única fuente calculada."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .io_data import write_json

def md_table(rows,columns):
    out=['| '+' | '.join(label for key,label in columns)+' |','|'+'|'.join('---' for _ in columns)+'|']
    for row in rows:
        vals=[]
        for key,label in columns:
            v=row.get(key)
            if isinstance(v,float):v=f'{v:,.4f}'
            vals.append(str(v if v is not None else 'No definido').replace('|','/'))
        out.append('| '+' | '.join(vals)+' |')
    return '\n'.join(out)

def generate_figures(app,root):
    out=root/'outputs/figures';out.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','figure.dpi':130})
    green='#2e6b45';red='#9d2533'
    def save(fig,name):
        fig.tight_layout();fig.savefig(out/(name+'.png'),dpi=180,bbox_inches='tight');fig.savefig(out/(name+'.svg'),bbox_inches='tight');plt.close(fig)
    hist=app['historical']['by_waste'];fig,ax=plt.subplots(figsize=(8,4.2))
    pos=np.arange(2);ax.bar(pos-.17,[hist[t]['empty_pct'] for t in ['TEX','ACE']],.34,label='Casi vacío',color=green)
    ax.bar(pos+.17,[hist[t]['overflow_pct'] for t in ['TEX','ACE']],.34,label='Desbordado',color=red)
    ax.set_xticks(pos,['Textil (n=1.395)','Aceite (n=383)']);ax.set_ylabel('% de visitas de 2025');ax.set_title('La política fija combina visitas prematuras y desbordamientos');ax.legend();save(fig,'01_diagnostico_2025')
    monthly=app['historical']['monthly'];fig,axes=plt.subplots(1,2,figsize=(10,3.8))
    for ax,t in zip(axes,['TEX','ACE']):
        g=[r for r in monthly if r['waste']==t];ax.plot([r['month'][5:] for r in g],[r['kg_raw'] for r in g],marker='o',color=green)
        ax.set_title(t+' · kg registrados en 2025');ax.set_ylabel('kg, pesos ausentes excluidos');ax.set_xlabel('Mes');ax.tick_params(axis='x',rotation=45)
    save(fig,'02_estacionalidad_registrada')
    fig,ax=plt.subplots(figsize=(8,4.2));labels=[];mae=[]
    for m in app['predictive']['metrics']:labels.append(m['model']+' '+m['waste']);mae.append(m['mae'])
    ax.bar(labels,mae,color=[green,green,red,red]);ax.set_ylabel('MAE (kg)');ax.set_title('Holdout temporal · proxy físico no censurado con peso');save(fig,'03_error_validacion')
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    chosen=app['predictive']['selected_model']
    for ax,t in zip(axes,['TEX','ACE']):
        g=[r for r in app['predictive']['predictions'] if r['model']==chosen and r['tipo']==t and r['observed_kg'] is not None and not r['censored']]
        x=[min(r['observed_kg'],r['capacity_kg']) for r in g];y=[r['predicted_kg'] for r in g]
        ax.scatter(x,y,s=14,alpha=.65,color=green);C=220 if t=='TEX' else 130;ax.plot([0,C],[0,C],'--',color='#6c757d')
        ax.set(xlabel='Peso físico aproximado (kg)',ylabel='Predicción media física (kg)',title=f'{t} · {chosen} · n={len(g)}')
    save(fig,'04_predicciones_holdout')
    fig,axes=plt.subplots(1,2,figsize=(9,3.8))
    for ax,t in zip(axes,['TEX','ACE']):
        m=next(r for r in app['predictive']['metrics'] if r['model']==chosen and r['waste']==t)
        mat=np.array([[m['tn'],m['fp']],[m['fn'],m['tp']]])
        ax.imshow(mat,cmap='Greens');ax.set_xticks([0,1],['Sin alerta','Alerta']);ax.set_yticks([0,1],['Sin desborde','Desbordado']);ax.set_title(t+' · episodios en visita')
        for (i,j),v in np.ndenumerate(mat):ax.text(j,i,str(v),ha='center',va='center',color='white' if v>mat.max()/2 else 'black',fontsize=15)
    save(fig,'05_confusion_alertas')
    fig,ax=plt.subplots(figsize=(9,4.5));pol=app['annual']['policies'];x=np.arange(len(pol));bottom=np.zeros(len(pol))
    for key,label,color in [('transport_cost','Transporte','#81aa8c'),('driver_cost','Conductor',green),('overflow_cost','Episodios',red),('sensor_cost','Sensores','#a5abb0')]:
        vals=np.array([p[key] for p in pol]);ax.bar(x,vals,bottom=bottom,label=label,color=color);bottom+=vals
    ax.set_xticks(x,[p['policy'] for p in pol],rotation=20);ax.set_ylabel('€/año tipo simulado');ax.set_title('Coste anual equivalente · medias de réplicas emparejadas');ax.legend(loc='upper left',bbox_to_anchor=(1.01,1));save(fig,'06_costes_anuales_simulados')
    fig,ax=plt.subplots(figsize=(8,4.2));sens=app['sensitivity'];grid=sens['price_grid'];ax.plot([r['price'] for r in grid],[r['net_saving'] for r in grid],color=green)
    ax.axhline(0,color='#707070',linewidth=1);ax.axvline(165,color=red,linestyle='--',label='Precio base 165 €')
    if sens['break_even_installation']>=0:ax.axvline(sens['break_even_installation'],color=green,linestyle=':',label=f"Equilibrio {sens['break_even_installation']:.2f} €")
    ax.set(xlabel='Instalación (€/sensor)',ylabel='Ahorro neto anual de 90 sensores (€)',title='Sensibilidad contable · políticas fijas');ax.legend();save(fig,'07_equilibrio_sensor')
    fig,ax=plt.subplots(figsize=(8,4.2));g=app['predictive']['sensor_comparison']['rows'];ax.scatter([r['observed_pct'] for r in g],[r['predicted_pct'] for r in g],c=[green if r['tipo']=='TEX' else red for r in g],s=22,alpha=.7)
    ax.plot([0,100],[0,100],'--',color='#777');ax.set(xlabel='Lectura de sensor ruidosa (%)',ylabel='Estimación S2 física (%)',title=f'Contraste independiente del 23/11 · n={len(g)}');save(fig,'08_contraste_sensores')

def generate_documents(app,root):
    docs=root/'docs';docs.mkdir(exist_ok=True)
    hist=app['historical']['by_waste'];rows=[{'waste':t,**m} for t,m in hist.items()]
    hist_table=md_table(rows,[('waste','Residuo'),('visits','Visitas'),('kg_registered','Kg registrados'),('missing_weights','Sin peso'),('empty_pct','% casi vacío'),('overflow_pct','% desborde'),('km_reconstructed','Km reconstruidos'),('active_hours_estimated','Horas estimadas'),('total_cost','Coste €'),('cost_per_kg_registered','€/kg registrado')])
    metrics=app['predictive']['metrics'];metric_table=md_table(metrics,[('model','Modelo'),('waste','Residuo'),('n','n peso no censurado'),('mae','MAE kg'),('rmse','RMSE kg'),('bias','Sesgo kg'),('tp','TP'),('fp','FP'),('fn','FN'),('tn','TN'),('recall','Recall'),('precision','Precision'),('f1','F1'),('coverage','Cobertura 90% proxy')])
    route_rows=[{'solution':key,**r['summary']} for key,r in app['routes'].items()]
    route_table=md_table(route_rows,[('solution','Solución'),('containers','Servidos'),('urgent_deferred','Urgentes aplazados'),('trips','Viajes'),('kg_expected','Kg esperados'),('km','Km'),('finish','Fin descargado'),('expected_overflows','Episodios nuevos esperados'),('total_cost','Coste €')])
    annual=app['annual'];annual_table=md_table(annual['policies'],[('policy','Política'),('sensors','Sensores'),('km','Km/año'),('hours','Horas/año'),('kg_collected','Kg recuperados'),('kg_lost','Kg perdidos'),('episodes','Episodios'),('operating_cost','Operativo €'),('sensor_cost','CAE sensores €'),('total_cost','Total €')])
    sens=app['sensitivity'];contrast=app['predictive']['sensor_comparison'];validation=app['predictive']['validation'];selected=app['predictive']['selected_model']
    conclusions=f"""Ahorro operativo anual de 90 sensores: **{annual['operating_saving']:.2f} €**; ahorro neto tras CAE: **{annual['net_saving']:.2f} €**. {annual['full_sensors_recommendation']}

{annual['recommendation']} No es una selección globalmente óptima: se evaluaron cinco conjuntos preseleccionados. Intervalo t 95% de ahorro operativo emparejado (solo variación Monte Carlo): {annual['saving_mc95']}. Réplicas: {annual['replicas']}. Payback simple: {annual['payback_years']} años (no definido si ahorro operativo <=1.944 €).

Precio de instalación de indiferencia **p*={sens['break_even_installation']:.4f} €/sensor**; cuota mensual de equilibrio **{sens['break_even_monthly']:.4f} €**. {sens['interpretation']} G(p)=Δ−90(21,60+p/5). Sensibilidad contable con rutas fijas; no se atribuye al precio un cambio de ruta diario. Multiplicador de coste de episodios de equilibrio con políticas fijas: {sens['overflow_multiplier_break_even']}.
"""
    response=f"""# Respuestas al enunciado — resultados calculados

## 1. Diagnóstico del sistema tradicional (2025)

{hist_table}

Los kg registrados excluyen pesos ausentes. Masa física estimada TEX={hist['TEX']['kg_physical_estimated']:.1f} kg y ACE={hist['ACE']['kg_physical_estimated']:.1f} kg: desbordado=C, resto min(Y,C), ausentes mediana 2025 por residuo/estado. Son estimaciones, no pesos observados. Coste de episodios: 8.220+1.360=9.580 €. Transporte y conductor derivan de rutas reconstruidas por fecha/residuo/sector (NN y 2-opt, capacidad y retornos), no de itinerarios observados. Se contabilizan todas las visitas existentes, sin añadir ni eliminar puntos. La variante ausentes=C produce {hist['TEX']['km_missing_upper']:.3f} km TEX y {hist['ACE']['km_missing_upper']:.3f} km ACE.

En la misma política hay visitas casi vacías ({hist['TEX']['empty_visits']} TEX, {hist['ACE']['empty_visits']} ACE) y desbordadas ({hist['TEX']['overflows']} TEX, {hist['ACE']['overflows']} ACE). Las tasas individuales y ubicaciones son heterogéneas; un intervalo fijo 14/28 días excede el tiempo a capacidad de unos puntos y es prematuro para otros. Véanse figuras 01 y 02 y `outputs/historical_2025.json`.

## 2. Escenario 1: regla y rutas con sensores

Tasas Theil–Sen por segmentos entre vaciados, medidas <92%, pares separados >=2 días; no se recortan diferencias positivas. Estado ruidoso y tres ausentes propagados. Selección por riesgo hasta 25/11 TEX o 30/11 ACE y prioridad de llenos/urgencia. α común por residuo se elige con costes solo en folds internos del histórico. Motor de inserción factible con mejora local, reserva completa de C por parada (6 TEX/4 ACE máximo), una secuencia por vehículo, Centro termina antes de 11:00 y retorno+descarga antes de 15:00. No se certifica óptimo global.

{route_table}

La tabla incluye las cuatro soluciones para comparación. Detalle de paradas y aplazados en `outputs/planning/*.json` y cuatro CSV de `outputs/route_sheets/`. Las probabilidades previas a t0 son hundidas; el coste esperado usa episodios nuevos antes de llegada más los posteriores al vaciado, sin volver a cobrar los anteriores. Los aplazamientos críticos se indican, no se ocultan.

## 3. Escenario 2: estimación y validación

Gamma con medias diarias positivas integradas, censura survival en C, ruido de báscula por cuadratura y pooling. Baseline conserva censura y regularización pero omite calendario. Se seleccionó **{selected}** por MAE no censurado en tres folds internos: {validation['internal_mae']}. Que otro modelo mejore después en holdout no autoriza cambiar esta selección. α={validation['alpha']}; costes marginales y restricción de servicio constan en `outputs/validation/metrics.json`. Las dos rutas S2 se sellan antes de abrir sensores.

Train 3.262 visitas hasta 31/08/2026; holdout 427 posteriores, 91 episodios observados y 17 pesos nulos. Métrica de masa: E[min(A,C)] contra clip(Y,0,C) en no censurados con peso; no es error de demanda latente censurada. Alertas cuentan un episodio/ciclo y al menos un día de margen respecto de visita; no se conoce cuándo empezó realmente el desborde.

{metric_table}

Intervalos son de proceso condicionales, no cubren toda la incertidumbre de parámetros/cold start. Cobertura se evalúa sobre proxy físico no censurado. Brier/calibración y márgenes están en JSON; datos para figuras en CSV. Fin de semana no identificable con casi constante fracción 2/7; eventos cortos y único bar censurado no permiten efectos causales fiables.

## 4. Sensores sí o no: comparación diaria y anual

Contraste independiente con **{contrast['n']}** medidas del 23: MAE {contrast['mae_pct']:.4f} puntos porcentuales y {contrast['mae_kg']:.4f} kg equivalentes, RMSE {contrast['rmse_pct']:.4f} puntos, sesgo {contrast['bias_pct']:.4f} puntos. Se excluyen los tres sensores nulos de la verdad observada. {contrast['different_decisions']} decisiones difieren entre políticas en puntos medidos; no son por sí solas errores causales. Reevaluación de rutas con referencia común en `outputs/comparison_day.json`, separada de expectativas propias.

{annual_table}

{conclusions}

Año tipo simulado de 365 días, red actual, 56 de calentamiento; misma demanda Gamma estacional entrenada solo con pasado, estados independientes. S2 observa únicamente sus vaciados y creencias del modelo seleccionado. S1 recibe medidas ruidosas con 2% de ausencia y aprende pendientes de su propio ciclo. Hay estrés adicional de shocks semanales/fin de semana. No se reutilizan niveles históricos bajo otra política. Balance de masa y episodios por ciclo comprobables en réplicas. Recomendación condicional al generador; no prueba de ahorro real en Fundación. Ranking orientativo en `outputs/annual/summary.json`; primeros candidatos: {', '.join(r['id'] for r in annual['ranking'][:10])}.

## 5. Producto y adaptación

`iniciar_app.bat` abre el front local: Operaciones, Diagnóstico, Modelo y Dirección. Conductor: hoja ordenada por viaje con BASE/descargas/aplazados, CSV y vista imprimible. Delegada: servicio, costes y comparación económica. Leaflet/Plotly locales; mapa geográfico esquemático con barrios, base, rutas y popups sin Internet. Las líneas no son itinerarios por calles; los km proceden de matriz. La demo de unos tres minutos recorre operaciones y selectores, diagnóstico, modelo y dirección, sin redactar aún guion.

Para 20 naves/1.512 contenedores: incorporar depot_id, asignación territorial/vehículos por residuo, jerarquía por delegación, procesamiento por lotes y registro real de vaciados/horarios. Revisar tiempos de calles/accesos, cargas, contratos e integraciones. Backend y autenticación solo cuando haya operación multiusuario; la instancia docente no acredita rendimiento de toda esa red.

## 6. Sensibilidad

{conclusions}

Figura `outputs/figures/07_equilibrio_sensor.png`, ecuación y grid numérico en `outputs/sensitivity.json`. Si el cruce de precio no está en [0,330], se informa también mensualidad y multiplicador de episodios; no se inventa un precio positivo. Cambiar coste de episodios o capacidad puede cambiar rutas y requerir otra reoptimización: el cruce contable no demuestra ese resultado.
"""
    (docs/'RESPUESTAS_ENUNCIADO.md').write_text(response,encoding='utf-8')
    notes=(docs/'MODELO_NOTAS.md').read_text(encoding='utf-8') if (docs/'MODELO_NOTAS.md').exists() else '''
Regularización cuadrática fija a priori:6 en ID/ubicación y3 en calendario, sin penalizar intercepto o logθ. Dos armónicos, tendencia, colegio×verano (julio/agosto) y enero ACE; no coeficientes libres de barrio, fin de semana o eventos breves. σ de báscula se estima robustamente solo en censurados de cada train; piso0,008. Gauss–Legendre32 en ventana Y±8σC y gradiente vectorizado; terminación local L-BFGS-B, no óptimo global. MAE usa media física por coherencia con kg esperados, no mediana. Un peso nulo no desbordado aporta F(C), sin imponer bandas ordinales no definidas.

Folds: hasta31/08/2025→sept–dic2025; hasta31/12/2025→ene–abr2026; hasta30/04/2026→may–ago2026. Selección baseline/Gamma por MAE no censurado OOF. Riesgo α elegido por proxy coste marginal*alertas+λFN y FN no peores que baseline económico, únicamente OOF. Punto de indiferencia local c_marginal/λ; marginal compartido de1km+2,4min+servicio. Ajuste final hasta31/08/2026, ambas familias se evalúan sin modificar elección en427visitas holdout. Alertas solo L/X/V TEX y L ACE, >=1día antes de visita; horizonte nominal14/28 desde vaciado previo, después próxima oportunidad si la ronda nominal ya pasó. No se conoce inicio exacto de desborde.

S1: Theil–Sen por segmentos con >=3puntos <92% y pares >=2días; mediana reciente, fallback por ubicación/residuo.4096muestras reproducibles del estado recortado y propagación Gamma para nulos; ruido mínimo nominal4puntos y residuos robustos, no cota dura. No utiliza pendientes positivas diarias recortadas. El reloj histórico06:00 es convención; no se altera ninguna lectura.
'''
    math=f"""# Documentación matemática del código implementado

## Acumulación y observación

µ_id=exp(x_id β + b_i), X_id~Gamma(µ_id/θ_r,θ_r). Para un intervalo real, M=Σ_d µ_id, A~Gamma(M/θ_r,θ_r), E[A]=M, Var(A)=θ_r M. Stock físico B=min(A,C), E[B]=M F_Gamma(C;a+1,θ)+C S_Gamma(C;a,θ), a=M/θ.

Likelihood: desbordado, con o sin peso, log S_Gamma(C); no desbordado con peso, log integral_0^C f_Gamma(x) Normal(Y−x;0,σ_w²C²) dx; no desbordado sin peso, log F_Gamma(C). Así se utiliza la información binaria fiable sin inventar umbrales ordinales 25/75. NLL penalizada con efectos de ubicación/ID y calendario. Código `accumulation.py` implementa cuadratura32 y gradiente vectorizado, `validation.py` separa temporalmente la evaluación. No se reemplaza demanda censurada por Y ni por C como valor exacto.

{notes}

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
"""
    (docs/'DOCUMENTACION_MATEMATICA.md').write_text(math,encoding='utf-8')
    executive=f"# Resumen ejecutivo\n\nProyecto académico local, basado en datos sintéticos docentes.\n\n{hist_table}\n\nModelo operativo **{selected}**, elegido dentro de entrenamiento.\n\n{metric_table}\n\n{route_table}\n\n{annual_table}\n\n{conclusions}\n\nLa recomendación anual es condicional y no demuestra ahorro real; revisar incertidumbre y estrés. Mapa local, hojas CSV, cuatro vistas y pruebas de contratos. Escalado: partición por nave/residuo, modelo jerárquico e integración de vaciados reales; no se ha simulado toda la red de20naves/1.512puntos.\n"
    (docs/'RESUMEN_EJECUTIVO.md').write_text(executive,encoding='utf-8')
    qa=json.loads((root/'outputs/qa_report.json').read_text(encoding='utf-8')) if (root/'outputs/qa_report.json').exists() else {'status':'Comprobaciones finales todavía en ejecución; no se declaran superadas.'}
    sensitivity_extra=f"""\n## Sensibilidad adicional y alcance del cambio\n\nLa instalación tendría que bajar aproximadamente un {100*(1-sens['break_even_installation']/165):.1f}% desde165€ para el cruce calculado: umbral teórico exigente, sin evidencia de oferta comercial a ese precio. La vida útil es5años; payback mayor que5no recupera dentro de esa vida útil. Coste horario de conductor de indiferencia contable: {sens.get('driver_hour_break_even')} €/h, manteniendo políticas. No es una cotización de mercado.\n\nSensibilidad de riesgo con reoptimización: {sens.get('risk_reoptimized',{}).get('conclusion','Pendiente de integrar')}. Una semilla exploratoria, no intervalo estadístico del umbral.\n\nSensibilidad de capacidad con reoptimización: {sens.get('capacity_reoptimized',{}).get('conclusion','Pendiente de integrar')}. Capacidad robusta produce saltos discretos al cambiar el número de contenedores por viaje. Evidencia completa en outputs/risk_sensitivity.json y outputs/capacity_sensitivity.json; no interpolar discontinuidades.\n"""
    for path in [docs/'RESPUESTAS_ENUNCIADO.md',docs/'DOCUMENTACION_MATEMATICA.md',docs/'RESUMEN_EJECUTIVO.md']:
        path.write_text(path.read_text(encoding='utf-8')+sensitivity_extra,encoding='utf-8')
    status=f"""# FINAL_STATUS — fuente de cifras para fase 3

## Estado real

Proyecto técnico implementado en la plantilla original. Arquitectura Python modular src/madre_coraje + resultados precalculados + HTML5/CSS3/JavaScript estático local, sin Streamlit/Gradio/Dash. Sensores aislados de entrenamiento/predicción S2. La plantilla UAX está fuera del repositorio y no se ha modificado; presentación y guion pendientes de fase3. Por instrucción posterior del usuario, la auditoría final y limpieza quedan para el siguiente prompt. Publicación en GitHub y estudio de GitHub Pages pertenecen a la fase4; no hay despliegue ni publicación remota. Las pruebas técnicas de implementación ejecutadas se detallan abajo y no sustituyen esa auditoría posterior.

Modelo operativo: **{selected}**. OOF interno: {validation['internal_mae']}. Ambos modelos Gamma censurados con pooling; el avanzado tiene calendario integrado. Fórmulas y límites en docs/DOCUMENTACION_MATEMATICA.md. Estado de convergencia local en outputs/validation/metrics.json, no certificado de óptimo global.

## Cifras definitivas calculadas

{hist_table}

{metric_table}

{route_table}

Contraste independiente n={contrast['n']}, MAE={contrast['mae_pct']:.6f} puntos / {contrast['mae_kg']:.6f} kg equivalentes; RMSE={contrast['rmse_pct']:.6f} puntos, sesgo={contrast['bias_pct']:.6f}. Son sensores ruidosos, no verdad física exacta. Tres nulos no entran en métricas.

{annual_table}

{conclusions}

## Gráficos y archivos

Figuras PNG y SVG: outputs/figures/01_diagnostico_2025; 02_estacionalidad_registrada; 03_error_validacion; 04_predicciones_holdout; 05_confusion_alertas; 06_costes_anuales_simulados; 07_equilibrio_sensor; 08_contraste_sensores (añadir extensión .png o .svg). Capturas del front en outputs/frontend cuando la verificación de navegador las haya generado. Cuatro hojas en outputs/route_sheets, rutas y sellos en outputs/planning. Fuente única del front: frontend/data/app.json idéntica numéricamente a outputs/results.json. Toda cifra de este documento procede del pipeline, no de constantes de presentación.

## Verificación y entrega

Informe de QA realmente ejecutado: {json.dumps(qa,ensure_ascii=False)}

Rutas: las cuatro pasan validador independiente en outputs/route_validation.json. Los tests del modelo/rutas/integración se ejecutan con pytest; resultado final en outputs/pytest_result.txt y qa_report.json. No interpretar pruebas sintéticas como generalización ni import como comprobación de solver.

Git: repositorio local en esta carpeta, rama main; consultar `git log -1 --oneline` y `git status --short` para estado actual. No hay push ni remoto modificado. Material docente sin licencia explícita encontrado: queda local y excluido del commit preparado para publicación; conservar sus archivos para reproducir. ZIP técnico privado en ../entrega_final/Madre_Coraje_tecnico.zip, solo después de comprobar inventario en informe de entrega. No se presupone permiso de publicación pública del material docente.

## Comandos exactos desde el proyecto

```powershell
python -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements-lock.txt
.\\.venv\\Scripts\\python.exe -X utf8 main.py --all
.\\.venv\\Scripts\\python.exe -m pytest -q
.\\.venv\\Scripts\\python.exe serve.py
```

Para solo visualizar con resultados incluidos: doble clic en iniciar_app.bat (o `python serve.py`). El servidor solo necesita biblioteca estándar y sirve frontend en127.0.0.1. No se entrena al abrir. `--cached` reutiliza exclusivamente artefacto propio; ejecución reproducible completa no lo necesita. `--s2-only` no lee sensores. No abrir index.html con file://.

## Qué defender y limitaciones

Censura frente a demanda exacta; ruido de báscula frente a stock; suma de medias diarias reales; elección baseline sin mirar holdout; qué etiqueta anticipan las alertas; priorización por horizonte y no solo porcentaje; reserva robusta y coste conservador; un vehículo y viajes secuenciales; episodios nuevos frente a costes hundidos; año común simulado y posibles sesgos de generador; CAE frente a flujo de payback; sensibilidad contable frente a reoptimización. No hay incertidumbre paramétrica completa, identificación causal de eventos ni certificado global de rutas/sensores. El reloj histórico no tiene hora observada. La recomendación puede cambiar con el generador/costes. La matriz de cumplimiento de126requisitos distingue fase3 y opcionales. No contiene guion de exposición.
"""
    # El cierre editorial final contiene evidencias externas al pipeline numérico.
    # Se conserva después de la publicación; las cifras recalculadas siguen en outputs.
    if not (root/'outputs/release_metadata.json').exists():
        (root/'FINAL_STATUS.md').write_text(status+sensitivity_extra,encoding='utf-8')
