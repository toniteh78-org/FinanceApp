# 2.66: пътувания (ново и минало, отметки, страница, кола, Начало, Дневник, меню, синхронизация); колата — Винетка и Пътна такса;
# джобове — обща карта; желание — графика и плочки; бутонът (i) — кръгъл.
import json, os, sys
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'t_b61.py')
src=open(SRC,encoding='utf-8').read()
exec(src.split("R={'bad':{}}")[0])
st['consent']={'v':'L1','at':'x'}; st['privacyOnOpen']=False
st.pop('n66grp',None)
car=st['cars'][0]['id']
st['transactions']+= [
  {"id":"v1","type":"expense","name":"Vignette Österreich","category":"car","amount":11.5,"date":"2026-12-03","walletId":"w1","car":{"id":car,"kind":"parking"}},
  {"id":"v2","type":"expense","name":"ASFINAG Maut","category":"car","amount":9.6,"date":"2026-12-04","walletId":"w1","car":{"id":car,"kind":"parking","km":150100}},
  {"id":"v3","type":"expense","name":"Parkhaus","category":"car","amount":4,"date":"2026-12-04","walletId":"w1","car":{"id":car,"kind":"parking"}},
  {"id":"h1","type":"expense","name":"Hotel Garda","category":"fun","amount":210,"date":"2026-12-04","walletId":"w1"},
  {"id":"k0","type":"expense","name":"Shell","category":"car","amount":50,"date":"2026-12-02","walletId":"w1","car":{"id":car,"kind":"fuel","km":149000}},
  {"id":"k9","type":"expense","name":"Aral","category":"car","amount":30,"date":"2026-12-09","walletId":"w1","car":{"id":car,"kind":"fuel","km":151200}}]
st['pockets']=[{"id":"p1","name":"Слушалки","balance":46,"target":80,"walletId":"w1","color":"#0EA5E9"},{"id":"p2","name":"Почивка","balance":620,"target":1500,"walletId":"w1","color":"#F59E0B"},{"id":"p3","name":"Резерв","balance":400,"target":0,"walletId":"w1"}]
st['wishlist']=[{'id':'w1','name':'Iphone 18 pro Max','priceEur':1500,'history':[{'date':'2026-12-14','sats':3674107},{'date':'2026-12-16','sats':3892092},{'date':'2026-12-19','sats':3627460}]}]
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844},has_touch=True).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e)[:200])); p.on('dialog',lambda x: x.accept())
    p.add_init_script(INIT); import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st)); localStorage.setItem('finance_family_me','m1')}", st)
    p.reload(); p.wait_for_timeout(1500); p.evaluate("MODAL_LOCK=false;closeModal()")
    # --- колата: нови групи и преместване на старите записи
    R['grp']=p.evaluate("[Object.keys(CAR_GROUPS), (()=>{const s=loadState();return ['v1','v2','v3'].map(i=>s.transactions.find(t=>t.id===i).car.kind)})(), loadState().n66grp]")
    R['sync']=p.evaluate("SYNC_COLLS.includes('trips')")
    # --- минало пътуване: намира записите, предлага колата и хотела
    p.evaluate("openTripForm()"); p.wait_for_timeout(200)
    p.fill('#tfName','Италия'); p.fill('#tfFrom','2026-12-02'); p.fill('#tfTo','2026-12-09')
    p.evaluate("const c=document.getElementById('tfCar');c.value=c.options[1].value;document.getElementById('tfBudget').value='800';document.getElementById('tfFrom').dispatchEvent(new Event('change'))"); p.wait_for_timeout(100)
    R['hint']=p.evaluate("document.getElementById('tfHint').textContent.length>0")
    p.evaluate("n66TripSave()"); p.wait_for_timeout(600)
    R['find']=p.evaluate("[N66F&&N66F.ids.length, N66F&&[...N66F.sel].sort(), document.querySelectorAll('.n66-frow').length, document.querySelectorAll('.n66-frow.on').length]")
    p.evaluate("n66FSave()"); p.wait_for_timeout(500)
    R['tagged']=p.evaluate("(()=>{const s=loadState(),id=s.trips[0].id;return s.transactions.filter(t=>t.trip===id).map(t=>t.id).sort()})()")
    R['page']=p.evaluate("""(()=>({tiles:document.querySelectorAll('.n66-ct').length, car:!!document.querySelector('.n66-car'), km:(document.querySelector('.n66-carp')||{}).textContent||'', bars:document.querySelectorAll('.n66-bars button').length, ring:!!document.querySelector('.n66-sum .n57-ring, .n66-sum svg'), tot:(document.querySelector('.n66-sum b')||{}).textContent}))()""")
    p.evaluate("closeModal()")
    # --- текущо пътуване: лента на Начало, ред в нов запис, записва се само
    p.evaluate("(()=>{const s=loadState();s.trips.push({id:'tr2',name:'Гърция',from:todayStr(),to:addDays(todayStr(),5),budget:0,color:'#14B8A6'});saveState(s);render()})()"); p.wait_for_timeout(300)
    R['banner']=p.evaluate("(()=>{const b=document.querySelector('#n59home .n66-hb');return b?b.textContent.includes('Гърция'):false})()")
    p.evaluate("openTxModal()"); p.wait_for_timeout(300)
    R['txrow']=p.evaluate("[!!document.querySelector('#n66TxTrip .n66-txr'), document.querySelector('#n66TxTrip input').checked]")
    p.evaluate("document.getElementById('txAmount').value='12';const c=document.getElementById('txCategory');c.value='food';c.dispatchEvent(new Event('change'));window.__nid=TXNEW;txWalletPocket.value='w_'+loadState().wallets[0].id;saveTx('')"); p.wait_for_timeout(400)
    R['newtrip']=p.evaluate("(loadState().transactions.find(t=>t.id===window.__nid)||{}).trip")
    # махнат превключвател → без пътуване
    p.evaluate("openTxModal();document.querySelector('#n66TxTrip input').click();document.getElementById('txAmount').value='5';const c=document.getElementById('txCategory');c.value='food';c.dispatchEvent(new Event('change'));window.__nid2=TXNEW;txWalletPocket.value='w_'+loadState().wallets[0].id;saveTx('')"); p.wait_for_timeout(400)
    R['notrip']=p.evaluate("(loadState().transactions.find(t=>t.id===window.__nid2)||{}).trip||''")
    # --- Дневник: знак и „Към пътуване“
    p.evaluate("closeModal();goView('transactions')"); p.wait_for_timeout(500)
    R['mark']=p.evaluate("document.querySelectorAll('#transactionsList .n66-tm').length")
    p.evaluate("n66PickTrip('t0')"); p.wait_for_timeout(200)
    R['pick']=p.evaluate("document.querySelectorAll('.n66-pick>button:not(.n66-pno)').length")
    p.evaluate("n66SetTrip('t0','tr2')"); p.wait_for_timeout(200)
    R['set']=p.evaluate("loadState().transactions.find(t=>t.id==='t0').trip")
    # детайлите на запис имат бутон
    p.evaluate("document.querySelector('#transactionsList .tx-row[data-txid] .tx-desc').click()"); p.wait_for_timeout(300)
    R['sheetbtn']=p.evaluate("!!document.querySelector('#n80Area #n66TxTrip')")
    p.evaluate("closeModal()")
    # --- Пари: карта „Пътувания“; меню
    R['sec']=p.evaluate("[document.getElementById('sec-trips')?.dataset.tab, document.querySelectorAll('#sec-trips .n66-tt').length]")
    R['menu']=p.evaluate("drEntries().top.some(e=>/Пътувания/.test(e.l))")
    # --- колата: „От тях в пътувания“
    p.evaluate(f"openEntPage('car','{car}')"); p.wait_for_timeout(300)
    R['carpage']=p.evaluate("[!!document.querySelector('.n66-cin'), document.querySelectorAll('.n66-cin>button').length]")
    p.evaluate("closeModal()")
    # --- джобове: обща карта
    p.evaluate("render()"); p.wait_for_timeout(300)
    R['pk']=p.evaluate("""(()=>({big:!!document.getElementById('n66Pk'),rings:document.querySelectorAll('#pocketsList .n57-ring').length,rows:document.querySelectorAll('#pocketsList .n73-pk').length}))()""")
    # --- желание
    p.evaluate("openWishDetails('w1')"); p.wait_for_timeout(300)
    R['wish']=p.evaluate("[!!document.querySelector('.tl103.on'), !!document.querySelector('.top103 svg.ch path'), document.querySelectorAll('.kv103>div').length, !!document.querySelector('.back103'), document.querySelectorAll('.ac103 button').length===3]")
    p.evaluate("closeModal();goView('invest')"); p.wait_for_timeout(400)
    R['help']=p.evaluate("(()=>{const b=document.querySelector('#sec-assets .help-btn');if(!b)return null;const c=getComputedStyle(b);return [c.borderRadius, c.width]})()")
    R['errs']=errs
    br.close()
G=R['grp']
assert 'vignette' in G[0] and 'toll' in G[0] and G[0].index('toll')<G[0].index('other') and G[1]==['vignette','toll','parking'] and G[2]==1, G
assert R['sync'], R
assert R['hint'], R
F=R['find']
assert F[0]>=6 and F[2]==F[0] and set(['v1','v2','v3','h1','k0','k9'])<=set(F[1]), F
assert set(['v1','v2','v3','h1','k0','k9'])<=set(R['tagged']), R['tagged']
P_=R['page']
assert P_['tiles']>=3 and P_['car'] and '2.200 km' in P_['km'] and P_['bars']==8 and P_['ring'], P_
assert R['banner'], R
assert R['txrow']==[True,True] and R['newtrip']=='tr2' and R['notrip']=='', (R['txrow'],R['newtrip'],R['notrip'])
assert R['mark']>=1 and R['pick']==2 and R['set']=='tr2' and R['sheetbtn'], R
assert R['sec'][0]=='money' and R['sec'][1]==2 and R['menu'], R
assert R['carpage'][0] and R['carpage'][1]>=1, R['carpage']
K=R['pk']
assert not K['big'] and K['rings']==0 and K['rows']>=2, K   # 2.73: без кръгове и голямата карта
assert R['wish']==[True,True,4,True,True], R['wish']
assert R['help'] and R['help'][0]=='50%', R['help']
assert not R['errs'], R['errs']
print('OK t_b66')
