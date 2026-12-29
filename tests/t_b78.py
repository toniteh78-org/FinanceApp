# 2.78: страницата се показва веднъж, готова; рисува се само веднъж; споделените суми не се презаписват с „моят дял“
import functools, http.server, os, re, sys, threading
T = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(T); sys.path.insert(0, T); import _route
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=os.path.join(ROOT, 'FinanceApp', 'Web'))); threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f'http://127.0.0.1:{srv.server_port}/'; STUB = "window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
HEAD = open(os.path.join(ROOT, 'web-test', 'head.js'), encoding='utf-8').read().replace('__BUILD__', '2026-01-01T00:00:00Z')   # заместителят на телефона + измислени данни
LOG = """window.__L=[];{const f=webkit.messageHandlers.finance,o=f.postMessage;f.postMessage=m=>{if(m.type==='shown')__L.push(['shown',document.documentElement.classList.contains('n78-boot')]);return o(m)};
  let was='';const k=()=>{const b=document.body;if(b){const vis=!document.documentElement.classList.contains('n78-boot')&&getComputedStyle(b).opacity!=='0';if(vis){const h=document.querySelector('.n59-hh'),s=[h&&Math.round(h.getBoundingClientRect().width),!!document.querySelector('.n74-io,.n75-io'),document.documentElement.scrollWidth,b.classList.contains('n74'),document.querySelector('header h1')?.style.fontSize].join('|');if(s!==was){was=s;__L.push(['екран',s])}}}requestAnimationFrame(k)};requestAnimationFrame(k)}"""
with sync_playwright() as pw:
    br = pw.chromium.launch(); p = br.new_context(viewport={'width': 390, 'height': 797}, has_touch=True, timezone_id='Europe/Berlin', locale='bg-BG').new_page()
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)[:300])); p.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' and 'ERR_' not in m.text else None)
    p.add_init_script('if(window.top===window){' + HEAD + LOG + '}'); p.route('**/*', _route.handler(B, STUB))
    for n in range(2):   # първо отваряне и всяко следващо
        p.goto(B); p.wait_for_timeout(3500); L = p.evaluate("__L")
        assert [x[0] for x in L].count('shown') == 1 and L[0] == ['shown', False], L
        scr = [x[1] for x in L if x[0] == 'екран']; assert len(scr) == 1, scr   # един екран, без междинни
        assert '|true|390|true|' in scr[0], scr
        # споделеният разход остава цял, а „моят дял“ е еднакъв навсякъде
        t = p.evaluate("loadState().transactions.find(t=>t.split)"); assert t['amount'] == 84 and '_full' not in t, t
        N = lambda x: re.sub(r'\s', '', x)
        home = re.search(r'Разходи(?:[+−]\d+%)?−([\d.]+,\d\d)€', N(p.locator('body').inner_text())).group(1)
        p.evaluate("appShowTab('stats')"); p.wait_for_timeout(600); assert home in N(p.locator('#anTiles').inner_text()), home
    # счупена страница → пак се показва (резервният таймер)
    p.evaluate("document.documentElement.classList.add('n78-boot')"); p.evaluate("n78Show()"); assert not p.evaluate("document.documentElement.classList.contains('n78-boot')")
    assert not errs, errs[:3]
    # обикновен браузър/Umbrel: нищо не се крие
    q = br.new_page(); q.route('**/*', _route.handler(B, STUB)); q.goto(B); q.wait_for_timeout(300); assert not q.evaluate("document.documentElement.classList.contains('n78-boot')||BOOT78")
sw = open(os.path.join(ROOT, 'FinanceApp', 'FinanceApp.swift'), encoding='utf-8').read(); assert '!model.pageShown' in sw
# 2.79: картата не разтяга екрана (петната и самата карта са overlay) и няма миг „отключено“ преди Face ID
lk = open(os.path.join(ROOT, 'FinanceApp', 'AppLock.swift'), encoding='utf-8').read()
assert all('.overlay {' in l for l in lk.splitlines() if 'Circle()' in l) and 'lock.mustRelock' in sw and re.search(r'\.overlay \{\s*if covered', sw)
print('OK')
