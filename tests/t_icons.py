# 2.34: икони (3 стила), търсене горе, търсене в теста, подредени редове в Дневника
import json, os
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1; window.__msgs=[];
window.webkit={messageHandlers:{finance:{postMessage:m=>window.__msgs.push(m)}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"budgets":{},
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":800,"group":"cash"}],"pockets":[],"assets":[],"assetTxs":[],"history":[],
    "recurring":[],"wishlist":[],"contracts":[],
    "transactions":[{"id":"t1","type":"expense","amount":89.9,"date":"2026-12-05","walletId":"w1","category":"transport","name":"Смяна на масло","tags":["Werkstatt Miete","Reparatur"]},
                    {"id":"t2","type":"expense","amount":12.5,"date":"2026-12-04","walletId":"w1","category":"food","name":"","tags":["Lidl"]}]}
R={}; bad=[]
with sync_playwright() as pw:
    br=pw.chromium.launch(); ctx=br.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    p=ctx.new_page(); errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.dismiss())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal()")
    R['title']=p.evaluate("document.querySelector('header h1').innerText.replace('☰','').trim()")
    R['logo']=p.evaluate("document.querySelector('header h1 .n92-lg .a91-s_wal')?'logo':''")
    R['search btn']=p.evaluate("(()=>{const b=document.querySelector('#bellBtn'); return !!(b && b.offsetWidth>30)})()")   # 2.59: горе са известията и „+“, търсенето е в менюто
    R['gear']=p.evaluate("document.querySelector('#settingsBtn .a91-s_gear')?'gear':''")
    R['h2 icon']=p.evaluate("!!document.querySelector('#sec-transactions .section-head h2 .ico, .section-head h2 .ico')")
    # търсене
    p.evaluate("openSearch()"); p.wait_for_timeout(200)
    p.fill('#gsQ','lidl'); p.wait_for_timeout(150)
    R['search lidl']=p.evaluate("document.getElementById('gsRes').innerText.includes('Lidl')")
    p.fill('#gsQ','бюдж'); p.wait_for_timeout(150)
    R['search place']=p.evaluate("document.getElementById('gsRes').innerText.includes('Бюджети')")
    p.fill('#gsQ','89'); p.wait_for_timeout(150)
    R['search amount']=p.evaluate("document.getElementById('gsRes').innerText.includes('Смяна на масло')")
    p.evaluate("closeModal()")
    # стил на иконите
    p.evaluate("openSettings()"); p.wait_for_timeout(200)
    R['settings icons']=p.evaluate("document.querySelectorAll('#modal .set-item .a91').length>5")
    p.evaluate("setIconPref('finance_icons','line')"); R['style line']=p.evaluate("document.documentElement.dataset.icons")
    p.evaluate("setIconPref('finance_search','icon')"); R['search icon']=p.evaluate("getComputedStyle(document.querySelector('#searchBtn .sb-t')).display")
    p.evaluate("setIconPref('finance_icons','glass');setIconPref('finance_search','pill');closeModal()")
    # тест: търсене
    p.evaluate("closeModal()")
    # редовете в Дневника: името не се троши, сумата и бутоните са вдясно
    p.evaluate("appShowTab && appShowTab('journal')"); p.wait_for_timeout(300)
    p.evaluate("document.querySelectorAll('#sec-transactions details.grp').forEach(d=>d.open=true)"); p.wait_for_timeout(100)
    m=p.evaluate("""(()=>{const r=[...document.querySelectorAll('#sec-transactions .tx-row')].find(x=>x.innerText.includes('Смяна на масло')); if(!r) return null;
      const row=r.getBoundingClientRect(), info=r.querySelector('.tx-desc').getBoundingClientRect(), right=r.querySelector('.tx-amount').getBoundingClientRect();
      const t=document.createRange(); const desc=r.querySelector('.tx-desc'); const tn=[...desc.childNodes].find(n=>n.nodeType===3&&n.nodeValue.includes('масло'));
      let lines=0; if(tn){t.selectNodeContents(tn); lines=new Set([...t.getClientRects()].map(x=>Math.round(x.top))).size;}
      return {infoW:Math.round(info.width), rightEdge:Math.round(row.right-right.right), titleLines:lines};})()""")
    R['row']=m
    if not m or m['titleLines']>1 or m['infoW']<150 or m['rightEdge']>14: bad.append(f'ред в Дневника: {m}')
    p.screenshot(path='/tmp/t_icons.png')
    if errs: bad.append(f'грешки: {errs[:3]}')
    br.close()
exp={'title':'Финанси','logo':'logo','search btn':True,'gear':'gear','h2 icon':True,'search lidl':True,'search place':True,'search amount':True,
     'settings icons':True,'style line':'line','search icon':'none'}
for k,v in exp.items():
    if R.get(k)!=v: bad.append(f'{k}: {R.get(k)!r} ≠ {v!r}')
print(json.dumps(R,ensure_ascii=False))
print('\n'.join(bad) if bad else 'OK')
raise SystemExit(1 if bad else 0)
