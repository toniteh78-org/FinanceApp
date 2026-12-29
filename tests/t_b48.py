# 2.48: Доклад — бутон в лентата, записи със скрийншот (смален), номера по билд, файл през „export“, изчистване
import json, os, base64
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1; window.__msgs=[];
window.webkit={messageHandlers:{finance:{postMessage:m=>window.__msgs.push(m)}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"budgets":{},
    "wallets":[{"id":"w1","name":"Кеш","icon":"💵","balance":800,"group":"cash"}],"pockets":[],"assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],"contracts":[],"transactions":[]}
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT)
    import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st)); localStorage.removeItem('finance_reports_v1')}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("closeModal()")
    R['btn']=p.evaluate("(()=>{openDrawer();const b=[...document.querySelectorAll('#drBody .dr-mini')].find(x=>x.innerText.includes('Доклад'));const r=b?b.getBoundingClientRect():{width:0,height:0};closeDrawer();return [r.width>0&&r.height>0, Math.round(Math.min(r.width,48))]})()")   # 2.59: Доклад е в менюто
    ver=p.evaluate("document.querySelector('meta[name=finance-version]').content"); short='.'.join(ver.split('.')[:2])
    # нов запис: текст + скрийншот
    p.evaluate("openReport()"); p.wait_for_timeout(200)
    R['title']=p.evaluate("document.getElementById('modalTitle').textContent")
    p.evaluate("openReportNew()"); p.wait_for_timeout(200)
    p.fill('#rpText','Бутонът излиза от рамката'); p.evaluate("rpKind('idea')")
    png=base64.b64decode(p.evaluate("(()=>{const c=document.createElement('canvas');c.width=1170;c.height=2532;const x=c.getContext('2d');for(let i=0;i<500;i++){x.fillStyle='hsl('+(i*7%360)+',70%,50%)';x.fillRect((i*37)%1170,(i*91)%2532,220,220)}return c.toDataURL('image/png').split(',')[1]})()"))
    p.set_input_files('#rpFile',files=[{'name':'shot.png','mimeType':'image/png','buffer':png}]); p.wait_for_timeout(800)
    R['thumbs']=p.evaluate("document.querySelectorAll('#rpThumbs img').length")
    p.evaluate("rpSaveEntry()"); p.wait_for_timeout(200)
    p.evaluate("openReportNew()"); p.wait_for_timeout(150)
    p.fill('#rpText','Втори запис'); p.evaluate("rpSaveEntry()"); p.wait_for_timeout(200)
    d=p.evaluate("JSON.parse(localStorage.getItem('finance_reports_v1'))")
    R['labels']=[i['label'] for i in d['items']]; R['kind']=d['items'][0]['kind']
    R['imgKB']=round(len(d['items'][0]['imgs'][0])/1024); R['imgs2']=len(d['items'][1]['imgs'])
    R['inState']=p.evaluate("JSON.stringify(loadState()).includes('Втори запис')")
    R['listN']=p.evaluate("document.querySelectorAll('#rpList .rp-item').length")
    # изтриване и ново число продължава
    p.evaluate("rpDel(JSON.parse(localStorage.getItem('finance_reports_v1')).items[1].id)"); p.wait_for_timeout(150)
    p.evaluate("openReportNew()"); p.wait_for_timeout(150); p.fill('#rpText','Трети'); p.evaluate("rpSaveEntry()"); p.wait_for_timeout(150)
    R['labels2']=p.evaluate("JSON.parse(localStorage.getItem('finance_reports_v1')).items.map(i=>i.label)")
    # приключване
    p.evaluate("window.__msgs.length=0; rpFinish()"); p.wait_for_timeout(200)
    m=p.evaluate("window.__msgs.filter(x=>x.type==='export')")
    R['export']=[m[0]['name'] if m else None, ('Бутонът излиза' in m[0]['json'] and 'data:image/jpeg' in m[0]['json'] and 'Трети' in m[0]['json']) if m else None]
    # изчистване
    p.evaluate("rpClear()"); p.wait_for_timeout(150)
    R['cleared']=p.evaluate("JSON.parse(localStorage.getItem('finance_reports_v1')).items.length")
    R['counter']=p.evaluate("JSON.parse(localStorage.getItem('finance_reports_v1')).counters")
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert not R['btn'][0],R   # 3.03: „Доклад“ вече не е в менюто
assert R['title'].endswith('Доклад'),R
assert R['thumbs']==1 and R['kind']=='idea' and R['imgKB']<250 and R['imgs2']==0,R
assert R['labels']==[short+' #1',short+' #2'] and not R['inState'] and R['listN']==2,R
assert R['labels2']==[short+' #1',short+' #3'],R
assert R['export'][0].startswith('doklad-') and R['export'][0].endswith('.html') and R['export'][1],R
assert R['cleared']==0 and R['counter'][short]==3,R
assert not errs,errs
print('OK t_b48')
