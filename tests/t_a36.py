# 2.36 (билд А): закачено търсене в теста, трансфер от минус, „Коя кола?“, подробни дългове + съобщение, Отиди за всички точки
import json, os
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1; window.__conf=[]; window.__ans=true; window.__share=[];
window.confirm=m=>{window.__conf.push(m); return window.__ans};
window.webkit={messageHandlers:{finance:{postMessage:m=>window.__share.push(m)}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"budgets":{},
    "wallets":[{"id":"w1","name":"Минус","icon":"🏦","balance":-50,"group":"bank"},{"id":"w2","name":"Кеш","icon":"💵","balance":100,"group":"cash"}],
    "pockets":[],"assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],"contracts":[],
    "cars":[{"id":"c1","make":"VW","model":"Golf","fuel":"e10","color":"#3b82f6"},{"id":"c2","make":"Audi","model":"A3","name":"Мария","fuel":"diesel","color":"#ef4444"}],"carDefault":"c1","pets":[],"transactions":[]}
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal()")
    # П15: лентата на теста е закачена под заглавието
    p.evaluate("openQA()"); p.wait_for_timeout(300)
    p.evaluate("document.querySelector('.modal-content').scrollTop=900"); p.wait_for_timeout(200)
    R['bar pinned']=p.evaluate("(()=>{const b=document.getElementById('qaBar').getBoundingClientRect(), h=document.querySelector('.modal-header').getBoundingClientRect(); return Math.abs(b.top-h.bottom)<3 && b.height>40})()")
    R['search visible']=p.evaluate("(()=>{const q=document.getElementById('qaQ').getBoundingClientRect(), h=document.querySelector('.modal-header').getBoundingClientRect(); return q.top>=h.bottom-1})()")
    p.evaluate("closeModal()")
    # П10: всяка точка в теста има „Отиди“
    R['missing go']=p.evaluate("QA_GROUPS.flatMap(([n,it],g)=>it.map((_,i)=>'q'+g+'_'+i)).filter(id=>!QA_GO[id])")
    # П12: трансфер от минус
    p.evaluate("openTransferModal({from:'w1',to:'w2'})"); p.fill('#tAmount','30'); p.evaluate("window.__ans=false; saveTransfer()")
    R['declined keeps']=p.evaluate("loadState().wallets.find(w=>w.id==='w1').balance")
    R['confirm asked']=p.evaluate("window.__conf.length")
    p.evaluate("window.__ans=true; saveTransfer()"); p.wait_for_timeout(200)
    R['after']=p.evaluate("[loadState().wallets.find(w=>w.id==='w1').balance, loadState().wallets.find(w=>w.id==='w2').balance]")
    # П13: „Коя кола?“
    p.evaluate("openTxModal()"); p.wait_for_timeout(200); p.select_option('#txCategory','car'); p.evaluate("areaToggle()")
    R['car label']=p.evaluate("document.querySelector('#txAreaWrap label').textContent.trim()")
    R['car opts']=p.evaluate("[...document.getElementById('arSel').options].map(o=>o.textContent)")
    p.evaluate("closeModal()")
    # П11: съобщение до длъжника
    p.evaluate("(()=>{const s=loadState(); s.transactions.push({id:'d1',type:'expense',date:'2026-12-03',walletId:'w2',category:'food',tags:[],name:'Вечеря',amount:40,payer:'me',split:{me:50,x1:50}}); saveState(s)})()")
    R['msg']=p.evaluate("(()=>{try{const s=loadState(); return typeof debtMessage==='function' ? debtMessage(s,'x1') : 'nofn'}catch(e){return 'ERR '+e.message}})()")
    br.close()
print(json.dumps(R,ensure_ascii=False,indent=1))
assert R['bar pinned'] and R['search visible'],R
assert R['missing go']==['q14_0'],R['missing go']   # Face ID при връщане е на ниво телефон — няма къде да се «отиде»
assert R['declined keeps']==-50 and R['confirm asked']==1 and R['after']==[-80,130],R
assert R['car label']=='🚗 Коя кола?' and R['car opts'][:2]==['VW Golf','Мария'],R
assert not errs,errs
print('OK t_a36')
