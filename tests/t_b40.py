# 2.40: П20 колело за км, П21 картинка за дълг, П23 прозорец „Карти“, П24 ред на договор, 🧪 тестът е изтрит
import json, os, datetime
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1;
window.webkit={messageHandlers:{finance:{postMessage:(m)=>{window.__msgs=(window.__msgs||[]).concat([m.type])}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""
t=datetime.date.today()
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"budgets":{},
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":1000,"group":"cash"}],"pockets":[],"assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],
    "contracts":[{"id":"c1","name":"Много дълго име на договор за интернет","amount":40,"period":"monthly","day":28,"start":t.replace(day=1).isoformat(),"walletId":"w1","category":"housing","active":True}],
    "transactions":[]}
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal()")
    R['no qa']=p.evaluate("[typeof openQA, typeof QA_GROUPS, !!document.getElementById('qaBack')]")
    R['km']=p.evaluate("(()=>{const h=document.createElement('div'); h.innerHTML=kmSelect('k',0); document.body.appendChild(h); const o=[...h.querySelectorAll('option')].map(x=>x.value); h.remove(); return [o[0],o[1],o[2],o.length]})()")
    R['oil no default']=p.evaluate("REMIND_PRESETS.car.find(x=>x.kind==='oil').km||0")
    R['tuv']=p.evaluate("REMIND_PRESETS.car.find(x=>x.kind==='tuv').months")
    # ред на договор
    p.evaluate("render();goView('money');n73Open('contracts');op97(document.querySelector('.g7').dataset.g.replace(/^/,'g'))"); p.wait_for_timeout(600)
    R['row']=p.evaluate("(()=>{const r=document.querySelector('#contractsBox .r7'); const n=r.querySelector('.q').getBoundingClientRect(), rr=(r.querySelector('.ok96')||r.querySelector('.z')).getBoundingClientRect(); return [n.width|0, rr.width|0, !!r.querySelector('.ok96')]})()")
    # прозорец „Карти“
    p.evaluate("openCards()"); p.wait_for_timeout(200)
    R['cards']=p.evaluate("(()=>{const r=document.querySelector('.cd-row'); const rr=r.getBoundingClientRect(); const sw=r.querySelector('.sw').getBoundingClientRect(); return [rr.height|0, sw.right<=rr.right+1]})()")
    p.evaluate("closeModal()")
    # картинка за дълг
    p.evaluate("""(()=>{const s=loadState(); s.members=s.members||{}; })()""")
    R['png']=p.evaluate("""(()=>{try{ window.ledger=()=>({o1:{items:[{t:{type:'expense',date:'2026-12-01',category:'food',name:'Пица',tags:[],amount:30},amt:20,full:30,sign:1},{t:{type:'expense',date:'2026-12-03',category:'transport',name:'Билет с много дълго име за проверка на отрязването на текста',tags:[],amount:12},amt:12,full:12,sign:-1}],net:8}}); const u=debtCardPng(loadState(),'o1'); const m=debtMessage(loadState(),'o1'); return [typeof u==='string' && u.startsWith('data:image/png') && u.length>5000, m.includes('🍔')||m.includes('🛒')||m.includes('📦')||m.length>20]; }catch(e){return String(e)}})()""")
    p.evaluate("shareDebt('o1')"); p.wait_for_timeout(200)
    R['sent']=p.evaluate("window.__msgs||[]")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert R['no qa']==['undefined','undefined',False],R
assert R['km'][0]=='' and R['km'][1]=='10000' and R['km'][2]=='11000' and R['km'][3]==92,R['km']
assert R['oil no default']==0 and R['tuv']==24,R
assert R['row'][0]>120 and R['row'][2],R['row']
assert R['cards'][0]<90 and R['cards'][1],R['cards']
assert R['png']==[True,True],R
assert 'shareImage' in R['sent'],R
assert not errs,errs
print('OK t_b40')
