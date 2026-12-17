# 2.35: Накратко (джобове като карта, ⚙️ скрий/подреди, нови карти), едно „Месеци живот“, ⚙️ за Бюджети, „+ Бюджет“ се крие при свита карта, P8/P9
import json, os
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1;
window.webkit={messageHandlers:{finance:{postMessage:()=>{}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,
    "budgets":{"food":{"amount":300,"period":"month"},"transport":{"amount":100,"period":"month"}},
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":800,"group":"cash"}],
    "pockets":[{"id":"p1","name":"Почивка","icon":"🏖","balance":200,"target":1000,"walletId":"w1"},{"id":"p2","name":"Кола","icon":"🚗","balance":100,"target":500,"walletId":"w1"}],
    "assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[{"id":"x1","name":"Телефон","priceEur":900}],
    "contracts":[{"id":"c1","name":"Наем","amount":700,"freq":"monthly","day":1,"start":"2026-01-01","walletId":"w1","active":True}],"transactions":[]}
R={}; bad=[]
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal()")
    labels=lambda: p.evaluate("[...document.querySelectorAll('#summaryBox .sum-card .l')].map(x=>x.innerText.trim())")
    L=labels(); R['cards']=L
    R['pockets small']=any('Джобове' in x for x in L) and not p.evaluate("!!document.querySelector('#summaryBox .sum-pocket')")
    R['pockets sum']=p.evaluate("[...document.querySelectorAll('#summaryBox .sum-card')].find(c=>c.innerText.includes('Джобове'))?.querySelector('.v').innerText.replace(/\\s/g,'')")
    R['new cards']=all(any(k in x for x in L) for k in ('Дългове','Биткойн Стандарт','Договори този месец'))
    R['runway one']=p.evaluate("document.querySelectorAll('.runway-grid .runway-card').length")
    R['runway two nums']=p.evaluate("!!document.getElementById('heroMonths') && !!document.getElementById('heroCashMonths') && document.getElementById('heroCashMonths').closest('.runway-card')===document.getElementById('heroMonths').closest('.runway-card')")
    # ⚙️ Накратко: скрий Дългове, премести Джобове най-горе
    p.evaluate("openSummaryCfg()"); p.wait_for_timeout(200)
    p.evaluate("""(()=>{const rows=[...document.querySelectorAll('#sumCfg .sum-cfg-row')];
      const d=rows.find(r=>r.dataset.id.includes('Дългове')); d.querySelector('input').checked=false;
      const pk=rows.find(r=>r.dataset.id.includes('Джобове')); document.getElementById('sumCfg').prepend(pk); saveSummaryCfg();})()""")
    p.wait_for_timeout(200); L2=labels()
    R['hidden debts']=not any('Дългове' in x for x in L2)
    R['pockets first']='Джобове' in (L2[0] if L2 else '')
    p.evaluate("openSummaryCfg()"); p.wait_for_timeout(150); p.evaluate("saveSummaryCfg(true)"); p.wait_for_timeout(150)
    R['reset back']=any('Дългове' in x for x in labels())
    # Бюджети: ⚙️, свиване, „+ Бюджет“ се крие, Подредба в настройките
    p.evaluate("goTo('money','sec-budgets')"); p.wait_for_timeout(500)
    R['budget gear']=p.evaluate("!!document.querySelector('#sec-budgets .section-head .mini-gear')")
    p.evaluate("miniOf('sec-budgets').open=false;miniSave();renderMiniCards(loadState())"); p.wait_for_timeout(150)
    R['add hidden collapsed']=p.evaluate("getComputedStyle(document.querySelector('#sec-budgets .section-head .btn-add')).display")
    p.evaluate("miniOf('sec-budgets').open=true;miniOf('sec-budgets').edit=true;miniSave();renderMiniCards(loadState())"); p.wait_for_timeout(150)
    R['add shown open']=p.evaluate("getComputedStyle(document.querySelector('#sec-budgets .section-head .btn-add')).display")
    R['budget sorter btn']=p.evaluate("[...document.querySelectorAll('#sec-budgets .mini-edit button')].some(b=>b.innerText.includes('Подредба'))")
    p.evaluate("miniOf('sec-budgets').edit=false;miniSave();renderMiniCards(loadState())")
    # P8: след „Отиди“ заглавието с ⚙️ не е под горната лента
    p.evaluate("qaGo('q4_3')"); p.wait_for_timeout(900)
    R['P8 gear visible']=p.evaluate("""(()=>{const g=document.querySelector('#sec-pockets .section-head .mini-gear').getBoundingClientRect(), h=document.querySelector('header').getBoundingClientRect(); return g.top>=h.bottom-2;})()""")
    p.evaluate("qaBackHide()")
    # P9: „Отиди“ при Нов договор → разделът Договори, без отворен прозорец
    p.evaluate("qaGo('q5_0')"); p.wait_for_timeout(900)
    R['P9 contracts']=p.evaluate("(()=>{const r=document.getElementById('sec-contracts').getBoundingClientRect(); return r.top<500 && r.bottom>0 && !document.getElementById('modal').classList.contains('show')})()")
    p.evaluate("qaBackHide();goView('home');window.scrollTo(0,0)"); p.wait_for_timeout(500); p.screenshot(path="/tmp/t_glance.png", full_page=True)
    if errs: bad.append(f'грешки: {errs[:3]}')
    br.close()
exp={'pockets small':True,'pockets sum':'300€','new cards':True,'runway one':1,'runway two nums':True,'hidden debts':True,'pockets first':True,'reset back':True,
     'budget gear':True,'add hidden collapsed':'none','budget sorter btn':True,'P8 gear visible':True,'P9 contracts':True}
for k,v in exp.items():
    if R.get(k)!=v: bad.append(f'{k}: {R.get(k)!r} ≠ {v!r}')
if R.get('add shown open')=='none': bad.append('+ Бюджет липсва при отворена карта')
print(json.dumps(R,ensure_ascii=False))
print('\n'.join(bad) if bad else 'OK')
raise SystemExit(1 if bad else 0)
