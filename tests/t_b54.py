# 2.54: плочки Портфолио/Договори, бързи прозорци отдолу, детайл на запис, сгънат ред тагове (2.50: избор на категория/тагове в прозорец отдолу, подкатегории като бутони, период в Дневник, дата на напомняне, цени/точка, доклад редакция
import json, os, datetime
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1;
window.webkit={messageHandlers:{finance:{postMessage:()=>{}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""

d=datetime.date.today().isoformat()
old=(datetime.date.today()-datetime.timedelta(days=400)).isoformat()
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"hiddenSecs":[],
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":800,"group":"cash"},{"id":"w2","name":"Стара","icon":"🏦","balance":5,"group":"bank"}],"pockets":[],"assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],"contracts":[],"budgets":{},
    "transactions":[{"id":"t1","type":"expense","name":"Lidl","category":"food","amount":23.5,"date":d,"walletId":"w1","tags":["Lidl"]},
                    {"id":"t2","type":"expense","name":"Бензин","category":"transport","amount":50,"date":d,"walletId":"w1"},
                    {"id":"t3","type":"expense","name":"Старо","category":"health","amount":9,"date":old,"walletId":"w2"}]}
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal()")
    # Анализ: плочки като в Накратко, цял екран
    p.evaluate("goView('stats')"); p.wait_for_timeout(500)
    R['tiles']=p.evaluate("[document.querySelectorAll('#anTiles .sum-card').length, [...document.querySelectorAll('section.an-src')].filter(e=>getComputedStyle(e).display!=='none').length]")
    R['tile0']=p.evaluate("document.querySelector('#anTiles .sum-card[data-id=\"sec-stats\"] .l').textContent")
    p.evaluate("document.querySelector('#anTiles .sum-card[data-id=\"sec-stats\"]').click()"); p.wait_for_timeout(400)
    R['open']=p.evaluate("[document.getElementById('anFull').classList.contains('on'), !!document.querySelector('#anBody #statsBox .seg'), getComputedStyle(document.getElementById('sec-stats')).display]")
    p.evaluate("document.querySelector('#anBody [data-st-period=\"week\"]').click()"); p.wait_for_timeout(300)
    R['stay']=p.evaluate("[document.getElementById('anFull').classList.contains('on'), !!document.querySelector('#anBody #statsBox .st-total')]")
    p.screenshot(path='/tmp/t54_an.png')
    p.evaluate("anClose()"); p.wait_for_timeout(300)
    R['closed']=p.evaluate("[document.getElementById('anFull').classList.contains('on'), document.body.classList.contains('ov-lock'), document.getElementById('sec-stats').parentNode.id==='anBody', document.querySelectorAll('#anTiles .sum-card').length]")
    # Дневник
    p.evaluate("goView('journal')"); p.wait_for_timeout(500)
    R['btns']=p.evaluate("[document.getElementById('txCatBtn2').textContent.trim(), document.getElementById('txWalBtn').textContent.trim()]")
    p.evaluate("openTxFilter('cat')"); p.wait_for_timeout(300)
    R['cats']=p.evaluate("[...document.querySelectorAll('#shBody .tf-row .tf-n>span, #shBody .ctile .ct-n')].map(e=>e.textContent)")
    R['pct']=p.evaluate("[...document.querySelectorAll('#shBody .ct-p')].map(e=>e.textContent)")
    p.screenshot(path='/tmp/t54_j.png')
    p.evaluate("openTxFilter('cat')") if False else None
    p.evaluate("[...document.querySelectorAll('#shBody .ctile')].find(b=>b.textContent.includes('Транспорт')).click()"); p.wait_for_timeout(300)
    R['pick']=p.evaluate("[document.getElementById('txCatBtn2').textContent.trim(), document.querySelectorAll('#transactionsList .tx-row').length, document.getElementById('sheetRoot').classList.contains('show')]")
    p.evaluate("txFilterPick('cat','')"); p.wait_for_timeout(200)
    p.evaluate("openTxFilter('wal')"); p.wait_for_timeout(300)
    R['wals']=p.evaluate("[...document.querySelectorAll('#shBody .tf-row .tf-n>span')].map(e=>e.textContent)")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert R['tiles'][0]>=1 and R['tiles'][1]==0,R
assert R['open'][0] and R['open'][1] and R['open'][2]!='none',R
assert R['stay'][0] and R['stay'][1],R
assert R['closed']==[False,False,False,R['tiles'][0]],R
assert len(R['cats'])==3 and all('%' in x for x in R['pct']),R
assert R['pick'][1]==1 and not R['pick'][2],R
assert len(R['wals'])==2 and not any('Стара' in x for x in R['wals']),R
assert not errs,errs
print('OK t_b54')
