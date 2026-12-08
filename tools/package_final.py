"""ZIP académico privado: originales conservados, dependencias regenerables fuera."""
from pathlib import Path
import hashlib,json,os,zipfile

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/'entrega_final'
EXCLUDE_DIRS={'.git','.venv','__pycache__','.pytest_cache','.ruff_cache','downloads'}

def main():
    OUT.mkdir(exist_ok=True)
    target=OUT/'Madre_Coraje_Proyecto_Final.zip'
    inventory=[]
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for parent,dirs,files in os.walk(ROOT):
            dirs[:]=sorted(d for d in dirs if d not in EXCLUDE_DIRS)
            for name in sorted(files):
                path=Path(parent)/name
                if path.suffix.lower() in {'.pkl','.pyc','.log','.tmp','.zip'} or name.endswith('_progress.json') or name=='online_smoke.txt':continue
                rel=path.relative_to(ROOT)
                data=path.read_bytes()
                z.writestr((Path(ROOT.name)/rel).as_posix(),data)
                inventory.append({'path':rel.as_posix(),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
    with zipfile.ZipFile(target) as z:assert z.testzip() is None
    work=ROOT.parent/'final_work';work.mkdir(exist_ok=True)
    (work/'package_inventory.json').write_text(json.dumps({'archive':target.name,'files':inventory,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()},ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'{target.name}: {len(inventory)} archivos, {target.stat().st_size} bytes, CRC correcto.')

if __name__=='__main__':main()
