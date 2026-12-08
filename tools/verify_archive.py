"""Comprueba la entrega extraída en una ruta temporal con espacios y ñ."""
from pathlib import Path
import json,subprocess,sys,tempfile,urllib.request,zipfile
ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT.parent/'entrega_final'

def main():
    archive=TARGET/'Madre_Coraje_tecnico.zip'
    with tempfile.TemporaryDirectory(prefix='verificación ñ con espacios ',dir=TARGET) as tmp:
        safe_root=Path(tmp).resolve()
        assert safe_root.parent==TARGET.resolve()  # limpieza automática acotada a esta carpeta nueva
        with zipfile.ZipFile(archive) as z:
            for name in z.namelist():
                dest=(safe_root/name).resolve()
                if safe_root not in dest.parents:raise ValueError('Ruta fuera del ZIP')
            z.extractall(safe_root)
        project=safe_root/ROOT.name
        process=subprocess.run([sys.executable,'-X','utf8','main.py','--s2-only'],cwd=project,capture_output=True,text=True,encoding='utf-8',timeout=180)
        if process.returncode:raise RuntimeError(process.stdout+process.stderr)
        server=subprocess.Popen([sys.executable,'-X','utf8','-u','serve.py','--no-browser','--port','0'],cwd=project,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
        try:
            server.stdout.readline();url=server.stdout.readline().strip()
            assert url.startswith('http://127.0.0.1:')
            html=urllib.request.urlopen(url,timeout=10).read()
            app=json.loads(urllib.request.urlopen(url+'data/app.json',timeout=10).read())
            assert b'leaflet' in html.lower() and len(app['routes'])==4
            try:urllib.request.urlopen(url+'../data/raw/contenedores.csv',timeout=5)
            except Exception:restricted=True
            else:restricted=False
            assert restricted
        finally:
            server.terminate();server.wait(timeout=10)
        result={'result':'PASS','zip':archive.name,'fresh_extraction':True,'special_characters_path':True,
          's2_pipeline_from_scratch':'PASS','independent_of_parent_audit':True,
          'local_http_frontend':'PASS','four_solutions_available':True,'raw_not_served':restricted,
          'environment':'Intérprete aislado del proyecto usado como runtime; código/datos leídos de la copia extraída, sin .venv en ZIP.',
          'stdout':process.stdout}
    (TARGET/'VERIFICACION_ZIP.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='stdout'},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
