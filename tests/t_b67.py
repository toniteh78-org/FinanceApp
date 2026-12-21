# 2.67: синхрон с Umbrel — истинският umbrel/server.py, браузър + „телефон“ (мостовете са заместени).
import json, os, sys, subprocess, socket, tempfile, time, shutil, urllib.request
from playwright.sync_api import sync_playwright
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
s=socket.socket(); s.bind(('127.0.0.1',0)); port=s.getsockname()[1]; s.close()
data=tempfile.mkdtemp(); U='http://127.0.0.1:%d'%port
srv=subprocess.Popen([sys.executable,os.path.join(ROOT,'umbrel','server.py')],env={**os.environ,'PORT':str(port),'DATA_DIR':data,'WWW_DIR':os.path.join(ROOT,'FinanceApp','Web')})
for _ in range(50):
    try: urllib.request.urlopen(U+'/api/claim'); break
    except Exception: time.sleep(0.1)
def http(method,path,headers={},body=None):
    try:
        r=urllib.request.urlopen(urllib.request.Request(U+path,data=body.encode() if body else None,method=method,headers=headers)); return r.status,r.read().decode()
    except urllib.error.HTTPError as e: return e.code,e.read().decode()
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
PHONE="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.__code=localStorage.getItem('__kc')||'';
window.webkit={messageHandlers:{finance:{postMessage:()=>{}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})},
 qrscan:{postMessage:async()=>({text:window.__scan})},
 umbrel:{postMessage:async m=>{ if(m.action==='load')return{code:localStorage.getItem('__kc')||''}; if(m.action==='save'){localStorage.setItem('__kc',m.code);return{}} if(m.action==='forget'){localStorage.removeItem('__kc');return{}}
   return await window.__req(m.method,m.query,m.body,(localStorage.getItem('__kc')||'').split('|')[3]) }}}};"""
st={"version":16,"consent":{"v":"L1","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"budgets":{},
    "wallets":[{"id":"w1","name":"Банка","icon":"🏦","balance":8000,"group":"bank"}],"pockets":[],"assets":[],"assetTxs":[],"history":[],
    "recurring":[],"wishlist":[],"contracts":[],"transactions":[{"id":"t%d"%i,"type":"expense","amount":i+1,"date":"2026-12-01","walletId":"w1","category":"food","tags":[]} for i in range(30)]}
bad=[]
def check(c,msg):
    if not c: bad.append(msg)
def block(r):
    u=r.request.url
    if u.startswith(U):
        if r.request.resource_type=='document':
            resp=r.fetch(); b=resp.text().replace(' crossorigin="anonymous"','')
            import re; return r.fulfill(response=resp,body=re.sub(r'\s+integrity="[^"]*"','',b))
        return r.continue_()
    if 'chart' in u.lower(): return r.fulfill(body=STUB,content_type='application/javascript')
    return r.abort()
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(); errs=[]
    def page(phone):
        p=br.new_context(viewport={'width':390,'height':844}).new_page()
        p.on('pageerror',lambda e: errs.append(str(e)[:300])); p.on('dialog',lambda d: d.accept())
        if phone:
            p.expose_function('__req',lambda m,q,b,t: dict(zip(('status','text'),http(m,'/api/data'+q,{'X-Token':t or '',**({'Content-Type':'application/json'} if b else {})},b or None))))
            p.add_init_script(PHONE)
        p.route('**/*',block); p.goto(U); p.wait_for_timeout(500); return p
    web=page(False); web.evaluate("localStorage.setItem('finance_lang','bg')"); web.reload(); web.wait_for_timeout(1200)
    web.evaluate("MODAL_LOCK=false;closeModal()"); web.evaluate("openUmbrel()"); web.wait_for_timeout(2500)
    code=web.evaluate("localStorage.getItem('finance_umbrel_conn')")
    check(code and code.startswith('FINUMB1|'+U+'|'),'няма код: %s'%code)
    check(web.evaluate("!!document.querySelector('#ubBox svg')"),'няма QR')
    check(not os.path.exists(os.path.join(data,'vault.json')),'празният браузър напълни Umbrel')
    if '--shot' in sys.argv: web.screenshot(path='/tmp/ub_web.png')
    ph=page(True); ph.evaluate("st=>{localStorage.setItem('finance_lang','bg');localStorage.setItem('finance_dashboard_v16',JSON.stringify(st))}",st); ph.reload(); ph.wait_for_timeout(1500)
    ph.evaluate("MODAL_LOCK=false;closeModal()"); ph.evaluate("openUmbrel()"); ph.wait_for_timeout(400)
    ph.evaluate("c=>{window.__scan=c}",code); ph.evaluate("ubScan()"); ph.wait_for_timeout(1500)
    n=lambda p: p.evaluate("[loadState().transactions.length, loadState().wallets.length, Number(loadState().wallets[0]?.balance)]")
    check(n(ph)==[30,1,8000],'телефонът се промени при свързване: %s'%n(ph))
    check(os.path.exists(os.path.join(data,'vault.json')),'телефонът не записа')
    check('Банка' not in open(os.path.join(data,'vault.json'),encoding='utf-8').read(),'данните не са шифровани')
    web.evaluate("ubSync(true)"); web.wait_for_timeout(1500)
    check(n(web)==[30,1,8000],'браузърът не получи данните: %s'%n(web))
    web.evaluate("(()=>{const s=loadState();s.transactions.push({id:'web1',type:'expense',amount:5,date:'2026-12-02',walletId:'w1',category:'food',tags:[]});saveState(s);render()})()"); web.wait_for_timeout(3800)
    ph.evaluate("ubSync(true)"); ph.wait_for_timeout(1500)
    check(n(ph)[0]==31,'записът от Umbrel не стигна: %s'%n(ph))
    ph.evaluate("(()=>{const s=loadState();s.transactions=s.transactions.filter(t=>t.id!=='t0');saveState(s);render()})()"); ph.wait_for_timeout(3800)
    web.evaluate("ubSync(true)"); web.wait_for_timeout(1500)
    check(n(web)[0]==30 and n(ph)[0]==30,'изтриването не стигна: %s %s'%(n(web),n(ph)))
    check(n(ph)[1]==1 and n(web)[1]==1,'двойни сметки')
    web.reload(); web.wait_for_timeout(3000); check(n(web)[0]==30,'след презареждане: %s'%n(web))
    check(http('GET','/api/data')[0]==401,'без жетон минава')
    check(http('GET','/api/data',{'X-Token':'0'*32})[0]==401,'грешен жетон минава')
    check(http('PUT','/api/data',{'X-Token':code.split('|')[3],'Content-Type':'application/json'},'{"v":0,"blob":"x"}')[0]==409,'стара версия презаписва')
    check(not errs,'грешки: %s'%errs[:3])
    br.close()
finally:
    srv.kill(); shutil.rmtree(data,ignore_errors=True)
print(json.dumps(bad,ensure_ascii=False)); sys.exit(1 if bad else 0)
