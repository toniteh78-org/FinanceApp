# 2.49: ново меню (9 реда, търсене, групи), нов потребител (5 карти), обиколка 4 стъпки, размер на текста, без хоризонтално изместване
import json, os, datetime
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1;
window.webkit={messageHandlers:{finance:{postMessage:()=>{}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""
d=datetime.date.today().isoformat()
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':360,'height':780}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("localStorage.setItem('finance_lang','bg'); localStorage.removeItem('finance_dashboard_v16')")
    # нов потребител: само 5 карти
    p.reload(); p.wait_for_timeout(1300)
    R['newhid']=p.evaluate("loadState().hiddenSecs")
    R['tourOpen']=p.evaluate("[document.getElementById('modal').classList.contains('show'), TOUR.length]")
    p.evaluate("closeModal()")
    # съществуващ потребител без hiddenSecs: нищо не се скрива
    st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"budgets":{},
        "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":800,"group":"cash"}],"pockets":[],"assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],"contracts":[],
        "transactions":[{"id":"t1","type":"expense","name":"Много дълго описание "+"дълго "*30+"Lidl","category":"food","amount":23.5,"date":d,"walletId":"w1","tags":["един-много-дълъг-таг-"*3]}]}
    p.evaluate("st=>localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal()")
    R['oldhid']=p.evaluate("loadState().hiddenSecs||null")
    # меню
    p.evaluate("openDrawer()"); p.wait_for_timeout(350)
    R['rows']=p.evaluate("[...document.querySelectorAll('#drBody .dr-item')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())")
    R['hasSearch']=p.evaluate("!!document.getElementById('drQ')")
    p.evaluate("drPage('settings')")
    R['settings']=p.evaluate("[...document.querySelectorAll('#drBody .dr-item')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())")
    p.evaluate("drPage('sec')")
    R['sec']=p.evaluate("[...document.querySelectorAll('#drBody .dr-item')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())")
    p.evaluate("drPage('')")
    for q in ('език','бекъп','budget','текст','доклад'):
        p.evaluate("q=>{const i=document.getElementById('drQ'); i.value=q; drSearch(q)}", q)
        R['q_'+q]=p.evaluate("[...document.querySelectorAll('#drBody .dr-item')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())")
    # размер на текста
    p.evaluate("closeDrawer(); openTextSize()"); p.wait_for_timeout(200)
    p.evaluate("a11ySet('text',2,openTextSize)"); p.wait_for_timeout(200)
    R['zoom']=p.evaluate("[document.documentElement.classList.contains('a11y-t2'), document.getElementById('modal').classList.contains('show')]")
    # без хоризонтално изместване в Дневник и Начало (всички размери)
    ov=[]
    for z in (0,1,2):
        p.evaluate("z=>{a11ySet('text',z,openTextSize); closeModal()}", z)
        for tab in ('home','journal','money','invest'):
            p.evaluate("t=>goView(t)", tab); p.wait_for_timeout(250)
            ov.append(p.evaluate("[document.documentElement.scrollWidth-document.documentElement.clientWidth, document.body.scrollWidth-window.innerWidth]"))
    R['ov']=ov
    p.evaluate("a11ySet('text',0,openTextSize); closeModal()")
    # обиколка: 4 стъпки
    p.evaluate("startTour()"); p.wait_for_timeout(200)
    R['tour']=p.evaluate("document.querySelector('#modal .modal-header, #modal h2')?.innerText")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert len(R['newhid'])==5 and 'sec-wallets' not in R['newhid'] and 'sec-stats' not in R['newhid'] and 'sec-assets' not in R['newhid'],R
assert R['tourOpen'][1]==4,R
assert R['oldhid'] in (None,[]),R
assert len(R['rows'])>=8 and any('Семейство' in x for x in R['rows']) and any('Настройки' in x for x in R['rows']) and not any('Подредба' in x for x in R['rows']) and R['hasSearch'],R
assert any('Размер на текста' in x for x in R['settings']) and any('Език' in x for x in R['settings']),R
assert any('Бюджети' in x for x in R['sec']),R
assert any('Език' in x for x in R['q_език']),R
assert any('Бекъп' in x for x in R['q_бекъп']),R
assert any('Размер' in x for x in R['q_текст']),R
assert any('Доклад' in x for x in R['q_доклад']),R
assert R['zoom'][0],R
assert all(a<=1 and b<=1 for a,b in R['ov']),R
assert not errs,errs
print('OK t_b49')
