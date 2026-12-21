# 2.61: нито едно емоджи на нито един екран и прозорец (с пълни данни); листовете следват пръста; новото „Делене и дългове“
import json, os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'t_b57.py'),encoding='utf-8').read().split("R={}")[0])
st['assets']=[{"id":"a1","name":"Bitcoin","type":"crypto","symbol":"BTC","currentPrice":60000},{"id":"a2","name":"Vanguard FTSE All-World","type":"etf","symbol":"VWCE","currentPrice":120}]
st['assetTxs']=[{"id":"x1","assetId":"a1","type":"buy","date":d,"qty":0.01,"price":50000,"walletId":"w1"},{"id":"x2","assetId":"a2","type":"buy","date":d,"qty":5,"price":100,"walletId":"w1"}]
st['customStats']=[{"id":"cs1","name":"Lidl","icon":"📊","cats":["food"],"tags":[],"card":True}]
st['contracts']=[{"id":"k1","name":"Netflix","amount":13.99,"day":int(T.day),"period":"monthly","category":"subscriptions","walletId":"w2","start":"2026-01-01","active":True},{"id":"k2","name":"Наем","amount":650,"day":1,"period":"monthly","category":"rent","walletId":"w2","start":"2026-01-01","active":True}]
st['transactions'][0]['tags']=['Lidl']
st['transactions'].append({"id":"t20","type":"expense","name":"Вечеря","category":"food","amount":96,"date":d,"walletId":"w2","_by":"m1","split":{"m1":48,"m2":48}})

st['contacts']=[{"id":"x1","name":"Иван"}]
st['splitRules']=[{"id":"sr1","kind":"cat","key":"food","split":{"m1":50,"m2":50}}]
st['transactions'].append({"id":"t21","type":"expense","name":"🛢️ Смяна на масло","category":"transport","amount":80,"date":d,"walletId":"w1","split":{"x1":40}})
st['wishlist']=[{"id":"wi1","name":"iPhone 🍏","priceEur":999,"icon":"📱"}]
st['recurring']=[{"id":"rc1","type":"expense","name":"Фитнес","amount":30,"category":"food","walletId":"w1","period":"monthly","day":5,"next":d}]
st['carParts']=[{"id":"cp1","car":"c1","name":"Зимни гуми","kind":"tires"}]
CALLS=[l.strip() for l in """openDebts()
openSettle(Object.keys(ledger(loadState()))[0])
openDebtsSheet()
openWalletPage('w1')
openEntPage('car','c1')
openEntPage('pet','pt1')
openRemindForm('car','c1')
openPartForm('c1')
openPaidModal('k1')
openPocketActionModal('p1','add')
openPocketQuick('p1')
openBudgetModal('food')
openBudgetModal()
openBudgetsSheet()
openWishModal()
openWishDetails('wi1')
openAssetDetails('a1')
openPeriodTx(todayStr().slice(0,8)+'01',todayStr(),'expense')
openPeriodTrades('2000-01-01',todayStr())
openStatTx('food')
openSubManager('expense','food')
openCatManager('expense')
openCatMeta('expense','food')
openTagMeta('Lidl')
openCatRules()
openCustomStat('cs1')
openCustomStat()
mergeModal('tag','Lidl')
openTxModal('t20')
openTxModal('t21')
openQuickAdd('expense')
openCatSheet()
openTagSheet()
openTxRange()
openTxBulk('all')
openBalancesModal()
openExpenseModal()
openRunway()
openReport()
openReportNew()
openTaxReport()
openDuplicates()
openImportList()
openExport()
openPrivacy()
openCopies()
openFsync()
openICloud()
openThemeModal()
openLangModal()
openA11y()
openIconPrefs()
openTextSize()
openNews(true)
openSettings()
openFamily()
n57Kids()
n57Kid('m3')
n57Odo('c1')
openArrange('wallets')
openPortfolioMenu()
openNotifs()
openPlus()
openDrawer()
anOpen('sec-stats')
anOpen('cs:cs1')
openArea('car')
openArea('pet')
openContractModal('k1')
openCars()""".split("\n")]
R={'bad':{}}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844},has_touch=True).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e)[:200])); p.on('dialog',lambda x: x.dismiss())
    p.add_init_script(INIT); import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st)); localStorage.setItem('finance_family_me','m1')}", st)
    p.reload(); p.wait_for_timeout(1500); p.evaluate("MODAL_LOCK=false;closeModal()")
    EMO="""(()=>{const out=[];const vis=e=>{for(let x=e;x&&x.nodeType===1;x=x.parentElement){const c=getComputedStyle(x);if(c.display==='none'||c.visibility==='hidden'||c.opacity==='0')return false}return true};
      const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while((n=w.nextNode())){if(N61_TEST.test(n.nodeValue)&&!n.parentElement.closest('script,style,.n57-em')&&vis(n.parentElement)){const m=n.nodeValue.match(N61_RE)||[];m.forEach(x=>{if(!N61_NOTEMO.has(x))out.push(x+'«'+n.nodeValue.trim().slice(0,30))})}}
      document.querySelectorAll('[placeholder]').forEach(e=>{if(N61_TEST.test(e.placeholder)&&vis(e))out.push('ph:'+e.placeholder)});
      document.querySelectorAll('option').forEach(o=>{if(N61_TEST.test(o.text))out.push('opt:'+o.text.slice(0,30))});return out})()"""
    for tab in ['home','money','stats','invest','journal']:
        p.evaluate(f"goView('{tab}')"); p.wait_for_timeout(300); p.evaluate("n61Flush()"); p.wait_for_timeout(100)
        e=p.evaluate(EMO)
        if e: R['bad']['tab:'+tab]=e[:8]
        pass
    for i,c in enumerate(CALLS):
        try:
            p.evaluate("MODAL_LOCK=false;closeModal();closeSheet();try{closeDrawer()}catch(e){};try{anClose()}catch(e){};try{ovClose()}catch(e){}")
            p.evaluate(c); p.wait_for_timeout(250); p.evaluate("n61Flush()"); p.wait_for_timeout(80)
            e=p.evaluate(EMO)
            if e: R['bad'][c]=e[:6]
            pass
        except Exception as ex: R['bad'][c]='ERR '+str(ex)[:120]

    # лист: дърпане нагоре за чертичката → цял екран; надолу → затваря
    p.evaluate("closeModal();closeSheet();openSheet('<div style=\\'height:2000px\\'>x</div>')"); p.wait_for_timeout(400)
    T="""(dy)=>{const g=document.getElementById('shGrip'),r=g.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2,mk=yy=>new Touch({identifier:1,target:g,clientX:x,clientY:yy});
      g.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,cancelable:true,touches:[mk(y)],changedTouches:[mk(y)]}));
      for(let k=1;k<=6;k++){const yy=y+dy*k/6;g.dispatchEvent(new TouchEvent('touchmove',{bubbles:true,cancelable:true,touches:[mk(yy)],changedTouches:[mk(yy)]}))}
      g.dispatchEvent(new TouchEvent('touchend',{bubbles:true,cancelable:true,touches:[],changedTouches:[mk(y+dy)]}));}"""
    p.evaluate(T,-320); p.wait_for_timeout(400)
    R['sheet up']=p.evaluate("document.querySelector('#sheetRoot .sh-panel').classList.contains('full')")
    p.evaluate(T,640); p.wait_for_timeout(400)
    R['sheet down']=p.evaluate("document.getElementById('sheetRoot').classList.contains('show')")
    # дългове: новият прозорец
    p.evaluate("closeSheet();openDebts()"); p.wait_for_timeout(300)
    R['debts']=p.evaluate("[document.querySelectorAll('#modalBody .n61-dc').length, document.querySelectorAll('#modalBody .n61-ab').length>0]")
    R['errs']=errs[:10]
    br.close()
print(json.dumps(R,ensure_ascii=False)[:3000])
assert not R['bad'], R['bad']
assert not R['errs'], R['errs']
assert R['sheet up'] and not R['sheet down'], R
assert R['debts'][0]>=2 and R['debts'][1], R
print('OK t_b61')
