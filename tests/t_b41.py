# 2.41: задържане на „Сметки“ подрежда самите сметки
import json, os
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1;
window.webkit={messageHandlers:{finance:{postMessage:(m)=>{(window.__ov=window.__ov||[]).push(m.type==='overlay'?m.on:null)}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"budgets":{},
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":800,"group":"cash"},{"id":"w2","name":"Банка","icon":"🏦","balance":500,"group":"cash"},{"id":"w3","name":"Revolut","icon":"💳","balance":50,"group":"cash"}],
    "pockets":[],"assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],"contracts":[],"transactions":[]}
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal();goView('wallets')"); p.wait_for_timeout(500)
    # 2.42: заглавието → блоковете; съдържанието → елементите
    hb=p.evaluate("(()=>{const r=document.querySelector('#sec-wallets .section-head h2').getBoundingClientRect();return [r.x+10,r.y+r.height/2]})()")
    p.mouse.move(*hb); p.mouse.down(); p.wait_for_timeout(700); p.mouse.up(); p.wait_for_timeout(300)
    R['head title']=p.evaluate("document.getElementById('ovTitle').textContent")
    R['seg']=p.evaluate("[getComputedStyle(document.getElementById('ovSeg')).display,[...document.querySelectorAll('#ovSeg button')].map(b=>b.textContent+(b.classList.contains('on')?'*':''))]")
    p.click('#ovSeg button[data-m=blocks]'); p.wait_for_timeout(200)
    R['blocks title']=p.evaluate("document.getElementById('ovTitle').textContent")
    R['head rows']=p.evaluate("[...document.querySelectorAll('#ovBody .ov-row, #ovBody .ov-tile')].map(r=>r.dataset.id)")
    R['sw msgs']=p.evaluate("(window.__ov||[]).filter(x=>x!==null)")
    p.click('#ovSeg button[data-m=items]'); p.wait_for_timeout(200)
    R['back title']=p.evaluate("document.getElementById('ovTitle').textContent")
    p.click('#ovDone'); p.wait_for_timeout(200)
    p.evaluate("window.__ov=[]")
    box=p.evaluate("(()=>{const e=document.querySelector('#sec-wallets .mini-line')||document.querySelector('#sec-wallets .wallet-list')||document.querySelector('#sec-wallets');const r=e.getBoundingClientRect();return [r.x+r.width*0.4,r.y+Math.min(r.height-4,r.height/2)]})()")
    p.mouse.move(*box); p.mouse.down(); p.wait_for_timeout(700); p.mouse.up(); p.wait_for_timeout(300)
    R['title']=p.evaluate("document.getElementById('ovTitle').textContent")
    R['rows']=p.evaluate("[...document.querySelectorAll('#ovBody .ov-row, #ovBody .ov-tile')].map(r=>r.dataset.id)")
    R['extra']=p.evaluate("getComputedStyle(document.getElementById('ovExtra')).display")
    # влачене: първата надолу
    r0=p.evaluate("(()=>{const c=document.querySelectorAll('#ovBody .ov-row, #ovBody .ov-tile');const a=c[0].getBoundingClientRect(),b=c[2].getBoundingClientRect();return [a.x+a.width/2,a.y+a.height/2,b.x+b.width/2,b.y+b.height*0.8]})()")
    p.mouse.move(r0[0],r0[1]); p.mouse.down(); p.wait_for_timeout(120); p.mouse.move(r0[0],r0[1]+20,steps=6); p.mouse.move(r0[2],r0[3],steps=30); p.wait_for_timeout(450); p.mouse.move(r0[2],r0[3]+1); p.wait_for_timeout(150); p.mouse.up(); p.wait_for_timeout(300)
    R['open']=p.evaluate("(window.__ov||[]).filter(x=>x!==null)")
    R['bg']=p.evaluate("getComputedStyle(document.getElementById('ovEdit')).position+'|'+getComputedStyle(document.getElementById('ovEdit')).zIndex")
    p.click('#ovDone'); p.wait_for_timeout(200)
    R['after']=p.evaluate("(window.__ov||[]).filter(x=>x!==null)")
    R['saved']=p.evaluate("loadState().order.wallets")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert 'Сметки' in R['title'],R
assert sorted(R['rows'])==['w1','w2','w3'],R
assert R['extra']=='none',R
assert 'Сметки' in R['head title'] and R['seg'][0]!='none' and R['seg'][1]==['Елементи*','Блокове'],R
assert 'секциите' in R['blocks title'] and 'Сметки' in R['back title'],R
assert R['sw msgs'] and False not in R['sw msgs'],R
assert 'sec-wallets' in R['head rows'] and 'sec-pockets' in R['head rows'],R
assert R['saved'] and R['saved'][0]!='w1' and R['saved'][-1]=='w1',R
assert R['open']==[True],R
assert R['after']==[True,False],R
assert R['bg'].startswith('fixed'),R
assert not errs,errs
print('OK t_b41')
