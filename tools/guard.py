#!/usr/bin/env python3
"""Страж за сигурност на таблото (FinanceApp/Web/index.html).

Билдът пада, ако:
  - се появи eval( / new Function( ;
  - се зареди външен скрипт, който не е в списъка или няма SRI (integrity) и фиксирана версия;
  - се появи адрес към хост, който не е в списъка ALLOWED_HOSTS.
С --online (в GitHub) сваля външния скрипт и проверява, че хешът му съвпада със записания в страницата.
Нов адрес или скрипт се разрешава само като се добави ТУК — т.е. с преглед на промяната."""
import re, sys, hashlib, base64, subprocess, pathlib

def fetch(u):
    return subprocess.run(['curl', '-fsSL', '--max-time', '90', u], check=True, capture_output=True).stdout

HTML = pathlib.Path(__file__).resolve().parent.parent / 'FinanceApp' / 'Web' / 'index.html'
ALLOWED_HOSTS = {
    'cdn.jsdelivr.net',            # Chart.js (с фиксирана версия и SRI)
    'umbrel.local', '100.x.y.z',   # твоят сървър (само пример в текст)
    'www.w3.org',                  # SVG namespace (не е заявка)
    'api.frankfurter.dev',         # валутни курсове
    'api.coingecko.com',           # цени на крипто
    'query1.finance.yahoo.com',    # цени на акции/ETF
    'www.gesetze-im-internet.de',  # връзка към закон (отваря се само при натискане)
    'www.adac.de',                 # връзка (отваря се само при натискане)
    'www.bitget.com', 'dashboard.strike.me', 'app.trading212.com',  # връзки към твоите платформи
}
CHART = 'https://cdn.jsdelivr.net/npm/chart.js@4.6.3/dist/chart.umd.min.js'
XLSX = 'https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js'
# фиксирани версии и SHA-256 (base64). Промяна — само с преглед тук.
PINNED = {CHART: 'qnKBpGsr7nLVfYf3EP99TghbbERoGw63lVbdJRPJbqg=', XLSX: 'yVBhl8r4CaB1tt7h2g02+xnacVj/6KiOewyWxdhiPJk='}
ALLOWED_SCRIPTS = {CHART}

def main():
    src = HTML.read_text(encoding='utf-8'); errs = []
    for pat in (r'\beval\s*\(', r'\bnew\s+Function\s*\('):
        if re.search(pat, src): errs.append(f'забранено: {pat}')
    scripts = re.findall(r'<script\b[^>]*\bsrc="([^"]+)"[^>]*>', src)
    tags = re.findall(r'<script\b[^>]*\bsrc="[^"]+"[^>]*>', src)
    for tag in tags:
        u = re.search(r'src="([^"]+)"', tag).group(1)
        if u not in ALLOWED_SCRIPTS: errs.append(f'външен скрипт извън списъка: {u}')
        if not re.search(r'integrity="sha(256|384|512)-[A-Za-z0-9+/=]+"', tag): errs.append(f'скриптът няма integrity (SRI): {u}')
        if 'crossorigin' not in tag: errs.append(f'скриптът няма crossorigin: {u}')
    for u, host in sorted(set(re.findall(r'(https?://([A-Za-z0-9.-]+))', src))):
        if set(host) <= {'.'}: continue
        if host.lower().rstrip('.') not in ALLOWED_HOSTS: errs.append(f'хост извън списъка: {host}')
    for u, h in PINNED.items():
        if u not in src: errs.append(f'в страницата липсва закованият адрес {u}')
        if f'sha256-{h}' not in src: errs.append(f'в страницата липсва SRI sha256-{h} за {u}')
    if '--online' in sys.argv:
        for tag in tags:
            u = re.search(r'src="([^"]+)"', tag).group(1)
            m = re.search(r'integrity="sha(256|384|512)-([A-Za-z0-9+/=]+)"', tag)
            if not m: continue
            data = fetch(u)
            got = base64.b64encode(getattr(hashlib, 'sha' + m.group(1))(data).digest()).decode()
            if got != m.group(2): errs.append(f'хешът на {u} НЕ съвпада: записан {m.group(2)}, истински {got}')
            else: print(f'✓ SRI съвпада за {u}')
    if '--embed' in sys.argv:   # в билда: сваля закованите файлове, проверява хеша и ги вгражда в приложението
        d = pathlib.Path(sys.argv[sys.argv.index('--embed') + 1]); names = {CHART: 'chart.umd.js', XLSX: 'xlsx.full.min.js'}
        for u, h in PINNED.items():
            data = fetch(u)
            got = base64.b64encode(hashlib.sha256(data).digest()).decode()
            if got != h: errs.append(f'хешът на {u} НЕ съвпада — не вграждам: записан {h}, истински {got}')
            else: (d / names[u]).write_bytes(data); print(f'✓ вграден {names[u]} ({len(data)} байта, хешът съвпада)')
        if not errs:
            idx = d / 'index.html'; page = idx.read_text(encoding='utf-8')
            page, n = re.subn(r'<script src="https://cdn\.jsdelivr\.net/npm/chart\.js[^"]*"[^>]*></script>', '<script src="chart.umd.js"></script>', page)
            if n != 1: errs.append('не намерих таг за Chart.js за заместване')
            else: idx.write_text(page, encoding='utf-8')
    if errs:
        print('✗ СТРАЖ:'); [print('  -', e) for e in errs]; sys.exit(1)
    print('✓ стражът: без eval, без външен код извън списъка, хостовете са в списъка')
main()
