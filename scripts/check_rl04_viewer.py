"""RL-04b.2d.16e: full browser navigation test from a repository checkout.

Requires Python, Playwright and its Chromium installation. Run from repository root:
  python scripts/check_rl04_viewer.py
No network, no deployment, no modification of content.
"""
import functools
import hashlib
import json
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from urllib.request import urlopen
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
docs = root / "docs"
editorial = root / "editorial" / "rl-lugares"
report = json.loads((editorial / "rl04b2d16-integracion.json").read_text())
transfer = json.loads((editorial / "rl04b2d15f-visor-custodia.json").read_text())
viewer = "apendices/cartografia-detalle/visor-v3-candidato.html"
prefix = "apendices/cartografia-detalle/v3/"

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(docs)))
Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/"
checks = 0

def check(ok, msg):
    global checks
    if not ok:
        raise AssertionError(msg)
    checks += 1

try:
    for row in transfer["transferencia"]["archivos"]:
        if row["archivo"].endswith(".html"):
            continue
        with urlopen(base + prefix + row["archivo"], timeout=10) as response:
            check(response.status == 200, row["archivo"])
            check(hashlib.sha256(response.read()).hexdigest() == row["sha256"], row["archivo"])
    for row in report["destinos"]["fichas"]:
        with urlopen(base + row["path"].removeprefix("docs/"), timeout=10) as response:
            raw = response.read()
            blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
            check(response.status == 200 and blob == row["blob"], row["path"])
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1440):
            page = browser.new_page(viewport={"width": width, "height": 900})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            response = page.goto(base + viewer, wait_until="load")
            check(response is not None and response.status == 200, "viewer navigation")
            markers = page.evaluate("markers")
            check(len(markers) == 39, "39 markers")
            for i, marker in enumerate(markers):
                page.locator("#listing").select_option(str(i))
                expected = base + "apendices/" + marker[5] + "/index.html"
                link = page.locator("#selection a")
                check(link.evaluate("(a) => a.href") == expected, marker[5])
                with page.expect_navigation(wait_until="load") as nav:
                    link.click()
                check(nav.value is not None and nav.value.status == 200, marker[5])
                check(page.url == expected, marker[5])
                page.goto(base + viewer, wait_until="load")
            check(not errors, str(errors))
            page.close()
        browser.close()
    print(json.dumps({"checks_passed": checks, "widths": [320, 390, 1440], "browser_navigations": 117}))
finally:
    server.shutdown()
