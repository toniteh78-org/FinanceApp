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
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal();goView('invest')"); p.wait_for_timeout(500)
    # 2) Портфолио: бутоните не покриват заглавието
    R['pf']=p.evaluate("""(()=>{const t=document.querySelector('#sec-assets .pf-title h2').getBoundingClientRect(),b=document.querySelector('#sec-assets .pf-btns').getBoundingClientRect(),c=document.querySelector('#sec-assets').getBoundingClientRect();
      const ov=!(b.left>=t.right-0.5||b.top>=t.bottom-0.5||b.bottom<=t.top+0.5);return [ov,b.right<=c.right,b.left>=c.left]})()""")
    # 1) без маркиране в екрана за подреждане
    p.evaluate("openArrangeSecs('money')"); p.wait_for_timeout(200)
    R['nosel']=p.evaluate("(()=>{const e=document.getElementById('ovHint');const c=getComputedStyle(e);const ev=new Event('selectstart',{bubbles:true,cancelable:true});e.dispatchEvent(ev);return [c.userSelect||c.webkitUserSelect,ev.defaultPrevented]})()")
    p.evaluate("ovClose()")
    # 3) Тагове
    p.evaluate("openCatManager('tags')"); p.wait_for_timeout(250)
    R['tag rows']=p.evaluate("[...document.querySelectorAll('#modalBody .cm-tap .n b')].map(b=>b.textContent.trim())")
    R['tag btns']=p.evaluate("document.querySelectorAll('#modalBody .cm-row .btn-sm').length")
    p.evaluate("document.querySelector('#modalBody .cm-tap').click()"); p.wait_for_timeout(250)
    R['tag page']=p.evaluate("[document.getElementById('modalTitle').textContent,[...document.querySelectorAll('#modalBody .set-item')].map(b=>b.children[1].firstChild.textContent.trim()),getComputedStyle(document.getElementById('modalBack')).display]")
    p.evaluate("closeModal()")
    # 4) Дневник: сумите са подравнени и текстът ползва широчината
    p.evaluate("goView('journal')"); p.wait_for_timeout(400)
    R['rows']=p.evaluate("""[...document.querySelectorAll('#transactionsList .tx-row')].map(r=>{const a=r.querySelector('.tx-amount').getBoundingClientRect(),i=r.querySelector('.tx-info').getBoundingClientRect(),w=r.getBoundingClientRect();return [Math.round(a.right),Math.round(i.width/w.width*100),Math.round(a.width)]})""")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert R['pf']==[False,True,True],R
assert R['nosel'][0]=='none' and R['nosel'][1],R
assert len(R['tag rows'])>=1 and R['tag btns']==0,R
assert R['tag page'][0].startswith('#') and len(R['tag page'][1])==5 and R['tag page'][2]!='none',R
assert len(R['rows'])>=4 and len({x[0] for x in R['rows']})==1 and all(x[1]>=62 for x in R['rows']),R
assert not errs,errs
print('OK t_b44')
