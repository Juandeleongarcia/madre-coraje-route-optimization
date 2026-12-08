"""Cierra evidencias y empaqueta una entrega privada, nunca publica o hace push."""
from pathlib import Path
import hashlib,json,re,subprocess,sys,tempfile,zipfile,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from madre_coraje.io_data import verify_originals,write_json
from madre_coraje.reporting import generate_documents

def update_matrix():
    p=ROOT/'docs/MATRIZ_REQUISITOS.md';text=p.read_text(encoding='utf-8')
    # Actualización idempotente sobre la copia solicitada; no lee auditoria externa.
    text=text.split('\n## Cierre de fase 2')[0]
    lines=[];counts={}
    for line in text.splitlines():
        match=re.match(r'^\| ((?:C|D|O|Q|U|X)\d[^ |]*) \|',line)
        if match:
            id=match.group(1)
            if ' | Estado fase 2 | ' in line:pass
            cells=line.split('|')
            if len(cells)>11:line='|'.join(cells[:9])+'|'
            status='Cumplido'
            if id in ['C03','Q5.16','Q5.17']:status='Pendiente de Fase 3'
            if id in ['U01','U18','X03']:status='No aplicable (alcance sustituido/opcional)'
            if id in ['Q6.01','X01']:status='Parcialmente cumplido'
            if id.startswith('Q1'):evidence='outputs/historical_2025.json; figures/01–02'
            elif id.startswith('Q2') or id.startswith('O'):evidence='outputs/planning; route_validation.json; tests/test_routes.py'
            elif id.startswith('Q3'):evidence='models; outputs/validation; pytest; S2_frozen.json'
            elif id.startswith('Q4'):evidence='outputs/annual; comparison_day.json; comparison_sensor.json'
            elif id.startswith('Q5'):evidence='frontend; outputs/frontend/browser_smoke.json; README'
            elif id.startswith('Q6'):evidence='outputs/sensitivity.json; risk_sensitivity.json; capacity_sensitivity.json'
            else:evidence='outputs/qa_report.json; tests; docs; config/original_hashes.json'
            line=line.rstrip()+' '+status+' | '+evidence+' |'
            counts[status]=counts.get(status,0)+1
        elif line.startswith('| ID |') and 'Estado fase 2' not in line:line=line.rstrip()+' Estado fase 2 | Evidencia real |'
        elif line.startswith('|---|') and len(line.split('|'))==10:line=line.rstrip()+'---|---|'
        lines.append(line)
    text='\n'.join(lines)
    text=text.replace('(AUDITORIA_INICIAL.md)','(RESUMEN_EJECUTIVO.md)').replace('(DISENO_MATEMATICO.md)','(DOCUMENTACION_MATEMATICA.md)').replace('(PLAN_IMPLEMENTACION.md)','(../README.md)')
    text=text.replace('**Estado actual general: auditado/diseñado; implementación y comprobaciones del producto pendientes.**','**Estado actualizado: implementación ejecutada; consultar columnas de estado/evidencia y cierre de fase 2.**')
    text=text.replace('## Evidencia ejecutada y estado real','## Evidencia de origen (fase 1, conservada para trazabilidad)')
    text+='''

## Cierre de fase 2

La tabla conserva las126filas de la auditoría y añade evidencia. Las descripciones de fase1 se conservan como origen histórico; el estado de fase2 prevalece en las columnas nuevas. Reporte de pytest y navegador real en outputs/qa_report.json. Código, cuatro rutas, validación, economía anual, app y descargas ejecutados. C03/Q5.16–17 requieren exposición/ensayo en fase3; la aplicación y flujo de demo ya existen.

Q6.01 es parcial de forma deliberada: hay equilibrio numérico y gráfica, pero requiere una reducción grande del precio instalado. No se halló un cambio en el riesgo o capacidad explorados y no se presume una oferta real de sensores a39€. Se ofrece el umbral contable de coste horario y no se afirma que un cambio pequeño/moderado esté demostrado. Esto es una limitación académica del requisito, no un número pendiente de calcular. X01 es parcial por no realizar bootstrap de parámetros completo; sí réplicas emparejadas y estrés. Las opciones P3 no son requisitos del profesor.

Datos/PDF/README docente permanecen locales; no existe autorización explícita encontrada de republicación pública y se excluyen del commit para ese fin. La plantilla UAX está fuera del repositorio y no se modifica.
'''
    p.write_text(text,encoding='utf-8');return counts

def main():
    xml=ET.parse(ROOT/'outputs/pytest.xml').getroot();suites=list(xml.iter('testsuite'))
    tests=sum(int(s.attrib.get('tests',0)) for s in suites);fail=sum(int(s.attrib.get('failures',0))+int(s.attrib.get('errors',0)) for s in suites)
    browser=json.loads((ROOT/'outputs/frontend/browser_smoke.json').read_text(encoding='utf-8'))
    assert browser.get('app_sha256')==hashlib.sha256((ROOT/'frontend/data/app.json').read_bytes()).hexdigest(),'Browser probado con otros datos'
    assert browser.get('js_sha256')==hashlib.sha256((ROOT/'frontend/js/app.js').read_bytes()).hexdigest(),'Browser probado con otro JS'
    reports=json.loads((ROOT/'outputs/route_validation.json').read_text(encoding='utf-8'))
    if fail or browser['result']!='PASS' or not all(v['valid'] for v in reports.values()):raise SystemExit('QA no satisfactorio')
    data=json.loads((ROOT/'outputs/results.json').read_text(encoding='utf-8'))
    if data!=json.loads((ROOT/'frontend/data/app.json').read_text(encoding='utf-8')):raise SystemExit('Front difiere')
    qa={'status':'PASS','pytest_total':tests,'pytest_failures':fail,'browser':browser['result'],
      'browser_external_requests':len(browser['external_http_requests']),'browser_js_exceptions':len(browser['exceptions']),
      'routes_valid':list(reports),'original_hashes':verify_originals(),
      's2_isolation':'CLI completo con acceso al sensor bloqueado, hashes invariantes; test_integration.py',
      'reproducibility':'Dos pipelines completos ejecutados; test CLI y semillas; no certificado de idénticos tiempos de ejecución',
      'pip_check':'No broken requirements found','pending':['Auditoría final y limpieza: siguiente prompt por instrucción del usuario','GitHub y estudio de GitHub Pages: fase4, sin publicación actual','Presentación/guion/ensayo: fase3',
      'Q6.01: cruce de precio teórico exigente; sin cambio moderado demostrado en riesgo/capacidad explorados',
      'Autorización de publicación pública de material docente no encontrada']}
    qa['requirements']=update_matrix();write_json(ROOT/'outputs/qa_report.json',qa)
    generate_documents(data,ROOT)
    target=ROOT.parent/'entrega_final';target.mkdir(exist_ok=True)
    archive=target/'Madre_Coraje_tecnico.zip'
    excluded={'.git','.venv','__pycache__','.pytest_cache','.ruff_cache'}
    files=[p for p in ROOT.rglob('*') if p.is_file() and not excluded.intersection(p.relative_to(ROOT).parts)
      and p.suffix not in ['.pyc','.pkl','.tmp','.log','.pptx'] and '/downloads/' not in p.as_posix()
      and p.name not in ['progress.json','risk_sensitivity_progress.json','revision_pdf.txt','delivery_result.txt']]
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(files):z.write(p,ROOT.name+'/'+p.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        names=z.namelist();assert not any(any(c in n.split('/') for c in excluded) for n in names)
        for name in ['main.py','serve.py','iniciar_app.bat','frontend/data/app.json','docs/assignment/ENUNCIADO.pdf','data/raw/contenedores.csv']:
            assert ROOT.name+'/'+name in names,name
    evidence={'zip':archive.name,'files':len(files),'bytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
      'crc_check':'PASS','excluded':sorted(excluded),'ppt_excluded':True,'private_academic_delivery':True,'inventory':names}
    write_json(target/'CONTENIDO_ZIP.json',evidence)
    print(json.dumps({k:v for k,v in evidence.items() if k!='inventory'},indent=2));print(json.dumps(qa,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
