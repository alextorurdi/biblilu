"""RT-04: control real en Chromium, navegación, filtros, selección y capturas."""
import functools,threading,shutil,json
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/rt04-control'; OUT.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(SimpleHTTPRequestHandler,directory=str(ROOT/'docs')))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/apendices/'
report={}
with sync_playwright() as pw:
    executable=shutil.which('google-chrome') or shutil.which('chromium')
    browser=pw.chromium.launch(executable_path=executable,headless=True,args=['--no-sandbox'])
    for w,h in [(320,700),(390,844),(1280,900)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(base+'atlas-pueblos/index.html')
        page.locator('#atlas-count').wait_for()
        page.wait_for_function("document.querySelectorAll('#atlas-list .atlas-entry').length===44")
        assert page.locator('.atlas-feature').count()==37
        assert page.locator('.atlas-region-label').count()==19
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
        page.screenshot(path=str(OUT/f'{w}-todos.png'),full_page=True)
        page.locator('#atlas-period').select_option('posterior')
        assert page.locator('#atlas-list .atlas-entry').count()==14
        assert page.locator('[data-pueblo="tribus/israelitas"] .atlas-region-label').count()==1
        assert page.locator('[data-pueblo="tribus/dan"] .atlas-region-label').count()==2
        page.locator('#atlas-list [data-pueblo="tribus/dan"]').click()
        page.wait_for_function("document.querySelector('#atlas-details h2').textContent==='Dan'")
        assert page.locator('.atlas-feature.active .atlas-region-label').count()==2
        assert page.locator('.atlas-feature.active .atlas-region-label').first.is_visible()
        page.screenshot(path=str(OUT/f'{w}-dan.png'),full_page=True)
        page.locator('#atlas-period').select_option('genesis')
        assert page.locator('#atlas-list .atlas-entry').count()==31
        assert page.locator('[data-pueblo="tribus/israelitas"] .atlas-region-label').count()==1
        page.locator('#atlas-list [data-pueblo="tribus/israelitas"]').click()
        page.wait_for_function("document.querySelector('#atlas-details h2').textContent==='Israelitas'")
        assert 'Gosén' in page.locator('#atlas-details').inner_text()
        assert 'Canaán · tradiciones posteriores' not in page.locator('#atlas-details .atlas-small').last.inner_text()
        page.locator('#atlas-period').select_option('todos')
        page.locator('#atlas-search').fill('hebreos')
        assert page.locator('#atlas-list .atlas-entry').count()==1
        page.locator('#atlas-search').fill('')
        page.locator('#atlas-list [data-pueblo="tribus/levitas"]').click()
        page.wait_for_function("document.querySelector('#atlas-details h2').textContent==='Levitas'")
        assert 'Sin territorio compacto' in page.locator('#atlas-details').inner_text()
        assert page.locator('.atlas-feature.active').count()==0
        page.locator('#atlas-list [data-pueblo="tribus/zuzitas"]').click()
        page.wait_for_function("document.querySelector('#atlas-details h2').textContent==='Zuzitas'")
        assert 'Localización desconocida' in page.locator('#atlas-details').inner_text()
        page.goto(base+'tribus/aser/index.html')
        page.locator('.map-links a').click()
        page.wait_for_function("document.querySelector('#atlas-details h2').textContent==='Aser'")
        assert page.locator('.atlas-feature.active').count()==1
        before=page.locator('#atlas-svg').get_attribute('viewBox')
        page.locator('#atlas-in').click()
        assert page.locator('#atlas-svg').get_attribute('viewBox')!=before
        page.screenshot(path=str(OUT/f'{w}-aser.png'),full_page=True)
        page.locator('#atlas-details .atlas-detail-link').click()
        assert page.url.endswith('/tribus/aser/index.html')
        assert not errors,errors
        report[str(w)]={'catalogo':44,'representados':37,'anclajes':19,'filtro_genesis':31,'filtro_posterior':14,'busqueda':True,'levitas':True,'desconocido':True,'enlace_ida_vuelta':True,'zoom':True,'desbordamiento':False,'errores_js':errors}
        page.close()
    browser.close()
server.shutdown()
(OUT/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False))
