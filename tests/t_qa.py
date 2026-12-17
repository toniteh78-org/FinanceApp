# 2.29: тест вътре в приложението (🟢 работи / 🔴 не работи / 🟡 не ми харесва)
import json, os
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_GUARD=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1; window.__msgs=[];
window.webkit={messageHandlers:{finance:{postMessage:m=>window.__msgs.push(m)}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}}};"""
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"budgets":{},"wallets":[{"id":"w1","name":"Банка","icon":"🏦","balance":8000,"group":"bank"}],"pockets":[],"assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],"contracts":[],"transactions":[]}
with sync_playwright() as pw:
    br=pw.chromium.launch(); ctx=br.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    p=ctx.new_page(); errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    p.route('**/*',lambda r: r.continue_() if r.request.url.startswith(B) else (r.fulfill(body=STUB,content_type='application/javascript') if 'chart' in r.request.url.lower() else r.abort()))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1200); p.evaluate("closeModal()")
    R={}
    p.evaluate("openQA()"); p.wait_for_timeout(300)
    R['rows']=p.evaluate("document.querySelectorAll('.qa-row').length")
    R['all untested']=p.evaluate("document.getElementById('qaSum').innerText.replace(/\\s+/g,' ')")
    p.evaluate("qaSet('q0_0','g'); qaSet('q0_1','r'); qaSet('q0_2','y')"); p.wait_for_timeout(100)
    p.evaluate("(()=>{const i=document.querySelector('.qa-row[data-id=\"q0_1\"] .qa-n'); i.value='не се отваря'; i.dispatchEvent(new Event('input',{bubbles:true}))})()")
    R['sum']=p.evaluate("document.getElementById('qaSum').innerText.replace(/\\s+/g,' ')")
    R['note visible r']=p.evaluate("getComputedStyle(document.querySelector('.qa-row[data-id=\"q0_1\"] .qa-n')).display")
    R['note hidden g']=p.evaluate("getComputedStyle(document.querySelector('.qa-row[data-id=\"q0_0\"] .qa-n')).display")
    p.evaluate("qaFilter('r')")
    R['filter r']=p.evaluate("[...document.querySelectorAll('.qa-row')].filter(x=>getComputedStyle(x).display!=='none').length")
    p.evaluate("qaFilter('')")
    R['toggle off']=p.evaluate("(qaSet('q0_0','g'),document.querySelector('.qa-row[data-id=\"q0_0\"]').dataset.s)")
    rep=p.evaluate("qaReportText()")
    R['report']=rep
    p.evaluate("qaReport()"); p.wait_for_timeout(200)
    R['report modal']=p.evaluate("document.getElementById('qaText').value.includes('не се отваря')")
    p.evaluate("closeModal()")
    p.reload(); p.wait_for_timeout(1000); p.evaluate("closeModal()"); p.evaluate("openQA()"); p.wait_for_timeout(300)
    R['persist']=p.evaluate("[document.querySelector('.qa-row[data-id=\"q0_1\"]').dataset.s, document.querySelector('.qa-row[data-id=\"q0_1\"] .qa-n').value]")
    p.evaluate("qaClear()"); p.wait_for_timeout(300)
    R['cleared']=p.evaluate("document.getElementById('qaSum').innerText.replace(/\\s+/g,' ')")
    p.evaluate("closeModal(); openDrawer()"); p.wait_for_timeout(300)
    R['drawer item']=p.evaluate("[...document.querySelectorAll('#drawer .dr-item')].some(x=>x.innerText.includes('Тест'))")
    p.evaluate("closeDrawer(); openSettings()"); p.wait_for_timeout(400)
    R['settings item']=p.evaluate("[...document.querySelectorAll('.set-item')].some(x=>x.innerText.includes('Тест'))")
    for k,v in R.items(): print(k,'=>',v)
    assert R['rows']>=80,R['rows']
    assert '⚪ %d'%R['rows'] in R['all untested'],R['all untested']
    assert '🟢 1' in R['sum'] and '🔴 1' in R['sum'] and '🟡 1' in R['sum'],R['sum']
    assert R['note visible r']=='block' and R['note hidden g']=='none'
    assert R['filter r']==1 and R['toggle off']==''
    assert '🔴 Не работи' in R['report'] and 'не се отваря' in R['report'] and '🟡 Не ми харесва' in R['report'] and 'работи\n• Начало › Нетно' not in R['report']
    assert R['report modal'] and R['persist']==['r','не се отваря']
    assert '🟢 0' in R['cleared'] and '🔴 0' in R['cleared']
    assert R['drawer item'] and R['settings item']
    assert not errs, errs
    print('OK t_qa')
