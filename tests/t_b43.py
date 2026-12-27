# 2.43: Назад/✕ + закачено търсене, компактно Портфолио, търсене по корен + подкатегория, страница на категория, „Видове“, знаци на магазини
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
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal();goView('invest')"); p.wait_for_timeout(500)
    # 3) Портфолио: ＋ и ⋯ вътре в картата, нищо не стърчи
    R['pf']=p.evaluate("""(()=>{const c=document.querySelector('#sec-assets').getBoundingClientRect();
      const bs=[...document.querySelectorAll('#sec-assets .pf-btns button')].map(b=>{const r=b.getBoundingClientRect();return [b.className.includes('pf-add'),Math.round(r.width),r.right<=c.right+0.5,r.left>=c.left]});
      return bs})()""")
    p.click('#pfMore'); p.wait_for_timeout(200)
    R['pf menu']=p.evaluate("[...document.querySelectorAll('#modalBody .set-item')].map(b=>b.textContent.replace(/\\s+/g,' ').trim())")
    p.evaluate("closeModal()")
    # 2) Настройки: закачено търсене + отчетливи Назад/✕
    p.evaluate("openSettings()"); p.wait_for_timeout(300)
    R['sticky']=p.evaluate("getComputedStyle(document.querySelector('.set-sw')).position")
    p.evaluate("document.querySelector('#modal .modal-content').scrollTop=400"); p.wait_for_timeout(100)
    R['sticky pos']=p.evaluate("(()=>{const h=document.querySelector('#modal .modal-header').getBoundingClientRect(),s=document.querySelector('.set-sw').getBoundingClientRect();return [Math.round(s.top-h.bottom)]})()")
    p.evaluate("document.querySelector('#modal .set-item').click()"); p.wait_for_timeout(250)
    R['back']=p.evaluate("(()=>{const b=document.getElementById('modalBack'),c=document.getElementById('modalClose');return [getComputedStyle(b).display,getComputedStyle(b).backgroundColor!==getComputedStyle(c).backgroundColor,Math.round(c.getBoundingClientRect().width)]})()")
    p.evaluate("closeModal()")
    # 4) търсене по корен + подкатегория
    p.evaluate("TXF.q='';goView('journal')" if False else "goView('journal')"); p.wait_for_timeout(400)
    p.evaluate("TXF.q='застраховки';renderTransactions(loadState())"); p.wait_for_timeout(200)
    R['search']=p.evaluate("[...document.querySelectorAll('#transactionsList .tx-desc')].map(e=>e.textContent.replace(/\\s+/g,' ').trim())")
    p.evaluate("TXF.q='ветерин';renderTransactions(loadState())")
    R['search2']=p.evaluate("document.querySelectorAll('#transactionsList .tx-desc').length")
    p.evaluate("TXF.q='';renderTransactions(loadState())")
    # 6) „Видове“
    R['kind opts']=p.evaluate("[...document.querySelectorAll('#txCatF option')].map(o=>o.value).filter(v=>v.startsWith('kind:'))")
    p.evaluate("TXF.cat='kind:insurance';renderTransactions(loadState())"); p.wait_for_timeout(200)
    R['kind']=p.evaluate("document.getElementById('transactionsList').innerText.replace(/\\s+/g,' ').slice(0,400)")
    R['kind n']=p.evaluate("document.querySelectorAll('#transactionsList .tx-desc').length")
    p.evaluate("TXF.cat='';renderTransactions(loadState())")
    # 7) знак на магазин
    R['mark']=p.evaluate("document.querySelectorAll('#transactionsList .st-mark').length")
    R['mark62']=p.evaluate("[...document.querySelectorAll('#transactionsList .st-mark')].every(m=>m.classList.contains('n62-tm')&&m.querySelector('svg,.a91'))")   # 2.62: всеки ред — стъклена иконка на категорията
    # 5) страница на категория
    p.evaluate("openCatManager('expense')"); p.wait_for_timeout(250)
    R['rows']=p.evaluate("document.querySelectorAll('#modalBody .cm-tap').length")
    R['row0']=p.evaluate("document.querySelector('#modalBody .cm-tap .n b').textContent.trim()")
    p.evaluate("[...document.querySelectorAll('#modalBody .cm-tap')].find(b=>b.textContent.includes('Домашни')).click()"); p.wait_for_timeout(250)
    R['page title']=p.evaluate("document.getElementById('modalTitle').textContent")
    R['page items']=p.evaluate("[...document.querySelectorAll('#modalBody .set-item, #modalBody .n60-acts button')].map(b=>b.children[1].firstChild.textContent.trim())")
    R['page back']=p.evaluate("getComputedStyle(document.getElementById('modalBack')).display")
    p.evaluate("[...document.querySelectorAll('#modalBody .set-item, #modalBody .n60-acts button')].find(b=>b.textContent.includes('Подкатегории')).click()"); p.wait_for_timeout(250)
    R['subs']=p.evaluate("document.getElementById('modalTitle').textContent+'|'+document.getElementById('modalBody').innerText.replace(/\\s+/g,' ').slice(0,200)")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert len(R['pf'])==3 and all(x[2] and x[3] for x in R['pf']) and R['pf'][2][0] and max(x[1] for x in R['pf'])<=44,R
assert len(R['pf menu'])==2 and 'борса' in R['pf menu'][0] and 'CSV' in R['pf menu'][1],R
assert R['sticky']=='sticky' and abs(R['sticky pos'][0])<=2,R
assert R['back'][0]!='none' and R['back'][1] and R['back'][2]>=36,R
assert any('Айра' in x for x in R['search']) and len(R['search'])>=3,R
assert R['search2']==1,R
assert R['kind opts']==['kind:insurance'],R
assert R['kind n']==3 and 'общо' in R['kind'] and 'Домашни любимци' in R['kind'] and 'Автомобил' in R['kind'],R
assert R['mark']>=1 and R['mark62'],R
assert R['rows']>=4 and 'Домашни' in R['page title'] and R['page back']!='none',R
assert any(x.startswith('Подкатегории') for x in R['page items']) and 'Преименувай' in R['page items'],R
assert 'Застраховка' in R['subs'] and 'Ветеринар' in R['subs'],R
assert not errs,errs
print('OK t_b43')
