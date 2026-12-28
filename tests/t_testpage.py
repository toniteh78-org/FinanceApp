# Тестовата страница (GitHub Pages): отваря се, нищо не гърми, внася копие, обновява се; в хранилището няма копие или ключ
import functools, http.server, json, os, re, subprocess, sys, tempfile, threading
T = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(T); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, T)
import _route, test_page
from playwright.sync_api import sync_playwright
# --- хранилището: нито копие, нито ключ
for f in subprocess.run(['git', 'ls-files', '-z'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split('\0'):
    if not f or not os.path.isfile(os.path.join(ROOT, f)): continue
    assert not re.search(r'\.(fbk|csv|xlsx|p8|p12|pem|mobileprovision)$|(^|/)(finance|TEST)-[^/]*\.json$', f), f'не бива да е в хранилището: {f}'
    raw = open(os.path.join(ROOT, f), 'rb').read()
    assert b'-----BEGIN ' + b'PRIVATE KEY' not in raw and b'-----BEGIN ' + b'RSA PRIVATE' not in raw, f'ключ в {f}'
    if f.endswith('.json'): assert not (b'"wallets"' in raw and b'"transactions"' in raw), f'копие в {f}'
# --- страницата
site = tempfile.mkdtemp(); test_page.build(site); assert set(os.listdir(site)) == test_page.FILES
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=site)); threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f'http://127.0.0.1:{srv.server_port}/'; STUB = "window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
OK = ('api.coingecko.com', 'api.frankfurter.dev', 'cdn.jsdelivr.net')
with sync_playwright() as pw:
    p = pw.chromium.launch().new_context(viewport={'width': 390, 'height': 797}, has_touch=True, accept_downloads=True).new_page()
    errs, csp, out = [], [], []
    p.on('pageerror', lambda e: errs.append(str(e)[:300])); p.on('dialog', lambda d: d.accept())
    p.on('console', lambda m: csp.append(m.text[:200]) if 'Content Security' in m.text or 'Content-Security' in m.text else None)
    p.on('request', lambda r: out.append(r.url) if r.url.startswith('http') and not r.url.startswith(B) else None)
    p.route('**/*', _route.handler(B, STUB)); p.goto(B); p.wait_for_timeout(2200)
    ver = p.evaluate("FINANCE_VERSION"); bar = lambda: p.locator('#tstBar').inner_text()
    assert f'ТЕСТ {ver}' in bar() and 'измислени данни' in bar(), bar()
    assert p.evaluate("document.body.classList.contains('n74')") and p.evaluate("loadState().transactions.length") > 60   # телефонната подредба, с данни
    assert not p.evaluate("modal.classList.contains('show')")
    for t in ('money', 'stats', 'invest', 'journal', 'home'):
        p.locator(f'#tstNav [data-t={t}]').click(); p.wait_for_timeout(200)
        assert p.evaluate("document.body.dataset.tab") == t and p.locator('#tstNav .on').get_attribute('data-t') == t, t
        assert p.evaluate("document.querySelector('header').getBoundingClientRect().top") >= 22
    p.locator('#tstNav .plus').click(); p.wait_for_timeout(300); assert p.evaluate("!!document.getElementById('n80')"); p.evaluate("closeModal()"); p.wait_for_timeout(300)
    p.locator('#tstNav [data-t=journal]').click(); p.wait_for_timeout(300); assert not p.locator('#tstNav .plus').is_visible()   # 2.80: в Дневник „+“ е горе
    p.locator('#tstNav [data-t=home]').click(); p.wait_for_timeout(300); assert p.locator('#tstNav .plus').is_visible()
    # всяка функция на телефона: ясно съобщение, без грешка
    tip = lambda: p.locator('#tstTip.on').inner_text() if p.locator('#tstTip.on').count() else ''
    p.evaluate("openBrokers()"); p.wait_for_timeout(400); assert p.locator('.bk-tile').count() >= 3; p.locator('.bk-tile').first.click(); p.wait_for_timeout(200)
    assert 'само в приложението' in tip() and p.locator('.bk-secret').count() == 0   # ключ не може да се въведе
    for js in ("openICloud()", "icloudNow()", "icloudSet(true)", "famScan()", "ubScan()", "syncBrokers()", "rcNative({action:'scan'}).catch(()=>0)", "fsNative({action:'choose'}).catch(()=>0)",
               "setAppIcon('AppIcon-Ocean')", "webkit.messageHandlers.finance.postMessage({type:'pdf',html:'x'})", "openUmbrel()", "openCopies()", "FIN_TEST.info()"):
        p.evaluate("document.getElementById('tstTip').classList.remove('on')"); p.evaluate(js); p.wait_for_timeout(350)
        if js.split('(')[0] not in ('openICloud', 'openUmbrel', 'openCopies', 'FIN_TEST.info'): assert 'само в приложението' in tip(), js
    assert p.evaluate("document.getElementById('tstNav').classList.contains('hide')"); p.evaluate("closeModal()"); p.wait_for_timeout(300); assert not p.evaluate("document.getElementById('tstNav').classList.contains('hide')")
    # износът се казва TEST-…, за да не се обърка с истинско копие
    with p.expect_download() as d: p.evaluate("navigator.canShare=undefined;document.getElementById('exportBtn').click();backupGo98()")
    assert d.value.suggested_filename.startswith('TEST-finance-')
    # внасяне на копие → „твоите данни“, остава и след презареждане
    p.wait_for_timeout(4000); st = p.evaluate("loadState()"); st.pop('testDemo'); st['wallets'][0]['balance'] = 4242.42
    p.set_input_files('#importFile', files=[{'name': 'finance.json', 'mimeType': 'application/json', 'buffer': json.dumps(st).encode()}]); p.wait_for_timeout(400); p.evaluate("document.getElementById('rsGo').click()"); p.wait_for_timeout(400)
    p.reload(); p.wait_for_timeout(1500); assert 'твоите данни' in bar() and p.evaluate("loadState().wallets[0].balance") == 4242.42
    # нова версия: презарежда се само веднъж; при отворен прозорец — само в лентата
    json.dump({'version': ver, 'build': '2099-01-01T00:00:00Z'}, open(os.path.join(site, 'version.json'), 'w'))
    p.reload(); p.wait_for_timeout(3000); assert '?v=2099' in p.url and 'нова версия' in bar(), (p.url, bar())
    p.wait_for_timeout(800); assert p.evaluate("loadState().wallets[0].balance") == 4242.42
    p.evaluate("FIN_TEST.reset()"); p.wait_for_timeout(1500); assert p.evaluate("loadState().testDemo") == 1
    bad = [u for u in out if not any('//' + h + '/' in u for h in OK)]
assert not errs, errs; assert not csp, csp; assert not bad, bad[:3]
print('OK')
