#!/bin/bash
# FinanceApp за Umbrel: табло, бекъпи и семейни акаунти.
# Пусни: cd ~/umbrel/home/Downloads && bash install.sh   (index.html трябва да е до този файл)
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"
APP="$HOME/umbrel/home/finance-app"
DATA="$HOME/umbrel/home/finance-data"            # базата с акаунтите и записите
BACKUP="$HOME/umbrel/home/Downloads/finance-backups"
[ -f "$SRC/index.html" ] || { echo "Липсва index.html до install.sh"; exit 1; }
mkdir -p "$APP/src" "$DATA" "$BACKUP"

# Копие на инсталатора до приложението (за повторно пускане след обновяване на umbrelOS)
if [ "$SRC" != "$APP/src" ]; then cp "$SRC/index.html" "$SRC/install.sh" "$APP/src/"; fi
cp "$SRC/index.html" "$APP/index.html"

cat > "$APP/server.py" <<'PY'
"""FinanceApp сървър за Umbrel.

Сервира таблото, прокси за Yahoo, JSON бекъпи (стар режим) и семейни акаунти:
вход, домакинства, роли, покани и синхронизация запис по запис (SQLite).
Само стандартната библиотека на Python.
"""
import base64, datetime, glob, hashlib, hmac, json, os, re, secrets, shutil, sqlite3, threading, time, urllib.error, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

APP_DIR = os.environ.get('APP_DIR', '/app')
DATA_DIR = os.environ.get('DATA_DIR', '/data')
BACKUP_DIR = os.environ.get('BACKUP_DIR', '/backups')
PORT = int(os.environ.get('PORT', '8088'))
DB_PATH = os.path.join(DATA_DIR, 'finance.db')
# 🧩 Таблото се обновява само от GitHub (само index.html; сървърът — на ръка с install.sh)
WEB_DIR = os.path.join(DATA_DIR, 'web')
WEB_URL = os.environ.get('FINANCE_WEB_URL', 'https://raw.githubusercontent.com/toniteh78-org/FinanceApp/main/FinanceApp/Web/index.html')
WEB_AUTO = os.environ.get('FINANCE_AUTO_UPDATE', '1') != '0'
WEB_EVERY = 3600
# В браузъра: таблото може да говори само с Umbrel и с услугите за цени (дори да е подменено)
CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net/npm/; "
       "style-src 'self' 'unsafe-inline'; img-src 'self' data: blob: https://cdn.jsdelivr.net/gh/spothq/cryptocurrency-icons@master/; "
       "font-src 'self' data:; connect-src 'self' https://api.coingecko.com https://query1.finance.yahoo.com https://query2.finance.yahoo.com https://api.frankfurter.dev; "
       "frame-src 'none'; object-src 'none'; base-uri 'none'; form-action 'self'")
web_state = {'checked': 0, 'result': ''}

KEEP_LAST = 50          # JSON бекъпи: последните N
KEEP_DAYS = 90          # + по един на ден
DB_BACKUP_DAYS = 30     # нощни копия на базата
ROLES = ('admin', 'member', 'viewer')
COLLS = ('wallets', 'pockets', 'assets', 'assetTxs', 'transactions', 'wishlist', 'history',
         'recurring', 'contracts', 'budgets', 'settings', 'nudges')
BALANCE_COLLS = ('wallets', 'pockets')
COLORS = ['#8b5cf6', '#10b981', '#f59e0b', '#3b82f6', '#ec4899', '#14b8a6', '#f97316', '#ef4444']
MAX_BODY = 20_000_000

write_lock = threading.Lock()
_local = threading.local()
_last_ms = 0
_ms_lock = threading.Lock()
_fails = {}             # ip -> [време на неуспешни опити]
_fails_lock = threading.Lock()

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL, name TEXT NOT NULL,
  pw TEXT NOT NULL, color TEXT, created INTEGER);
CREATE TABLE IF NOT EXISTS households(id TEXT PRIMARY KEY, name TEXT NOT NULL, created INTEGER);
CREATE TABLE IF NOT EXISTS members(household TEXT NOT NULL, user TEXT NOT NULL, role TEXT NOT NULL,
  expires INTEGER, joined INTEGER, PRIMARY KEY(household, user));
CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, token_hash TEXT UNIQUE NOT NULL, user TEXT NOT NULL,
  device TEXT, created INTEGER, last_seen INTEGER);
CREATE TABLE IF NOT EXISTS invites(code TEXT PRIMARY KEY, household TEXT NOT NULL, role TEXT NOT NULL,
  access_days INTEGER, created_by TEXT, created INTEGER, expires INTEGER, used_by TEXT);
CREATE TABLE IF NOT EXISTS records(household TEXT NOT NULL, coll TEXT NOT NULL, id TEXT NOT NULL,
  owner TEXT NOT NULL, vis TEXT NOT NULL, data TEXT, by TEXT, updated INTEGER NOT NULL,
  deleted INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(household, coll, id));
CREATE INDEX IF NOT EXISTS records_updated ON records(household, updated);
"""


# ---------- помощни ----------

# ===================== 🔑 БРОКЕРИ (ключове само за четене) =====================
# Ключовете стоят само тук: DATA_DIR/brokers/<потребител>.json (права 600). Към приложението не се връщат.
BROKER_DIR = os.path.join(DATA_DIR, 'brokers')
BROKERS = {'t212': ('key', 'secret'), 'bitget': ('key', 'secret', 'passphrase'), 'strike': ('key',)}


def broker_keys(uid):
    try:
        with open(os.path.join(BROKER_DIR, uid + '.json')) as f:
            return json.load(f)
    except Exception:
        return {}


def broker_save(uid, data):
    os.makedirs(BROKER_DIR, exist_ok=True)
    os.chmod(BROKER_DIR, 0o700)
    path = os.path.join(BROKER_DIR, uid + '.json')
    with open(path + '.tmp', 'w') as f:
        json.dump(data, f)
    os.chmod(path + '.tmp', 0o600)
    os.replace(path + '.tmp', path)


def http_json(url, headers):
    req = urllib.request.Request(url, headers={**headers, 'Accept': 'application/json', 'User-Agent': 'FinanceApp'})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read() or b'null')
    except urllib.error.HTTPError as e:
        raise ApiError(502, f'{e.code} {"ключът е невалиден или няма права" if e.code in (401, 403) else "грешка при брокера"}')
    except urllib.error.URLError:
        raise ApiError(502, 'няма връзка')


def fetch_t212(k):
    auth = base64.b64encode(f"{k['key']}:{k['secret']}".encode()).decode()
    rows = http_json('https://live.trading212.com/api/v0/equity/portfolio', {'Authorization': 'Basic ' + auth}) or []
    return [{'kind': 'stock', 'ticker': r.get('ticker'), 'qty': r.get('quantity'), 'avg': r.get('averagePrice'),
             'price': r.get('currentPrice')} for r in rows if r.get('quantity')]


def fetch_bitget(k):
    path, ts = '/api/v2/spot/account/assets', str(int(time.time() * 1000))
    sign = base64.b64encode(hmac.new(k['secret'].encode(), (ts + 'GET' + path).encode(), hashlib.sha256).digest()).decode()
    r = http_json('https://api.bitget.com' + path, {'ACCESS-KEY': k['key'], 'ACCESS-SIGN': sign, 'ACCESS-TIMESTAMP': ts,
                                                   'ACCESS-PASSPHRASE': k['passphrase'], 'locale': 'en-US'}) or {}
    if str(r.get('code', '00000')) != '00000':
        raise ApiError(502, r.get('msg') or 'грешка при Bitget')
    out = []
    for a in r.get('data') or []:
        q = sum(float(a.get(x) or 0) for x in ('available', 'frozen', 'locked'))
        if q > 0:
            out.append({'kind': 'crypto', 'ticker': (a.get('coin') or '').upper(), 'qty': q})
    return out


def fetch_strike(k):
    rows = http_json('https://api.strike.me/v1/balances', {'Authorization': 'Bearer ' + k['key']}) or []
    out = []
    for b in rows:
        q = float(b.get('total') or b.get('current') or 0)
        if q:
            cur = (b.get('currency') or '').upper()
            out.append({'kind': 'crypto' if cur in ('BTC', 'USDT') else 'cash', 'ticker': cur, 'qty': q})
    return out


BROKER_FETCH = {'t212': fetch_t212, 'bitget': fetch_bitget, 'strike': fetch_strike}


def now_ms():
    """Строго нарастващо време в ms (курсор за синхронизацията)."""
    global _last_ms
    with _ms_lock:
        t = int(time.time() * 1000)
        _last_ms = t if t > _last_ms else _last_ms + 1
        return _last_ms


def db():
    c = getattr(_local, 'conn', None)
    if c is None:
        c = sqlite3.connect(DB_PATH, timeout=15, isolation_level=None, check_same_thread=False)
        c.row_factory = sqlite3.Row
        c.execute('PRAGMA journal_mode=WAL')
        c.execute('PRAGMA busy_timeout=15000')
        _local.conn = c
    return c


def init_db():
    os.makedirs(DATA_DIR, exist_ok=True)
    db().executescript(SCHEMA)


def new_id():
    return secrets.token_urlsafe(9)


def hash_pw(pw):
    salt = secrets.token_bytes(16)
    h = hashlib.scrypt(pw.encode(), salt=salt, n=2 ** 14, r=8, p=1, dklen=32)
    return 'scrypt$' + base64.b64encode(salt).decode() + '$' + base64.b64encode(h).decode()


def check_pw(pw, stored):
    try:
        _, s, h = stored.split('$')
        got = hashlib.scrypt(pw.encode(), salt=base64.b64decode(s), n=2 ** 14, r=8, p=1, dklen=32)
        return hmac.compare_digest(got, base64.b64decode(h))
    except Exception:
        return False


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def norm_email(e):
    return str(e or '').strip().lower()


def valid_email(e):
    return bool(re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', e)) and len(e) <= 200


def too_many_fails(ip):
    with _fails_lock:
        t = time.time()
        lst = [x for x in _fails.get(ip, []) if t - x < 900]
        _fails[ip] = lst
        return len(lst) >= 10


def note_fail(ip):
    with _fails_lock:
        _fails.setdefault(ip, []).append(time.time())


def norm_vis(v):
    if v == 'household':
        return 'household'
    if isinstance(v, list):
        ids = sorted({str(x) for x in v if isinstance(x, str) and len(x) < 40})
        return json.dumps(ids) if ids else 'private'
    return 'private'


def can_see(vis, owner, uid):
    if owner == uid or vis == 'household':
        return True
    if vis.startswith('['):
        try:
            return uid in json.loads(vis)
        except Exception:
            return False
    return False


def membership(uid, household):
    row = db().execute('SELECT role, expires FROM members WHERE household=? AND user=?', (household, uid)).fetchone()
    if not row:
        return None
    if row['expires'] and row['expires'] < int(time.time() * 1000):
        return None
    return row['role']


def user_payload(uid):
    c = db()
    u = c.execute('SELECT id, email, name, color FROM users WHERE id=?', (uid,)).fetchone()
    hh = c.execute('''SELECT h.id, h.name, m.role, m.expires FROM members m JOIN households h ON h.id=m.household
                      WHERE m.user=? ORDER BY m.joined''', (uid,)).fetchall()
    now = int(time.time() * 1000)
    return {
        'user': dict(u),
        'households': [dict(h) for h in hh if not h['expires'] or h['expires'] > now],
    }


def new_session(uid, device):
    token = secrets.token_urlsafe(32)
    t = int(time.time() * 1000)
    db().execute('INSERT INTO sessions(id, token_hash, user, device, created, last_seen) VALUES(?,?,?,?,?,?)',
                 (new_id(), token_hash(token), uid, str(device or 'Устройство')[:80], t, t))
    return token


# ---------- бекъпи ----------

def json_backups():
    return sorted(glob.glob(os.path.join(BACKUP_DIR, 'finance-*.json')))


def prune_json_backups():
    files = json_backups()
    keep = set(files[-KEEP_LAST:])
    per_day = {}
    for f in files:
        per_day[os.path.basename(f)[8:18]] = f
    keep |= set(sorted(per_day.values())[-KEEP_DAYS:])
    for f in files:
        if f not in keep:
            os.remove(f)


def db_backup_loop():
    """Веднъж на ден копие на базата в папката с бекъпите."""
    while True:
        try:
            if os.path.exists(DB_PATH):
                day = datetime.date.today().isoformat()
                target = os.path.join(BACKUP_DIR, f'finance-db-{day}.sqlite')
                if not os.path.exists(target):
                    src = sqlite3.connect(DB_PATH)
                    dst = sqlite3.connect(target + '.tmp')
                    with dst:
                        src.backup(dst)
                    dst.close(); src.close()
                    os.replace(target + '.tmp', target)
                    for old in sorted(glob.glob(os.path.join(BACKUP_DIR, 'finance-db-*.sqlite')))[:-DB_BACKUP_DAYS]:
                        os.remove(old)
        except Exception as e:
            print('db backup failed:', e, flush=True)
        time.sleep(3600)


# ---------- HTTP ----------

class ApiError(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code, self.msg = code, msg


class H(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, fmt, *args):
        if '/api/sync' not in (args[0] if args else ''):
            super().log_message(fmt, *args)

    def reply(self, code, body, kind, extra=None):
        self.send_response(code)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def json(self, code, obj):
        self.reply(code, json.dumps(obj, ensure_ascii=False).encode(), 'application/json; charset=utf-8')

    def ip(self):
        return self.client_address[0]

    def body(self):
        size = int(self.headers.get('Content-Length', 0) or 0)
        if not 0 <= size < MAX_BODY:
            raise ApiError(413, 'Твърде голяма заявка')
        raw = self.rfile.read(size) if size else b''
        return raw

    def body_json(self):
        try:
            d = json.loads(self.body() or b'{}')
            if not isinstance(d, dict):
                raise ValueError
            return d
        except ValueError:
            raise ApiError(400, 'Невалидни данни')

    def auth(self):
        h = self.headers.get('Authorization', '')
        if not h.startswith('Bearer '):
            raise ApiError(401, 'Не си влязъл')
        row = db().execute('SELECT id, user FROM sessions WHERE token_hash=?', (token_hash(h[7:].strip()),)).fetchone()
        if not row:
            raise ApiError(401, 'Сесията е изтекла. Влез отново.')
        db().execute('UPDATE sessions SET last_seen=? WHERE id=?', (int(time.time() * 1000), row['id']))
        return row['user'], row['id']

    # ----- маршрути -----

    def do_GET(self):
        path = urllib.parse.unquote(self.path.split('?')[0])
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
        try:
            if path in ('/', '/index.html'):
                with open(index_path(), 'rb') as f:
                    return self.reply(200, f.read(), 'text/html; charset=utf-8', {'Content-Security-Policy': CSP})
            if path == '/api/web/state':
                return self.json(200, web_state_payload())
            if path == '/api/web/pending.html':
                try:
                    with open(os.path.join(WEB_DIR, 'pending.html'), 'rb') as f:
                        return self.reply(200, f.read(), 'text/plain; charset=utf-8')
                except OSError:
                    return self.reply(404, b'', 'text/plain')
            if path == '/latest':
                files = json_backups()
                if not files:
                    return self.reply(404, b'{}', 'application/json')
                with open(files[-1], 'rb') as f:
                    data = f.read()
                return self.reply(200, data, 'application/json', {'X-Stamp': os.path.basename(files[-1])[8:-5]})
            m = re.fullmatch(r'/yahoo/([A-Za-z0-9.^=-]{1,20})', path)
            if m:
                return self.yahoo(m[1])
            if path == '/api/status':
                n = db().execute('SELECT COUNT(*) FROM users').fetchone()[0]
                return self.json(200, {'setup': n > 0, 'version': 6, 'web': build_of_file(index_path()), 'webSigned': bool(approved_file()[0]),
                                       'webAuto': WEB_AUTO and not os.path.exists(os.path.join(WEB_DIR, 'off')),
                                       'webChecked': web_state['checked'], 'webResult': web_state['result']})
            if path == '/api/me':
                uid, _ = self.auth()
                return self.json(200, user_payload(uid))
            if path == '/api/invite':
                return self.invite_info(query.get('code', [''])[0])
            if path == '/api/members':
                uid, _ = self.auth()
                return self.members(uid, query.get('household', [''])[0])
            if path == '/api/brokers':
                uid, _ = self.auth()
                keys = broker_keys(uid)
                return self.json(200, {'brokers': {b: b in keys for b in BROKERS}})
            if path == '/api/brokers/holdings':
                uid, _ = self.auth()
                keys, out = broker_keys(uid), []
                for b, k in keys.items():
                    try:
                        out.append({'broker': b, 'holdings': BROKER_FETCH[b](k)})
                    except ApiError as e:
                        out.append({'broker': b, 'error': e.msg})
                    except Exception:
                        out.append({'broker': b, 'error': 'неочакван отговор'})
                return self.json(200, {'results': out})
            if path == '/api/receipt':
                uid, _ = self.auth()
                return self.receipt_get(uid, query.get('household', [''])[0], query.get('tx', [''])[0])
            if path == '/api/preview':
                uid, _ = self.auth()
                return self.preview(uid, query.get('household', [''])[0], query.get('user', [''])[0])
            if path == '/api/sessions':
                uid, sid = self.auth()
                rows = db().execute('SELECT id, device, created, last_seen FROM sessions WHERE user=? ORDER BY last_seen DESC', (uid,)).fetchall()
                return self.json(200, {'sessions': [dict(r, current=r['id'] == sid) for r in rows]})
            return self.reply(404, b'not found', 'text/plain')
        except ApiError as e:
            return self.json(e.code, {'error': e.msg})

    def do_POST(self):
        path = self.path.split('?')[0]
        try:
            if path == '/backup':
                return self.json_backup()
            routes = {
                '/api/setup': self.api_setup, '/api/login': self.login, '/api/logout': self.logout,
                '/api/join': self.join, '/api/invite': self.create_invite, '/api/sync': self.sync,
                '/api/members/update': self.member_update, '/api/members/remove': self.member_remove,
                '/api/sessions/revoke': self.session_revoke, '/api/password': self.password,
                '/api/household/rename': self.household_rename, '/api/profile': self.profile,
                '/api/receipt': self.receipt_put, '/api/receipt/delete': self.receipt_delete,
                '/api/brokers/save': self.brokers_save, '/api/brokers/remove': self.brokers_remove,
                '/api/web/register': lambda: self.json(200, web_register(self.ip(), self.body_json())),
                '/api/web/approve': lambda: self.json(200, web_approve(self.body_json())),
                '/api/web/key-request': lambda: self.json(200, web_key_request(self.body_json())),
                '/api/web/key-approve': lambda: self.json(200, web_key_approve(self.body_json())),
            }
            fn = routes.get(path)
            if not fn:
                return self.reply(404, b'not found', 'text/plain')
            return fn()
        except ApiError as e:
            return self.json(e.code, {'error': e.msg})

    # ----- стари функции -----

    def yahoo(self, sym):
        url = 'https://query1.finance.yahoo.com/v8/finance/chart/' + urllib.parse.quote(sym) + '?range=1d&interval=1d'
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=15) as r:
                return self.reply(200, r.read(), 'application/json')
        except Exception:
            return self.reply(502, b'{}', 'application/json')

    def json_backup(self):
        if self.headers.get('Content-Type') != 'application/json':
            raise ApiError(400, 'bad request')
        raw = self.body()
        try:
            d = json.loads(raw)
            assert all(k in d for k in ('wallets', 'assets', 'transactions'))
        except Exception:
            raise ApiError(400, 'bad data')
        stamp = self.headers.get('X-Stamp', '')
        if not re.fullmatch(r'\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d', stamp):
            stamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        files = json_backups()
        if files:
            with open(files[-1], 'rb') as f:
                if f.read() == raw:
                    return self.reply(200, b'ok', 'text/plain')
        name = os.path.join(BACKUP_DIR, f'finance-{stamp}.json')
        with open(name + '.tmp', 'wb') as f:
            f.write(raw)
        os.replace(name + '.tmp', name)
        prune_json_backups()
        return self.reply(200, b'ok', 'text/plain')

    # ----- акаунти -----

    def api_setup(self):
        d = self.body_json()
        name, email, pw = str(d.get('name', '')).strip()[:60], norm_email(d.get('email')), str(d.get('password', ''))
        hname = str(d.get('household', '')).strip()[:60] or 'Домакинство'
        if not name or not valid_email(email) or len(pw) < 8:
            raise ApiError(400, 'Попълни име, имейл и парола (поне 8 знака)')
        with write_lock:
            c = db()
            if c.execute('SELECT COUNT(*) FROM users').fetchone()[0]:
                raise ApiError(409, 'Вече има създаден акаунт. Влез с него.')
            uid, hid, t = new_id(), new_id(), int(time.time() * 1000)
            c.execute('BEGIN IMMEDIATE')
            c.execute('INSERT INTO users VALUES(?,?,?,?,?,?)', (uid, email, name, hash_pw(pw), COLORS[0], t))
            c.execute('INSERT INTO households VALUES(?,?,?)', (hid, hname, t))
            c.execute('INSERT INTO members VALUES(?,?,?,?,?)', (hid, uid, 'admin', None, t))
            token = new_session(uid, d.get('device'))
            c.execute('COMMIT')
        return self.json(200, {'token': token, **user_payload(uid)})

    def login(self):
        ip = self.ip()
        if too_many_fails(ip):
            raise ApiError(429, 'Твърде много опити. Опитай след 15 минути.')
        d = self.body_json()
        row = db().execute('SELECT id, pw FROM users WHERE email=?', (norm_email(d.get('email')),)).fetchone()
        if not row or not check_pw(str(d.get('password', '')), row['pw']):
            note_fail(ip)
            raise ApiError(401, 'Грешен имейл или парола')
        with write_lock:
            token = new_session(row['id'], d.get('device'))
        return self.json(200, {'token': token, **user_payload(row['id'])})

    def logout(self):
        _, sid = self.auth()
        with write_lock:
            db().execute('DELETE FROM sessions WHERE id=?', (sid,))
        return self.json(200, {'ok': True})

    def session_revoke(self):
        uid, _ = self.auth()
        d = self.body_json()
        with write_lock:
            db().execute('DELETE FROM sessions WHERE id=? AND user=?', (str(d.get('id', '')), uid))
        return self.json(200, {'ok': True})

    def password(self):
        uid, sid = self.auth()
        d = self.body_json()
        row = db().execute('SELECT pw FROM users WHERE id=?', (uid,)).fetchone()
        if not check_pw(str(d.get('old', '')), row['pw']):
            raise ApiError(401, 'Старата парола е грешна')
        if len(str(d.get('new', ''))) < 8:
            raise ApiError(400, 'Новата парола трябва да е поне 8 знака')
        with write_lock:
            db().execute('UPDATE users SET pw=? WHERE id=?', (hash_pw(str(d['new'])), uid))
            db().execute('DELETE FROM sessions WHERE user=? AND id<>?', (uid, sid))   # изхвърля другите устройства
        return self.json(200, {'ok': True})

    def profile(self):
        uid, _ = self.auth()
        d = self.body_json()
        name = str(d.get('name', '')).strip()[:60]
        if not name:
            raise ApiError(400, 'Името е празно')
        with write_lock:
            db().execute('UPDATE users SET name=? WHERE id=?', (name, uid))
        return self.json(200, user_payload(uid))

    # ----- домакинство -----

    def require_admin(self, uid, household):
        if membership(uid, household) != 'admin':
            raise ApiError(403, 'Само админ може да прави това')

    def members(self, uid, household):
        if not membership(uid, household):
            raise ApiError(403, 'Нямаш достъп до това домакинство')
        rows = db().execute('''SELECT u.id, u.name, u.email, u.color, m.role, m.expires, m.joined,
                               (SELECT MAX(last_seen) FROM sessions s WHERE s.user=u.id) AS last_seen
                               FROM members m JOIN users u ON u.id=m.user WHERE m.household=? ORDER BY m.joined''',
                            (household,)).fetchall()
        hh = db().execute('SELECT name FROM households WHERE id=?', (household,)).fetchone()
        return self.json(200, {'household': {'id': household, 'name': hh['name']}, 'members': [dict(r) for r in rows]})

    # ----- 🔑 брокери -----

    def brokers_save(self):
        uid, _ = self.auth()
        d = self.body_json()
        b = str(d.get('broker', ''))
        if b not in BROKERS:
            raise ApiError(400, 'Непознат брокер')
        k = {f: str(d.get(f, '')).strip()[:500] for f in BROKERS[b]}
        if not all(k.values()):
            raise ApiError(400, 'Попълни всички полета')
        BROKER_FETCH[b](k)            # проверка, че ключът работи, преди да го запазим
        keys = broker_keys(uid)
        keys[b] = k
        broker_save(uid, keys)
        return self.json(200, {'ok': True})

    def brokers_remove(self):
        uid, _ = self.auth()
        b = str(self.body_json().get('broker', ''))
        keys = broker_keys(uid)
        keys.pop(b, None)
        broker_save(uid, keys)
        return self.json(200, {'ok': True})

    # ----- снимки на бележки: файлове в DATA_DIR/receipts/<домакинство>/<запис>.jpg -----

    def receipt_path(self, household, tx):
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,40}', household or '') or not re.fullmatch(r'[A-Za-z0-9_-]{1,60}', tx or ''):
            raise ApiError(400, 'Невалиден запис')
        return os.path.join(DATA_DIR, 'receipts', household, tx + '.jpg')

    def receipt_allowed(self, uid, household, tx, write=False):
        role = membership(uid, household)
        if not role or (write and role == 'viewer'):
            raise ApiError(403, 'Нямаш достъп')
        row = db().execute('SELECT owner, vis, deleted FROM records WHERE household=? AND coll=? AND id=?',
                           (household, 'transactions', tx)).fetchone()
        # още несинхронизиран запис може да получи снимка; иначе трябва да го виждаш
        if row and not row['deleted'] and not can_see(row['vis'], row['owner'], uid):
            raise ApiError(403, 'Нямаш достъп до този запис')
        if not write and not row:
            raise ApiError(404, 'Няма такъв запис')

    def receipt_put(self):
        uid, _ = self.auth()
        d = self.body_json()
        hid, tx = str(d.get('household', '')), str(d.get('tx', ''))
        self.receipt_allowed(uid, hid, tx, write=True)
        try:
            raw = base64.b64decode(str(d.get('data', '')), validate=True)
        except Exception:
            raise ApiError(400, 'Невалидна снимка')
        if not raw.startswith(b'\xff\xd8') or len(raw) > 3_000_000:
            raise ApiError(400, 'Снимката трябва да е JPEG до 3 MB')
        path = self.receipt_path(hid, tx)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + '.tmp', 'wb') as f:
            f.write(raw)
        os.replace(path + '.tmp', path)
        return self.json(200, {'ok': True, 'size': len(raw)})

    def receipt_get(self, uid, household, tx):
        self.receipt_allowed(uid, household, tx)
        path = self.receipt_path(household, tx)
        if not os.path.exists(path):
            raise ApiError(404, 'Няма снимка')
        with open(path, 'rb') as f:
            return self.json(200, {'data': base64.b64encode(f.read()).decode()})

    def receipt_delete(self):
        uid, _ = self.auth()
        d = self.body_json()
        hid, tx = str(d.get('household', '')), str(d.get('tx', ''))
        self.receipt_allowed(uid, hid, tx, write=True)
        path = self.receipt_path(hid, tx)
        if os.path.exists(path):
            os.remove(path)
        return self.json(200, {'ok': True})

    def preview(self, uid, household, who):
        """Админ: какво вижда друг член (или нов член) — БЕЗ неговите лични записи."""
        self.require_admin(uid, household)
        c = db()
        if who != 'new' and not membership(who, household):
            raise ApiError(404, 'Няма такъв член')
        rows = c.execute('SELECT * FROM records WHERE household=? AND deleted=0', (household,)).fetchall()
        out, hidden = [], 0
        for r in rows:
            if who == 'new':
                ok = r['vis'] == 'household'
            else:
                ok = can_see(r['vis'], r['owner'], who)
                # неговите собствени записи — само ако и админът ги вижда (общи / споделени с него)
                if ok and r['owner'] == who and not can_see(r['vis'], r['owner'], uid):
                    ok, hidden = False, hidden + 1
            if ok:
                out.append({'coll': r['coll'], 'id': r['id'], 'data': json.loads(r['data']), 'vis': r['vis'],
                            'owner': r['owner'], 'by': r['by']})
        return self.json(200, {'records': out, 'hidden': hidden})

    def household_rename(self):
        uid, _ = self.auth()
        d = self.body_json()
        hid = str(d.get('household', ''))
        self.require_admin(uid, hid)
        name = str(d.get('name', '')).strip()[:60]
        if not name:
            raise ApiError(400, 'Името е празно')
        with write_lock:
            db().execute('UPDATE households SET name=? WHERE id=?', (name, hid))
        return self.json(200, {'ok': True})

    def create_invite(self):
        uid, _ = self.auth()
        d = self.body_json()
        hid, role = str(d.get('household', '')), str(d.get('role', 'member'))
        self.require_admin(uid, hid)
        if role not in ROLES:
            raise ApiError(400, 'Непозната роля')
        days = int(d.get('accessDays') or 0) or None
        code = secrets.token_urlsafe(8).replace('-', 'x').replace('_', 'y')
        t = int(time.time() * 1000)
        with write_lock:
            db().execute('INSERT INTO invites VALUES(?,?,?,?,?,?,?,?)', (code, hid, role, days, uid, t, int(t + 7 * 864e5), None))
        return self.json(200, {'code': code, 'expires': int(t + 7 * 864e5)})

    def invite_row(self, code):
        row = db().execute('SELECT * FROM invites WHERE code=?', (str(code)[:40],)).fetchone()
        if not row or row['used_by'] or row['expires'] < int(time.time() * 1000):
            raise ApiError(404, 'Поканата е невалидна или изтекла')
        return row

    def invite_info(self, code):
        if too_many_fails(self.ip()):
            raise ApiError(429, 'Твърде много опити')
        try:
            row = self.invite_row(code)
        except ApiError:
            note_fail(self.ip())
            raise
        hh = db().execute('SELECT name FROM households WHERE id=?', (row['household'],)).fetchone()
        return self.json(200, {'household': hh['name'], 'role': row['role']})

    def join(self):
        ip = self.ip()
        if too_many_fails(ip):
            raise ApiError(429, 'Твърде много опити. Опитай след 15 минути.')
        d = self.body_json()
        try:
            inv = self.invite_row(d.get('code'))
        except ApiError:
            note_fail(ip)
            raise
        t = int(time.time() * 1000)
        expires = t + inv['access_days'] * 864e5 if inv['access_days'] else None
        logged = self.headers.get('Authorization', '').startswith('Bearer ')
        with write_lock:
            c = db()
            if logged:
                uid, _ = self.auth()
                token = None
            else:
                name, email, pw = str(d.get('name', '')).strip()[:60], norm_email(d.get('email')), str(d.get('password', ''))
                if not name or not valid_email(email) or len(pw) < 8:
                    raise ApiError(400, 'Попълни име, имейл и парола (поне 8 знака)')
                if c.execute('SELECT 1 FROM users WHERE email=?', (email,)).fetchone():
                    raise ApiError(409, 'Този имейл вече има акаунт. Влез и въведи кода от Настройки.')
                uid = new_id()
                n = c.execute('SELECT COUNT(*) FROM users').fetchone()[0]
                c.execute('INSERT INTO users VALUES(?,?,?,?,?,?)', (uid, email, name, hash_pw(pw), COLORS[n % len(COLORS)], t))
                token = new_session(uid, d.get('device'))
            if not c.execute('SELECT 1 FROM members WHERE household=? AND user=?', (inv['household'], uid)).fetchone():
                c.execute('INSERT INTO members VALUES(?,?,?,?,?)', (inv['household'], uid, inv['role'], expires, t))
            c.execute('UPDATE invites SET used_by=? WHERE code=?', (uid, inv['code']))
        out = user_payload(uid)
        out['joined'] = inv['household']
        if token:
            out['token'] = token
        return self.json(200, out)

    def member_update(self):
        uid, _ = self.auth()
        d = self.body_json()
        hid, target, role = str(d.get('household', '')), str(d.get('user', '')), str(d.get('role', ''))
        self.require_admin(uid, hid)
        if role not in ROLES:
            raise ApiError(400, 'Непозната роля')
        if target == uid and role != 'admin':
            admins = db().execute("SELECT COUNT(*) FROM members WHERE household=? AND role='admin'", (hid,)).fetchone()[0]
            if admins <= 1:
                raise ApiError(400, 'Ти си единственият админ')
        days = int(d.get('accessDays') or 0)
        expires = int(time.time() * 1000 + days * 864e5) if days else None
        with write_lock:
            db().execute('UPDATE members SET role=?, expires=? WHERE household=? AND user=?', (role, expires, hid, target))
        return self.json(200, {'ok': True})

    def member_remove(self):
        uid, _ = self.auth()
        d = self.body_json()
        hid, target = str(d.get('household', '')), str(d.get('user', ''))
        if target != uid:
            self.require_admin(uid, hid)
        elif membership(uid, hid) == 'admin':
            admins = db().execute("SELECT COUNT(*) FROM members WHERE household=? AND role='admin'", (hid,)).fetchone()[0]
            if admins <= 1:
                raise ApiError(400, 'Ти си единственият админ')
        t = now_ms()
        with write_lock:
            c = db()
            c.execute('BEGIN IMMEDIATE')
            c.execute('DELETE FROM members WHERE household=? AND user=?', (hid, target))
            # Личните му записи в домакинството се трият (общите остават)
            c.execute("UPDATE records SET deleted=1, data=NULL, updated=? WHERE household=? AND owner=? AND vis<>'household'",
                      (t, hid, target))
            c.execute('COMMIT')
        return self.json(200, {'ok': True})

    # ----- синхронизация -----

    def sync(self):
        uid, _ = self.auth()
        d = self.body_json()
        hid = str(d.get('household', ''))
        role = membership(uid, hid)
        if not role:
            raise ApiError(403, 'Нямаш достъп до това домакинство')
        since = int(d.get('since') or 0)
        changes = d.get('changes') or []
        if not isinstance(changes, list) or len(changes) > 20000:
            raise ApiError(400, 'Невалидни промени')
        rejected = []
        if changes and role != 'viewer':
            with write_lock:
                c = db()
                c.execute('BEGIN IMMEDIATE')
                try:
                    for ch in changes:
                        if not isinstance(ch, dict):
                            continue
                        coll, rid = str(ch.get('coll', '')), str(ch.get('id', ''))
                        if coll not in COLLS or not rid or len(rid) > 120:
                            continue
                        row = c.execute('SELECT owner, vis, data, deleted FROM records WHERE household=? AND coll=? AND id=?',
                                        (hid, coll, rid)).fetchone()
                        if row and not row['deleted'] and not can_see(row['vis'], row['owner'], uid):
                            rejected.append((coll, rid))
                            continue
                        t = now_ms()
                        if ch.get('delete'):
                            if row:
                                c.execute('UPDATE records SET deleted=1, data=NULL, by=?, updated=? WHERE household=? AND coll=? AND id=?',
                                          (uid, t, hid, coll, rid))
                            continue
                        data = ch.get('data')
                        if not isinstance(data, dict):
                            continue
                        owner = row['owner'] if row and not row['deleted'] else uid
                        vis = norm_vis(ch.get('vis')) if owner == uid else row['vis']
                        # Балансите се събират (двама харчат едновременно → и двете промени остават)
                        if coll in BALANCE_COLLS and 'delta' in ch and row and not row['deleted'] and row['data']:
                            try:
                                old = json.loads(row['data'])
                                data['balance'] = round(float(old.get('balance') or 0) + float(ch['delta']), 8)
                            except (ValueError, TypeError):
                                pass
                        payload = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
                        c.execute('''INSERT INTO records(household, coll, id, owner, vis, data, by, updated, deleted)
                                     VALUES(?,?,?,?,?,?,?,?,0)
                                     ON CONFLICT(household, coll, id) DO UPDATE SET owner=excluded.owner, vis=excluded.vis,
                                     data=excluded.data, by=excluded.by, updated=excluded.updated, deleted=0''',
                                  (hid, coll, rid, owner, vis, payload, uid, t))
                    c.execute('COMMIT')
                except Exception:
                    c.execute('ROLLBACK')
                    raise
        c = db()
        rows = c.execute('SELECT * FROM records WHERE household=? AND updated>? ORDER BY updated', (hid, since)).fetchall()
        for coll, rid in rejected:   # отказаните: връщаме сървърната версия, за да се изравни устройството
            r = c.execute('SELECT * FROM records WHERE household=? AND coll=? AND id=?', (hid, coll, rid)).fetchone()
            if r and r['updated'] <= since:
                rows.append(r)
        cursor = since
        out = []
        for r in rows:
            cursor = max(cursor, r['updated'])
            if r['deleted'] or not can_see(r['vis'], r['owner'], uid):
                out.append({'coll': r['coll'], 'id': r['id'], 'deleted': 1})
            else:
                out.append({'coll': r['coll'], 'id': r['id'], 'data': json.loads(r['data']), 'vis': r['vis'],
                            'owner': r['owner'], 'by': r['by'], 'updated': r['updated']})
        return self.json(200, {'now': cursor, 'records': out, 'role': role, 'readonly': role == 'viewer' and bool(changes)})


def build_of(data):
    m = re.search(rb'name="finance-build" content="(\d{8,14})"', data or b'')
    return m[1].decode() if m else ''


def build_of_file(path):
    try:
        with open(path, 'rb') as f:
            return build_of(f.read())
    except OSError:
        return ''


# ================= 🔐 ПОДПИСАНО ТАБЛО =================
# Umbrel тегли новото табло от GitHub като „чакащо“. Телефоните получават само „одобреното“:
# подписано с ключ от Secure Enclave на доверено устройство (ECDSA P-256 / SHA-256).
# Първият ключ се регистрира с еднократен код, който показва install.sh. Следващите устройства —
# само с подпис от вече доверено. Нулиране: sudo docker exec finance python /app/server.py web-reset
WEB_MSG = b'FINANCEAPP-WEB-1\n'          # + sha256 на таблото (hex)
KEY_MSG = b'FINANCEAPP-KEY-1\n'          # + sha256 на новия публичен ключ (hex)
CODE_ABC = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'
web_lock = threading.Lock()

# --- ECDSA P-256: само проверка, на чист Python ---
_P = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF
_N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
_B = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
_G = (0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296,
      0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5)


def _on_curve(pt):
    x, y = pt
    return 0 <= x < _P and 0 <= y < _P and (y * y - (x * x * x - 3 * x + _B)) % _P == 0


def _add(a, b):
    if a is None:
        return b
    if b is None:
        return a
    if a[0] == b[0]:
        if (a[1] + b[1]) % _P == 0:
            return None
        lam = (3 * a[0] * a[0] - 3) * pow(2 * a[1], -1, _P) % _P
    else:
        lam = (b[1] - a[1]) * pow(b[0] - a[0], -1, _P) % _P
    x = (lam * lam - a[0] - b[0]) % _P
    return (x, (lam * (a[0] - x) - a[1]) % _P)


def _mul(k, pt):
    out = None
    while k:
        if k & 1:
            out = _add(out, pt)
        pt = _add(pt, pt)
        k >>= 1
    return out


def parse_pub(raw):
    """Публичен ключ X9.63 (0x04 || X || Y, 65 байта) → точка; None ако е невалиден"""
    if not isinstance(raw, (bytes, bytearray)) or len(raw) != 65 or raw[0] != 4:
        return None
    pt = (int.from_bytes(raw[1:33], 'big'), int.from_bytes(raw[33:], 'big'))
    return pt if _on_curve(pt) else None


def parse_der_sig(sig):
    """DER SEQUENCE { INTEGER r, INTEGER s } → (r, s); строго, иначе None"""
    try:
        if len(sig) < 8 or sig[0] != 0x30 or sig[1] != len(sig) - 2:
            return None
        out, i = [], 2
        for _ in range(2):
            if sig[i] != 0x02:
                return None
            ln = sig[i + 1]
            v = sig[i + 2:i + 2 + ln]
            if ln == 0 or ln > 33 or len(v) != ln or v[0] & 0x80 or (ln > 1 and v[0] == 0 and not v[1] & 0x80):
                return None
            out.append(int.from_bytes(v, 'big'))
            i += 2 + ln
        return tuple(out) if i == len(sig) else None
    except IndexError:
        return None


def ecdsa_verify(pub_raw, msg, sig_der):
    q, rs = parse_pub(pub_raw), parse_der_sig(sig_der)
    if not q or not rs:
        return False
    r, s = rs
    if not (1 <= r < _N and 1 <= s < _N):
        return False
    e = int.from_bytes(hashlib.sha256(msg).digest(), 'big')
    w = pow(s, -1, _N)
    pt = _add(_mul(e * w % _N, _G), _mul(r * w % _N, q))
    return pt is not None and pt[0] % _N == r


# --- файлове ---
def _wp(name):
    return os.path.join(WEB_DIR, name)


def _read_json(name, default):
    try:
        with open(_wp(name), encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def _write(name, data):
    os.makedirs(WEB_DIR, mode=0o700, exist_ok=True)
    tmp = _wp(name + '.tmp')
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'wb') as f:
        f.write(data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False, indent=1).encode())
    os.replace(tmp, _wp(name))


def sha_hex(data):
    return hashlib.sha256(data).hexdigest()


def version_of(data):
    m = re.search(rb'name="finance-version" content="([\d.]{1,20})"', data or b'')
    return m[1].decode() if m else ''


def version_of_file(path):
    try:
        with open(path, 'rb') as f:
            return version_of(f.read())
    except OSError:
        return ''


def web_keys():
    return _read_json('keys.json', [])


def key_fp(raw_b64):
    """Кратък отпечатък на ключа, за сравнение на екрана: XXXX-XXXX-XXXX"""
    h = sha_hex(base64.b64decode(raw_b64)).upper()
    return f'{h[:4]}-{h[4:8]}-{h[8:12]}'


def setup_code(new=False):
    """Еднократният код за първия ключ (само докато няма ключове)"""
    with web_lock:
        if web_keys():
            return ''
        code = '' if new else (_read_json('setup.json', {}) or {}).get('code', '')
        if not code:
            code = ''.join(secrets.choice(CODE_ABC) for _ in range(8))
            _write('setup.json', {'code': code, 'created': int(time.time())})
        return code


def approved_file():
    """(путь, мета) на одобреното табло, само ако файлът отговаря на подписа"""
    meta = _read_json('approved.json', None)
    if not meta:
        return None, None
    try:
        with open(_wp('approved.html'), 'rb') as f:
            data = f.read()
    except OSError:
        return None, None
    return (_wp('approved.html'), meta) if sha_hex(data) == meta.get('sha256') else (None, None)


def index_path():
    """Одобреното (подписано) табло; ако още няма — каченото с install.sh"""
    p, _ = approved_file()
    return p or os.path.join(APP_DIR, 'index.html')


def web_state_payload():
    _, ap = approved_file()
    pend = _read_json('pending.json', None)
    if pend and pend.get('build', '') <= build_of_file(index_path()):
        pend = None
    return {'keys': [{'id': k['id'], 'name': k['name'], 'key': k['key'], 'fp': key_fp(k['key']), 'added': k['added'],
                      'by': k.get('by'), 'sig': k.get('sig')} for k in web_keys()],
            'approved': ap, 'pending': pend, 'setupOpen': not web_keys(),
            'requests': [{'key': r['key'], 'name': r['name'], 'fp': key_fp(r['key']), 'at': r['at']}
                         for r in _read_json('requests.json', [])],
            'current': {'build': build_of_file(index_path()), 'version': version_of_file(index_path()), 'signed': bool(ap)}}


def web_update_once():
    """Сваля таблото от GitHub. Не го пуска — оставя го „чакащо“ за одобрение."""
    if os.path.exists(_wp('off')):
        web_state['result'] = 'изключено'
        return
    req = urllib.request.Request(WEB_URL, headers={'User-Agent': 'FinanceApp-Umbrel', 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read(8_000_001)
    if len(data) > 8_000_000 or b'FINANCE_APP' not in data or b'</html>' not in data[-200:]:
        raise ValueError('файлът не прилича на таблото')
    new, cur = build_of(data), build_of_file(index_path())
    if not new:
        raise ValueError('няма маркер за версия')
    if new <= cur:
        web_state['result'] = f'най-новото ({cur})'
        return
    with web_lock:
        old = _read_json('pending.json', None)
        if old and old.get('sha256') == sha_hex(data):
            web_state['result'] = f'чака одобрение ({new})'
            return
        _write('pending.html', data)
        _write('pending.json', {'build': new, 'version': version_of(data), 'sha256': sha_hex(data),
                                'size': len(data), 'fetched': int(time.time())})
    web_state['result'] = f'чака одобрение ({new})'
    print(f'web: ново табло {version_of(data) or new} чака одобрение', flush=True)


def _b64(d, k, size=None):
    try:
        v = base64.b64decode(str(d.get(k, '')), validate=True)
    except (ValueError, TypeError):
        raise ApiError(400, 'Невалидни данни')
    if size and len(v) > size:
        raise ApiError(400, 'Невалидни данни')
    return v


def web_register(ip, d):
    """Първи ключ: само с кода от install.sh и само докато няма ключове"""
    if too_many_fails(ip):
        raise ApiError(429, 'Твърде много опити. Опитай след 15 минути.')
    key = _b64(d, 'key', 65)
    if not parse_pub(key):
        raise ApiError(400, 'Невалиден ключ')
    name = str(d.get('name', 'iPhone'))[:40]
    with web_lock:
        if web_keys():
            raise ApiError(409, 'Вече има регистриран ключ. Добави устройството от доверено или нулирай през SSH.')
        code = (_read_json('setup.json', {}) or {}).get('code', '')
        given = re.sub(r'[^A-Z0-9]', '', str(d.get('code', '')).upper())
        if not code or not hmac.compare_digest(given, code):
            note_fail(ip)
            raise ApiError(403, 'Грешен код')
        kb = base64.b64encode(key).decode()
        _write('keys.json', [{'id': new_id(), 'name': name, 'key': kb, 'added': int(time.time())}])
        try:
            os.remove(_wp('setup.json'))
        except OSError:
            pass
    print(f'web: регистриран ключ {key_fp(kb)} ({name})', flush=True)
    return {'ok': True, 'fp': key_fp(kb)}


def _signer(d, msg):
    """Кой доверен ключ е подписал msg; иначе ApiError"""
    sig = _b64(d, 'sig', 80)
    for k in web_keys():
        if ecdsa_verify(base64.b64decode(k['key']), msg, sig):
            return k, base64.b64encode(sig).decode()
    raise ApiError(403, 'Подписът не е от доверено устройство')


def web_approve(d):
    sha = str(d.get('sha256', '')).lower()
    if not re.fullmatch(r'[0-9a-f]{64}', sha):
        raise ApiError(400, 'Невалидни данни')
    k, sig = _signer(d, WEB_MSG + sha.encode())
    with web_lock:
        try:
            with open(_wp('pending.html'), 'rb') as f:
                data = f.read()
        except OSError:
            raise ApiError(404, 'Няма чакащо табло')
        if sha_hex(data) != sha:
            raise ApiError(409, 'Чакащото табло се смени — отвори одобрението наново')
        meta = {'build': build_of(data), 'version': version_of(data), 'sha256': sha, 'sig': sig,
                'key': k['key'], 'keyName': k['name'], 'at': int(time.time())}
        _write('approved.html', data)
        _write('approved.json', meta)
        for n in ('pending.html', 'pending.json'):
            try:
                os.remove(_wp(n))
            except OSError:
                pass
    print(f"web: одобрено {meta['version'] or meta['build']} от {k['name']}", flush=True)
    return {'ok': True, 'approved': meta}


def web_key_request(d):
    """Ново устройство иска да стане доверено — чака подпис от вече доверено"""
    key = _b64(d, 'key', 65)
    if not parse_pub(key):
        raise ApiError(400, 'Невалиден ключ')
    kb = base64.b64encode(key).decode()
    with web_lock:
        if any(k['key'] == kb for k in web_keys()):
            return {'ok': True, 'trusted': True}
        reqs = [r for r in _read_json('requests.json', []) if r['key'] != kb][-4:]
        reqs.append({'key': kb, 'name': str(d.get('name', 'Устройство'))[:40], 'at': int(time.time())})
        _write('requests.json', reqs)
    return {'ok': True, 'fp': key_fp(kb)}


def web_key_approve(d):
    key = _b64(d, 'key', 65)
    kb = base64.b64encode(key).decode()
    signer, sig = _signer(d, KEY_MSG + sha_hex(key).encode())
    with web_lock:
        reqs = _read_json('requests.json', [])
        req = next((r for r in reqs if r['key'] == kb), None)
        if not req:
            raise ApiError(404, 'Няма такава заявка')
        keys = web_keys()
        if not any(k['key'] == kb for k in keys):
            keys.append({'id': new_id(), 'name': req['name'], 'key': kb, 'added': int(time.time()),
                         'by': signer['key'], 'sig': sig})
            _write('keys.json', keys)
        _write('requests.json', [r for r in reqs if r['key'] != kb])
    print(f"web: добавено устройство {req['name']} ({key_fp(kb)}) от {signer['name']}", flush=True)
    return {'ok': True}


def web_cli(cmd):
    """Команди през SSH: web-code (показва кода), web-reset (маха всички ключове и дава нов код)"""
    if cmd == 'web-reset':
        with web_lock:
            for n in ('keys.json', 'requests.json', 'setup.json'):
                try:
                    os.remove(_wp(n))
                except OSError:
                    pass
        print('🔐 Ключовете са махнати. Одобреното табло остава.')
    code = setup_code()
    if code:
        print(f'🔐 Код за защита на таблото: {code[:4]}-{code[4:]}')
        print('   Във Финанси: ☰ → 🔐 Защита на таблото → Регистрирай този iPhone')
    else:
        print('🔐 Таблото е защитено: ' + ', '.join(f"{k['name']} ({key_fp(k['key'])})" for k in web_keys()))


def web_update_loop():
    time.sleep(60)
    while True:
        try:
            web_update_once()
        except Exception as e:      # няма интернет, GitHub не отговаря и т.н. — опитваме пак след час
            web_state['result'] = f'грешка: {e}'[:200]
        web_state['checked'] = int(time.time())
        time.sleep(WEB_EVERY)


def main():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    init_db()
    code = setup_code()
    if code:
        print(f'🔐 Код за защита на таблото: {code[:4]}-{code[4:]}', flush=True)
    threading.Thread(target=db_backup_loop, daemon=True).start()
    if WEB_AUTO:
        threading.Thread(target=web_update_loop, daemon=True).start()
    print(f'FinanceApp server on :{PORT}', flush=True)
    ThreadingHTTPServer(('0.0.0.0', PORT), H).serve_forever()


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] in ('web-code', 'web-reset'):
        web_cli(sys.argv[1])
    else:
        main()
PY

sudo docker rm -f finance >/dev/null 2>&1 || true
sudo docker run -d --name finance --restart unless-stopped -p 8088:8088 \
  -v "$APP":/app:ro -v "$DATA":/data -v "$BACKUP":/backups \
  --user "$(id -u):$(id -g)" python:3-alpine python /app/server.py
# Същото като docker-compose (за Dockge/Portainer от App Store на Umbrel — те го пускат сами след всяко обновяване)
cat > "$APP/docker-compose.yml" <<YML
services:
  finance:
    image: python:3-alpine
    container_name: finance
    restart: unless-stopped
    user: "$(id -u):$(id -g)"
    ports: ["8088:8088"]
    command: python /app/server.py
    volumes:
      - $APP:/app:ro
      - $DATA:/data
      - $BACKUP:/backups
YML

# Проверка, че сървърът отговаря
for i in 1 2 3 4 5 6 7 8 9 10; do
  if curl -fs http://localhost:8088/api/status >/dev/null 2>&1; then echo "✅ Сървърът работи"; break; fi
  sleep 1
done
echo "Готово! Отвори http://umbrel.local:8088"
echo "Базата: $DATA   Бекъпи: $BACKUP"
# 🔐 update.sh е махнат: сървърът се обновява само с файлове, които си качил ти
rm -f "$APP/src/update.sh"
# Кодът за първия ключ (показва се само докато няма регистриран iPhone)
sleep 1
sudo docker exec finance python /app/server.py web-code || true
echo "Новото табло от GitHub чака твоето одобрение във Финанси (🔐 Защита на таблото)."
echo "Нулиране на ключовете: sudo docker exec finance python /app/server.py web-reset"
echo "След обновяване на umbrelOS: bash $APP/src/install.sh"
