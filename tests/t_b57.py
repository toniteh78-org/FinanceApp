# 2.57: нов облик — общ модел на прозорците (чипове, икона в заглавието), бюджети с пръстени, страница на сметка,
# коли/любимци със снимка, Дневник: седмица/година/ден, по-плавно подреждане, ново меню, семейство + джобни, отчет, защита, часовник с глас/сметка
import json, os, datetime
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1;
window.__msgs=[];
window.webkit={messageHandlers:{finance:{postMessage:m=>{window.__msgs.push(m)}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async(m)=>m.action==='scan'?({lines:['ODO','148 320 km']}):({ok:true})}, fsync:{postMessage:async()=>({})}}};"""
T=datetime.date.today(); d=T.isoformat()
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"hiddenSecs":[],
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":800,"group":"cash"},{"id":"w2","name":"Карта","icon":"💳","balance":300,"group":"bank"},{"id":"w3","name":"Мира","icon":"🧒","balance":40,"group":"cash"}],
    "pockets":[{"id":"p1","name":"Слушалки","icon":"🎧","target":80,"balance":46,"walletId":"w3"}],"assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],"contracts":[],
    "budgets":{"food":{"amount":200,"period":"monthly"},"transport":{"amount":100,"period":"monthly"}},
    "cars":[{"id":"c1","make":"VW","model":"Golf","color":"#6366f1","fuel":"e10"}],"carDefault":"c1",
    "pets":[{"id":"pt1","name":"Макс","species":"dog","color":"#f97316"}],"petDefault":"pt1",
    "reminders":[{"id":"r1","area":"car","ent":"c1","title":"Винетка","kind":"custom","group":"other","months":12,"last":(T-datetime.timedelta(days=340)).isoformat(),"lead":7,"on":True}],
    "family":{"name":"Нашите","members":[{"id":"m1","name":"Тони"},{"id":"m2","name":"Ани"},{"id":"m3","name":"Мира","allowW":"w3","allowAmt":10}]},
    "transactions":[{"id":"t%d"%i,"type":"expense","name":"Netto","category":"food","amount":10+i,"date":d,"walletId":"w1","_by":"m2"} for i in range(3)]
      +[{"id":"t9","type":"expense","name":"Shell","category":"transport","amount":40,"date":d,"walletId":"w2","car":{"id":"c1","km":148000,"kind":"fuel"}},
        {"id":"t10","type":"income","name":"Заплата","category":"salary","amount":2000,"date":d,"walletId":"w2"}]}
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e)+' | '+(e.stack or '')[:400])); p.on('dialog',lambda x: x.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal()")
    # общ модел: заглавие с икона (текстът остава същият), чипове вместо падащо меню
    p.evaluate("openModal('⚙️ Тест', '<div class=field><label>Период</label><select id=selX><option value=a>А</option><option value=b>Б</option></select></div>')")
    R['title']=p.evaluate("[document.getElementById('modalTitle').textContent, !!document.querySelector('#modalTitle .n57-tic')]")
    p.click('.n57-chip[data-v=b]'); R['chip']=p.evaluate("document.getElementById('selX').value")
    p.evaluate("document.getElementById('selX').value='a'"); R['chipSync']=p.evaluate("document.querySelector('.n57-chip.on').dataset.v")
    p.evaluate("closeModal(); goView('money')"); p.wait_for_timeout(400)
    R['budgets']=p.evaluate("[!!document.querySelector('#budgetsList .n57-hero'), document.querySelectorAll('#budgetsList .n74-b .n74-bar').length, !!document.querySelector('#budgetsList .n57-add')]")
    p.screenshot(path='/tmp/t57_money.png', full_page=True)
    p.evaluate("openBudgetModal()"); p.wait_for_timeout(200)
    R['bmodal']=p.evaluate("[!!document.querySelector('.n57-big #bAmount'), !!document.getElementById('bRange'), document.querySelectorAll('#modalBody .csh-cell').length]")
    p.screenshot(path='/tmp/t57_budget.png')
    p.evaluate("closeModal(); openWalletPage('w2')"); p.wait_for_timeout(200)
    R['wallet']=p.evaluate("[document.querySelectorAll('#modalBody .n57-acts4 button').length, document.querySelectorAll('#modalBody .n57-row').length]")
    p.screenshot(path='/tmp/t57_wallet.png')
    p.evaluate("closeModal(); openArea('car')"); p.wait_for_timeout(200)
    R['car']=p.evaluate("[!!document.querySelector('#anBody .y98'), document.querySelectorAll('#anBody .g98 i').length, document.querySelectorAll('#anBody .rr98').length]")
    p.screenshot(path='/tmp/t57_car.png')
    p.evaluate("n57Odo('c1')"); p.wait_for_timeout(100)
    p.evaluate("document.getElementById('odoKm').value='148500'; n57OdoSave('c1')"); p.wait_for_timeout(200)
    R['odo']=p.evaluate("carLastKm(loadState(),'c1')")
    p.evaluate("closeModal(); openArea('pet')"); p.wait_for_timeout(200)
    R['pet']=p.evaluate("!!document.querySelector('#anBody .y98')&&AN_SEC==='sec-pets'"); p.evaluate('n75Close()')
    p.evaluate("closeModal(); goView('journal')"); p.wait_for_timeout(300)
    R['jmonth']=p.evaluate("[!!document.querySelector('#n59jt .n57-seg, #transactionsList .n57-seg'), document.querySelectorAll('#transactionsList .tc-d').length]")
    p.evaluate("n57TxGo('week')"); p.wait_for_timeout(300)
    R['jweek']=p.evaluate("document.querySelectorAll('#transactionsList .n75-7 > button, #transactionsList .n57-wk > button').length")
    p.screenshot(path='/tmp/t57_week.png')
    p.evaluate("n57TxGo('year')"); p.wait_for_timeout(300)
    R['jyear']=p.evaluate("document.querySelectorAll('#transactionsList .n57-yr button').length")
    p.screenshot(path='/tmp/t57_year.png')
    p.evaluate("n57TxGo('day')"); p.wait_for_timeout(300)
    R['jday']=p.evaluate("[TXRANGE&&TXRANGE.from, !!document.querySelector('#n59jt .n57-seg button.on, #transactionsList .n57-seg button.on')]")
    p.evaluate("openDrawer()"); p.wait_for_timeout(300)
    R['drawer']=p.evaluate("[document.querySelectorAll('#drBody .dr-tile').length, [...document.querySelectorAll('#drBody .dr-item')].some(b=>b.innerText.includes('Настройки'))]")
    p.screenshot(path='/tmp/t57_menu.png')
    p.evaluate("closeDrawer(); localStorage.setItem('finance_family_me','m1'); openFamily()"); p.wait_for_timeout(300)
    R['family']=p.evaluate("[!!document.querySelector('#modalBody .n57-fam'), document.querySelectorAll('#modalBody .n57-av').length]")
    p.screenshot(path='/tmp/t57_family.png')
    p.evaluate("n57Kid('m3')"); p.wait_for_timeout(200)
    R['kid']=p.evaluate("[document.querySelector('#modalBody').innerText.includes('40'), !!document.querySelector('#modalBody .n57-ring')]")
    p.evaluate("closeModal(); openExport()"); p.wait_for_timeout(200)
    R['export']=p.evaluate("document.querySelectorAll('#modalBody .n57-fmt button').length")
    p.evaluate("n57ExCsv(); n57ExPdf()"); p.wait_for_timeout(200)
    R['exmsg']=p.evaluate("window.__msgs.filter(m=>m.type==='export'||m.type==='pdf').map(m=>m.type+':'+m.name)")
    p.evaluate("closeModal(); openPrivacy()"); p.wait_for_timeout(200)
    R['priv']=p.evaluate("document.querySelectorAll('#modalBody .n57-row').length")
    p.evaluate("closeModal(); appWatchAdd({text:'23,40 netto карта'})"); p.wait_for_timeout(300)
    R['watch']=p.evaluate("(()=>{const t=loadState().transactions.find(x=>x.amount===23.4);return t?[t.walletId,t.category]:null})()")
    p.evaluate("appWatchAdd({amount:5,cat:'food',wallet:'w1'})"); p.wait_for_timeout(300)
    R['watch2']=p.evaluate("(()=>{const t=loadState().transactions.find(x=>x.amount===5);return t?t.walletId:null})()")
    p.evaluate("goView('stats')"); p.wait_for_timeout(400)
    try:
        p.evaluate("anEdit()"); p.wait_for_timeout(300)
        R['arr']=p.evaluate("document.querySelectorAll('#ovBody .sum-card[data-id]').length")
        p.evaluate("ovClose()")
    except Exception as e: R['arr']=str(e)[:80]
    br.close()
print(json.dumps(R,ensure_ascii=False)); print('ERR',errs)
assert not errs, errs
assert R['title'][0].replace('⚙️','').strip()=='Тест' and R['title'][1], R   # 2.61+: емоджито може вече да е махнато (зависи кога минава наблюдателят)
assert R['chip']=='b' and R['chipSync']=='a', R
assert R['budgets'][0] and R['budgets'][1]==2 and R['budgets'][2], R
assert R['bmodal'][0] and R['bmodal'][1] and R['bmodal'][2]>3, R
assert R['wallet'][0]==4 and R['wallet'][1]>=1, R
assert R['car'][0] and R['car'][1]==12 and R['car'][2]>=1, R
assert R['odo']==148500 and R['pet'], R
assert R['jmonth'][0] and R['jmonth'][1]>=28 and R['jweek']==7 and R['jyear']==12 and R['jday'][0]==d and R['jday'][1], R
assert R['drawer'][0]>=9 and R['drawer'][1], R
assert R['family'][0] and R['family'][1]>=3 and R['kid'][0] and R['kid'][1], R
assert R['export']==4 and any(x.startswith('export:') and x.endswith('.csv') for x in R['exmsg']) and any(x.startswith('pdf:') for x in R['exmsg']), R
assert R['priv']>=4, R
assert R['watch']==['w2','food'] and R['watch2']=='w1', R
print('OK t_b57')
