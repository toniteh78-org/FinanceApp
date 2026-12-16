"""46.2: вградените тройки X3('бг','de','en') → ключ в lang/*.json + X3('бг').
Ползване: python3 tools/i18n/inline.py            → само доклад
          python3 tools/i18n/inline.py --apply    → записва index.html и lang/*.json
Преобразуват се само тройки от три прости низа (без ${}), без конфликт с вече наличен превод."""
import re, json, sys, os
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
P = os.path.join(root, 'FinanceApp', 'Web', 'index.html')
NAMES = ('C3', 'IC3', 'BK3', 'RC3', 'FS3')
h = open(P, encoding='utf-8').read()
cfg = json.load(open(os.path.join(root, 'lang', 'languages.json'), encoding='utf-8'))
order = cfg['order']
tr = {c: json.load(open(os.path.join(root, 'lang', c + '.json'), encoding='utf-8')) for c in order}
CYR = re.compile('[А-Яа-яЁё]')
norm = lambda s: re.sub(r'\s+', ' ', s).strip()

def lit(s, i):
    """низ в кавички от позиция i → (стойност, край, има_${}) или None"""
    q = s[i]
    if q not in '\'"': return None
    j = i + 1; out = []
    while j < len(s):
        c = s[j]
        if c == '\\':
            n = s[j + 1]
            if n == 'u': out.append(chr(int(s[j + 2:j + 6], 16))); j += 6; continue
            if n == 'x': out.append(chr(int(s[j + 2:j + 4], 16))); j += 4; continue
            out.append({'n': '\n', 't': '\t', 'r': '\r'}.get(n, n)); j += 2; continue
        if c == q: return ''.join(out), j + 1
        if c == '\n': return None
        out.append(c); j += 1
    return None

def args(s, i):
    """i сочи след '(' → списък от (начало, край) на аргументите, позиция след ')' ; None при сложен случай"""
    j = i; depth = 0; start = i; res = []
    while j < len(s):
        c = s[j]
        if c in '\'"':
            r = lit(s, j)
            if not r: return None
            j = r[1]; continue
        if c == '`':
            k = j + 1; d2 = 0
            while k < len(s):
                if s[k] == '\\': k += 2; continue
                if s[k] == '$' and s[k + 1] == '{': d2 += 1; k += 2; continue
                if s[k] == '}' and d2: d2 -= 1; k += 1; continue
                if s[k] == '`' and not d2: break
                k += 1
            j = k + 1; continue
        if c in '([{': depth += 1
        elif c in ')]}':
            if depth == 0:
                res.append((start, j)); return res, j + 1
            depth -= 1
        elif c == ',' and depth == 0:
            res.append((start, j)); start = j + 1
        j += 1
    return None

def enc(v): return "'" + v.replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n') + "'"

found = []   # (start, end, name, [bg, de, en])
conf = []; complex_ = 0; skipped = 0
for m in re.finditer(r'(?<![A-Za-z0-9_$.])(' + '|'.join(NAMES) + r')\(', h):
    if h[max(0, m.start() - 6):m.start()].endswith(('=> ', 'const ', 'let ')) and False: continue
    r = args(h, m.end())
    if not r: complex_ += 1; continue
    rng, end = r
    if len(rng) != 3: complex_ += 1; continue
    vals = []
    for a, b in rng:
        seg = h[a:b].strip(); off = a + (len(h[a:b]) - len(h[a:b].lstrip()))
        x = lit(h, off) if seg and seg[0] in '\'"' else None
        if not x or x[1] != off + len(seg): vals = None; break
        vals.append(x[0])
    if not vals: complex_ += 1; continue
    found.append((m.start(), end, m.group(1), vals))

# конфликти: същият бг ключ с различен превод
byk = {}
for _, _, _, v in found: byk.setdefault(v[0], set()).add((v[1], v[2]))
ok = []
for st, en, nm, v in found:
    bg = v[0]
    if not CYR.search(bg) or bg != norm(bg): skipped += 1; continue
    if len(byk[bg]) > 1: conf.append(bg); continue
    ex = [tr[c].get(bg) for c in order]
    if any(e is not None and e != t for e, t in zip(ex, v[1:])): conf.append(bg); continue
    ok.append((st, en, nm, v))
print(f'вградени тройки: {len(found)}, сложни/пропуснати: {complex_}, без кирилица/интервали: {skipped}, конфликти: {len(set(conf))}, за преместване: {len(ok)}')
if '--apply' not in sys.argv:
    for c in sorted(set(conf))[:15]: print('  конфликт:', c[:60])
    sys.exit(0)
new = h; add = {c: {} for c in order}
for st, en, nm, v in sorted(ok, key=lambda x: -x[0]):
    new = new[:st] + f'{nm}({enc(v[0])})' + new[en:]
    for c, t in zip(order, v[1:]): add[c][v[0]] = t
open(P, 'w', encoding='utf-8').write(new)
for c in order:
    tr[c].update(add[c])
    open(os.path.join(root, 'lang', c + '.json'), 'w', encoding='utf-8').write(json.dumps(tr[c], ensure_ascii=False, indent=0, separators=(',', ': ')) + '\n')
print('✓ записано; пусни tools/i18n/build.py')
