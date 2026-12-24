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
    import _route; p.route('**/*',_route.handler(B,STUB))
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
    st=lambda js: p.evaluate(js)
    opts=p.evaluate("(()=>{openTxModal();const o=[...document.getElementById('txCategory').options].map(x=>x.value).filter(v=>v&&!['__new','pets','car'].includes(v));closeModal();return o})()")
    A,Bc=opts[0],opts[1]
    def hint(): return p.evaluate("document.getElementById('txRuleHint')?.innerText||''")
    # 1) явно правило попълва категорията
    st("(c=>{const s=loadState();s.catRules=[{id:'r1',text:'lidl',type:'expense',cat:c,on:true}];saveState(s)})('%s')"%A)
    p.evaluate("document.getElementById('modal').classList.remove('show')"); p.evaluate("openTxModal()"); p.wait_for_timeout(300)
    p.select_option('#txCategory',Bc); p.evaluate("delete document.getElementById('txCategory').dataset.touched")
    p.evaluate("tagToggle(true)"); p.fill('#txTags','Lidl Filiale'); p.dispatch_event('#txTags','change'); p.wait_for_timeout(250)
    assert p.eval_on_selector('#txCategory','e=>e.value')==A, 'правилото не попълни категорията'
    assert 'Lidl'.lower() in hint().lower() and 'Правило' in hint(), hint()   # 2.61: иконата вместо емоджи
    # 2) ръчен избор е по-важен
    p.select_option('#txCategory',Bc); p.evaluate("tagToggle(true)"); p.fill('#txTags','Lidl 2'); p.dispatch_event('#txTags','change'); p.wait_for_timeout(250)
    assert p.eval_on_selector('#txCategory','e=>e.value')==Bc, 'презаписа ръчния избор'
    # 3) предложение от историята (без правило)
    st("(a=>{const s=loadState();s.catRules=[];['2026-11-01','2026-11-05','2026-11-09'].forEach((d,i)=>s.transactions.push({id:'h'+i,type:'expense',date:d,walletId:'w1',category:a,tags:['Aldi'],name:'',amount:10+i}));saveState(s)})('%s')"%A)
    p.evaluate("closeModal();openTxModal()"); p.wait_for_timeout(300)
    p.evaluate("document.getElementById('txCategory').value='%s'"%Bc)
    p.evaluate("tagToggle(true)"); p.fill('#txTags','Aldi'); p.dispatch_event('#txTags','change'); p.wait_for_timeout(250)
    assert p.query_selector('#txRuleUse'), 'няма предложение: '+hint()
    assert p.eval_on_selector('#txCategory','e=>e.value')==Bc, 'предложението не бива да сменя само'
    p.evaluate("document.getElementById('txRuleUse').click()"); p.wait_for_timeout(200); v=p.eval_on_selector('#txCategory','e=>e.value'); assert v==A,(v,A,Bc,hint())
    # 4) „Винаги ли?“ след смяна на категория на стар запис
    st("(b=>{const s=loadState();s.transactions.push({id:'e1',type:'expense',date:'2026-12-10',walletId:'w1',category:b,tags:['Rewe'],name:'',amount:12});saveState(s)})('%s')"%Bc)
    p.evaluate("closeModal();openTxModal('e1')"); p.wait_for_timeout(300)
    p.select_option('#txCategory',A); p.evaluate("saveTx('e1')"); p.wait_for_timeout(900)
    rule=p.evaluate("(loadState().catRules||[]).find(r=>r.text==='Rewe')")
    assert rule and rule['cat']==A, rule
    # 5) приложи към стари
    st("(b=>{const s=loadState();s.transactions.push({id:'o1',type:'expense',date:'2026-10-01',walletId:'w1',category:b,tags:['Rewe'],name:'',amount:5});saveState(s)})('%s')"%Bc)
    rid=rule['id']; p.evaluate("openRuleApply('%s')"%rid); p.wait_for_timeout(250)
    assert p.query_selector_all('.ruChk'), 'няма стари за промяна'
    p.evaluate("ruleApply('%s')"%rid); p.wait_for_timeout(250)
    assert p.evaluate("loadState().transactions.find(t=>t.id==='o1').category")==A
    # 6) екраните за правила на de/en без кирилица
    for lang in ['de','en']:
        p.evaluate("l=>localStorage.setItem('finance_lang',l)",lang); p.reload(); p.wait_for_timeout(900); p.evaluate("closeModal()")
        for c in ["openCatRules()","openRuleForm('')"]:
            p.evaluate(c); p.wait_for_timeout(200)
            txt=p.evaluate("document.getElementById('modal').innerText").replace('Банка','')
            cyr=[ch for ch in txt if '\u0400'<=ch<='\u04ff']
            assert not cyr, (lang,c,''.join(cyr)[:30])
    assert not errs, errs
    print('rules OK')
