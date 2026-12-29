# 2.60: заковано начало, цветове в Накратко, календар, икона/цвят, сметки като карти, категории като икони,
# нови прозорци (превод, джоб, сметка, договор, правило, страници), снимки (изрязване, смаляване), член, дете, карта за дълга, подреждане с пръст
import json, os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'t_b57.py'),encoding='utf-8').read().split("R={}")[0])
st['assets']=[{"id":"a1","name":"Bitcoin","type":"crypto","symbol":"BTC","currentPrice":60000},{"id":"a2","name":"Vanguard FTSE All-World","type":"etf","symbol":"VWCE","currentPrice":120}]
st['assetTxs']=[{"id":"x1","assetId":"a1","type":"buy","date":d,"qty":0.01,"price":50000,"walletId":"w1"},{"id":"x2","assetId":"a2","type":"buy","date":d,"qty":5,"price":100,"walletId":"w1"}]
st['customStats']=[{"id":"cs1","name":"Lidl","icon":"📊","cats":["food"],"tags":[],"card":True}]
st['contracts']=[{"id":"k1","name":"Netflix","amount":13.99,"day":int(T.day),"period":"monthly","category":"subscriptions","walletId":"w2","start":"2026-01-01","active":True},{"id":"k2","name":"Наем","amount":650,"day":1,"period":"monthly","category":"rent","walletId":"w2","start":"2026-01-01","active":True}]
st['transactions'][0]['tags']=['Lidl']
st['transactions'].append({"id":"t20","type":"expense","name":"Вечеря","category":"food","amount":96,"date":d,"walletId":"w2","_by":"m1","split":{"m1":48,"m2":48}})
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e)+' | '+(e.stack or '')[:300])); p.on('dialog',lambda x: x.accept())
    p.add_init_script(INIT); import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st)); localStorage.setItem('finance_family_me','m1')}", st)
    p.reload(); p.wait_for_timeout(1500); p.evaluate("MODAL_LOCK=false;closeModal()")
    # горе: настройки, без „+“; Начало: закован блок само на Начало
    R['hdr']=p.evaluate("[!!document.getElementById('plusBtn'), getComputedStyle(document.getElementById('settingsBtn')).display]")
    R['pin']=p.evaluate("[getComputedStyle(document.getElementById('n59home')).position, document.getElementById('n59home').dataset.tab, !!document.querySelector('#n59home .n74-h .n74-nav')]")
    p.evaluate("window.scrollTo(0,600)"); p.wait_for_timeout(150)
    R['pin top']=p.evaluate("Math.round(document.getElementById('n59home').getBoundingClientRect().top)")
    p.evaluate("goView('invest')"); p.wait_for_timeout(250)
    R['pin other']=p.evaluate("getComputedStyle(document.getElementById('n59home')).display")
    R['pf']=p.evaluate("[document.querySelectorAll('#n59pf .n65-alist .n65-at').length, document.querySelectorAll('#n59pf .n69-leg > span').length]")
    p.evaluate("goView('home')"); p.wait_for_timeout(250)
    # Накратко: цветове
    R['colors']=p.evaluate("Object.fromEntries([...document.querySelectorAll('#summaryBox .sum-card')].map(c=>[c.dataset.id,(c.className.match(/n60-(\\w)/)||[])[1]]))")
    # календар
    p.evaluate("openTxModal()"); p.wait_for_timeout(200)
    R['date btn']=p.evaluate("[!!document.querySelector('#modalBody .n60-date'), document.querySelector('#modalBody .n60-date').innerText.trim()]")
    p.evaluate("document.querySelector('#modalBody .n60-date').click()"); p.wait_for_timeout(150)
    p.evaluate("document.querySelectorAll('#n60dp .n60-seg3 button')[1].click()"); p.wait_for_timeout(150)
    R['date pick']=p.evaluate("[document.getElementById('txDate').value===arAddDays(todayStr(),-1), document.querySelector('#modalBody .n60-date').innerText.trim()]")
    R['wallet cards']=p.evaluate("document.querySelectorAll('#modalBody .n60-wc button').length")
    p.evaluate("closeModal()")
    # икона и цвят на сметка
    p.evaluate("openWalletModal()"); p.wait_for_timeout(200)
    p.fill('#wName','Revolut'); p.fill('#wBalance','96')
    p.evaluate("document.querySelector('#modalBody .n60-icp [data-w=bank]').click(); document.querySelectorAll('#wCol button')[3].click()")
    R['wcard']=p.evaluate("document.querySelector('#modalBody .n60-wcard').innerText.replace(/\\s+/g,' ').trim()")
    p.evaluate("document.getElementById('n60Save').click()"); p.wait_for_timeout(250)
    R['wallet saved']=p.evaluate("(()=>{const w=loadState().wallets.find(x=>x.name==='Revolut');return w?[w.icon,w.color]:null})()")
    # превод: двете сметки различни, бързи суми
    p.evaluate("closeModal();openTransferModal()"); p.wait_for_timeout(200)
    R['trf']=p.evaluate("[document.getElementById('tFrom').value===''&&document.getElementById('tTo').value==='', document.querySelectorAll('#modalBody .n60-qa button').length]")
    p.evaluate("document.querySelector('#modalBody .n60-qa button').click()"); R['trf amt']=p.evaluate("document.getElementById('tAmount').value")
    # джоб: превю и срок
    p.evaluate("closeModal();openPocketModal()"); p.wait_for_timeout(200)
    p.evaluate("[...'1200'].forEach(k=>n86Key(k));n86Cat('housing')"); p.fill('#n86Nm','Нова кола'); p.evaluate("n86Pane('auto')"); p.click('#paOn'); p.fill('#n88Am','100')
    R['pk plan']=p.evaluate("document.querySelector('#n86Note').innerText.replace(/\\s+/g,' ')")
    # договор: ден като лента, категории като икони
    p.evaluate("closeModal();openContractModal()"); p.wait_for_timeout(200)
    p.evaluate("document.querySelector('#modalBody .n60-days button[data-d=\"5\"]').click()")
    R['ct']=p.evaluate("[document.getElementById('ctDay').value, document.querySelectorAll('#modalBody .n60-cg button').length>3]")
    # правило като изречение
    p.evaluate("closeModal();openRuleForm('')"); p.wait_for_timeout(200)
    p.fill('#ruText','Netto'); p.dispatch_event('#ruText','input')
    R['rule']=p.evaluate("document.querySelector('#modalBody .n60-rule').innerText.replace(/\\s+/g,' ')")
    # страница на категория
    p.evaluate("closeModal();openCatPage('expense','food')"); p.wait_for_timeout(200)
    R['catpage']=p.evaluate("[!!document.querySelector('#modalBody .ch103'), document.querySelectorAll('#modalBody .g103 button,#modalBody .rw103').length]")
    # следващи плащания, моите статистики
    p.evaluate("closeModal();openNextDue()"); p.wait_for_timeout(200)
    R['next']=p.evaluate("document.querySelectorAll('#shBody .n60-tlr').length")
    p.evaluate("closeSheet();openStatsManager()"); p.wait_for_timeout(200)
    R['stats']=p.evaluate("document.querySelectorAll('#shBody .n60-stt').length")
    # долна лента: място → икона
    p.evaluate("closeSheet();openTabBar()"); p.wait_for_timeout(200)
    p.evaluate("document.querySelector('#modalBody .n60-tbar [data-slot=\"1\"]').click()"); p.wait_for_timeout(80)
    p.evaluate("document.querySelector('#modalBody .n60-tba [data-k=\"budgets\"]').click()"); p.wait_for_timeout(80)
    R['tab']=p.evaluate("document.getElementById('tabSlot1').value")
    # снимка: изрязване и смаляване (корица ≤ 1024, иконка 256)
    p.evaluate("closeModal();n59Member('m2')"); p.wait_for_timeout(200)
    p.evaluate("""(()=>{const c=document.createElement('canvas');c.width=3000;c.height=2000;const g=c.getContext('2d');g.fillStyle='#0af';g.fillRect(0,0,3000,2000);g.fillStyle='#f50';g.fillRect(1000,600,1000,800);
      const img=new Image(); img.onload=()=>n60CropOpen(img,c.toDataURL('image/jpeg',.9),r=>{N60MP={...r,changed:true};window.__ph=r;n60MemberRedraw()},{}); img.src=c.toDataURL('image/jpeg',.9);})()"""); p.wait_for_timeout(500)
    R['crop open']=p.evaluate("document.getElementById('n60cr').classList.contains('on')")
    p.evaluate("n60CropDone()"); p.wait_for_timeout(200)
    R['photo']=p.evaluate("(()=>{const r=window.__ph;return r?[r.thumb.length<60000, r.cover.length<400000, r.cover.length>r.thumb.length]:null})()")
    p.evaluate("n59MemberSave('m2')"); p.wait_for_timeout(600)
    R['member']=p.evaluate("(()=>{const m=loadState().family.members.find(x=>x.id==='m2');return [!!m.photo, !!m.photoId, m.photo.length<60000, !!n60Cover(m) && n60Cover(m).length>m.photo.length]})()")
    # добави: дете със снимка
    p.evaluate("closeModal();n60AddWho()"); p.wait_for_timeout(200)
    R['who']=p.evaluate("document.querySelectorAll('#shBody .n60-who button').length")
    p.evaluate("closeSheet();n60NewMember('kid')"); p.wait_for_timeout(200)
    p.fill('#mName','Ема'); p.evaluate("n60NewMemberSave()"); p.wait_for_timeout(300)
    R['kid']=p.evaluate("(()=>{const m=loadState().family.members.find(x=>x.name==='Ема');return m?m.role:null})()")
    # кола: голямата снимка отгоре
    p.evaluate("closeModal();openAreaForm('car');set98f('open',true)"); p.wait_for_timeout(200)
    R['car photo']=p.evaluate("!!document.querySelector(`#modalBody [onclick='newP98()']`)")
    # картата за дълга
    R['debt']=p.evaluate("""(()=>{const s=loadState(),o=Object.keys(ledger(s))[0]; if(!o) return 'no debt'; const u=debtCardPng(s,o), m=debtMessage(s,o); return [u.startsWith('data:image/png'), m.includes('Моите финанси')]})()""")
    # подреждане с пръст: бързо плъзгане = превъртане; задържане = вдига плочката
    p.evaluate("sumEdit(true)"); p.wait_for_timeout(250)
    R['touch']=p.evaluate("""(async()=>{const c=document.querySelector('#ovBody .sum-card'),r=c.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2,ev=(t,dx,dy)=>new PointerEvent(t,{bubbles:true,pointerType:'touch',pointerId:7,clientX:x+dx,clientY:y+dy,button:0});
      c.dispatchEvent(ev('pointerdown',0,0)); document.dispatchEvent(ev('pointermove',0,30)); const quick=OVD===null;
      c.dispatchEvent(ev('pointerdown',0,0)); await new Promise(z=>setTimeout(z,320)); const armed=!!(OVD&&OVD.armed); document.dispatchEvent(ev('pointermove',0,40)); const on=!!(OVD&&OVD.on); document.dispatchEvent(ev('pointerup',0,40)); return [quick,armed,on]})()""")
    p.evaluate("ovClose()")
    R['errs']=errs
    br.close()
print(json.dumps(R,ensure_ascii=False))
assert not errs, errs
assert R['hdr']==[False,'flex'] or (not R['hdr'][0] and R['hdr'][1]!='none'), R
assert R['pin'][0]=='static' and R['pin'][1]=='home' and R['pin'][2] and R['pin other']=='none', R
assert R['pf'][0]==2 and R['pf'][1]==2, R
assert R['colors'].get('💸 Разходи')=='r' and R['colors'].get('💰 Приходи')=='g', R
assert R['date btn'][0] and R['date btn'][1]=='Днес' and R['date pick']==[True,'Вчера'] and R['wallet cards']>=3, R
assert 'Revolut' in R['wcard'] and R['wallet saved']==['🏦','#EC4899'], R
assert R['trf'][0] and R['trf'][1]==4 and R['trf amt']=='50', R
assert 'готово през' in R['pk plan'], R
assert R['ct']==['5',True] and 'Netto' in R['rule'] and 'намира' in R['rule'], R
assert R['catpage'][0] and R['catpage'][1]>=4 and R['next']>=2 and R['stats']==2 and R['tab']=='budgets', R
assert R['crop open'] and R['photo']==[True,True,True] and R['member'][0] and R['member'][2], R
assert R['who']==6 and R['kid']=='kid' and R['car photo'], R
assert R['touch']==[True,True,True], R
print('OK t_b60')
