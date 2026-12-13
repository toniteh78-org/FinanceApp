"""Изважда българските текстове от index.html: прости низове, части от шаблони (между HTML таговете), HTML текст и атрибути.
Резултат: chunks.json — списък от уникални ключове. „\u0001“ стои на мястото на ${…} (динамична стойност)."""
import re, json, sys, html
from html.parser import HTMLParser

SRC = sys.argv[1]
OUT = sys.argv[2]
src = open(SRC, encoding='utf-8').read()
CYR = re.compile('[А-Яа-яЁё]')
PH = '\u0001'
ATTRS = ('placeholder', 'title', 'aria-label', 'label', 'alt')
keys = {}

def add(s, kind):
    s = re.sub(r'\s+', ' ', s).strip()
    s = html.unescape(s)
    if not CYR.search(s):
        return
    # водещи/завършващи разделители и емоджи остават извън ключа → по-малко варианти
    keys.setdefault(s, kind)

def text_chunks(marked):
    """marked: шаблон с PH вместо ${}. Връща текстовете между таговете + стойностите на важните атрибути."""
    out = []
    pos = 0
    for m in re.finditer(r'<(/?[a-zA-Z][^<>]*)>', marked):
        out.append(('t', marked[pos:m.start()]))
        tag = m.group(1)
        for a in ATTRS:
            for am in re.finditer(r'\b' + a + r'="([^"]*)"', tag):
                out.append(('a', am.group(1)))
        pos = m.end()
    out.append(('t', marked[pos:]))
    return out

# ---------- JS ----------
scripts = [(m.start(1), m.group(1)) for m in re.finditer(r'<script>([\s\S]*?)</script>', src)]
def scan_js(js):
    i, n = 0, len(js)
    prev = ''  # последен значещ знак (за регулярни изрази)
    def read_template(i):
        """i сочи след `. Връща (marked_text, нов_i, вложени_низове)."""
        parts, buf = [], []
        while i < n:
            c = js[i]
            if c == '\\':
                buf.append(js[i:i + 2]); i += 2; continue
            if c == '`':
                parts.append(''.join(buf)); return PH.join(parts), i + 1
            if c == '$' and i + 1 < n and js[i + 1] == '{':
                parts.append(''.join(buf)); buf = []
                i = read_expr(i + 2)
                continue
            buf.append(c); i += 1
        return PH.join(parts + [''.join(buf)]), i
    def read_expr(i):
        depth = 1
        nonlocal_prev = '('
        while i < n:
            c = js[i]
            if c in '\'"':
                i = read_str(i)
                continue
            if c == '`':
                t, i = read_template(i + 1)
                emit_template(t)
                continue
            if c == '/' and i + 1 < n and js[i + 1] == '/':
                i = js.find('\n', i); i = n if i < 0 else i; continue
            if c == '{': depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0: return i + 1
            i += 1
        return i
    def read_str(i):
        q = js[i]; j = i + 1; buf = []
        while j < n and js[j] != q:
            if js[j] == '\\':
                nx = js[j + 1]
                buf.append({'n': '\n', 't': '\t'}.get(nx, nx)); j += 2; continue
            buf.append(js[j]); j += 1
        s = ''.join(buf)
        if CYR.search(s):
            if '<' in s:
                for k, v in text_chunks(s): add(v, 'jsstr')
            else:
                for part in s.split('\n'): add(part, 'str')
        return j + 1
    def emit_template(t):
        t = t.replace('\\n', '\n').replace("\\'", "'").replace('\\`', '`')
        for k, v in text_chunks(t):
            for part in v.split('\n'):
                add(part, 'tpl')
    while i < n:
        c = js[i]
        if c == '/' and i + 1 < n and js[i + 1] == '/':
            j = js.find('\n', i); i = n if j < 0 else j; continue
        if c == '/' and i + 1 < n and js[i + 1] == '*':
            j = js.find('*/', i + 2); i = n if j < 0 else j + 2; continue
        if c in '\'"':
            i = read_str(i); prev = 'x'; continue
        if c == '`':
            t, i = read_template(i + 1); emit_template(t); prev = 'x'; continue
        if c == '/' and (prev in '(,=[!&|?:{};+' or prev == ''):
            # регулярен израз
            j = i + 1; cls = False
            while j < n:
                if js[j] == '\\': j += 2; continue
                if js[j] == '[': cls = True
                elif js[j] == ']': cls = False
                elif js[j] == '/' and not cls: break
                j += 1
            i = j + 1
            while i < n and js[i].isalpha(): i += 1
            prev = 'x'; continue
        if not c.isspace():
            prev = c if c in '(,=[!&|?:{};+' else 'x'
            # ключови думи return/typeof → след тях може регулярен израз
            if js.startswith('return', i) and not (js[i - 1].isalnum() if i else False):
                prev = '('; i += 6; continue
        i += 1

for _, js in scripts:
    scan_js(js)

# ---------- HTML (извън скриптовете) ----------
body = re.sub(r'<script>[\s\S]*?</script>', '', src)
body = re.sub(r'<style>[\s\S]*?</style>', '', body)
class P(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for a, v in attrs:
            if a in ATTRS and v: add(v, 'html-attr')
    def handle_data(self, d):
        add(d, 'html')
P().feed(body)

json.dump(keys, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(keys), 'keys;', sum(1 for k in keys if PH in k), 'with placeholders')
