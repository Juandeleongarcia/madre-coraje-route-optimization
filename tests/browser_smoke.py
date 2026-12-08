"""Optional real Chrome smoke test. Requires Chrome and websocket-client.

Run from the project root: python tests/browser_smoke.py
Uses a fresh temporary profile, serves only frontend on loopback and blocks
external access through a non-listening proxy. No account or real browser profile.
"""
from __future__ import annotations

import base64
import hashlib
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import time
from urllib.request import urlopen

import websocket

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/frontend"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def run():
    global OUT
    parser=argparse.ArgumentParser();parser.add_argument('--url');args=parser.parse_args()
    if args.url:OUT=ROOT/'outputs/frontend_online'
    if not CHROME.exists():
        raise SystemExit("Chrome not found; supply a local executable in CHROME.")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'browser_smoke.json').write_text(json.dumps({'result':'RUNNING'}),encoding='utf-8')
    downloads = OUT / "downloads"
    downloads.mkdir(exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT / "frontend")))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = args.url or f"http://127.0.0.1:{server.server_port}/"
    with tempfile.TemporaryDirectory(prefix="madre-coraje-chrome-") as profile:
        # Port zero selects a free debugging port. Chrome writes it into profile.
        process = subprocess.Popen([str(CHROME), "--headless=new", "--no-first-run",
            "--disable-background-networking", "--disable-extensions", "--disable-sync",
            "--remote-debugging-port=0", "--remote-allow-origins=*",
            "--proxy-server=http://127.0.0.1:9", "--proxy-bypass-list=127.0.0.1;localhost;juandeleongarcia.github.io",
            f"--user-data-dir={profile}", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ws = None
        try:
            portfile = Path(profile) / "DevToolsActivePort"
            for _ in range(100):
                if portfile.exists():
                    break
                time.sleep(.1)
            port = int(portfile.read_text().splitlines()[0])
            targets = json.loads(urlopen(f"http://127.0.0.1:{port}/json/list").read())
            ws = websocket.create_connection(next(x["webSocketDebuggerUrl"] for x in targets if x["type"] == "page"), timeout=15)
            counter = 0
            events = []

            def call(method, params=None):
                nonlocal counter
                counter += 1
                target = counter
                ws.send(json.dumps({"id": target, "method": method, "params": params or {}}))
                while True:
                    msg = json.loads(ws.recv())
                    if msg.get("id") == target:
                        if "error" in msg:
                            raise RuntimeError(msg["error"])
                        return msg.get("result", {})
                    events.append(msg)

            def evaluate(expr):
                response = call("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
                if response.get("exceptionDetails"):
                    raise RuntimeError(response["exceptionDetails"])
                return response.get("result", {}).get("value")

            call("Page.enable")
            call("Runtime.enable")
            call("Log.enable")
            call("Network.enable")
            call("Emulation.setDeviceMetricsOverride", {"width": 1440, "height": 1100, "deviceScaleFactor": 1, "mobile": False})
            call("Browser.setDownloadBehavior", {"behavior": "allow", "downloadPath": str(downloads)})
            call("Page.navigate", {"url": url})
            for _ in range(150):
                ready = evaluate("Boolean(window.MadreCoraje)")
                if ready:
                    break
                time.sleep(.1)
            assert ready, evaluate("document.getElementById('error').textContent")
            results = {"browser": "Chrome headless, fresh temporary profile", "url": url,
                "external_network": "blocked by local non-listening proxy", "checks": {}, "screenshots": []}
            values = {}
            for scenario in ["S1", "S2"]:
                for waste in ["TEX", "ACE"]:
                    evaluate(f"document.getElementById('scenario-select').value='{scenario}';document.getElementById('scenario-select').dispatchEvent(new Event('change',{{bubbles:true}}));document.getElementById('waste-select').value='{waste}';document.getElementById('waste-select').dispatchEvent(new Event('change',{{bubbles:true}}));")
                    observed = evaluate("({key:document.getElementById('scenario-select').value+'_'+document.getElementById('waste-select').value,kpis:[...document.querySelectorAll('#operation-kpis .kpi-value')].map(e=>e.textContent),stops:document.querySelectorAll('#stop-table tbody tr').length,deferred:document.querySelectorAll('#deferred-table tbody tr').length,summary:MadreCoraje.getCurrentRoute().summary,markers:document.querySelectorAll('#map .leaflet-interactive').length})")
                    key = f"{scenario}_{waste}"
                    assert observed["key"] == key
                    assert observed["stops"] == observed["summary"]["containers"]
                    assert observed["stops"] + observed["deferred"] == (60 if waste == "TEX" else 30)
                    assert observed["markers"] > 0
                    values[key] = observed
                    path = downloads / f"hoja_ruta_{key}_2026-11-23.csv"
                    if path.exists():path.unlink()  # exige una descarga nueva, no un artefacto anterior
                    evaluate("document.getElementById('download-route').click()")
                    for _ in range(50):
                        if path.exists():
                            break
                        time.sleep(.1)
                    assert path.exists() and path.read_text(encoding="utf-8-sig").startswith('"Fecha"')
            results["checks"]["four_selectors_map_table_kpi_downloads"] = True
            results["route_views"] = values
            evaluate("MadreCoraje.select('S1','TEX')")
            for view in ["operaciones", "historico", "modelo", "direccion"]:
                evaluate(f"document.querySelector('[data-view=\"{view}\"]').click()")
                time.sleep(.25)
                state = evaluate(f"({{visible:getComputedStyle(document.getElementById('view-{view}')).display,plots:document.querySelectorAll('#view-{view} .js-plotly-plot').length,errors:document.querySelectorAll('#view-{view} .empty-message').length}})")
                assert state["visible"] == "block"
                if view != "operaciones":
                    assert state["plots"] >= 3, state
                results["checks"][f"navigation_{view}"] = state
                image = call("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": False})["data"]
                dest = OUT / f"{view}.png"
                dest.write_bytes(base64.b64decode(image))
                results["screenshots"].append(str(dest.relative_to(ROOT)).replace("\\", "/"))
            evaluate("document.querySelector('[data-view=\"modelo\"]').click();document.getElementById('confusion-waste').value='ACE';document.getElementById('confusion-waste').dispatchEvent(new Event('change',{bubbles:true}));")
            assert evaluate("document.getElementById('confusion-chart').data[0].z.flat().reduce((a,b)=>a+b,0)") == 90
            results["checks"]["confusion_waste_selector"] = True
            evaluate("document.querySelector('[data-view=\"operaciones\"]').click()")
            call("Emulation.setEmulatedMedia", {"media": "print"})
            assert evaluate("getComputedStyle(document.querySelector('.sidebar')).display") == "none"
            assert evaluate("getComputedStyle(document.querySelector('.route-sheet')).display") == "block"
            results["checks"]["print_styles_keep_driver_sheet"] = True
            call("Emulation.setEmulatedMedia", {"media": "screen"})
            evaluate("document.querySelector('#stop-table [data-focus-id]').click()")
            assert evaluate("Boolean(document.querySelector('.leaflet-popup-content'))")
            results["checks"]["container_popup_from_driver_sheet"] = True
            call("Emulation.setDeviceMetricsOverride", {"width": 390, "height": 844, "deviceScaleFactor": 1, "mobile": False})
            time.sleep(.25)
            evaluate("window.scrollTo(0,0)")
            mobile = evaluate("({width:innerWidth,scrollWidth:document.documentElement.scrollWidth})")
            assert mobile["scrollWidth"] <= mobile["width"] + 2, mobile
            results["checks"]["mobile_no_page_overflow"] = mobile
            image = call("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": False})["data"]
            (OUT / "operaciones_movil.png").write_bytes(base64.b64decode(image))
            results["screenshots"].append("outputs/frontend/operaciones_movil.png")
            exceptions = [e for e in events if e.get("method") == "Runtime.exceptionThrown"]
            console_errors = [e for e in events if e.get("method") == "Log.entryAdded" and e.get("params", {}).get("entry", {}).get("level") == "error"]
            requests = [e["params"]["request"]["url"] for e in events if e.get("method") == "Network.requestWillBeSent"]
            external = [x for x in requests if x.startswith(("http://", "https://")) and not x.startswith(url)]
            results["exceptions"] = exceptions
            results["console_errors"] = console_errors
            results["external_http_requests"] = external
            assert not exceptions and not console_errors and not external, results
            results["checks"]["no_js_exceptions_or_console_errors"] = True
            results["checks"]["offline_no_external_requests"] = True
            results["result"] = "PASS"
            results['app_sha256']=hashlib.sha256((ROOT/'frontend/data/app.json').read_bytes()).hexdigest()
            results['js_sha256']=hashlib.sha256((ROOT/'frontend/js/app.js').read_bytes()).hexdigest()
            (OUT / "browser_smoke.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
            print(json.dumps(results, ensure_ascii=False, indent=2))
        finally:
            if ws:
                ws.close()
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
            server.shutdown()


if __name__ == "__main__":
    run()
