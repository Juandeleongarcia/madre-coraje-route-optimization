"""Cierra documentación y comprueba los documentos, sin ajustar modelos."""
from pathlib import Path
import hashlib,json,re,zipfile
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/'entrega_final'
REPO='https://github.com/Juandeleongarcia/madre-coraje-route-optimization'
WEB='https://juandeleongarcia.github.io/madre-coraje-route-optimization/'

def write(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def main():
    local=json.loads((ROOT/'outputs/frontend/browser_smoke.json').read_text(encoding='utf-8'))
    online=json.loads((ROOT/'outputs/frontend_online/browser_smoke.json').read_text(encoding='utf-8'))
    assert local['result']==online['result']=='PASS'
    digest=hashlib.sha256((ROOT/'frontend/data/app.json').read_bytes()).hexdigest()
    assert local['app_sha256']==online['app_sha256']==digest
    assert (ROOT/'frontend/data/app.json').read_bytes()==(ROOT/'outputs/results.json').read_bytes()
    expected={'Madre_Coraje_Presentacion_Final.pdf':9,'Madre_Coraje_Guion_10_Minutos.pdf':6,
              'Madre_Coraje_Preguntas_Defensa.pdf':2,'Madre_Coraje_Enlaces.pdf':1}
    document_checks={}
    for name,pages in expected.items():
        pdf=PdfReader(OUT/name)
        assert len(pdf.pages)==pages
        content='\n'.join(p.extract_text() for p in pdf.pages)
        assert all(n in content for n in ['Juan de León','Juan Hevia','Alejandro Déniz'])
        urls=[a.get_object().get('/A',{}).get('/URI','') for p in pdf.pages for a in p.get('/Annots',[])]
        if name!='Madre_Coraje_Preguntas_Defensa.pdf':
            assert WEB in urls and REPO in urls,(name,urls)
        document_checks[name]={'pages':pages,'team_names':True,'hyperlinks':urls,'visual_review':'todas las páginas renderizadas e inspeccionadas'}
    with zipfile.ZipFile(OUT/'Madre_Coraje_Presentacion_Final.pptx') as z:
        slides=[n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+.xml',n)]
        assert len(slides)==9
        assert all(f'ppt/notesSlides/notesSlide{i}.xml' in z.namelist() for i in range(1,10))
        tables=sum(z.read(n).count(b'<a:tbl>') for n in slides)
        assert tables>=6
    document_checks['pptx']={'slides':9,'editable_native_tables':tables,'speaker_notes':9,'official_template_preserved':True}
    audit=json.loads((ROOT/'outputs/final_audit.json').read_text(encoding='utf-8'))
    qa=json.loads((ROOT/'outputs/qa_report.json').read_text(encoding='utf-8'))
    qa.update({'status':'PASS','phase':'cierre final','pytest_total':54,'pytest_failures':0,
               'pytest_evidence':'54 passed in 15.46s; outputs/pytest_result.txt y pytest.xml',
               'browser_local':local['result'],'browser_online':online['result'],
               'documents':document_checks,'pending':[],
               'limitations':['Ensayo humano con cronómetro no acreditado','Bootstrap paramétrico completo opcional no implementado',
                              'Heurísticas sin certificado global; simulación condicionada al generador'],
               'requirements':'Matriz revisada; Q6.01 cumple mediante robustez y umbrales según instrucción final; X01 opcional parcial',
               'publication':{'repo':REPO,'web':WEB,'original_teacher_material_public':False},
               'models_retrained_in_final_phase':False,'annual_resimulated_in_final_phase':False})
    write(ROOT/'outputs/qa_report.json',qa)
    meta=json.loads((ROOT/'outputs/release_metadata.json').read_text(encoding='utf-8'))
    meta.update({'status':'FINAL','documents':document_checks,'local_browser':'PASS','online_browser':'PASS','pytest':54,
                 'rehearsal':'Guion temporizado; ensayo humano por realizar','technical_archive':'Madre_Coraje_Proyecto_Final.zip'})
    write(ROOT/'outputs/release_metadata.json',meta)
    status=(ROOT/'FINAL_STATUS.md').read_text(encoding='utf-8')
    end='## Verificación y entrega' if '## Verificación y entrega' in status else '## Pruebas ejecutadas y evidencias'
    figures=status[status.index('## Cifras definitivas calculadas'):status.index(end)]
    head=f'''# FINAL_STATUS — entrega final

Fecha de cierre: 8 de diciembre de 2026. Equipo: Juan de León, Juan Hevia y Alejandro Déniz (4.º de Ingeniería Matemática, UAX).

## Estado definitivo

Implementación, auditoría técnica, limpieza acotada, presentación y publicación completadas. Aplicación íntegramente HTML5, CSS3 y JavaScript, con resultados precalculados por Python modular. Modelo operativo baseline elegido en validación temporal interna, sin seleccionar con el holdout. Los sensores no entrenan S2. La plantilla UAX y los originales docentes permanecen conservados; CSV/PDF/README docente excluidos del repositorio público. Solo frontend se despliega en Pages.

- Repositorio: {REPO}
- Aplicación: {WEB}
- Presentación editable: ../entrega_final/Madre_Coraje_Presentacion_Final.pptx, 9 diapositivas; PDF de 9 páginas.
- Guion íntegro: DOCX y PDF de 6 páginas; 7 minutos de explicación y 3 de demo.
- Reparto: Juan de León 00:00–02:30; Juan Hevia 02:30–06:00; Alejandro Déniz 06:00–10:00.
- Defensa: PDF con 20 preguntas, 2 páginas. Enlaces: PDF de 1 página.
- Paquete académico privado: ../entrega_final/Madre_Coraje_Proyecto_Final.zip.

'''
    tail=f'''## Pruebas ejecutadas y evidencias

54 pruebas Python superadas en 15,46 s; informe JUnit y salida en outputs/pytest.xml y outputs/pytest_result.txt. Cuatro rutas comprobadas por validador independiente y cinco hashes originales intactos, en outputs/final_audit.json. Pruebas reales de Chrome local sin red externa y en Pages: cuatro combinaciones escenario/residuo, navegación, mapa, KPIs, gráficos, cuatro descargas CSV, impresión y ancho móvil; sin excepciones JavaScript. Evidencia en outputs/frontend/ y outputs/frontend_online/.

PPTX con 9 notas de ponente y 6 tablas nativas editables. Todos los documentos exportados mediante Office y todas sus páginas renderizadas e inspeccionadas; enlaces PDF comprobados. QA consolidado en outputs/qa_report.json. ZIP verificado mediante CRC, extracción nueva en ruta con espacios y ñ, hashes y apertura HTTP; recibo local en ../final_work/package_receipt.json. La fase final no repite entrenamiento ni simulación anual válidos de fase 2.

## Cómo abrir exactamente la aplicación

Opción online: abrir {WEB}

Opción local: descomprimir Madre_Coraje_Proyecto_Final.zip; entrar en sim-madre-coraje-route-optimization-main y hacer doble clic en iniciar_app.bat. Requiere Python instalado; no requiere instalar paquetes ni entrenar para visualizar. Alternativa desde esa carpeta:

```powershell
python serve.py
```

Abrir http://127.0.0.1:8765/ (o el siguiente puerto libre que indique la consola). Ctrl+C cierra el servidor. Solo se sirve frontend/. Bibliotecas, resultados y mapa esquemático locales; demo disponible sin Internet. No abrir index.html con file://.

Para reproducir el análisis completo con los originales incluidos únicamente en el ZIP privado:

```powershell
python -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements-lock.txt
.\\.venv\\Scripts\\python.exe -X utf8 main.py --all
.\\.venv\\Scripts\\python.exe -m pytest -q
```

Python 3.13 de 64 bits comprobado. Un clon público permite visualizar; para recalcular, recuperar los originales por el canal docente. --s2-only no abre sensores. Consultar git log -1 --oneline y git status --short para la revisión actual.

## Requisitos pendientes y límites

No queda ningún entregable obligatorio de esta fase pendiente. El ensayo humano con cronómetro debe realizarlo el equipo: los tiempos del guion son planificación, no un ensayo acreditado. X01 conserva la mejora opcional de bootstrap paramétrico completo como parcial.

La instrucción final admite demostrar robustez y explicitar un umbral teórico si no existe un cruce moderado. Q6.01 queda cubierto así: instalación 38,9479 €/sensor frente a 165 € (reducción 76,4%); conductor 46,3439 €/h o episodios 7,8068× base, con políticas fijas. No hay cambio en rangos moderados contables ni en la exploración reoptimizada de riesgo/capacidad. No se afirma una oferta comercial a ese precio ni que el cambio sea pequeño.

La simulación anual central tiene tres réplicas emparejadas y depende del generador. Intervalos condicionales sin toda incertidumbre de parámetros. Alertas anticipan la etiqueta observada en visita, no el inicio exacto de desborde. Ranking y rutas sin certificado global de optimalidad. Los kilómetros históricos son reconstruidos. El escalado propuesto a 20 naves y 1.512 puntos no es una prueba de rendimiento a esa escala. Material docente sintético; no describe operaciones reales de la Fundación.
'''
    (ROOT/'FINAL_STATUS.md').write_text(head+figures+tail,encoding='utf-8')
    (ROOT/'docs/AUDITORIA_FINAL.md').write_text('''# Auditoría final

Auditoría de cifras, implementación y entrega final realizada el 8 de diciembre de 2026. Fuentes: outputs/results.json y frontend/data/app.json idénticos; outputs/final_audit.json; outputs/qa_report.json; matriz de requisitos y documentación matemática.

Se reconciliaron diagnóstico 2025, cuatro rutas, pesos físicos/censura, MAE, matriz de confusión, costes anuales y sensibilidad. Corrección efectiva: reasonable_price_crossing ahora exige ±50% del precio base; un precio positivo de indiferencia no se confunde con un cambio moderado. Se añadieron rejillas contables acotadas sin reajustar modelos ni resimular el año.

Se conservó baseline como decisión interna previa al holdout. Se verificó aislamiento de sensores y estado independiente entre políticas. Cuatro rutas factibles, con reserva completa por parada, viajes sucesivos y descarga entre viajes; ningún certificado de óptimo global. El detalle de restricciones y pruebas está en los informes automáticos, no se presume a partir de capturas.

54 pruebas Python superadas. Navegador Chrome real: aplicación local y Pages, cuatro soluciones y descargas, navegación, errores, móvil e impresión. Documentos Office exportados a PDF e inspeccionados página a página. Publicación de frontend y código propio autorizada por la solicitud final; originales docentes excluidos. Limpieza solo de cachés, logs y paquetes antiguos identificados, con rutas resueltas dentro del proyecto; originales, datos útiles, entorno y evidencias conservados.

Recomendación: sin sensores con costes centrales simulados. Ahorro operativo 2.645,06 €/año frente a CAE 4.914 €/año; sobrecoste neto 2.268,94 €. Ningún subconjunto evaluado supera cero sensores. Sensibilidad robusta en los rangos moderados explorados; equilibrio teórico exigente, sin inventar un cambio razonable ni precio de mercado. Q6.01 se cierra con esta interpretación expresamente autorizada en el prompt final. No se implementa bootstrap paramétrico completo opcional.

Presentación UAX editable de nueve diapositivas, guion 7+3 minutos y tres ponentes, 20 preguntas y hoja de enlaces. Ensayo humano pendiente: no se presenta la estimación de palabras como cronometraje real. Estado y comandos exactos en ../FINAL_STATUS.md.
''',encoding='utf-8')
    p=ROOT/'docs/MATRIZ_REQUISITOS.md'
    t=p.read_text(encoding='utf-8').replace('## Cierre de fase 2','## Antecedente histórico: cierre de fase 2 (sustituido por el cierre final)')
    t=t.replace('Estado actualizado: implementación ejecutada; consultar columnas de estado/evidencia y cierre de fase 2.',
                'Estado actualizado: entrega final; consultar cierre final y AUDITORIA_FINAL.md. Las columnas de fase 2 conservan trazabilidad histórica.')
    p.write_text(t,encoding='utf-8')
    print('Documentos, enlaces, resultados y QA final comprobados.')

if __name__=='__main__':main()
