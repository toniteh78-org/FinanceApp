# 2.56: плочки в Пари, календар, портфолио, сатоши, меню, настройки, тагове, QR, часовник, прищипване: бърз запис, Внимание, умно търсене, категории, семейство, известия: плочки Портфолио/Договори, бързи прозорци отдолу, детайл на запис, сгънат ред тагове (2.50: избор на категория/тагове в прозорец отдолу, подкатегории като бутони, период в Дневник, дата на напомняне, цени/точка, доклад редакция
import json, os, datetime
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1;
window.webkit={messageHandlers:{finance:{postMessage:()=>{}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""

d=datetime.date.today().isoformat()
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"hiddenSecs":[],
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":800,"group":"cash"},{"id":"w2","name":"Revolut","icon":"💳","balance":300,"group":"bank"}],"pockets":[],
    "assets":[{"id":"a1","name":"Bitcoin","type":"crypto","symbol":"BTC","currentPrice":60000}],
    "assetTxs":[{"id":"x1","assetId":"a1","type":"buy","date":d,"qty":0.01,"price":50000,"walletId":"w1"}],
    "history":[{"date":(datetime.date.today()-datetime.timedelta(days=28)).isoformat(),"netWorth":1500,"invest":500,"cash":1000,"months":3}],"recurring":[],"wishlist":[{"id":"wi1","name":"Телефон","priceEur":900}],"contracts":[],
    "budgets":{"food":{"amount":200,"period":"monthly"},"transport":{"amount":100,"period":"monthly"}},
    "transactions":[{"id":"t%d"%i,"type":"expense","name":"Netto","category":"food","amount":10+i,"date":d,"walletId":"w1"} for i in range(3)]+[{"id":"t9","type":"expense","name":"Shell","category":"transport","amount":40,"date":d,"walletId":"w1","tags":["Shell"]}]}
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e)+' | '+(e.stack or '')[:400])); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal()")
    R['viewport']=p.evaluate("document.querySelector('meta[name=viewport]').content")
    p.evaluate("goView('money');n73Open('wallets')"); p.wait_for_timeout(400)
    R['wtiles']=p.evaluate("[document.querySelectorAll('#walletsList .mtile').length, document.querySelectorAll('#budgetsList .mtile[data-id]').length, getComputedStyle(document.querySelector('#walletsList .n73-list')).display]")
    p.evaluate("arrangeFor('sec-wallets')"); p.wait_for_timeout(300)
    R['jiggle']=p.evaluate("[document.querySelectorAll('#ovBody .ov-tile').length, getComputedStyle(document.querySelector('#ovBody .ov-tile')).animationName]")
    p.evaluate("ovClose()"); p.wait_for_timeout(200)
    p.evaluate("goView('journal')"); p.wait_for_timeout(400)
    R['cal']=p.evaluate("[document.querySelectorAll('#transactionsList .tc-d').length, document.querySelectorAll('#transactionsList .tc-f').length, !!document.querySelector('.tc-max')]")
    p.screenshot(path='/tmp/t56_j.png')
    p.evaluate("document.querySelector('.tc-d.tc-today').click()"); p.wait_for_timeout(300)
    R['calday']=p.evaluate("[TXRANGE&&TXRANGE.from, document.querySelectorAll('#transactionsList .tx-row').length]")
    p.evaluate("goView('invest')"); p.wait_for_timeout(400)
    R['pf']=p.evaluate("[!!document.querySelector('.pf-hero b'), document.querySelectorAll('.pf-seg button').length, !!document.querySelector('.pf-line')]")
    p.screenshot(path='/tmp/t56_pf.png')
    p.evaluate("goView('bitcoin')"); p.wait_for_timeout(400)
    R['sats']=p.evaluate("[document.querySelector('.sats-hero b').textContent, document.querySelectorAll('#wishlistContainer .mtile').length]")
    p.evaluate("satsBuys(false)"); p.wait_for_timeout(200)
    R['sats2']=p.evaluate("document.querySelectorAll('#wishlistContainer .mtile').length")
    p.evaluate("openDrawer()"); p.wait_for_timeout(300)
    R['menu']=p.evaluate("[...document.querySelectorAll('#drBody .dr-hd')].map(e=>e.textContent)")
    p.evaluate("closeDrawer();openSettings()"); p.wait_for_timeout(300)
    R['cc']=p.evaluate("document.querySelectorAll('.cc-grid .cc-t').length")
    p.evaluate("closeModal();openCatManager('tags')"); p.wait_for_timeout(300)
    R['tags']=p.evaluate("[document.querySelectorAll('.tag-cloud .tg-c').length, (document.querySelector('.tag-sug b')||{}).textContent||'']")
    p.evaluate("tagBulk('Netto')"); p.wait_for_timeout(300)
    R['bulk']=p.evaluate("loadState().transactions.filter(t=>(t.tags||[]).includes('Netto')).length")
    p.evaluate("closeModal()")
    R['qr']=p.evaluate("(()=>{const m=qrMatrix('FINFAM1;ABCD-EFGH;m1;Вкъщи');return [m.length, qrSvg('x').startsWith('<svg')]})()")
    n0=p.evaluate("loadState().transactions.length")
    p.evaluate("appWatchAdd({amount:7.5,cat:'food',type:'expense',wallet:loadState().wallets[0].id})"); p.wait_for_timeout(400)
    R['watch']=p.evaluate("(n0=>{const s=loadState();const t=s.transactions[s.transactions.length-1];return [s.transactions.length-n0,t.amount,t.category,document.getElementById('modal').classList.contains('show')]})(%d)"%n0)
    p.evaluate("appPinch(1.3,'start');appPinch(1.3,'end')"); p.wait_for_timeout(200)
    R['pinch']=p.evaluate("[getComputedStyle(document.documentElement).getPropertyValue('--uiz').trim(), JSON.parse(localStorage.getItem('finance_a11y')).zoom]")
    p.evaluate("appNotifGo('add:expense:food')"); p.wait_for_timeout(800)
    R['wadd']=p.evaluate("[!!document.getElementById('n80'), document.getElementById('txCategory').value, document.getElementById('sheetRoot')?.className]")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert 'user-scalable=no' in R['viewport'],R
assert R['wtiles'][0]==2 and R['wtiles'][1]==2 and R['wtiles'][2]=='flex',R
assert R['jiggle'][0]==2 and R['jiggle'][1]=='sumWiggle',R
assert R['cal'][0]>=28 and R['cal'][1]>=1 and R['cal'][2],R
assert R['calday'][0]==d and R['calday'][1]>=4,R
assert R['pf']==[True,4,True],R
assert R['sats'][0].replace('.','').replace(' ','').replace('\u202f','')=='1000000',R
assert R['sats'][1]>=1 and R['sats2']==0,R
assert len(R['menu'])>=1,R   # 2.57: 9 бутона + „Още“
assert R['cc']==4,R
assert R['tags'][0]>=1,R
assert R['qr'][0]>=21 and R['qr'][1],R
assert R['watch'][0]==1 and R['watch'][1]==7.5 and R['watch'][2]=='food' and not R['watch'][3],R
assert R['pinch'][1]==130,R
assert R['wadd'][:2]==[True,'food'],R
assert not errs,errs
print('OK t_b56')
