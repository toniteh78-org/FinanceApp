# Временна диагностика: таблото в истински iPhone симулатор, с измислени данни; мери ширината във времето
import http.server, json, os, pathlib, re, subprocess, sys, threading, time
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'tools')); import test_page
test_page.build('/tmp/site'); subprocess.run([sys.executable, str(R / 'tools/guard.py'), '--embed', '/tmp/site'], check=True)
H = open('/tmp/site/index.html', encoding='utf-8').read(); H = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>', '', H)
PRE = """<script>try{localStorage.clear();localStorage.setItem('finance_a11y',JSON.stringify({text:0,hc:false,tap:false,zoom:%ZOOM%}))}catch(e){}
window.__D=[];(()=>{let w='';const T0=performance.now();const r=e=>{const b=document.querySelector(e);if(!b)return null;const q=b.getBoundingClientRect();return [Math.round(q.left),Math.round(q.right)]};
const m=()=>{const a=document.querySelector('.app');return JSON.stringify({z:document.documentElement.style.getPropertyValue('--uiz'),iw:innerWidth,vv:Math.round(visualViewport.width),sw:document.documentElement.scrollWidth,sx:Math.round(scrollX),body:r('body'),app:r('.app'),hh:r('.n59-hh'),boot:document.documentElement.classList.contains('n78-boot')})};
window.__log=n=>{const s=m();if(s!==w||n){w=s;__D.push([Math.round(performance.now()-T0),n||'',JSON.parse(s)])}};
const k=()=>{if(document.body)__log();requestAnimationFrame(k)};requestAnimationFrame(k);
setTimeout(()=>{__log('преди');const a=document.querySelector('.app');a.style.display='none';a.offsetHeight;a.style.display='';__log('след пълно преподреждане');
 const wide=[...document.querySelectorAll('.app *')].filter(e=>e.offsetParent&&e.getBoundingClientRect().right>innerWidth+1).slice(0,14).map(e=>e.tagName+'.'+String(e.className).slice(0,40)+' '+r2(e));
 render();__log('след render');fetch('/log?v=%NAME%',{method:'POST',body:JSON.stringify({ua:navigator.userAgent,D:__D,wide})})},6000);
const r2=e=>{const q=e.getBoundingClientRect();return Math.round(q.left)+'-'+Math.round(q.right)}})()</script>"""
FIX = """<style>.app{zoom:%Z%}</style><script>document.documentElement.style.setProperty('--uiz','%Z%')</script>"""
def page(name):
    zoom = '100' if name == 'z100' else '110'
    h = H.replace('<head>', '<head>' + PRE.replace('%ZOOM%', zoom).replace('%NAME%', name), 1)
    if name == 'early': h = h.replace("window.BOOT78 = ", "document.documentElement.style.setProperty('--uiz','1.1');\nwindow.BOOT78 = ", 1)
    return h.encode()
GOT = {}
class S(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        p = s.path.split('?')[0].strip('/')
        if p in ('now', 'z100', 'early'): b, t = page(p), 'text/html; charset=utf-8'
        elif (pathlib.Path('/tmp/site') / p).is_file() and p: b, t = (pathlib.Path('/tmp/site') / p).read_bytes(), 'text/javascript' if p.endswith('.js') else 'application/octet-stream'
        else: s.send_response(404); s.end_headers(); return
        s.send_response(200); s.send_header('Content-Type', t); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_POST(s):
        d = json.loads(s.rfile.read(int(s.headers['Content-Length']))); GOT[s.path.split('v=')[1]] = d; s.send_response(204); s.end_headers()
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8765), S); threading.Thread(target=srv.serve_forever, daemon=True).start()
PW = '--pw' in sys.argv
if not PW:
    L = json.loads(subprocess.check_output(['xcrun', 'simctl', 'list', 'devices', 'available', '-j']))['devices']
    dev = [(rt, d) for rt, ds in L.items() if 'iOS' in rt for d in ds if 'iPhone' in d['name']]; rt, d = dev[-1]
    for a, b in dev:
        if re.search(r'mini|SE|16e|iPhone 1[67]$', b['name']): rt, d = a, b
    print('СИМУЛАТОР', rt, d['name'], flush=True); u = d['udid']
    subprocess.run(['xcrun', 'simctl', 'boot', u]); subprocess.run(['xcrun', 'simctl', 'bootstatus', u, '-b'], stdout=subprocess.DEVNULL, timeout=600)
else:
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start(); br = pw.webkit.launch(); print('WEBKIT', br.version)
os.makedirs('/tmp/shots', exist_ok=True)
for n in ('z100', 'now', 'early'):
    if PW:
        pg = br.new_context(viewport={'width': 375, 'height': 762}, device_scale_factor=3, is_mobile=True, has_touch=True, locale='bg-BG').new_page(); pg.goto(f'http://127.0.0.1:8765/{n}'); pg.wait_for_timeout(9000)
    else: subprocess.run(['xcrun', 'simctl', 'openurl', u, f'http://127.0.0.1:8765/{n}'])
    for i in range(90):
        time.sleep(1)
        if n in GOT: break
    if not PW: subprocess.run(['xcrun', 'simctl', 'io', u, 'screenshot', f'/tmp/shots/{n}.png'])
    g = GOT.get(n); print('=====', n, (g or {}).get('ua', 'НЯМА ОТГОВОР'))
    for x in (g or {}).get('D', []): print(json.dumps(x, ensure_ascii=False))
    print('извън екрана:', (g or {}).get('wide')); sys.stdout.flush()
