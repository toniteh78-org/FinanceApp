# 2.38 (билд Б, П14+П16): подкатегории и платени договори
import json, os, datetime
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1;
window.webkit={messageHandlers:{finance:{postMessage:()=>{}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""
today=datetime.date.today()
day=min(today.day,28)
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"budgets":{},
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":1000,"group":"cash"}],"pockets":[],
    "assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],
    "subcats":{"expense:housing":["Наем","Интернет"]},
    "contracts":[{"id":"c1","name":"Интернет","amount":40,"period":"monthly","day":28,"start":today.replace(day=1).isoformat(),"walletId":"w1","category":"housing","sub":"Интернет","active":True},
                 {"id":"c2","name":"Наем","amount":700,"period":"monthly","day":1,"start":today.replace(day=1).isoformat(),"walletId":"w1","category":"housing","active":True}],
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
    # подкатегории в „Нов разход“
    p.evaluate("openTxModal()"); p.wait_for_timeout(200)
    p.evaluate("(()=>{const c=document.getElementById('txCategory'); c.value='housing'; c.dispatchEvent(new Event('change'))})()")
    R['sub opts']=p.evaluate("[...document.querySelectorAll('#txSub option')].map(o=>o.textContent)")
    p.evaluate("document.getElementById('txSub').value='Наем'; document.getElementById('txAmount').value='50'; txWalletPocket.value='w_'+loadState().wallets[0].id; saveTx('')"); p.wait_for_timeout(300)
    R['tx sub']=p.evaluate("loadState().transactions.map(t=>t.sub)")
    # мениджър: добавяне, преименуване, подреждане
    p.evaluate("openSubManager('expense','housing')"); p.wait_for_timeout(150)
    p.evaluate("n64NewSub('expense','housing',()=>{}); document.getElementById('n64nsName').value='Ремонти'; n64NsSave()"); p.wait_for_timeout(150)
    p.evaluate("(()=>{const s=loadState(),k='expense:housing',l=s.subcats[k],x=l.splice(2,1);l.splice(1,0,...x);saveState(s)})()")
    R['subs']=p.evaluate("loadState().subcats['expense:housing']")
    # rename чрез prompt е приет без текст (dialog accept) → без промяна; ръчно:
    p.evaluate("(()=>{const s=loadState(); s.subcats['expense:housing']=['Наем','Интернет','Ремонти']; saveState(s)})()")
    p.evaluate("sub103('expense','housing','Наем'); document.getElementById('scN').value='Квартира'; sSave103('expense','housing','Наем')"); p.wait_for_timeout(100)
    R['renamed']=p.evaluate("[loadState().subcats['expense:housing'][0], loadState().transactions[0].sub]")
    # статус на договорите
    R['status']=p.evaluate("(()=>{const s=loadState(); return s.contracts.map(c=>{const x=contractStatus(s,c); return x&&x.st})})()")
    p.evaluate("render()"); p.wait_for_timeout(200)
    R['badges']=p.evaluate("document.querySelectorAll('#contractsBox .g7').length>=1&&/(1 чака|2 чакат|2 договора)/.test(document.querySelector('#contractsBox').textContent)")
    # „Платено“ без категория/подкатегория е невъзможно; после платено
    p.evaluate("openPaidModal('c1')"); p.wait_for_timeout(150)
    p.evaluate("document.getElementById('pdAmount').value='43.5'; document.getElementById('pdSub').value=''; savePaid('c1')"); p.wait_for_timeout(200)
    R['need sub']=p.evaluate("loadState().transactions.filter(t=>t.contractId==='c1').length")
    p.evaluate("document.getElementById('pdSub').value='Интернет'; savePaid('c1')"); p.wait_for_timeout(300)
    R['paid']=p.evaluate("(()=>{const s=loadState(); const t=s.transactions.find(t=>t.contractId==='c1'); return [t.amount,t.sub,t.category,contractStatus(s,s.contracts[0]).st,s.wallets[0].balance]})()")
    # Накратко: остава / платено вече
    R['card']=p.evaluate("(()=>{const s=loadState(); renderSummary(s); const c=[...document.querySelectorAll('#summaryBox .sum-card')].find(x=>x.textContent.includes('Договори този месец')); return c? c.textContent.replace(/\\s+/g,' ') : null})()")
    # авто-договорът не се записва втори път
    p.evaluate("(()=>{const s=loadState(); const c=s.contracts[0]; s.recurring=[{id:'r1',contractId:'c1',type:'expense',walletId:'w1',category:'housing',sub:'Интернет',name:'Интернет',amount:40,day:%d,period:'monthly',next:'%s'}]; c.recurringId='r1'; saveState(s); runRecurring()})()"%(today.day,today.isoformat()))
    R['no dup']=p.evaluate("loadState().transactions.filter(t=>t.contractId==='c1').length")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert R['sub opts'][0].startswith('—') and 'Наем' in R['sub opts'] and R['sub opts'][-1].startswith('＋'),R['sub opts']
assert R['tx sub']==['Наем'],R
assert 'Ремонти' in R['subs'],R
assert R['renamed']==['Квартира','Квартира'],R['renamed']
assert R['status'][0] in ('soon','late') and R['status'][1] in ('soon','late'),R['status']
assert R['badges'] is True,R   # 2.97: договорите са в групи „За какво“
assert R['need sub']==0,R
assert R['paid'][:4]==[43.5,'Интернет','housing','paid'] and abs(R['paid'][4]-(1000-50-43.5))<0.01,R['paid']
assert R['card'] and 'платено вече' in R['card'] and '43,50' in R['card'],R['card']
assert R['no dup']==1,R
assert not errs,errs
print('OK t_b38')
