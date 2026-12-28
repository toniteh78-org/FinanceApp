# 2.51: плочки Портфолио/Договори, бързи прозорци отдолу, детайл на запис, сгънат ред тагове (2.50: избор на категория/тагове в прозорец отдолу, подкатегории като бутони, период в Дневник, дата на напомняне, цени/точка, доклад редакция
import json, os, datetime
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1;
window.webkit={messageHandlers:{finance:{postMessage:()=>{}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""

d=datetime.date.today().isoformat()
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"hiddenSecs":[],
    "budgets":{"food":{"amount":100,"period":"monthly"}},
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":800,"group":"cash"}],"pockets":[],
    "assets":[{"id":"a1","name":"Bitcoin","type":"crypto","symbol":"BTC","currentPrice":6400},{"id":"a2","name":"Ethereum","type":"crypto","symbol":"ETH","currentPrice":300}],
    "assetTxs":[{"id":"x1","assetId":"a1","type":"buy","date":d,"qty":1,"price":6000,"walletId":"w1"},{"id":"x2","assetId":"a2","type":"buy","date":d,"qty":2,"price":250,"walletId":"w1"}],
    "history":[],"recurring":[],"wishlist":[],
    "contracts":[{"id":"k1","name":"Интернет","category":"bills","amount":30,"period":"monthly","day":5,"walletId":"w1","active":True,"start":d},{"id":"k2","name":"Ток","category":"housing","amount":60,"period":"monthly","day":9,"walletId":"w1","active":True,"start":d}],
    "transactions":[{"id":"t1","type":"expense","name":"Lidl","category":"food","amount":23.5,"date":d,"walletId":"w1","tags":["Lidl"],"note":"бележка"}]}
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal();goView('invest')"); p.wait_for_timeout(400)
    p.evaluate("document.querySelectorAll('#assetsList details.grp').forEach(d=>d.open=true)"); p.wait_for_timeout(200)
    R['assets']=p.evaluate("[document.querySelectorAll('#assetsList .asset-card').length, getComputedStyle(document.querySelector('#assetsList details.grp')).display, Math.round(document.querySelector('#assetsList .asset-card').getBoundingClientRect().width)]")
    p.evaluate("goView('money')"); p.wait_for_timeout(300)
    R['ct']=p.evaluate("[document.querySelectorAll('#contractsBox .g7').length, getComputedStyle(document.querySelector('.g7 .top')).display, Math.round(document.querySelector('#contractsBox .g7').getBoundingClientRect().width)]")
    p.evaluate("openBudgetsSheet()"); p.wait_for_timeout(300)
    R['bud']=p.evaluate("[document.getElementById('sheetRoot').classList.contains('show'), document.querySelectorAll('#shBody .n57-btile').length]")
    p.evaluate("closeSheet(); openNextDue()"); p.wait_for_timeout(300)
    R['next']=p.evaluate("[document.getElementById('sheetRoot').classList.contains('show'), document.querySelectorAll('#shBody .set-item').length]")
    p.evaluate("closeSheet(); openDebtsSheet()"); p.wait_for_timeout(300)
    R['debt']=p.evaluate("document.getElementById('sheetRoot').classList.contains('show')")
    p.evaluate("localStorage.setItem('finance_collapsed', JSON.stringify(['sec-assets','sec-transactions']))")
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal();goView('invest')"); p.wait_for_timeout(400)
    R['coll']=p.evaluate("[document.getElementById('sec-assets').classList.contains('collapsed'), Math.round(document.querySelector('#sec-assets .pf-top').getBoundingClientRect().height)]")
    p.evaluate("document.querySelector('#sec-assets .section-head h2').click()")
    R['coll2']=p.evaluate("document.getElementById('sec-assets').classList.contains('collapsed')")
    p.evaluate("goView('journal')"); p.wait_for_timeout(400)
    p.evaluate("document.querySelector('#transactionsList details.grp').open=true"); p.wait_for_timeout(200)
    p.click('#transactionsList .tx-row .tx-date'); p.wait_for_timeout(300)
    R['row']=p.evaluate("[document.getElementById('modal').classList.contains('show')&&!!document.getElementById('n80'), document.getElementById('n80').innerText.includes('Lidl')]")
    p.evaluate("closeModal(); openTxModal()"); p.wait_for_timeout(300)
    R['tag0']=p.evaluate("getComputedStyle(document.getElementById('txTagBox')).display")
    p.evaluate("tagToggle(true)"); p.wait_for_timeout(100)
    R['tag1']=p.evaluate("getComputedStyle(document.getElementById('txTagBox')).display")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert R['assets'][0]==2 and R['assets'][1]=='grid' and R['assets'][2]<190,R
assert R['ct'][0]>=1 and R['ct'][1]=='flex',R   # 2.97: групи на цял ред вместо малки карти
assert R['bud'][0] and R['bud'][1]==1,R
assert R['next'][0] and R['next'][1]==2,R
assert R['debt'],R
assert R['row'][0] and R['row'][1],R
assert R['tag0']=='none' and R['tag1']!='none',R
assert R['coll'][0] is False and R['coll'][1]>20 and R['coll2'] is False,R
assert not errs,errs
print('OK t_b51')
