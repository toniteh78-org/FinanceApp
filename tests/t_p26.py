# 2.26: свиваеми Сметки/Джобове/Договори, око за сумите, закачена горна лента, ☰ се затваря от долната лента, Карти с „отива в“
import json, os
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_GUARD=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1; window.__msgs=[];
window.webkit={messageHandlers:{finance:{postMessage:m=>window.__msgs.push(m)}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}}};"""
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":True,"budgets":{},
    "wallets":[{"id":"w1","name":"Банка","icon":"🏦","balance":8000,"group":"bank"},{"id":"w2","name":"Кеш","icon":"💵","balance":300,"group":"cash"}],
    "pockets":[{"id":"pk1","name":"Почивка","icon":"🏖️","walletId":"w1","balance":400,"target":1000}],
    "assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],
    "contracts":[{"id":"ct1","name":"Телефон","amount":30,"day":3,"period":"monthly","category":"insurance","walletId":"w1","start":"2026-01-03","active":True,"key":"insurance|30"}],
    "transactions":[]}
with sync_playwright() as pw:
    br=pw.chromium.launch(); ctx=br.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    p=ctx.new_page(); errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    p.route('**/*',lambda r: r.continue_() if r.request.url.startswith(B) else (r.fulfill(body=STUB,content_type='application/javascript') if 'chart' in r.request.url.lower() else r.abort()))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1200); p.evaluate("closeModal()")
    R={}
    # горна лента: закачена, на български
    R['header sticky']=p.evaluate("getComputedStyle(document.querySelector('header')).position")
    R['title']=p.evaluate("document.querySelector('header h1').innerText")
    # око за сумите
    R['eye visible']=p.evaluate("!document.getElementById('eyeBtn').hidden")
    R['masked']=p.evaluate("document.body.classList.contains('priv-mask')")
    p.evaluate("document.getElementById('eyeBtn').click()"); p.wait_for_timeout(300)
    R['unmasked']=not p.evaluate("document.body.classList.contains('priv-mask')")
    R['eye icon open']=p.evaluate("document.getElementById('eyeBtn').innerText")
    p.evaluate("document.getElementById('eyeBtn').click()"); p.wait_for_timeout(300)
    R['masked again']=p.evaluate("document.body.classList.contains('priv-mask')")
    # свиваеми блокове
    p.evaluate("document.body.dataset.tab='money'"); p.wait_for_timeout(200)
    for sid in ('sec-wallets','sec-pockets','sec-contracts'):
        g=lambda: p.evaluate("id=>[document.querySelector('#'+id+' .det-pill')?.innerText, document.getElementById(id).classList.contains('mini'), getComputedStyle(document.querySelector('#'+id+' .sec-actions')).display!=='none']",sid)
        R[sid+' start']=g()                                  # отворено: Скрий, не е mini, бутоните се виждат
        p.evaluate("id=>document.querySelector('#'+id+' .mini-line').click()",sid); p.wait_for_timeout(200)
        R[sid+' folded']=g()                                 # Детайли, mini, бутоните скрити
        R[sid+' line']=p.evaluate("id=>document.querySelector('#'+id+' .mini-line span').innerText",sid)
        p.evaluate("id=>document.querySelector('#'+id+' .mini-line').click()",sid); p.wait_for_timeout(200)
    p.screenshot(path='t_p26_money.png')
    # Карти: „отива в“
    p.evaluate("openCards()"); p.wait_for_timeout(200)
    R['cards badge']=p.evaluate("[...document.querySelectorAll('.cd-to')].map(x=>x.innerText)")
    p.evaluate("closeModal()")
    # ☰ отворено → бутон на лентата го затваря и води към раздела
    p.evaluate("openDrawer()"); p.wait_for_timeout(300)
    R['drawer open']=p.evaluate("document.getElementById('drawer').classList.contains('show')")
    p.evaluate("appShowTab('home')"); p.wait_for_timeout(300)
    R['drawer closed after tab']=not p.evaluate("document.getElementById('drawer').classList.contains('show')")
    R['tab home']=p.evaluate("document.body.dataset.tab")
    p.evaluate("openDrawer()"); p.wait_for_timeout(300); p.evaluate("appShowTab('journal')"); p.wait_for_timeout(300)
    R['tab journal']=(p.evaluate("document.body.dataset.tab"), not p.evaluate("document.getElementById('drawer').classList.contains('show')"))
    # тап на заглавието отваря ☰
    p.evaluate("document.querySelector('header h1').click()"); p.wait_for_timeout(300)
    R['title opens drawer']=p.evaluate("document.getElementById('drawer').classList.contains('show')")
    R['grp aligned']=p.evaluate("(()=>{const bad=[];document.querySelectorAll('details.grp>summary').forEach(su=>{if(!su.offsetParent)return;const n=su.firstElementChild.getBoundingClientRect(),pr=su.getBoundingClientRect();const sum=su.querySelector('.sum');if(sum){const q=sum.getBoundingClientRect();if(q.left>n.left+2)bad.push('sum не е под името')}});return bad})()")
    # P5: достъпност
    p.evaluate("openA11y()"); p.wait_for_timeout(200)
    R['a11y modal']=p.evaluate("document.getElementById('modalTitle')?.innerText||document.querySelector('.modal-content h2')?.innerText")
    base=p.evaluate("parseFloat(getComputedStyle(document.body).zoom||1)")
    p.evaluate("a11ySet('text',2)"); p.wait_for_timeout(200)
    R['zoom big']=(base, p.evaluate("parseFloat(getComputedStyle(document.body).zoom||1)"), p.evaluate("document.documentElement.classList.contains('a11y-t2')"))
    m0=p.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--muted').trim()")
    p.evaluate("a11ySet('hc',true)"); p.wait_for_timeout(200)
    R['hc']=(m0!=p.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--muted').trim()"))
    p.evaluate("a11ySet('tap',true)"); p.wait_for_timeout(200)
    R['tap']=p.evaluate("document.documentElement.classList.contains('a11y-tap')")
    p.evaluate("closeModal()")
    p.reload(); p.wait_for_timeout(1000); p.evaluate("closeModal()")
    R['persist']=p.evaluate("['a11y-t2','a11y-hc','a11y-tap'].every(c=>document.documentElement.classList.contains(c))")
    p.evaluate("a11ySet('text',0);a11ySet('hc',false);a11ySet('tap',false);closeModal()")
    R['settings item']=p.evaluate("(openSettings(),1)"); p.wait_for_timeout(300)
    R['settings has a11y']=p.evaluate("[...document.querySelectorAll('.set-item')].some(x=>x.innerText.includes('Достъпност'))")
    p.evaluate("closeModal()")
    for k,v in R.items(): print(k,'=>',v)
    assert R['zoom big'][1]>R['zoom big'][0] and R['zoom big'][2] and R['hc'] and R['tap'] and R['persist'] and R['settings has a11y'],R
    assert R['grp aligned']==[],R['grp aligned']
    exp={'header sticky':'sticky','eye visible':True,'masked':True,'unmasked':True,'eye icon open':'👁','masked again':True,'drawer open':True,'drawer closed after tab':True,'tab home':'home',
         'tab journal':('journal',True),'title opens drawer':True}
    for k,v in exp.items(): assert R[k]==v,(k,R[k],v)
    assert 'dashboard' not in R['title'] and 'финанси' in R['title'], R['title']
    for sid in ('sec-wallets','sec-pockets','sec-contracts'):
        assert R[sid+' start']==['Скрий ⌃',False,True],(sid,R[sid+' start'])
        assert R[sid+' folded']==['Детайли ›',True,False],(sid,R[sid+' folded'])
        assert R[sid+' line'] and '—'!=R[sid+' line'],(sid,R[sid+' line'])
    assert R['cards badge'] and all('→' in b for b in R['cards badge']),R['cards badge']
    assert not errs, errs
    print('OK t_p26')
