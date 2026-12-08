"""Edita una copia de la plantilla UAX con PowerPoint nativo. No cambia el original."""
from pathlib import Path
import json,re,win32com.client
ROOT=Path(__file__).resolve().parents[1];PARENT=ROOT.parent;OUT=PARENT/'entrega_final';WORK=PARENT/'final_work'
BLUE=0xAC6007  # color se sustituye por azul exacto de marca de plantilla
BLUE=0xAA6408
BLACK=0x242424;GRAY=0x666666;WHITE=0xFFFFFF
REPO='https://github.com/Juandeleongarcia/madre-coraje-route-optimization';WEB='https://juandeleongarcia.github.io/madre-coraje-route-optimization/'
def rgb(r,g,b):return r+256*g+65536*b
BLUE=rgb(10,96,171)

def text(slide,value,x,y,w,h,size=20,color=BLACK,bold=False,name='Body'):
 value=re.sub(r'(?<=\d)(?=[A-Za-zÁÉÍÓÚáéíóú])',' ',value)
 value=re.sub(r'(?<=[a-záéíóú])(?=\d)',' ',value)
 value=re.sub(r'(?<=[A-Za-záéíóú]):(?=\S)',': ',value)
 sh=slide.Shapes.AddTextbox(1,x,y,w,h);sh.Name=name;tf=sh.TextFrame
 tf.MarginLeft=0;tf.MarginRight=0;tf.MarginTop=0;tf.MarginBottom=0;tf.WordWrap=True
 tr=tf.TextRange;tr.Text=value;tr.Font.Name='Muli';tr.Font.Size=size;tr.Font.Color.RGB=color;tr.Font.Bold=-1 if bold else 0
 tr.ParagraphFormat.SpaceAfter=8
 return sh
def title(s,t,n):
 text(s,t,38,92,880,47,30,BLUE,True,'Title');text(s,str(n),895,507,30,18,11,GRAY,name='Page number')
def note(s,t):text(s,t,38,485,850,28,12,GRAY,name='Source and qualification')
def table(s,headers,rows,x,y,w,h,widths=None,size=18):
 tb=s.Shapes.AddTable(len(rows)+1,len(headers),x,y,w,h).Table
 if widths:
  for j,f in enumerate(widths,1):tb.Columns(j).Width=w*f
 for i,row in enumerate([headers]+rows,1):
  for j,v in enumerate(row,1):
   c=tb.Cell(i,j);c.Shape.TextFrame.TextRange.Text=re.sub(r'(?<=[A-Za-záéíóú]):(?=\S)',': ',str(v));tr=c.Shape.TextFrame.TextRange
   tr.Font.Name='Muli';tr.Font.Size=size;tr.Font.Bold=-1 if i==1 else 0;tr.Font.Color.RGB=WHITE if i==1 else BLACK
   c.Shape.Fill.ForeColor.RGB=BLUE if i==1 else rgb(242,246,250) if i%2==0 else WHITE
   c.Shape.TextFrame.MarginLeft=9;c.Shape.TextFrame.MarginTop=8
 return tb
def line(s,t,x,y,w=850,size=21):return text(s,t,x,y,w,65,size)

def main():
 app=win32com.client.Dispatch('PowerPoint.Application');src=next(PARENT.glob('*.pptx'))
 for existing in list(app.Presentations):
  if existing.Name=='Madre_Coraje_Presentacion_Final.pptx':existing.Close()
 p=app.Presentations.Open(str(src),True,False,False)
 # Copia de fuente, conservando todos los masters, layouts y recursos.
 output=OUT/'Madre_Coraje_Presentacion_Final.pptx';p.SaveAs(str(output),24)
 # Fuente: portada1, cuerpo2 (logo superior), cuerpo3 y cierre4. Reutilizamos1 y duplicamos2.
 p.Slides(4).Delete();p.Slides(3).Delete()
 while p.Slides.Count<9:
  duplicate=p.Slides(2).Duplicate();duplicate.MoveTo(p.Slides.Count)
 cover=p.Slides(1)
 for name in ['TextBox 1','TextBox 2','TextBox 10']:
  try:cover.Shapes(name).Delete()
  except Exception:pass
 sh=text(cover,'MADRE CORAJE',46,145,650,65,39,WHITE,True,'Title');sh.TextFrame.TextRange.Font.Name='LM Roman 10'
 text(cover,'Optimización de rutas de recogida y\nevaluación económica de sistemas sensorizados',48,220,615,78,23,WHITE,name='Subtitle')
 text(cover,'Juan de León    Juan Hevia    Alejandro Déniz',48,325,600,28,19,WHITE)
 text(cover,'4.º de Ingeniería Matemática\nUniversidad Alfonso X el Sabio\nRutas de recogida y logística inversa\nNoviembre 2026',48,350,580,105,16,WHITE)
 # No fecha de exposición ni nombre de profesora inventados.
 s=p.Slides(2);title(s,'Una frecuencia fija produce dos ineficiencias',2)
 text(s,'90 contenedores:60 de textil y30 de aceite',38,149,870,32,22)
 table(s,['2025 observado','Textil','Aceite'],[
  ['Visitas','1.395','383'],['Casi vacíos','93 (6,67%)','16 (4,18%)'],['Desbordados','274 (19,64%)','68 (17,75%)'],['Kg registrados','184.927','29.401,4'],['Coste reconstruido','16.695,13 €','3.729,48 €']],38,198,875,249,[.42,.29,.29],19)
 note(s,'Fuente: histórico2025. Kg sin imputar ausentes. Km/tiempos y costes de rutas reconstruidos, no observados.')
 s=p.Slides(3);title(s,'Con sensores, importa el horizonte de riesgo',3)
 text(s,'06:00 del23/11/2026\n87 medidas válidas y3 reconstrucciones\nACE-012, ACE-013, TEX-022',38,160,430,116,22)
 text(s,'Ritmo robusto entre vaciados\nTheil–Sen, pendiente no negativa\nRuido y saturación tratados',510,160,410,116,22)
 text(s,'pᵢ = P[Bᵢ(06:00) + Dᵢ(06:00,h) > Cᵢ]',45,303,875,55,29,BLUE,True,'Equation')
 table(s,['Residuo','Próxima oportunidad','Horizonte'],[['Textil','25 de noviembre','2 días'],['Aceite','30 de noviembre','7 días']],45,372,870,94,[.28,.45,.27],18)
 note(s,'Se prioriza por riesgo y tiempo a capacidad. Las lecturas ausentes amplían incertidumbre, no equivalen a vacío.')
 s=p.Slides(4);title(s,'Sin sensores, la demanda puede estar censurada',4)
 text(s,'Xᵢd ∼ Gamma(μᵢd/θᵣ, θᵣ)\nμᵢd = exp(xᵢdβ + bᵢ)',38,158,500,91,28,BLUE,name='Equation')
 text(s,'Acumulación real entre vaciados\nM = Σd μᵢd\nE[A] = M     Var(A) = θᵣM',565,157,350,112,23)
 text(s,'Masa física: B = min(A,C)',38,290,870,47,28,BLUE,True,'Equation')
 table(s,['Observación','Contribución al ajuste'],[['Desbordado, con o sin peso','Supervivencia SΓ(C)'],['Peso conocido, no desbordado','Gamma con ruido de báscula'],['Sin peso, no desbordado','Información parcial FΓ(C)']],38,351,875,116,[.46,.54],17)
 note(s,'Pooling por ubicación/ID y regularización. Baseline: tasa constante. Avanzado: calendario y tendencia. Intervalos condicionales.')
 s=p.Slides(5);title(s,'Elegimos antes de mirar el holdout',5)
 text(s,'3.262 visitas hasta31/08/2026\nTres folds internos:baseline20,24kg frente aGamma25,90kg',38,151,875,65,21)
 table(s,['Holdout:427 visitas','Baseline','Gamma'],[['MAE textil (kg)','23,98','21,04'],['MAE aceite (kg)','9,55','5,62']],38,233,530,134,[.48,.26,.26],20)
 table(s,['Operativo','Sin alerta','Alerta'],[['Sin desborde','262','74'],['Desbordado','3','88']],600,233,313,134,[.42,.29,.29],16)
 text(s,'Recall96,70%     Precisión54,32%     F1 69,57%',38,392,875,34,22,BLUE,True)
 text(s,'Mantenemos el baseline elegido internamente, aunque Gamma mejore en holdout',38,438,875,36,19)
 note(s,'MAE en pesos no censurados conocidos. Alertas anticipan etiqueta de visita, no instante exacto del primer desbordamiento.')
 s=p.Slides(6);title(s,'Cuatro rutas factibles con viajes consecutivos',6)
 text(s,'Primero servicio urgente; después coste de transporte, personal y episodios nuevos',38,148,875,42,19)
 text(s,'Σ Cᵢ yᵢk ≤ Qᵣ     Sₖ₊₁ ≥ Aₖ + δᵣ     tᵢ+sᵣ ≤ 11:00 en Centro',38,199,875,43,23,BLUE,name='Equation')
 table(s,['Escenario / residuo','Paradas','Viajes','Kg','Km','Fin descarga','Coste €'],[
 ['Sensores / textil','11','2','2.182,47','39,280','11:20:16','87,27'],['Sensores / aceite','4','1','396,09','21,314','09:22:09','34,36'],['Sin sensores / textil','10','2','1.670,55','31,836','10:56:24','82,24'],['Sin sensores / aceite','7','2','635,34','33,388','10:18:08','58,04']],38,264,875,162,[.28,.08,.08,.16,.12,.16,.12],16)
 text(s,'Reserva robusta:6 TEX o4 ACE por viaje. Inserción,2-opt e intercambios',38,446,875,30,18)
 note(s,'Un vehículo por residuo. Regreso y descarga antes de15:00. Validador independiente. Sin certificado de optimalidad global.')
 s=p.Slides(7);title(s,'El ahorro operativo no cubre los90 sensores',7)
 annual=json.loads((ROOT/'outputs/annual/summary.json').read_text(encoding='utf-8'))
 # Barras y etiquetas nativas editables, datos de las políticas existentes.
 for j,(label,value) in enumerate([('Sin sensores',19330.92101333333),('90 sensores',21599.858133333335)]):
  y=189+j*88;text(s,label,38,y,210,35,23)
  bar=s.Shapes.AddShape(1,270,y,465*value/23000,38);bar.Fill.ForeColor.RGB=BLUE if j==0 else rgb(120,146,173);bar.Line.Visible=0
  text(s,f'{value:,.2f} €'.replace(',','X').replace('.',',').replace('X','.'),755,y,160,36,25,BLUE,True)
 text(s,'Ahorro operativo:2.645,06 €/año\nCAE de sensores:4.914 €/año\nSobrecoste neto:2.268,94 €/año',38,365,520,102,22)
 text(s,'Ninguno de los conjuntos\n10 /30 /60 sensores\nmejora el coste sin sensores',590,365,320,100,21)
 note(s,'Año tipo simulado,3réplicas emparejadas. Generador del pasado. Episodios contados una vez hasta vaciado. Recomendación condicional.')
 s=p.Slides(8);title(s,'El equilibrio exige un cambio importante de costes',8)
 pic=s.Shapes.AddPicture(str(ROOT/'outputs/figures/07_equilibrio_sensor.png'),False,True,38,155,520,300)
 text(s,'Instalación:p*=38,95 €\nPrecio base:165 €\nReducción del76,4%',590,159,330,105,24,BLUE,True)
 text(s,'Otros umbrales contables\nConductor:46,34 €/h\nEpisodios:7,81×base\nSin cambio en rangos moderados',590,291,330,139,20)
 note(s,'Políticas fijas para umbrales contables. Reoptimización exploratoria de riesgo/capacidad sin cruce. Escala:20naves y1.512puntos por depósito.')
 s=p.Slides(9);title(s,'Demostración: del plan a la decisión',9)
 s.Shapes.AddPicture(str(ROOT/'outputs/frontend/operaciones.png'),False,True,38,150,575,330)
 text(s,'1. Operaciones y viajes\n2. Diagnóstico2025\n3. Modelo y validación\n4. Dirección y sensibilidad',640,157,280,150,21)
 a=text(s,'Abrir aplicación HTML',640,335,280,32,19,BLUE,True);a.ActionSettings(1).Hyperlink.Address=WEB
 a=text(s,'Abrir repositorio GitHub',640,380,280,32,19,BLUE,True);a.ActionSettings(1).Hyperlink.Address=REPO
 text(s,'Respaldo local:\niniciar_app.bat',640,432,280,51,18)
 # Notas editables con fuentes, tiempos y texto de apoyo.
 speech=json.loads((WORK/'speech.json').read_text(encoding='utf-8'))
 for i in range(1,10):
  slide=p.Slides(i)
  b=next((x for x in speech['blocks'] if x[1]==i),None)
  source='Fuente:outputs/results.json, outputs/validation/metrics.json y hojas de ruta. Datos docentes sintéticos. '
  content=(f'{b[0]} {b[2]}–{b[3]}\n{b[4]}\nAcción:{b[5]}' if b else 'Alejandro Déniz 07:00–10:00. Demostración guiada en el guion.')
  try:slide.NotesPage.Shapes.Placeholders(2).TextFrame.TextRange.Text=source+'\n'+content
  except Exception:pass
  slide.Export(str(WORK/f'slide_{i}.png'),'PNG',1600,900)
 p.Save();p.SaveAs(str(OUT/'Madre_Coraje_Presentacion_Final.pdf'),32)
 render=WORK/'deck_render';render.mkdir(exist_ok=True);p.Export(str(render),'PNG',1600,900)
 print('Guardadas9diapositivas yPDF');p.Close()
 word=win32com.client.Dispatch('Word.Application');word.Visible=False
 docs=[(OUT/'Madre_Coraje_Guion_10_Minutos.docx',OUT/'Madre_Coraje_Guion_10_Minutos.pdf'),(WORK/'preguntas.docx',OUT/'Madre_Coraje_Preguntas_Defensa.pdf'),(WORK/'enlaces.docx',OUT/'Madre_Coraje_Enlaces.pdf')]
 for source,dest in docs:
  doc=word.Documents.Open(str(source),ReadOnly=True,AddToRecentFiles=False);doc.ExportAsFixedFormat(str(dest),17);print(dest.name,doc.ComputeStatistics(2),'paginas');doc.Close(False)
 word.Quit()
if __name__=='__main__':main()
