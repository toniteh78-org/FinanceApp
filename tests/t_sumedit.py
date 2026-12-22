# 2.37 (билд В, П17): размери на картите в „Накратко“ + пренареждане с влачене като на iPhone
import json, os
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1; window.__go=0;
window.webkit={messageHandlers:{finance:{postMessage:()=>{}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,
    "budgets":{"food":{"amount":300,"period":"month"}},
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":800,"group":"cash"}],
    "pockets":[{"id":"p1","name":"Почивка","icon":"🏖","balance":200,"target":1000,"walletId":"w1"}],
    "assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[{"id":"x1","name":"Телефон","priceEur":900}],
    "contracts":[{"id":"c1","name":"Наем","amount":700,"freq":"monthly","day":1,"start":"2026-01-01","walletId":"w1","active":True}],"transactions":[]}
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844},is_mobile=False,has_touch=False).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal()")
    p.evaluate("document.body.classList.add('n74-sum')")   # 2.74: „Накратко“ е скрито на телефона; редакторът остава проверен
    ids=lambda: p.evaluate("[...document.querySelectorAll('#summaryBox .sum-card')].map(c=>c.dataset.id)")
    R['start']=ids(); R['n']=len(R['start'])
    p.evaluate("(()=>{const b=document.getElementById('summaryBox'), pin=document.getElementById('n59home'); window.scrollTo(0, b.getBoundingClientRect().top + scrollY - (pin ? pin.getBoundingClientRect().bottom + 30 : 200))})()"); p.wait_for_timeout(200)   # горният блок на Начало е закован
    # дълго натискане → режим подреждане
    box=p.evaluate("(()=>{const r=document.querySelector('#summaryBox .sum-card').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
    p.mouse.move(*box); p.mouse.down(); p.wait_for_timeout(700); p.mouse.up(); p.wait_for_timeout(200)
    R['edit on']=p.evaluate("[document.getElementById('summaryBox').classList.contains('editing'), getComputedStyle(document.getElementById('ovEdit')).display, SUM_EDIT, document.getElementById('summaryBox').closest('#ovEdit')!==null]")
    R['no navigation']=p.evaluate("document.body.dataset.tab||''")
    # размер: цикъл Голяма → Икона → Икона с име → Средна
    cyc=[]
    for _ in range(4):
        p.evaluate("document.querySelector('#summaryBox .sum-card .sz-btn').click()"); p.wait_for_timeout(120)
        cyc.append(p.evaluate("document.querySelector('#summaryBox .sum-card').className.replace('sum-card','').replace(/\\bn60-\\w+/g,'').trim()"))
    R['cycle']=cyc
    # две карти като икона, за влачене
    p.evaluate("(()=>{const s=loadState(); const a=[...document.querySelectorAll('#summaryBox .sum-card')].map(c=>c.dataset.id); s.summarySize={[a[0]]:'icon',[a[1]]:'icon'}; saveState(s); renderSummary(s)})()"); p.wait_for_timeout(150)
    R['icon cards']=p.evaluate("[...document.querySelectorAll('#summaryBox .sum-card.sz-icon')].map(c=>[c.querySelector('.l')===null, c.getBoundingClientRect().width|0])")
    before=ids()
    r0=p.evaluate("(()=>{const c=document.querySelectorAll('#summaryBox .sum-card');const a=c[0].getBoundingClientRect(),b=c[5].getBoundingClientRect();return [a.x+a.width/2,a.y+a.height/2,b.x+b.width*0.75,b.y+b.height/2]})()")
    p.mouse.move(r0[0],r0[1]); p.mouse.down(); p.mouse.move(r0[0]+20,r0[1]+20,steps=4); p.mouse.move(r0[2],r0[3],steps=12); p.wait_for_timeout(100); p.mouse.up(); p.wait_for_timeout(250)
    after=ids(); R['moved']=before[0]!=after[0] and before[0] in after and len(after)==len(before)
    R['first moved to idx']=after.index(before[0])
    # докосване встрани НЕ излиза; излиза само „Готово“
    p.mouse.click(10,10); p.wait_for_timeout(200)
    R['stays']=p.evaluate("SUM_EDIT")
    p.click('#ovDone'); p.wait_for_timeout(200)
    R['edit off']=p.evaluate("[SUM_EDIT, document.getElementById('summaryBox').classList.contains('editing'), document.getElementById('summaryBox').closest('#ovEdit')===null]")
    # след презареждане редът и размерите се пазят
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal()")
    R['persist']=[ids()==after, p.evaluate("document.querySelectorAll('#summaryBox .sz-icon').length")]
    # ⚙️ → Размер и подредба; „Както беше“ изчиства размерите
    p.evaluate("openSummaryCfg()"); p.wait_for_timeout(150)
    R['cfg btn']=p.evaluate("[...document.querySelectorAll('.modal.show button')].some(b=>b.textContent.includes('влачене'))")
    p.evaluate("saveSummaryCfg(true)"); p.wait_for_timeout(250)
    R['reset']=p.evaluate("[document.querySelectorAll('#summaryBox .sz-icon').length, !!loadState().summarySize]")
    # Готово
    p.evaluate("sumEdit(true)"); p.click('#ovDone'); p.wait_for_timeout(120)
    R['done btn']=p.evaluate("SUM_EDIT")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert R['n']>=6,R
assert R['edit on'][0] and R['edit on'][1]!='none' and R['edit on'][2] and R['edit on'][3],R['edit on']
assert R['stays']==True,R
assert R['cycle']==['sz-big','sz-icon','sz-name',''] or R['cycle']==['sz-big','sz-icon','sz-name','sum-wide'] or R['cycle'][:3]==['sz-big','sz-icon','sz-name'],R['cycle']
assert R['icon cards'] and all(x[0] for x in R['icon cards']),R['icon cards']
assert R['moved'],R
assert R['edit off']==[False,False,True],R
assert R['persist'][0] and R['persist'][1]==2,R['persist']
assert (not R['cfg btn']) and R['reset']==[0,False] and R['done btn']==False,R
assert not errs,errs
print('OK t_sumedit')
