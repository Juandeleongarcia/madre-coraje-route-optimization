"""Sirve únicamente frontend en loopback. Nunca entrena al abrir la aplicación."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import webbrowser

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8765);parser.add_argument('--no-browser',action='store_true');args=parser.parse_args()
    folder=Path(__file__).resolve().parent/'frontend'
    if not (folder/'data/app.json').exists():raise SystemExit('Faltan resultados. Ejecute python main.py --all.')
    server=None
    for port in range(args.port,args.port+10):
        try:server=ThreadingHTTPServer(('127.0.0.1',port),partial(SimpleHTTPRequestHandler,directory=str(folder)));break
        except OSError:continue
    if server is None:raise SystemExit('No hay puerto local disponible. Use --port OTRO_PUERTO.')
    url=f'http://127.0.0.1:{server.server_port}/'
    print(f'Madre Coraje · proyecto académico\n{url}\nCtrl+C para cerrar.',flush=True)
    if not args.no_browser:webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=='__main__':main()
