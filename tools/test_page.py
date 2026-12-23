#!/usr/bin/env python3
"""Сглобява тестовата страница (GitHub Pages) от същото табло, което влиза в приложението.
Ползване: python3 tools/test_page.py ПАПКА
Самият index.html не се променя: добавят се само web-test/head.js, page.css, tail.js и иконите.
В папката влизат точно файловете от FILES — нищо друго от хранилището."""
import datetime, json, pathlib, re, shutil, sys
root = pathlib.Path(__file__).resolve().parent.parent
FILES = {'index.html', 'version.json', 'manifest.webmanifest', 'icon-180.png', 'icon-512.png'}

def once(s, pat, new, flags=0):
    s, n = re.subn(pat, lambda m: new, s, count=1, flags=flags)
    assert n == 1, f'не намерих в таблото: {pat}'
    return s

def build(out, now=None):
    out = pathlib.Path(out); shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
    now = (now or datetime.datetime.now(datetime.timezone.utc)).strftime('%Y-%m-%dT%H:%M:%SZ')
    rd = lambda n: (root / 'web-test' / n).read_text(encoding='utf-8')
    h = (root / 'FinanceApp' / 'Web' / 'index.html').read_text(encoding='utf-8')
    ver = re.search(r'<meta name="finance-version" content="([^"]+)"', h).group(1)
    csp = re.search(r'<meta http-equiv="Content-Security-Policy" content="[^"]+">', h).group(0)
    # „мостовете“ — веднага след защитата, преди всеки друг код; защитата остава същата + файлът за иконата
    h = h.replace(csp, csp.replace("default-src 'none';", "default-src 'none'; manifest-src 'self';", 1)
        + '\n<meta name="robots" content="noindex,nofollow">\n<link rel="manifest" href="manifest.webmanifest">\n<link rel="apple-touch-icon" href="icon-180.png">'
        + '\n<script>' + rd('head.js').replace('__BUILD__', now) + '</script>', 1)
    assert "manifest-src 'self'" in h
    h = once(h, r'<meta name="viewport" content="[^"]*">', '<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1, user-scalable=no, viewport-fit=cover">')
    h = once(h, r'<meta name="apple-mobile-web-app-status-bar-style" content="[^"]*">', '<meta name="apple-mobile-web-app-status-bar-style" content="black">')
    h = once(h, r'<meta name="apple-mobile-web-app-title" content="[^"]*">', '<meta name="apple-mobile-web-app-title" content="Финанси ТЕСТ">')
    h = once(h, r'<title>[^<]*</title>', '<title>Финанси ТЕСТ</title>')
    i = h.rindex('</body>')
    h = h[:i] + '<style>' + rd('page.css') + '</style>\n<script>' + rd('tail.js') + '</script>\n' + h[i:]
    (out / 'index.html').write_text(h, encoding='utf-8')
    (out / 'version.json').write_text(json.dumps({'version': ver, 'build': now}))
    (out / 'manifest.webmanifest').write_text(json.dumps({'name': 'Финанси ТЕСТ', 'short_name': 'Финанси ТЕСТ', 'start_url': './', 'scope': './', 'display': 'standalone',
        'background_color': '#0a0e14', 'theme_color': '#0a0e14', 'icons': [{'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'}]}, ensure_ascii=False), encoding='utf-8')
    for n in ('icon-180.png', 'icon-512.png'): shutil.copy(root / 'web-test' / n, out / n)
    assert {p.name for p in out.iterdir()} == FILES
    return ver, now

if __name__ == '__main__':
    print('тестова страница:', *build(sys.argv[1]))
