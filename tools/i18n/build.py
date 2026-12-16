"""Сглобява езиковите файлове (lang/*.json) в таблото: пренаписва реда „const I18N_DICT = …;“ в index.html.
Ползване:  python3 tools/i18n/build.py          → записва index.html
           python3 tools/i18n/build.py --check  → само проверява (код 1, ако index.html не отговаря на файловете)
Български е изходният език (ключовете). Нов език: lang/<код>.json със същите ключове + код в lang/languages.json → order + meta (име, loc за дати, num за числа).
Липсващ превод → пада на български текст (и се показва в доклада)."""
import json, re, sys, os
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
P = os.path.join(root, 'FinanceApp', 'Web', 'index.html')
cfg = json.load(open(os.path.join(root, 'lang', 'languages.json'), encoding='utf-8'))
order = cfg['order']
tr = {c: json.load(open(os.path.join(root, 'lang', c + '.json'), encoding='utf-8')) for c in order}
keys = []
for c in order:
    for k in tr[c]:
        if k not in keys: keys.append(k)
missing = {c: [k for k in keys if k not in tr[c]] for c in order}
d = {k: [tr[c].get(k, k) for c in order] for k in keys}
line = 'const I18N_META = ' + json.dumps(cfg['meta'], ensure_ascii=False, separators=(',', ':')) + '; const I18N_ORDER = ' + json.dumps(order) + '; const I18N_DICT = ' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';'
h = open(P, encoding='utf-8').read()
new, n = re.subn(r'^(?:const I18N_META = .*?; )?(?:const I18N_ORDER = .*?; )?const I18N_DICT = \{.*\};$', lambda m: line, h, count=1, flags=re.M)
assert n == 1, 'не намирам реда I18N_DICT'
for c in order:
    if missing[c]: print(f'⚠ {c}: липсват {len(missing[c])} превода (пада на български)')
print(f'ключове: {len(keys)}, езици: {", ".join(order)}')
if '--check' in sys.argv:
    if new != h: print('✗ index.html не отговаря на lang/*.json — пусни build.py'); sys.exit(1)
    print('✓ index.html отговаря на езиковите файлове'); sys.exit(0)
out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else P
open(out, 'w', encoding='utf-8').write(new); print('✓ записано', out)
