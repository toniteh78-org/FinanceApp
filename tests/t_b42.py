# 2.42: стъкло/боке, без маркиране, Назад в Настройки + търсачка, лентата затваря прозорци, „Следващо теглене“, преименувания
import json, os
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1;
window.webkit={messageHandlers:{finance:{postMessage:()=>{}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"budgets":{},
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":800,"group":"cash"},{"id":"w2","name":"Банка","icon":"🏦","balance":500,"group":"cash"}],
    "pockets":[],"assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],"transactions":[],
    "contracts":[{"id":"c1","name":"Телефон","amount":30,"category":"Комуникации","period":"monthly","day":20,"walletId":"w1","active":True,"key":"k1"},
                 {"id":"c2","name":"Интернет","amount":25,"category":"Комуникации","period":"monthly","day":22,"walletId":"w2","active":True,"key":"k2"}],
    "order":{"summary":["📑 Фиксирани","💸 Похарчено"]},"summaryHidden":["💸 Похарчено"],"summarySize":{"📑 Фиксирани":"big"}}
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal();goView('home')"); p.wait_for_timeout(400)
    # 1) стъкло + боке
    p.evaluate("ovOpen({title:'t',box:Object.assign(document.createElement('div'),{className:'ov-list'}),cardSel:'.ov-row'})")
    R['glass']=p.evaluate("(()=>{const e=document.getElementById('ovEdit');const c=getComputedStyle(e),b=getComputedStyle(e,'::before');return [c.backdropFilter||c.webkitBackdropFilter,b.content,b.filter,e.getBoundingClientRect().height]})()")
    p.evaluate("ovClose()")
    # 2) без маркиране
    R['nosel']=p.evaluate("(()=>{const e=document.querySelector('section.card');const c=getComputedStyle(e);return c.userSelect||c.webkitUserSelect})()")
    # 7) преименувания + миграция на запазените ключове
    R['cards']=p.evaluate("LAST_SUMMARY_ALL")
    R['mig']=p.evaluate("(()=>{const s=loadState();return [s.order.summary,s.summaryHidden,s.summarySize]})()")
    # 6) следващо теглене
    p.evaluate("openNextDue()"); p.wait_for_timeout(200)
    R['next']=p.evaluate("[...document.querySelectorAll('#shBody .set-item')].map(b=>b.textContent.replace(/\\s+/g,' ').trim())")
    p.evaluate("closeModal();closeSheet()")
    # 4) Настройки: Назад + търсачка
    p.evaluate("openSettings()"); p.wait_for_timeout(300)
    R['back0']=p.evaluate("getComputedStyle(document.getElementById('modalBack')).display")
    p.fill('#setSearch','стъкло'); p.wait_for_timeout(100)
    R['search']=p.evaluate("[...document.querySelectorAll('#modalBody .set-list .set-item')].filter(e=>e.style.display!=='none').map(e=>e.querySelector('span:nth-child(2)').firstChild.textContent)")
    p.fill('#setSearch',''); p.wait_for_timeout(100)
    p.evaluate("[...document.querySelectorAll('.set-item')].find(b=>b.textContent.includes('Тема')).click()"); p.wait_for_timeout(300)
    R['sub title']=p.evaluate("document.getElementById('modalTitle').textContent")
    R['back1']=p.evaluate("getComputedStyle(document.getElementById('modalBack')).display")
    p.click('#modalBack'); p.wait_for_timeout(300)
    R['after back']=p.evaluate("document.getElementById('modalTitle').textContent")
    R['back2']=p.evaluate("getComputedStyle(document.getElementById('modalBack')).display")
    p.evaluate("[...document.querySelectorAll('.set-item')].find(b=>b.textContent.includes('Език')).click()"); p.wait_for_timeout(300)
    p.click('#modalClose'); p.wait_for_timeout(200)
    R['closed']=p.evaluate("[document.getElementById('modal').classList.contains('show'),getComputedStyle(document.getElementById('modalBack')).display]")
    # 5) лентата (appShowTab) затваря прозорец
    p.evaluate("openDebts()"); p.wait_for_timeout(200)
    R['debt open']=p.evaluate("document.getElementById('modal').classList.contains('show')")
    p.evaluate("appShowTab('home')"); p.wait_for_timeout(200)
    R['debt closed']=not p.evaluate("document.getElementById('modal').classList.contains('show')")
    # Карти: без бутон за подреждане
    p.evaluate("openCards()"); p.wait_for_timeout(200)
    R['cards btn']=p.evaluate("[...document.querySelectorAll('#modalBody button')].some(b=>b.textContent.includes('влачене'))")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert 'blur' in R['glass'][0] and R['glass'][1] not in ('none','normal') and R['glass'][3]>=800,R
assert R['nosel']=='none',R
assert '📑 Договори' in R['cards'] and '💸 Разходи' in R['cards'] and not any('Фиксирани' in c or 'Похарчено' in c for c in R['cards']),R
assert R['mig'][0]==['📑 Договори','💸 Разходи'] and R['mig'][1]==['💸 Разходи'] and R['mig'][2].get('📑 Договори')=='big',R
assert len(R['next'])==2 and any('Телефон' in r and 'Кеш' in r for r in R['next']) and any('Интернет' in r and 'Банка' in r for r in R['next']),R   # редът зависи от днешната дата
assert R['back0']=='none' and R['back1']!='none' and 'Настройки' in R['after back'] and R['back2']=='none',R
assert R['search']==['Тема','Икони и търсене'] or ('Тема' in R['search'] and len(R['search'])<=3),R
assert R['closed']==[False,'none'],R
assert R['debt open'] and R['debt closed'],R
assert not R['cards btn'],R
assert not errs,errs
print('OK t_b42')
