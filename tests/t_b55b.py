# 2.55b: бърз запис, Внимание, умно търсене, категории, семейство, известия: плочки Портфолио/Договори, бързи прозорци отдолу, детайл на запис, сгънат ред тагове (2.50: избор на категория/тагове в прозорец отдолу, подкатегории като бутони, период в Дневник, дата на напомняне, цени/точка, доклад редакция
import json, os, datetime
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1;
window.webkit={messageHandlers:{finance:{postMessage:()=>{}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""

d=datetime.date.today().isoformat()
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"hiddenSecs":[],
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":800,"group":"cash"},{"id":"w2","name":"Банка","icon":"🏦","balance":5,"group":"bank"}],"pockets":[],"assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],
    "contracts":[{"id":"k1","name":"Наем","category":"housing","amount":600,"period":"monthly","day":int(d[8:10]),"walletId":"w2","active":True,"start":"2025-01-01"}],
    "budgets":{"food":{"amount":20,"period":"monthly"}},
    "transactions":[{"id":"t1","type":"expense","name":"Lidl","category":"food","amount":23.5,"date":d,"walletId":"w1","tags":["Дете"],"split":{"me":10}},
                    {"id":"t2","type":"expense","name":"Бензин","category":"transport","amount":50,"date":d,"walletId":"w1"}]}
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e)+' | '+(e.stack or '')[:600])); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal();goView('home')"); p.wait_for_timeout(300)
    R['qa']=p.evaluate("document.querySelectorAll('.qa-row button').length")
    R['attn']=p.evaluate("[...document.querySelectorAll('#attnBox .attn b')].map(e=>e.textContent)")
    # бърз запис
    p.evaluate("openQuickAdd('expense')"); p.wait_for_timeout(400)
    [p.locator(f'#n80Pad [data-k="{k}"]').click() for k in ['1','2',',','4']]
    p.evaluate("document.querySelector('#n80Cats button').click()"); p.wait_for_timeout(150)
    p.evaluate("document.getElementById('txName').value='Кафе';n80Wal('w_'+loadState().wallets[0].id);n80Save()"); p.wait_for_timeout(500)
    R['saved']=p.evaluate("(()=>{const t=loadState().transactions.find(x=>x.name==='Кафе');return t?[t.amount,t.type,t.walletId,!!t.category,document.getElementById('modal').classList.contains('show')]:null})()")
    # търсене
    p.evaluate("openSearch()"); p.wait_for_timeout(200)
    p.fill('#gsQ','lidl 23'); p.wait_for_timeout(200)
    R['gsadd']=p.evaluate("!!document.querySelector('#gsRes .gs-add')")
    p.fill('#gsQ','бензин '+d[:4]); p.wait_for_timeout(200)
    R['gssum']=p.evaluate("document.querySelector('#gsRes .gs-sum')?.textContent||''")
    p.fill('#gsQ','храни'); p.wait_for_timeout(200)
    R['gscat']=p.evaluate("document.querySelectorAll('#gsRes .ctile').length")
    p.evaluate("document.querySelector('#gsRes .ctile').click()"); p.wait_for_timeout(400)
    R['catscr']=p.evaluate("[document.getElementById('anFull').classList.contains('on'), !!document.querySelector('#anBody .cat-hero'), document.querySelectorAll('#anBody .cat-bars i').length]")
    p.screenshot(path='/tmp/t55_cat.png')
    p.evaluate("anClose()"); p.wait_for_timeout(200)
    R['catsback']=p.evaluate("[AN_SEC, document.querySelectorAll('#anBody .ctile').length]")
    p.screenshot(path='/tmp/t55_cats.png')
    p.evaluate("anClose()"); p.wait_for_timeout(200)
    R['closed']=p.evaluate("[AN_SEC, document.getElementById('anFull').classList.contains('on')]")
    # Внимание: тап към бюджети
    p.evaluate("goView('home')"); p.wait_for_timeout(200)
    p.screenshot(path='/tmp/t55_home.png')
    # семейство
    p.evaluate("openFamily()"); p.wait_for_timeout(200)
    p.fill('#famMe','Тони'); p.fill('#famOther','Ани'); p.evaluate("famCreate()"); p.wait_for_timeout(400)
    R['fam']=p.evaluate("[inFamily(), AUTH.user.name, loadState().transactions.find(t=>t.id==='t1').split, Object.keys(loadState().family)]")
    p.evaluate("closeModal(); openTxModal()"); p.wait_for_timeout(200)
    p.evaluate("document.getElementById('txAmount').value='5';txWalletPocket.value='w_'+loadState().wallets[0].id"); p.evaluate("saveTx('')"); p.wait_for_timeout(300)
    R['by']=p.evaluate("(()=>{const s=loadState();const t=s.transactions[s.transactions.length-1];return [t._by===AUTH.user.id, toRecords(s)['settings/household'].family.members.length]})()")
    # известия
    R['notif']=p.evaluate("(()=>{const s=loadState();return pay102(s).filter(x=>/липс|зареди|fehl/i.test(x.body)).map(x=>[x.go,x.title.slice(0,30)])})()")
    p.evaluate("appNotifOff('pay-xyz')"); R['off']=p.evaluate("loadState().notifOff")
    p.evaluate("appNotifGo('contract:k1')"); p.wait_for_timeout(600)
    R['go']=p.evaluate("[document.body.dataset.tab, document.getElementById('modal').classList.contains('show')]")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert R['qa']==3,R
assert any('Хранителни' in x for x in R['attn']),R
assert R['saved'] and R['saved'][0]==12.4 and R['saved'][1]=='expense' and R['saved'][3] and not R['saved'][4],R
assert R['gsadd'],R
assert '−50' in R['gssum'],R
assert R['gscat']>=1 and R['catscr'][0] and R['catscr'][1] and R['catscr'][2]==12,R
assert R['catsback'][0]=='x:cats' and R['catsback'][1]>=1 and R['closed']==[None,False],R
assert R['fam'][0] and R['fam'][1]=='Тони' and 'me' not in R['fam'][2],R
assert R['by']==[True,2],R
assert R['notif'] and R['notif'][0][0]=='wallet:w2',R
assert R['off']==['pay-xyz'],R
assert R['go'][1],R
assert not errs,errs
print('OK t_b55b')
