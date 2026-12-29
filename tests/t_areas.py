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
    p.evaluate("document.body.dataset.tab='stats'")

    S=lambda: p.evaluate("loadState()")
    def SET(id,v): p.evaluate("([i,v])=>{const e=document.getElementById(i);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}",[id.lstrip('#'),v])
    # --- 36: oil change expense with km ---
    p.evaluate("()=>{openTxModal();document.getElementById('txWalletPocket').value='w_'+loadState().wallets[0].id}"); p.wait_for_timeout(200)
    SET('#txAmount','89'); SET('#txCategory','car'); p.evaluate("areaToggle()")
    SET('#arKind','repair'); SET('#txName','Ölwechsel ATU'); p.dispatch_event('#txName','input'); p.wait_for_timeout(100)
    print('rem box on:', p.evaluate("document.getElementById('arRemOn')?.checked"), p.evaluate("document.getElementById('arRemKind').value"), p.evaluate("document.getElementById('arRemKm').value"))
    p.evaluate("(()=>{const c=document.getElementById('arRemOn'); if(c&&!c.checked)c.click()})()"); SET('#arRemKm','20000'); SET('#carKm','52000')
    p.evaluate("saveTx()"); p.wait_for_timeout(300)
    r=[x for x in S()['reminders'] if x['kind']=='oil'][0]; print('oil rem:', r['last'], r['lastKm'], r['km'])
    # TÜV new reminder via expense
    p.evaluate("()=>{openTxModal();document.getElementById('txWalletPocket').value='w_'+loadState().wallets[0].id}"); p.wait_for_timeout(200)
    SET('#txAmount','140'); SET('#txCategory','car'); p.evaluate("areaToggle()"); SET('#arKind','tuv'); p.wait_for_timeout(100)
    p.evaluate("(()=>{const c=document.getElementById('arRemOn'); if(c&&!c.checked)c.click()})()"); p.wait_for_timeout(100)
    print('tuv box:', p.evaluate("document.getElementById('arRemOn')?.checked"), p.evaluate("document.getElementById('arRemMonths').value"))
    p.evaluate("saveTx()"); p.wait_for_timeout(300)
    t=[x for x in S()['reminders'] if x['kind']=='tuv'][0]; print('tuv rem:', t['last'], t['months'], t.get('lead'))
    # pet worm via meds
    p.evaluate("()=>{openTxModal();document.getElementById('txWalletPocket').value='w_'+loadState().wallets[0].id}"); p.wait_for_timeout(200)
    SET('#txAmount','25'); SET('#txCategory','pets'); p.evaluate("areaToggle()"); SET('#arKind','meds'); SET('#txName','Bravecto'); p.dispatch_event('#txName','input'); p.wait_for_timeout(100)
    p.evaluate("(()=>{const c=document.getElementById('arRemOn'); if(c&&!c.checked)c.click()})()"); p.wait_for_timeout(100)
    print('pet guess:', p.evaluate("document.getElementById('arRemKind').value"), p.evaluate("document.getElementById('arRemOn').checked"))
    p.evaluate("saveTx()"); p.wait_for_timeout(300)
    # ordinary repair: off by default
    p.evaluate("()=>{openTxModal();document.getElementById('txWalletPocket').value='w_'+loadState().wallets[0].id}"); p.wait_for_timeout(200)
    SET('#txAmount','300'); SET('#txCategory','car'); p.evaluate("areaToggle()"); SET('#arKind','repair'); SET('#txName','Auspuff'); p.dispatch_event('#txName','input')
    print('plain repair rem on:', p.evaluate("document.getElementById('arRemOn').checked")); p.evaluate("closeModal()")
    # --- 37: buy winter tyres ---
    p.evaluate("()=>{openTxModal();document.getElementById('txWalletPocket').value='w_'+loadState().wallets[0].id}"); p.wait_for_timeout(200)
    SET('#txAmount','480'); SET('#txName','Michelin Alpin 6'); SET('#txCategory','car'); p.evaluate("areaToggle()"); SET('#arKind','tyres'); p.wait_for_timeout(100)
    print('part box:', p.evaluate("document.getElementById('arPart').value"), p.evaluate("document.getElementById('arPSeason').value"))
    SET('#arPName','Michelin Alpin 6'); SET('#carKm','52500')
    p.evaluate("saveTx()"); p.wait_for_timeout(300)
    parts=S().get('carParts',[]); print('parts:', [(x['name'],x['season'],x['alpine'],x['mounts']) for x in parts])
    print('winter rem auto:', [x['kind'] for x in S()['reminders'] if x['area']=='car'])
    # manual summer set (not mounted), add tread, swap
    p.evaluate("openPartForm('k1','')"); p.wait_for_timeout(150)
    p.select_option('#pfSeason','summer'); p.fill('#pfName','Conti EcoContact'); p.fill('#pfSince','2024-04-01'); p.fill('#pfKm','20000'); p.uncheck('#pfMount'); p.evaluate("savePart('k1','')"); p.wait_for_timeout(200)
    p.evaluate("""(()=>{const s=loadState(); const x=s.carParts.find(q=>q.name==='Conti EcoContact'); x.mounts=[{from:'2024-04-01',fromKm:20000,to:'2024-10-15',toKm:26000},{from:'2025-04-01',fromKm:36000,to:'2025-10-20',toKm:43000}]; saveState(s);})()""")
    p.evaluate("openTyreSwap('k1')"); p.wait_for_timeout(150)
    print('swap chips:', p.evaluate("[...document.querySelectorAll('#swSets .chip')].map(c=>c.innerText)"))
    p.fill('#swKm','53000'); p.fill('#swTread','3.5'); p.evaluate("saveTyreSwap('k1')"); p.wait_for_timeout(300)
    for x in S()['carParts']: print(' ', x['name'], 'mounted', any('to' not in m for m in x['mounts']), x.get('tread'))
    html=p.evaluate("document.querySelector('.modal')?.innerText || document.body.innerText.slice(0,0)")
    print('form parts:', [l for l in p.evaluate("document.getElementById('modalBody')?.innerText || ''").split('\n') if 'km' in l][:4])
    # warnings: winter set w/o alpine
    p.evaluate("(()=>{const s=loadState(); s.carParts[0].alpine=false; saveState(s); render();})()")
    p.evaluate("document.body.dataset.tab='stats'; asOf('car').size='large'; renderAreaCards(loadState())")
    print('card warn:', [l for l in p.evaluate("document.getElementById('carStatsBox').innerText").split('\n') if '⚠️' in l])
    p.evaluate("openFineInfo('winter')"); p.wait_for_timeout(100)
    print('fine links:', p.evaluate("[...document.querySelectorAll('.modal a')].map(a=>a.href)"))
    # notifications lead
    p.evaluate("window.__msgs=[]; notifyKeys.areas=null; syncAreaNotifications(loadState())")
    n=p.evaluate("window.__msgs.filter(m=>m.notify||m.type==='notify'||JSON.stringify(m).includes('area-')).map(m=>JSON.stringify(m)).join('').slice(0,0)")
    items=[(i['date'],i['title'],i['body'][:60]) for m in p.evaluate("window.__msgs") if m.get('type')=='notify' and m.get('group')=='areas' for i in m['items']]
    print('notifs:', items)
    # 34: pills
    p.evaluate("closeModal(); asOf('car').size='small'; renderAreaCards(loadState())")
    print('pill:', p.evaluate("document.querySelector('#carStatsBox .det-pill')?.innerText"), '| summary after:', p.evaluate("getComputedStyle(document.querySelector('details.grp>summary'),'::after').content"))
    p.evaluate("document.body.dataset.tab='home'"); p.wait_for_timeout(200); p.screenshot(path='t54_home.png')
    p.evaluate("document.body.dataset.tab='stats'"); p.evaluate("document.getElementById('sec-cars').scrollIntoView()"); p.wait_for_timeout(150); p.screenshot(path='t54_stats.png')
    p.evaluate("openAreaForm('car','k1')"); p.wait_for_timeout(200); p.evaluate("document.querySelector('.set-sep:last-of-type')?.scrollIntoView()"); p.screenshot(path='t54_form.png')
    p.evaluate("(()=>{const m=document.querySelector('.modal-body')||document.querySelector('.modal'); const seps=[...document.querySelectorAll('.set-sep')]; seps[seps.length-1].scrollIntoView({block:'start'});})()"); p.wait_for_timeout(200); p.screenshot(path='t54_parts.png')
    p.evaluate("closeModal(); document.body.dataset.tab='accounts'"); p.wait_for_timeout(200)
    p.evaluate("document.querySelector('details.grp')?.scrollIntoView({block:'center'})"); p.wait_for_timeout(150); p.screenshot(path='t54_grp.png')
    print('errors', errs)
    assert not errs, errs
