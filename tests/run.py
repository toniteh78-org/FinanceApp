"""Пуска всички автоматични проверки върху таблото (без телефон). Код ≠ 0 → билдът не тръгва.
Ползване: python3 tests/run.py   (нужни: playwright + chromium)"""
import concurrent.futures, os, subprocess, sys, threading, http.server, socketserver, functools, re
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
web = os.path.join(root, 'FinanceApp', 'Web')
ok = True
# 1) езиковите файлове отговарят на таблото
r = subprocess.run([sys.executable, os.path.join(root, 'tools', 'i18n', 'build.py'), '--check']); ok &= r.returncode == 0
r = subprocess.run([sys.executable, os.path.join(root, 'tools', 'guard.py')]); ok &= r.returncode == 0
# 2) синтаксис на основния скрипт
html = open(os.path.join(web, 'index.html'), encoding='utf-8').read()
bad = 0
for i, sc in enumerate(re.findall(r'<script>(.*?)</script>', html, re.S)):
    open(f'/tmp/_s{i}.js', 'w', encoding='utf-8').write(sc)
    bad += subprocess.run(['node', '--check', f'/tmp/_s{i}.js']).returncode != 0
ok &= bad == 0
r = type('R', (), {'returncode': bad})
print('синтаксис:', 'OK' if r.returncode == 0 else 'ГРЕШКА')
# 3) сървър + сценарии в браузър
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class Srv(socketserver.ThreadingTCPServer): daemon_threads = True
srv = Srv(('127.0.0.1', 0), functools.partial(Q, directory=web)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
# по два наведнъж: един след друг не се побират в 20-те минути на GitHub
def run(t):
    return t, subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), t)], env={**os.environ, 'TEST_PORT': str(port), 'PYTHONPATH': os.path.join(os.path.dirname(os.path.abspath(__file__)), '_clock')}, capture_output=True, text=True, cwd='/tmp')
T = sorted(f for f in os.listdir(os.path.dirname(os.path.abspath(__file__))) if f.startswith('t_') and f.endswith('.py'))
again = []
with concurrent.futures.ThreadPoolExecutor(2) as ex:
    for t, r in ex.map(run, T):
        print(('✓' if r.returncode == 0 else '… още веднъж сам:'), t, flush=True)
        if r.returncode: print(r.stdout[-1500:], r.stderr[-1500:]); again.append(t)
# чакането в тестовете е на милисекунди и при два наведнъж може да не стигне; истинска грешка пада и сама
for t in again:
    r = run(t)[1]; print(('✓ (сам)' if r.returncode == 0 else '✗'), t, flush=True)
    if r.returncode: print(r.stdout[-1500:], r.stderr[-1500:]); ok = False
print('ВСИЧКО МИНАВА' if ok else 'ИМА ГРЕШКИ')
sys.exit(0 if ok else 1)
