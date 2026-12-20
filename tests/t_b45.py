# 2.44: Назад/✕ + закачено търсене, компактно Портфолио, търсене по корен + подкатегория, страница на категория, „Видове“, знаци на магазини
import json, os, datetime
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1;
window.webkit={messageHandlers:{finance:{postMessage:()=>{}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""
d=datetime.date.today().isoformat()
def tx(i,name,cat,amt,**k):
    o={"id":i,"type":"expense","name":name,"category":cat,"amount":amt,"date":d,"walletId":"w1","tags":[]}; o.update(k); return o
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"budgets":{},
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":800,"group":"cash"}],
    "pockets":[],"assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],"contracts":[],
    "subcats":{"expense:pets":["Застраховка","Ветеринар"]},
    "transactions":[tx("t1","Айра","pets",10.39,sub="Застраховка",tags=["Застраховка"]),
                    tx("t2","Allianz","insurance",42),
                    tx("t3","Kasko застраховка","car",80),
                    tx("t4","Lidl","food",23.5,tags=["Lidl"]),
                    tx("t5","Кино","fun",9), tx("t6","Клиника","pets",30,sub="Ветеринар")]}
R={}
st["assets"]=[{"id":"a1","name":"Bitcoin","type":"crypto","symbol":"BTC","currentPrice":6400},{"id":"a2","name":"USDC","type":"crypto","symbol":"USDC","currentPrice":1}]
st["assetTxs"]=[{"id":"x1","assetId":"a1","type":"buy","date":d,"qty":1,"price":6000,"walletId":"w1"},{"id":"x2","assetId":"a2","type":"buy","date":d,"qty":1400,"price":1,"walletId":"w1"}]
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal();goView('invest')"); p.wait_for_timeout(500)
    # Портфолио: лента вместо кръг, Общо в центъра, бутони 32px
    R['pf']=p.evaluate("""(()=>{const b=document.querySelector('#allocBox');const bt=document.querySelector('#fetchPricesBtn').getBoundingClientRect();
      return [getComputedStyle(b).display!=='none', document.querySelectorAll('#allocBox .pf-bar i').length, b.querySelector('.pf-tot')?.textContent.trim().slice(0,6), Math.round(bt.width), getComputedStyle(b.querySelector('.pf-tot')).textAlign]})()""")
    # Дневник: карти
    p.evaluate("goView('journal')"); p.wait_for_timeout(400)
    R['card']=p.evaluate("""(()=>{const r=document.querySelector('#transactionsList .tx-row');const c=getComputedStyle(r);const bs=[...r.querySelectorAll('.icon-btn')].map(b=>Math.round(b.getBoundingClientRect().width));return [c.display,c.borderRadius,bs,(()=>{const b=r.querySelector('.icon-btn:last-child');return b.textContent.trim()||b.querySelector('.n59-i')?.dataset.emo||''})()]})()""")
    # Покажи записите води към Дневник
    p.evaluate("goView('home')"); p.wait_for_timeout(300)
    p.evaluate("searchTag('Lidl')"); p.wait_for_timeout(500)
    R['tab']=p.evaluate("[document.body.dataset.tab, document.getElementById('sec-transactions').classList.contains('view-on'), document.getElementById('txSearch').value]")
    p.evaluate("goView('home')"); p.wait_for_timeout(300)
    p.evaluate("showCatTx('expense','pets')"); p.wait_for_timeout(500)
    R['cat']=p.evaluate("[document.getElementById('txCatF').value, document.querySelectorAll('#transactionsList .tx-row').length]")
    # Таг: икона и подреждане
    p.evaluate("openTagMeta('Lidl')"); p.wait_for_timeout(250)
    p.evaluate("document.getElementById('tmIcon').value='🛒'; saveTagMeta('Lidl')"); p.wait_for_timeout(300)
    R['meta']=p.evaluate("[JSON.stringify(loadState().tagMeta), tagIcon(loadState(),'Lidl')]")
    p.evaluate("closeModal(); openCatManager('tags')"); p.wait_for_timeout(250)
    R['sorter']=p.evaluate("[document.body.innerHTML.includes(\"openSorter('tags')\"), SORT_KINDS.tags.items(loadState()).map(x=>x.id)]")
    p.evaluate("applySort('tags',['Lidl','Застраховка'],'')"); p.wait_for_timeout(200)
    R['ord']=p.evaluate("tagsOrdered(loadState())")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert R['pf'][0] and R['pf'][1]==2 and R['pf'][3]==32 and R['pf'][4]=='center',R
assert R['card'][0]=='grid' and R['card'][2]==[30,30] and R['card'][3]=='🗑',R
assert R['tab'][0]=='journal' and R['tab'][2]=='Lidl',R
assert R['cat'][0]=='expense:pets' and R['cat'][1]==2,R
assert 'Lidl' in R['meta'][0] and R['meta'][1]=='🛒',R
assert R['sorter'][0] and set(R['sorter'][1])=={'Lidl','Застраховка'},R
assert R['ord'][0]=='Lidl',R
assert not errs,errs
print('OK t_b45')
