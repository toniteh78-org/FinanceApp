import json
from playwright.sync_api import sync_playwright
import os
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
FRESS=[["Fressnapf Filiale 123","Trockenfutter Adult 12kg  54,99","Leckerli  3,49","Summe EUR 58,48","15.12.2026"]]
INIT="""window.FINANCE_APP=1; window.FINANCE_GUARD=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1; window.__msgs=[]; window.__parts=%s; window.__n=0;
window.webkit={messageHandlers:{finance:{postMessage:m=>window.__msgs.push(m)}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})},
 receipts:{postMessage:async m=>{ if(m.action==='save') return {ok:true}; if(m.action==='scan') return {lines:window.__parts[0]}; }}}};"""
T=lambda i,d,a,cat,pet=None,car=None: {"id":i,"type":"expense","date":d,"walletId":"w1","category":cat,"tags":[],"name":"","amount":a,**({"pet":pet} if pet else {}),**({"car":car} if car else {})}
TX=[T('p1','2026-11-02',50,'pets',{"id":"a1","kind":"food"}),T('p2','2026-11-20',120,'pets',{"id":"a1","kind":"vet"}),T('p3','2026-12-05',45,'pets',{"id":"a1","kind":"food"}),
    T('c1','2026-12-01',60,'car',car={"id":"k1","kind":"fuel","km":50000,"liters":35,"full":True}),T('c0','2026-06-01',60,'car',car={"id":"k1","kind":"fuel","km":44000,"liters":35,"full":True}),
    T('ins','2026-12-03',380,'insurance')]
with sync_playwright() as pw:
    br=pw.chromium.launch(); ctx=br.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    p=ctx.new_page(); errs=[]; p.on('pageerror',lambda e: errs.append(str(e)+' '+(e.stack or '')[:300])); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT % json.dumps(FRESS))
    p.route('**/*',lambda r: r.continue_() if r.request.url.startswith(B) else (r.fulfill(body=STUB,content_type='application/javascript') if 'chart' in r.request.url.lower() else r.abort()))
    p.goto(B); p.wait_for_timeout(300)
    st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"budgets":{},
        "wallets":[{"id":"w1","name":"Банка","icon":"🏦","balance":8000,"group":"bank"}],"pockets":[],"assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],
        "contracts":[{"id":"ct1","name":"KFZ Versicherung","amount":380,"day":3,"period":"yearly","category":"insurance","walletId":"w1","start":"2026-12-03","active":True,"key":"insurance|380"}],
        "cars":[{"id":"k1","make":"Opel","model":"Astra","color":"#3b82f6","fuel":"e10"}],"carDefault":"k1",
        "pets":[{"id":"a1","name":"Айра","species":"dog","since":"2026-01-01","color":"#f59e0b"}],"petDefault":"a1",
        "reminders":[{"id":"r1","area":"car","ent":"k1","title":"🛢️ Смяна на масло","kind":"oil","group":"repair","months":12,"km":15000,"last":"2026-01-10","lastKm":36000,"on":True},
                     {"id":"r2","area":"pet","ent":"a1","title":"💉 Ваксинация","kind":"vaccine","group":"vet","months":12,"last":"2026-01-05","on":True}],
        "transactions":TX}
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1200); p.evaluate("closeModal()")
    def snap(n): p.screenshot(path=n)
    R={}
    # --- 1) карта кола: малка по подразбиране
    p.evaluate("document.body.dataset.tab='stats'"); p.wait_for_timeout(200)
    car=lambda: p.evaluate("(()=>{const e=document.getElementById('carStatsBox')||document.querySelector('#sec-cars .car-stats, #sec-cars [id$=Box]');return null})()")
    sel="#sec-cars"
    pill=lambda: p.evaluate("document.querySelector('#sec-cars .det-pill')?.innerText")
    stc=lambda: p.evaluate("document.querySelectorAll('#sec-cars .st-card').length")
    gearbox=lambda: p.evaluate("!!document.querySelector('#sec-cars .car-box')")
    R['start']=(pill(),stc(),gearbox())
    p.evaluate("document.querySelector('#sec-cars .btn-sm').click()"); p.wait_for_timeout(200)
    R['after gear']=(pill(),stc(),gearbox())           # очаквам: Детайли, 0 карти, редактор виден
    p.evaluate("document.querySelector('#sec-cars .mini-line').click()"); p.wait_for_timeout(200)
    R['gear+details']=(pill(),stc(),gearbox())         # Скрий, >0 карти, редактор виден
    p.evaluate("document.querySelector('#sec-cars .mini-line').click()"); p.wait_for_timeout(200)
    R['hide details']=(pill(),stc(),gearbox())         # Детайли, 0, редактор още виден
    # готово затваря само настройките
    p.evaluate("[...document.querySelectorAll('#sec-cars .btn-sm')].find(b=>b.innerText.includes('Готово')).click()"); p.wait_for_timeout(200)
    R['done']=(pill(),stc(),gearbox())                 # Детайли, 0, без редактор
    # голяма = отворена
    p.evaluate("document.querySelector('#sec-cars .btn-sm').click()"); p.wait_for_timeout(150)
    p.evaluate("[...document.querySelectorAll('#sec-cars .chip')].find(b=>b.innerText.includes('Голяма')).click()"); p.wait_for_timeout(200)
    R['large']=(pill(),stc(),gearbox())                # Скрий, >0
    snap('t57_car_large.png')
    p.evaluate("[...document.querySelectorAll('#sec-cars .btn-sm')].find(b=>b.innerText.includes('Готово')).click()"); p.wait_for_timeout(150)
    p.evaluate("document.querySelector('#sec-cars .mini-line').click()"); p.wait_for_timeout(200)
    R['large hide']=(pill(),stc(),gearbox())           # Детайли, 0
    # --- 2) мини карта Статистика
    mp=lambda id: p.evaluate("id=>[document.querySelector('#'+id+' .det-pill')?.innerText, document.getElementById(id).classList.contains('mini'), !!document.querySelector('#'+id+' .mini-edit .car-box')]",id)
    R['stats start']=mp('sec-stats')                   # large по подразбиране: Скрий, не е mini
    p.evaluate("document.querySelector('#sec-stats .mini-line').click()"); p.wait_for_timeout(200)
    R['stats click']=mp('sec-stats')                   # Детайли, mini
    p.evaluate("document.querySelector('#sec-stats .mini-gear').click()"); p.wait_for_timeout(200)
    R['stats gear']=mp('sec-stats')                    # Детайли, mini, редактор
    snap('t57_stats_gear.png')
    p.evaluate("document.querySelector('#sec-stats .mini-line').click()"); p.wait_for_timeout(200)
    R['stats open+gear']=mp('sec-stats')               # Скрий, не mini, редактор
    # --- 3) Карти: скрий бюджети
    p.evaluate("document.body.dataset.tab='money'"); p.wait_for_timeout(200)
    vis=lambda id: p.evaluate("id=>getComputedStyle(document.getElementById(id)).display!=='none'",id)
    R['budgets visible']=vis('sec-budgets')
    p.evaluate("openCards()"); p.wait_for_timeout(200); snap('t57_cards.png')
    p.evaluate("toggleCard('sec-budgets',false)"); p.wait_for_timeout(200)
    R['budgets hidden']=vis('sec-budgets')
    p.evaluate("closeModal(); openDrawer()"); p.wait_for_timeout(300)
    R['drawer has budgets']=p.evaluate("[...document.querySelectorAll('#drawer .dr-item')].some(x=>x.innerText.includes('Бюджети'))")
    R['drawer has cards']=p.evaluate("[...document.querySelectorAll('#drawer .dr-item')].some(x=>x.innerText.includes('Карти'))")
    p.evaluate("goView('budgets')"); p.wait_for_timeout(400)
    R['budgets as view']=vis('sec-budgets')
    p.evaluate("closeDrawer(); showView('money')"); p.wait_for_timeout(200)
    p.evaluate("toggleCard('sec-budgets',true); moveCard('sec-budgets',-1)"); p.wait_for_timeout(200)
    R['order money']=p.evaluate("layoutOrderOf(loadState()).filter(k=>TAB_OF[k]==='money')")
    # --- 4) картата Бюджети в Начало води към бюджетите
    p.evaluate("(()=>{const s=loadState();s.budgets={insurance:{amount:300,period:'monthly'}};saveState(s);render();})()"); p.wait_for_timeout(300)
    p.evaluate("document.body.dataset.tab='home'"); p.wait_for_timeout(200)
    R['home budgets card']=p.evaluate("(()=>{const c=[...document.querySelectorAll('.sum-card')].find(x=>x.innerText.includes('Бюджети'));if(!c)return 'няма карта';c.click();return 'клик'})()")
    p.wait_for_timeout(500)
    R['after home click']=(p.evaluate("document.body.dataset.tab"), vis('sec-budgets'))
    for k,v in R.items(): print(k,'=>',v)
    print('errors',errs)
    D,K,H='Детайли ›','Скрий ⌃',None
    exp={'start':(D,0,False),'after gear':(D,0,True),'hide details':(D,0,True),'done':(D,0,False),'large hide':(D,0,False),
         'stats start':[K,False,False],'stats click':[D,True,False],'stats gear':[D,True,True],'stats open+gear':[K,False,True],
         'budgets visible':True,'budgets hidden':False,'drawer has budgets':True,'drawer has cards':True,'budgets as view':True,
         'home budgets card':'клик','after home click':('money',True)}
    for k,v in exp.items(): assert R[k]==v,(k,R[k],v)
    assert R['gear+details'][0]==K and R['gear+details'][1]>0 and R['gear+details'][2]
    assert R['large'][0]==K and R['large'][1]>0
    assert not errs, errs
