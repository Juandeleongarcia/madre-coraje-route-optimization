"""Contenido y DOCX finales desde resultados guardados, sin reentrenar."""
from pathlib import Path
import json,re
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT.parent/'entrega_final';OUT.mkdir(exist_ok=True)
WORK=ROOT.parent/'final_work';WORK.mkdir(exist_ok=True)
REPO='https://github.com/Juandeleongarcia/madre-coraje-route-optimization'
WEB='https://juandeleongarcia.github.io/madre-coraje-route-optimization/'
NAMES=['Juan de León','Juan Hevia','Alejandro Déniz']

BLOCKS=[
('Juan de León',1,'00:00','00:20',
'Somos Juan de León, Juan Hevia y Alejandro Déniz. Hemos estudiado cómo recoger textil y aceite en Jerez y si merece la pena instalar sensores. Compararemos decisiones operativas y costes, manteniendo las restricciones reales del caso.',
'Señalar título y equipo. Pausa breve antes del diagnóstico.'),
('Juan de León',2,'00:20','01:25',
'Madre Coraje aprovecha la recogida y el reciclaje para sostener su actividad social. El caso representa una red docente de sesenta contenedores de textil y treinta de aceite. El sistema tradicional visita sectores con una frecuencia fija. En 2025 encontramos noventa y tres visitas casi vacías de textil y dieciséis de aceite, pero también doscientos setenta y cuatro y sesenta y ocho desbordamientos. La misma frecuencia resulta excesiva para algunos puntos y demasiado lenta para otros. Reconstruimos recorridos usando exclusivamente las visitas registradas y la matriz suministrada. Los kilómetros son aproximaciones del itinerario, no mediciones históricas. El coste conjunto supera veinte mil euros, incluyendo transporte, conductor y episodios.',
'Señalar porcentajes y coste. No leer todas las filas. Dejar unos segundos para la tabla.'),
('Juan de León',3,'01:25','02:30',
'Con sensores, a las seis de la mañana conocemos el nivel, pero esa medida tiene ruido y puede faltar. Estimamos la tasa mediante pendientes robustas dentro de segmentos entre vaciados. No interpretamos las caídas de medida como depósitos negativos. El día objetivo faltan tres lecturas: propagamos sus últimas observaciones y ampliamos la incertidumbre. La regla mira hacia la siguiente oportunidad: dos días para textil y siete para aceite. Por eso un contenedor medio que crece rápido puede tener más prioridad que otro más lleno que crece despacio. Calculamos el riesgo y elegimos los urgentes. Juan Hevia explicará cómo hacemos esta misma estimación cuando no disponemos de sensores.',
'Señalar p_defer y horizontes 25/30 noviembre. Transición a Juan Hevia.'),
('Juan Hevia',4,'02:30','03:40',
'Sin sensores distinguimos demanda depositada y masa recogible. Si la demanda supera la capacidad, el excedente puede perderse. En ese caso observar la capacidad no revela toda la demanda: tenemos censura. Modelamos incrementos Gamma positivos y sumamos sus medias a lo largo del intervalo real entre vaciados. La media acumulada es M y la varianza es theta por M. Un registro desbordado contribuye mediante la probabilidad de superar C, la supervivencia de Gamma. Los pesos ausentes conservan información de estado y vaciado. Regularizamos efectos individuales y de ubicación para compartir información, especialmente en contenedores nuevos. El modelo estacional añade calendario y tendencia. El baseline conserva censura y regularización, con tasas constantes. Los intervalos son condicionales al modelo y no incluyen toda incertidumbre de parámetros.',
'Señalar A~Gamma(M/θ,θ), B=min(A,C) y SΓ(C). Hacer pausa tras explicar censura.'),
('Juan Hevia',5,'03:40','04:45',
'Entrenamos hasta el treinta y uno de agosto de 2026 y reservamos las cuatrocientas veintisiete visitas posteriores. La selección se hizo antes, con tres particiones temporales internas. Allí ganó el baseline, con veinte coma veinticuatro kilos de MAE frente a veinticinco coma noventa del estacional. En el holdout Gamma mejora, y lo mostramos, pero cambiar de modelo después de verlo contaminaría la evaluación. Mantenemos el baseline para operar. Anticipó la etiqueta de ochenta y ocho de los noventa y un episodios, con setenta y cuatro falsas alarmas. Estas últimas son alertas en ciclos cuya visita no registró desbordamiento: implican cautela y posibles visitas adelantadas. No conocemos el instante exacto en que empezó cada episodio.',
'Señalar selección interna frente a holdout, luego confusión. MAE se evalúa en pesos no censurados conocidos.'),
('Juan Hevia',6,'04:45','06:00',
'Convertimos las prioridades en rutas con un único vehículo por residuo. Nuestra heurística inserta paradas donde caben, crea retornos para descargar y mejora recorridos con dos-opt e intercambios. Primero atiende el servicio urgente y después reduce el coste. No tenemos un certificado de óptimo global. Para garantizar la capacidad reservamos la capacidad completa de cada contenedor: como máximo seis de textil o cuatro de aceite por viaje. Es conservador y puede aumentar el número de viajes. Cada propuesta comprueba la secuencia completa, incluyendo descarga entre viajes y descarga final. Un validador independiente vuelve a calcular distancias, tiempos, cargas y costes. Las cuatro soluciones resultan factibles: los servicios del Centro terminan antes de las once y los vehículos quedan descargados antes de las quince. En la tabla vemos diferencias de selección y kilómetros, no solo distinto orden. Alejandro presenta ahora la decisión económica.',
'Señalar secuencia BASE, ventanas y cuatro rutas. No sumar reservas entre viajes como si fueran la carga simultánea.'),
('Alejandro Déniz',7,'06:00','06:35',
'La comparación anual es simulada y emparejada: ambas políticas reciben la misma demanda, con estados independientes. Sin sensores obtenemos diecinueve mil trescientos treinta y un euros; con noventa sensores, veintiún mil seiscientos. Los sensores ahorran operación, pero su coste equivalente de cuatro mil novecientos catorce euros supera ese ahorro. Tampoco resultan rentables los subconjuntos evaluados. Si hubiera un piloto, empezaríamos por el ranking de riesgo e incertidumbre, sin afirmar que sea óptimo.',
'Señalar barras y diferencia neta de 2.268,94€. Ranking completo en aplicación.'),
('Alejandro Déniz',8,'06:35','07:00',
'El equilibrio de instalación está en treinta y ocho coma noventa y cinco euros por sensor, una reducción del setenta y seis por ciento. Es un umbral teórico exigente. Las variaciones moderadas estudiadas no cambian la decisión. Recomendamos empezar sin sensores y revisar el piloto si cambian costes o incertidumbre. Ahora mostramos la aplicación.',
'Señalar p*. Pasar a diapositiva9 y abrir la aplicación, o iniciar_app.bat si falla Internet.'),
]
DEMO=[
('07:00','07:25','Operaciones: escenario «Con sensores», residuo «Textil»',
'Esta es la vista de la mañana. El conductor ve las paradas y las horas; la delegada puede revisar carga, costes y riesgo. Las conexiones son esquemáticas y los kilómetros vienen de la matriz.'),
('07:25','07:45','Pulsar un contenedor y señalar viajes1/2 y regreso a BASE',
'El detalle muestra el origen del nivel y la incertidumbre. Los dos viajes corresponden al mismo vehículo y se realizan consecutivamente, con descarga entre ambos.'),
('07:45','08:05','Cambiar escenario a «Sin sensores»',
'Ahora la selección procede del modelo congelado. Se actualizan a la vez el mapa, los indicadores y la hoja. Las lecturas no participaron en el entrenamiento ni en esta decisión.'),
('08:05','08:25','Cambiar residuo a «Aceite» y mostrar tabla de viajes',
'Aceite tiene otra capacidad y una semana hasta la próxima oportunidad. Aquí aparecen dos viajes. La carga total del día puede superar la del vehículo porque descarga entre viajes.'),
('08:25','08:45','Pulsar «Descargar CSV» y señalar aplazados; evitar abrir Excel durante la demo',
'La hoja descargable incluye orden, barrio, llegada, kilos previstos y retornos. Los aplazados y sus motivos siguen visibles para planificar la siguiente jornada.'),
('08:45','09:10','Abrir «Modelo predictivo» y señalar MAE y matriz',
'Aquí están los dos modelos y la separación temporal. El recall alto tiene un coste: falsas alarmas. La tabla permite valorar ese equilibrio y muestra la cobertura de intervalos como aproximación.'),
('09:10','09:40','Abrir «Dirección y decisión» y desplazar a ranking y sensibilidad',
'Esta vista reúne el año simulado, los conjuntos parciales y el punto de equilibrio. La recomendación depende de los supuestos, y no demuestra un ahorro real de la Fundación. El ranking identifica candidatos para un posible piloto.'),
('09:40','10:00','Señalar conclusión y cerrar',
'Entregamos cuatro rutas factibles y una comparación reproducible. Para ampliar a veinte naves y mil quinientos doce puntos, separaríamos planificación por depósito y residuo y registraríamos vaciados y tiempos reales. Gracias.'),
]

QUESTIONS=[
('¿Por qué hay censura?', 'Al desbordarse, la capacidad limita lo recogible. La demanda depositada pudo superar ese valor y no la observamos completa. Usamos supervivencia en C.'),
('¿Qué diferencia demanda y masa física?', 'A es demanda latente; B=min(A,C) es stock recogible. La báscula añade ruido de medición.'),
('¿Por qué Gamma y cuáles son sus momentos?', 'Tiene soporte positivo y escala común por residuo. Incrementos con media µ y escala θ se suman: la acumulación tiene media M y varianza θM.'),
('¿Cómo tratáis pesos ausentes o superiores a C?', 'No alteramos raw. El estado desbordado aporta supervivencia aunque no haya peso; no desbordado sin peso aporta F(C). El ruido de báscula explica mediciones fuera de capacidad en el modelo de observación.'),
('¿Qué aporta regularizar?', 'Penaliza efectos individuales extremos y comparte información con ubicación/residuo. Los IDs nuevos usan efecto individual cero del grupo, con dispersión de proceso.'),
('¿Por qué no operáis con Gamma estacional si gana holdout?', 'El baseline ganó selección temporal interna. Elegir después de ver holdout sería usar el conjunto reservado para tomar decisiones de modelo.'),
('¿Qué información temporal usa el modelo?', 'Integra medias diarias en todo el intervalo real. El avanzado incorpora armónicos, tendencia y proxies identificables; no atribuimos causalidad a eventos breves.'),
('¿Cómo evitáis fuga desde sensores?', 'S2 funciona sin abrir su archivo. Congelamos parámetros, predicciones y rutas antes del contraste independiente de87lecturas.'),
('¿Qué significa MAE?', 'Media del error absoluto en kg. La métrica principal compara masa física esperada con un proxy de peso no censurado conocido; no evalúa demanda latente censurada.'),
('¿Qué significan recall y falsas alarmas?', 'Recall=88/91=96,70%. Precision=88/162=54,32% y F1=69,57%. Hay74ciclos alertados sin etiqueta de desborde en visita; pueden implicar visitas adelantadas.'),
('¿Anticipáis el inicio exacto de desborde?', 'No. El histórico etiqueta el estado al visitar, sin fecha del primer cruce. Las alertas tienen al menos un día de margen respecto de la visita observada.'),
('¿Cómo tratáis sensores ausentes o caídas?', 'Propagamos la última medida y aumentamos incertidumbre. Estimamos pendientes robustas entre vaciados, evitando interpretar ruido o reinicios como depósito negativo.'),
('¿Cómo seleccionáis un contenedor?', 'Riesgo hasta próxima oportunidad, estado actual y tiempo a capacidad. El umbral se ajustó en particiones internas mediante coste de alertas y episodios, con un piso de servicio.'),
('¿Qué significa objetivo lexicográfico?', 'Primero prioriza atención urgente y nivel de servicio. Después compara costes. Un pequeño ahorro no permite omitir sin justificación un punto crítico.'),
('¿La heurística garantiza el óptimo?', 'No. Encuentra soluciones factibles mediante inserción, 2-opt, relocate y swap. El benchmark exacto de seis puntos solo certifica su subproblema.'),
('¿Cómo garantizáis capacidad y horarios?', 'Reserva completa de220/130kg por parada, carga máxima1400/600por viaje. Recalculamos tiempos y descargas consecutivos; el validador independiente verifica Centro y fin antes de15:00.'),
('¿Por qué simular un año?', 'Cambiar fechas de vaciado cambia niveles. No sirve reutilizar las lecturas históricas bajo otra política. Comparamos demanda común y estados independientes, con balance de masa y episodios por ciclo.'),
('¿Por qué no compensan los sensores?', 'Ahorro operativo2645,06€/año frente a4914€de coste anual equivalente, diferencia neta−2268,94€. Es un resultado condicionado a la simulación y sus parámetros.'),
('¿Cuáles sensorizaríais primero?', 'El ranking comienza ACE-014, TEX-008, TEX-059, TEX-007 y TEX-040. Combina riesgo, incertidumbre y coste de error; los conjuntos de10/30/60no superaron la alternativa sin sensores.'),
('¿Qué robustez tiene la conclusión y cómo escaláis?', 'Precio teórico de equilibrio38,95€; conductor46,34€/h o episodios7,81×base con políticas fijas. Los rangos moderados y las reoptimizaciones exploradas no cambian la decisión. Para escalar, depot_id, partición por residuo y jerarquía entre naves.'),
]

def document(title):
 d=Document();sec=d.sections[0];sec.page_height=Inches(11.7);sec.page_width=Inches(8.3)
 for name in ['Normal','Title','Heading 1','Heading 2']:
  style=d.styles[name];style.font.name='Times New Roman';style.font.size=Pt(12 if name=='Normal' else 17 if name=='Title' else 14)
  style.font.color.rgb=RGBColor(0,0,0)
  rfonts=style.element.find(qn('w:rPr')).find(qn('w:rFonts'))
  if rfonts is not None:
   for attr in list(rfonts.attrib):
    if 'Theme' in attr or 'theme' in attr:del rfonts.attrib[attr]
  for border in style.element.xpath('./w:pPr/w:pBdr'):border.getparent().remove(border)
 d.styles['Normal'].paragraph_format.space_after=Pt(6)
 d.add_heading(title,0);d.add_paragraph('Universidad Alfonso X el Sabio\n4.º de Ingeniería Matemática\n'+', '.join(NAMES))
 foot=sec.footer.paragraphs[0];foot.text='Madre Coraje — material de preparación oral';return d

def link(d,label,url):
 p=d.add_paragraph();h=OxmlElement('w:hyperlink');h.set(qn('r:id'),p.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True));r=OxmlElement('w:r');t=OxmlElement('w:t');t.text=label+'\n'+url;r.append(t);h.append(r);p._p.append(h)

def main():
 d=document('Madre Coraje: guion de diez minutos');tab=d.add_table(rows=1,cols=3);tab.style='Table Grid'
 for c,t in zip(tab.rows[0].cells,['Integrante','Intervalo','Responsabilidad']):c.text=t
 for row in [('Juan de León','00:00–02:30','Contexto, diagnóstico y sensores'),('Juan Hevia','02:30–06:00','Modelo, validación y rutas'),('Alejandro Déniz','06:00–10:00','Economía, sensibilidad y demo de3min')]:
  for c,t in zip(tab.add_row().cells,row):c.text=t
 d.add_paragraph('Objetivo:7min de explicación y3min de demostración. Ritmo previsto130–145palabras/minuto en explicación; la demo reserva tiempo para pulsaciones y desplazamientos. Ensayar con cronómetro: el cálculo de palabras no acredita un ensayo real.')
 last=None
 for who,slide,start,end,text,action in BLOCKS:
  if who!=last:
   if last is not None:d.add_page_break()
   d.add_heading(who,1);last=who
  d.add_heading(f'Diapositiva {slide} — {start} a {end}',2)
  p=d.add_paragraph(text);p.paragraph_format.keep_together=True;p.paragraph_format.keep_with_next=True
  d.add_paragraph('Acción: '+action).paragraph_format.keep_together=True
 d.add_heading('Diapositiva9 — demostración de07:00a10:00',2)
 for start,end,action,text in DEMO:d.add_heading(start+'–'+end,2);d.add_paragraph('Acción: '+action);d.add_paragraph(text)
 d.add_heading('Apertura y alternativa local',1);link(d,'Aplicación HTML',WEB);link(d,'Repositorio',REPO)
 d.add_paragraph('Si falla Internet: abrir la carpeta del proyecto y hacer doble clic en iniciar_app.bat. Alternativa: python serve.py. Navegar a http://127.0.0.1:8765/. Tener la app abierta antes de empezar. Si falla el equipo, mostrar captura de diapositiva9 y hojas de ruta incluidas en el ZIP.')
 def normalize(doc):
  for p in doc.paragraphs:
   for r in p.runs:
    if not r.text:continue
    r.text=re.sub(r'(?<=\d)(?=[A-Za-zÁÉÍÓÚáéíóú])',' ',r.text)
    r.text=re.sub(r'(?<=[a-záéíóú])(?=\d)',' ',r.text)
    r.text=re.sub(r'(?<=[€%])(?=[A-Za-z])',' ',r.text)
  for tab in doc.tables:
   for row in tab.rows:
    for cell in row.cells:
     for p in cell.paragraphs:
      for r in p.runs:r.text=re.sub(r'(?<=\d)(?=[A-Za-zÁÉÍÓÚáéíóú])',' ',r.text)
 normalize(d);d.save(OUT/'Madre_Coraje_Guion_10_Minutos.docx')
 q=document('Madre Coraje: preguntas de defensa')
 q.styles['Normal'].paragraph_format.space_after=Pt(3)
 q.styles['Heading 2'].paragraph_format.space_before=Pt(8)
 q.styles['Heading 2'].paragraph_format.space_after=Pt(3)
 q.styles['Heading 2'].font.size=Pt(13)
 for i,(question,answer) in enumerate(QUESTIONS,1):q.add_heading(f'{i}. {question}',2);q.add_paragraph(answer)
 normalize(q);q.save(WORK/'preguntas.docx')
 e=document('Madre Coraje: acceso al proyecto');link(e,'Repositorio GitHub',REPO);link(e,'Aplicación HTML publicada',WEB)
 e.add_heading('Alternativa local',1);e.add_paragraph('Descomprimir Madre_Coraje_Proyecto_Final.zip. Abrir la carpeta sim-madre-coraje-route-optimization-main y hacer doble clic en iniciar_app.bat. Se necesita Python instalado. Con resultados incluidos no hace falta entrenar ni instalar librerías para abrir la app. Comando alternativo: python serve.py.')
 e.add_paragraph('Proyecto académico con datos sintéticos docentes. El frontend conserva cuatro secciones: Operaciones, Diagnóstico, Modelo predictivo y Dirección. Los originales docentes quedan excluidos de publicación pública.')
 normalize(e);e.save(WORK/'enlaces.docx')
 counts=[{'speaker':who,'slide':slide,'start':start,'end':end,'words':len(text.split())} for who,slide,start,end,text,action in BLOCKS]
 (WORK/'speech.json').write_text(json.dumps({'blocks':BLOCKS,'demo':DEMO,'word_counts':counts,'demo_words':sum(len(t.split()) for a,b,c,t in DEMO),'repo':REPO,'web':WEB},ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(counts,ensure_ascii=False));print('DOCX creados')
if __name__=='__main__':main()
