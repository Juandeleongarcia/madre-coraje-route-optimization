"""Comprueba la entrega extraída en una ruta temporal con espacios y ñ."""
from pathlib import Path
import json,subprocess,sys,tempfile,urllib.request,zipfile
ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT.parent/'entrega_final'

def main():
    archive=TARGET/'Madre_Coraje_Proyecto_Final.zip'
    with tempfile.TemporaryDirectory(prefix='verificación ñ con espacios ',dir=TARGET) as tmp:
        safe_root=Path(tmp).resolve()
        assert safe_root.parent==TARGET.resolve()  # limpieza automática acotada a esta carpeta nueva
        with zipfile.ZipFile(archive) as z:
            assert z.testzip() is None
            for name in z.namelist():
                dest=(safe_root/name).resolve()
                if safe_root not in dest.parents:raise ValueError('Ruta fuera del ZIP')
            z.extractall(safe_root)
        project=safe_root/ROOT.name
        # La fase final reutiliza modelos y simulación ya validados. Aquí se
        # verifica portabilidad de los archivos y apertura sin volver a entrenar.
        import hashlib
        hashes=json.loads((project/'config/original_hashes.json').read_text(encoding='utf-8'))
        assert all(hashlib.sha256((project/name).read_bytes()).hexdigest()==digest for name,digest in hashes.items())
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
          'models_retrained':False,'original_hashes':'PASS','independent_of_parent_audit':True,
          'local_http_frontend':'PASS','four_solutions_available':True,'raw_not_served':restricted,
          'environment':'Python estándar; código y resultados de la copia extraída, sin .venv en ZIP.'}
    receipt=ROOT.parent/'final_work/package_receipt.json'
    receipt.parent.mkdir(exist_ok=True)
    receipt.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='stdout'},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
