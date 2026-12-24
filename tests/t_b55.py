# 2.55: плочки Портфолио/Договори, бързи прозорци отдолу, детайл на запис, сгънат ред тагове (2.50: избор на категория/тагове в прозорец отдолу, подкатегории като бутони, период в Дневник, дата на напомняне, цени/точка, доклад редакция
import json, os, datetime
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1;
window.webkit={messageHandlers:{finance:{postMessage:()=>{}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""

d=datetime.date.today().isoformat()
old=(datetime.date.today()-datetime.timedelta(days=400)).isoformat()
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"hiddenSecs":[],
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":800,"group":"cash"}],"pockets":[],"assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],"contracts":[],"budgets":{},
    "transactions":[{"id":"t1","type":"expense","name":"Lidl","category":"food","amount":23.5,"date":d,"walletId":"w1","tags":["Дете"]},
                    {"id":"t2","type":"expense","name":"Бензин","category":"transport","amount":50,"date":d,"walletId":"w1"},
                    {"id":"t3","type":"expense","name":"Играчки","category":"other","amount":9,"date":d,"walletId":"w1","tags":["Дете"]}]}
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal()")
    # собствена статистика
    p.evaluate("goView('stats')"); p.wait_for_timeout(400)
    p.evaluate("openCustomStat()"); p.wait_for_timeout(300)
    p.fill('#csName','Детето'); p.fill('#csTags','Дете')
    p.evaluate("saveCustomStat('')"); p.wait_for_timeout(500)
    R['tiles']=p.evaluate("[...document.querySelectorAll('#anTiles .sum-card')].map(e=>e.querySelector('.l').textContent)")
    R['val']=p.evaluate("[...document.querySelectorAll('#anTiles .sum-card')].find(e=>e.textContent.includes('Детето')).querySelector('.v').textContent")
    # подреждане: Детето първо
    p.evaluate("anEdit()"); p.wait_for_timeout(300)
    R['ov']=p.evaluate("[!!N80A, document.querySelectorAll('#anTiles .sum-card[data-id]').length]")
    p.evaluate("(()=>{const b=document.querySelector('#anTiles');[...b.querySelectorAll('.sum-card[data-id]')].reverse().forEach(c=>c.parentElement.appendChild(c))})()")
    p.evaluate("n80AEnd()"); p.wait_for_timeout(700)
    R['order']=p.evaluate("[...document.querySelectorAll('#anTiles .sum-card[data-id]')].map(e=>e.dataset.id)")
    # цял екран на собствената
    p.evaluate("document.querySelector('#anTiles .sum-card[data-id^=\"cs:\"]').click()"); p.wait_for_timeout(300)
    R['cs']=p.evaluate("[document.getElementById('anFull').classList.contains('on'), document.querySelectorAll('#anBody .history-row').length, document.querySelector('#anBody .st-total').textContent]")
    p.evaluate("document.querySelector('#anBody .btn-sm').click()"); p.wait_for_timeout(500)
    R['jr']=p.evaluate("[document.body.dataset.tab, document.getElementById('anFull').classList.contains('on'), document.querySelectorAll('#transactionsList .tx-row').length]")
    # от Статистика към Дневник
    p.evaluate("goView('stats')"); p.wait_for_timeout(300)
    p.evaluate("anOpen('sec-stats')"); p.wait_for_timeout(500)
    p.evaluate("document.querySelector('#anBody .st-cat > summary').click()"); p.wait_for_timeout(200)
    p.evaluate("document.querySelector('#anBody [data-st-go]').click()"); p.wait_for_timeout(500)
    R['go']=p.evaluate("[document.body.dataset.tab, TXF.cat, !!TXRANGE, document.querySelectorAll('#transactionsList .tx-row').length]")
    R['drawer']=p.evaluate("(()=>{openDrawer();return [...document.querySelectorAll('#drBody .dr-item')].map(b=>b.innerText.replace(/\\s+/g,' ').trim()).filter(x=>/Автомоб|Любим/.test(x)).length})()")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert any('Детето' in x for x in R['tiles']) and any('Моите статистики' in x for x in R['tiles']),R
assert '32,50' in R['val'],R
assert R['ov']==[True,R['ov'][1]] and R['ov'][1]>=2,R
assert R['order'][0].startswith('cs:'),R
assert R['cs'][0] and R['cs'][1]==2 and '32' in R['cs'][2],R
assert R['jr'][1] is False and R['jr'][2]==2,R
assert R['go'][1].startswith('expense:') and R['go'][2] and R['go'][3]>=1,R
assert R['drawer']<=2,R   # 2.57: Коли и Любимци са отново бутони в новото меню
assert not errs,errs
print('OK t_b55')
