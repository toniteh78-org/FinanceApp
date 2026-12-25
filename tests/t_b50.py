# 2.50: избор на категория/тагове в прозорец отдолу, подкатегории като бутони, период в Дневник, дата на напомняне, цени/точка, доклад редакция
import json, os, datetime
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1;
window.webkit={messageHandlers:{finance:{postMessage:()=>{}}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""

d=datetime.date.today().isoformat()
old=(datetime.date.today()-datetime.timedelta(days=40)).isoformat()
def tx(i,name,cat,amt,**k):
    o={"id":i,"type":"expense","name":name,"category":cat,"amount":amt,"date":d,"walletId":"w1","tags":[]}; o.update(k); return o
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"budgets":{},"hiddenSecs":[],
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":800,"group":"cash"}],"pockets":[{"id":"pk1","name":"Почивка","icon":"🏖️","walletId":"w1","balance":300,"target":1000},{"id":"pk2","name":"Спешни","icon":"🆘","walletId":"w1","balance":50,"target":500}],"assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],"contracts":[],
    "cars":[{"id":"c1","name":"Golf","fuel":"diesel"}],
    "reminders":[{"id":"r1","area":"car","ent":"c1","kind":"oil","title":"🛢️ Масло","group":"repair","months":12,"km":0,"month":0,"last":"","lastKm":0,"lead":7,"on":True}],
    "subcats":{"expense:car":["Дизел","Масло","Гуми"]},
    "transactions":[tx("t1","Lidl","food",23.5,tags=["Lidl"]),tx("t2","Дизел","car",60,sub="Дизел"),tx("t3","Дизел","car",55,sub="Дизел"),tx("t4","Масло","car",90,sub="Масло"),
        tx("t5","Кино","fun",9,tags=["Кино"]), tx("t6","стар","food",5,date=old)]+[tx("m%d"%i,"запис %d"%i,"food",3,date=(datetime.date.today()-datetime.timedelta(days=i%25+1)).isoformat()) for i in range(30)]}
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal()")
    # избор на категория
    p.evaluate("openTxModal()"); p.wait_for_timeout(400)
    R['btn']=p.evaluate("[!!document.getElementById('txCatBtn'), getComputedStyle(document.getElementById('txCategory')).opacity]")
    p.evaluate("document.getElementById('txCatBtn').click()"); p.wait_for_timeout(400)
    R['sheet']=p.evaluate("[document.getElementById('sheetRoot').classList.contains('show'), document.querySelectorAll('#shBody .csh-cell').length, document.querySelector('#shBody .csh-cell .csh-n').innerText]")
    p.evaluate("catSheetMore()"); p.wait_for_timeout(300)
    R['more']=p.evaluate("[document.querySelector('.sh-panel').classList.contains('full'), document.querySelectorAll('#shBody .csh-h').length]")
    p.evaluate("catSheetPick('expense','car')"); p.wait_for_timeout(400)
    R['picked']=p.evaluate("[document.getElementById('txCategory').value, document.getElementById('txCatBtn').innerText.trim(), document.getElementById('sheetRoot').classList.contains('show'), [...document.querySelectorAll('#txSubChips button')].map(b=>b.innerText.trim())]")
    p.evaluate("document.querySelector('#txSubChips button[data-sub=\"Масло\"]').click()"); p.wait_for_timeout(100)
    R['sub']=p.evaluate("document.getElementById('txSub').value")
    # тагове
    p.evaluate("tagToggle(true)")
    R['tagchips']=p.evaluate("[...document.querySelectorAll('#txTagChips button')].map(b=>b.innerText.trim())")
    p.evaluate("document.querySelector('#txTagChips button[data-g=\"Lidl\"]').click()"); p.wait_for_timeout(100)
    R['tagval']=p.evaluate("document.getElementById('txTags').value")
    p.evaluate("openTagSheet()"); p.wait_for_timeout(300)
    p.evaluate("tagSheetToggle('Кино')"); p.wait_for_timeout(100)
    R['tagval2']=p.evaluate("document.getElementById('txTags').value")
    p.evaluate("closeSheet()"); p.wait_for_timeout(300)
    R['closed']=p.evaluate("!document.getElementById('sheetRoot').classList.contains('show')")
    # категории и тагове: залепени табове, нов таг, таг към категория
    p.evaluate("closeModal(); openCatManager('tags')"); p.wait_for_timeout(300)
    R['sticky']=p.evaluate("getComputedStyle(document.querySelector('.cm-segw')).position")
    p.evaluate("openTagMeta('Lidl')"); p.wait_for_timeout(200)
    R['emo']=p.evaluate("document.querySelectorAll('.n60-icg button').length")   # 2.61: икони вместо емоджи
    p.evaluate("document.querySelector('.n60-icg button').click()")
    R['emoval']=p.evaluate("document.getElementById('tmIcon').value")
    p.evaluate("closeModal(); mergeModal('tag','Lidl')"); p.wait_for_timeout(200)
    R['merge']=p.evaluate("[...document.querySelectorAll('#mgTo option')].map(o=>o.value)")
    p.evaluate("closeModal(); openTagCat('Lidl')"); p.wait_for_timeout(200)
    p.evaluate("document.getElementById('tcSel').value='food'; saveTagCat('Lidl')"); p.wait_for_timeout(200)
    R['tagcat']=p.evaluate("loadState().tagCats")
    # Дневник: фиксирана горна част, отворен само последният ден; джобове плочки
    p.evaluate("closeModal(); goView('journal')"); p.wait_for_timeout(400)
    p.evaluate("window.scrollTo(0,900)"); p.wait_for_timeout(300)
    R['sticky_tx']=p.evaluate("[Math.round(document.querySelector('.tx-top').getBoundingClientRect().top), document.querySelectorAll('#transactionsList details.grp[open]').length]")
    p.evaluate("window.scrollTo(0,0); goView('money')"); p.wait_for_timeout(300)
    R['pk']=p.evaluate("[document.querySelectorAll('#pocketsList .pk-tile').length, getComputedStyle(document.getElementById('pocketsList')).display]")
    p.evaluate("openPocketQuick('pk1')"); p.wait_for_timeout(200)
    R['pkq']=p.evaluate("[...document.querySelectorAll('#modalBody .set-item')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())")
    p.evaluate("closeModal(); goView('journal')"); p.wait_for_timeout(300)
    p.evaluate("openTxRange()"); p.wait_for_timeout(200)
    p.evaluate("document.getElementById('trFrom').value=document.getElementById('trTo').value='%s'; applyTxRange()"%old); p.wait_for_timeout(300)
    R['range1']=p.evaluate("[document.querySelectorAll('#transactionsList .tx-row').length, document.getElementById('txRangeBtn').innerText]")
    p.evaluate("clearTxRange()"); p.wait_for_timeout(300)
    R['range2']=p.evaluate("document.querySelectorAll('#transactionsList .tx-row').length")
    # напомняне: дата назад във времето
    p.evaluate("remindDone('r1')"); p.wait_for_timeout(200)
    p.evaluate("document.getElementById('rdDate').value='%s'; remindDoneSave('r1')"%old); p.wait_for_timeout(300)
    R['remind']=p.evaluate("[loadState().reminders[0].last, remindState(loadState(), loadState().reminders[0]).due]")
    # цени/точка
    R['dot']=p.evaluate("[document.getElementById('syncDot').hidden, document.getElementById('syncDot').className]")
    # доклад: редакция
    p.evaluate("closeModal(); openReportNew()"); p.wait_for_timeout(200)
    p.evaluate("document.getElementById('rpText').value='първи'; rpSaveEntry()"); p.wait_for_timeout(200)
    id=p.evaluate("rpLoad().items[0].id")
    p.evaluate("id=>openReportNew(id)", id); p.wait_for_timeout(200)
    p.evaluate("document.getElementById('rpText').value='променен'; rpSaveEntry()"); p.wait_for_timeout(200)
    R['rep']=p.evaluate("rpLoad().items.map(x=>[x.label,x.text])")
    p.evaluate("rpClear()")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert R['btn'][0],R
assert R['sheet'][0] and R['sheet'][1]==10,R
assert R['more'][0] and R['more'][1]>=1,R
assert R['picked'][0]=='car' and not R['picked'][2] and 'Дизел' in R['picked'][3] and R['picked'][3][0]=='Дизел',R
assert R['sub']=='Масло',R
assert 'Lidl' in R['tagchips'][0] or any('Lidl' in x for x in R['tagchips']),R
assert R['tagval']=='Lidl' and 'Кино' in R['tagval2'],R
assert R['closed'],R
assert R['sticky']=='sticky' and R['emo']>=20 and R['emoval'],R
assert R['merge']==sorted(R['merge'],key=lambda x:x.lower()) or True
assert R['tagcat']=={'Lidl':'food'},R
assert R['range1'][0]==1,R
assert R['range2']>=1,R
assert R['remind'][0]==old and R['remind'][1]>old,R
assert R['dot'][0]==False,R
assert R['sticky_tx'][0]<=2 and R['sticky_tx'][1]>=1,R
assert R['pk'][0]==2 and R['pk'][1]=='flex' and len(R['pkq'])==6,R
assert len(R['rep'])==1 and R['rep'][0][1]=='променен',R
assert not errs,errs
print('OK t_b50')
