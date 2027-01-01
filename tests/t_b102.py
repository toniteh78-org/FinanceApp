# 3.02: сметка в друга валута връща точно колкото е излязло; без курс не се смята 1:1; без сметка няма запис; едно известие за деня
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    J("()=>{MODAL_LOCK=false;closeModal();window.confirm=()=>true;window.fetch=()=>Promise.reject(new Error('off'))}")
    SEED = """fx=>{closeModal();const s=loadState();s.transactions=[];s.planned=[];s.contracts=[];s.recurring=[];s.pockets=[];s.budgets={};s.reminders=[];s.assetTxs=[];s.trash=[];s.assets=[{id:'a1',name:'SAP',symbol:'SAP',type:'stock',price:100}];
      s.cars=[{id:'k1',make:'VW',model:'Golf',fuel:'diesel',own:{walletId:'e',date:'2024-01-01',price:9000,kind:'cash'}}];s.wallets=[{id:'e',name:'Sparkasse',icon:'🏦',balance:1000,type:'bank'},{id:'u',name:'USD сметка',icon:'💵',balance:500,type:'bank',currency:'USD'},{id:'b',name:'Ledger',icon:'₿',balance:0.05,type:'crypto',currency:'BTC'}];
      s.btcPrice=fx?60000:null;localStorage.setItem(FX_KEY,JSON.stringify({rates:fx?{USD:fx}:{},at:Date.now()}));saveState(s);render()}"""
    BAL = lambda i: J("i=>loadState().wallets.find(w=>w.id===i).balance", i); N = lambda: J("loadState().transactions.length"); TOAST = lambda: J("document.getElementById('toast').innerText")
    LAST = lambda: J("loadState().transactions.at(-1)")
    def NEW(sum_, wal=None):
        J("([a,w])=>{closeModal();openTxModal();n80Set('txAmount',a,'input');n80Cat('food');if(w)n80Wal('w_'+w)}", [str(sum_), wal]); w8(80)
    RATE = lambda r: J("r=>localStorage.setItem(FX_KEY,JSON.stringify({rates:{USD:r},at:Date.now()}))", r)
    # 1. без сметка няма запис
    J(SEED, 1.17); NEW(50); assert J("document.getElementById('txWalletPocket').value") == '' and 'Избери сметка' in J("document.getElementById('n80Wal').innerText"); J("n80Save()"); w8(80)
    assert N() == 0 and TOAST() == 'Избери сметка' and J("modal.classList.contains('show')") and J("document.getElementById('n80Go').classList.contains('dim102')")
    J("n80Wal('w_e')"); J("n80Save()"); w8(80); assert N() == 1 and BAL('e') == 950 and 'wq' not in LAST()
    # 2. друга валута: излиза, сменя се и се връща точно, дори курсът да е друг
    NEW(50, 'u'); assert '58,50' in J("document.getElementById('n102Fx').innerText"); J("n80Save()"); w8(80); assert BAL('u') == 441.5 and LAST()['wq'] == {'u': -58.5}
    RATE(1.24); i = LAST()['id']; J("i=>{openTxModal(i);n80Set('txName','x','input');n80Save()}", i); w8(80); assert BAL('u') == 441.5, BAL('u')
    J("i=>{openTxModal(i);n80Set('txAmount','100','input');n80Save()}", i); w8(80); assert BAL('u') == 383, BAL('u')
    J("i=>n80Del(i)", i); assert BAL('u') == 500; J("n80Undo()"); assert BAL('u') == 383; J("i=>n80Del(i)", i); assert BAL('u') == 500
    J("()=>{closeModal();openTransferModal();n80Set('tAmount','124','input');n80Tr('tFrom','e');n80Tr('tTo','u');n80TrSave()}"); w8(80); assert BAL('u') == 653.76 and BAL('e') == 826; i = LAST()['id']; RATE(1); J("i=>n80Del(i)", i); assert (BAL('u'), BAL('e')) == (500, 950), (BAL('u'), BAL('e'))
    # стар запис без wq: по днешния курс, както преди
    RATE(1.1); J("()=>{const s=loadState();s.transactions.push({id:'old',type:'expense',date:todayStr(),amount:10,category:'food',name:'o',walletId:'u',tags:[]});saveState(s);n80Del('old')}"); assert BAL('u') == 511
    # 3. без курс: нищо 1:1
    J(SEED, 0); NEW(50, 'u'); J("n80Save()"); w8(80); assert N() == 0 and BAL('u') == 500 and 'Няма курс за долара' in J("document.getElementById('n102Fx').innerText")
    J("()=>{const q=document.getElementById('fxQ102');q.value='58,50';q.dispatchEvent(new Event('input'));n80Save()}"); w8(80); assert N() == 1 and BAL('u') == 441.5 and J("FXT") is None; J("n80Del(loadState().transactions[0].id)"); assert BAL('u') == 500
    J("()=>{closeModal();openTransferModal();n80Set('tAmount','20','input');n80Tr('tFrom','b');n80Tr('tTo','e');n80TrSave()}"); w8(80); assert N() == 0 and J("document.getElementById('fx102').classList.contains('on')")
    J("()=>{fxA102.value='0,0004';document.querySelector('#fx102 [data-ok]').click()}"); w8(80); assert N() == 1 and BAL('b') == 0.0496 and BAL('e') == 1020, (BAL('b'), BAL('e'))
    J("()=>{const s=loadState();s.recurring=[{id:'r1',type:'expense',amount:10,category:'food',name:'R',walletId:'u',freq:'monthly',next:todayStr()}];saveState(s);runRecurring()}"); assert N() == 1 and BAL('u') == 500
    RATE(1.2); J("runRecurring()"); assert N() == 2 and BAL('u') == 488 and LAST()['wq'] == {'u': -12}, (N(), BAL('u'))
    J(SEED, 0); J("goView('home')"); w8(150); assert 'без $ и ₿: няма курс' in J("document.body.innerText"); H = J("loadState().history?.length||0"); J("()=>{const s=loadState();takeSnapshot(s,true);window._h=s.history}") if J("takeSnapshot.length") else None
    J("goView('money')"); w8(150); assert 'Без 500,00 $ и 0,05 ₿' in J("document.body.innerText").replace('\u00a0', ' ')
    # 4. бързо, честите и часовникът: без казана сметка се отваря и чака
    J(SEED, 1.17); J("()=>{closeModal();const o=n59Parse('23 лидл');window._r=n59Save(o)}"); w8(150); assert N() == 0 and J("_r") is False and J("modal.classList.contains('show')") and '23,00' in J("document.getElementById('n80').innerText"), J("document.getElementById('modalBody').innerText")
    J("n80Wal('w_e')"); J("n80Save()"); w8(80); assert N() == 1 and BAL('e') == 977
    J("()=>{closeModal();n59Save(n59Parse('10 лидл sparkasse'))}"); w8(80); assert N() == 2 and BAL('e') == 967, (N(), BAL('e'))
    J("closeModal();appWatchAdd({type:'expense',amount:5,cat:'food'})"); w8(200); assert N() == 2 and J("modal.classList.contains('show')") and not J("modal.classList.contains('qa-silent')")
    J("closeModal();appWatchAdd({type:'expense',amount:5,cat:'food',wallet:'e'})"); w8(200); assert N() == 3 and BAL('e') == 962 and not J("modal.classList.contains('show')")
    n = N(); TK = "appWatchTake({type:'expense',amount:6,cat:'food',wid:'w-9'})"; assert J(TK) == 'wait' and J("modal.classList.contains('show')") and J(TK) == 'wait'; J("n80Wal('w_e')"); J("n80Save()"); w8(80)
    assert N() == n + 1 and LAST()['wid'] == 'w-9' and J(TK) == 'ok' and N() == n + 1; T8 = TK.replace('w-9', 'w-8'); assert J(T8) == 'wait'; J("closeModal()"); assert J(T8) == 'wait' and not J("modal.classList.contains('show')")
    J("document.dispatchEvent(new Event('visibilitychange'))"); assert J(T8) == 'wait' and J("modal.classList.contains('show')"); J("closeModal()"); assert J(T8) == 'ok' and N() == n + 1; J("n80Del(loadState().transactions.at(-1).id)")
    N = lambda: J("loadState().transactions.length")
    # 5. сделка: „Стар актив“ е избор, не подразбиране
    J("()=>{closeModal();openAssetTxModal('a1');const q=document.getElementById('txQty')||document.querySelector('#modalBody [id*=Qty]')}"); w8(120)
    Q = J("[...document.querySelectorAll('#modalBody input')].map(e=>e.id)"); q, pr = [x for x in Q if 'q' in x.lower() and 'ty' in x.lower() or 'Quantity' in x][0], [x for x in Q if 'rice' in x][0]
    J("([q,r])=>{document.getElementById(q).value='2';document.getElementById(r).value='100';saveAssetTx('a1')}", [q, pr]); w8(80); assert J("loadState().assetTxs.length") == 0 and TOAST() == 'Избери сметка'
    J("()=>{document.querySelector('#ow102 [data-v]').click();saveAssetTx('a1')}"); w8(120); assert J("loadState().assetTxs.length") == 1 and BAL('e') == 962 and not J("loadState().assetTxs[0].walletId"), J("loadState().assetTxs")
    # 6. кола: сметката на колата не се избира сама
    J("closeModal();add98('k1','fuel')"); w8(100); assert J("F98.d.wal") == '' and J("document.querySelectorAll('.w113 .ask102').length") == 1; J("()=>{F98.d.sum=30;addS98()}"); w8(80); assert N() == 3 and TOAST() == 'Избери сметка'
    J("()=>{F98.d.wal='u';F98.d.full=true;addS98()}"); w8(80); assert N() == 4 and BAL('u') == 464.9 and LAST()['wq'] == {'u': -35.1}, BAL('u')
    # 7. изтриване на сметка с договори
    J(SEED, 1.17); J("()=>{const s=loadState();s.contracts=[{id:'c1',name:'A',amount:5,period:'monthly',day:1,category:'food',walletId:'e',active:true,recurringId:'r1'},{id:'c2',name:'B',amount:6,period:'monthly',day:1,category:'food',walletId:'e',active:true}];s.recurring=[{id:'r1',type:'expense',amount:5,category:'food',name:'A',walletId:'e',contractId:'c1',freq:'monthly',next:'2099-01-01'}];saveState(s);delWallet('e')}"); w8(120)
    assert J("loadState().wallets.length") == 3 and '2 договора' in J("document.getElementById('dw102').innerText"); J("dwGo102(1)"); assert J("loadState().wallets.length") == 3 and TOAST() == 'Избери сметка'
    J("dw102('e','u');dwGo102(1)"); assert J("[loadState().wallets.length,...loadState().contracts.map(c=>c.walletId),loadState().recurring[0].walletId]") == [2, 'u', 'u', 'u']
    J("delWallet('u');dwGo102(0)"); assert J("[loadState().wallets.length,loadState().recurring.length,noW102(loadState()).length,loadState().contracts[0].recurringId??null]") == [1, 0, 2, None]
    J("cw102('b')"); assert J("noW102(loadState()).length") == 0
    # 8. едно известие за деня
    J(SEED, 1.17); PAY = """([b,n])=>{const s=loadState(),d=addDays(todayStr(),3);s.notifyDays=3;s.lowDays=3;s.wallets[0].balance=b;s.contracts=Array.from({length:n},(_,i)=>({id:'g'+i,name:'D'+i,amount:25,category:'food',day:+d.slice(8,10),walletId:'e',period:'monthly',active:true}));saveState(s);return [d,pay102(loadState())]}"""
    d, L = J(PAY, [1000, 8]); X = [x for x in L if d in x['id']]; assert len(X) == 1 and X[0]['title'] == '8 плащания след 3 дни' and '200,00' in X[0]['body'] and 'D0, D1, D2, D3 и още 4' in X[0]['body'] and X[0]['go'] == 'pays:' + d, X
    d, L = J(PAY, [155, 8]); X = [x for x in L if d in x['id']]; assert len(X) == 4 and 'липсват 45,00' in X[0]['body'] and '155,00' in X[0]['body'], X
    J("d=>{localStorage.setItem('zz','1');const s=loadState();s.notifOff=['pay-day-'+d+'-3'];saveState(s)}", d)
    if J("(peekState().notifOff||[]).length"): assert not [x for x in J("pay102(loadState())") if d in x['id']]
    J("()=>{const s=loadState();delete s.notifOff;saveState(s)}"); d, L = J(PAY, [1000, 1]); X = [x for x in L if d in x['id']]; assert len(X) == 1 and X[0]['go'] == 'contract:g0', X
    J(PAY, [155, 8]); A = [x for x in J("n59Alerts(loadState())") if x['k'] == 'pay']; assert A[0]['t'].startswith('8 плащания') and A[0]['rows'] == '' and '45,00' in A[0]['red'], A; J("i=>bOpen103(i)" if 0 else "i=>{openNotifs();bOpen103(i)}", A[0]['id']); assert J("document.querySelectorAll('#bell103 .r102').length") == 8
    # 9. кола и любимец: цветове, „Запази“ най-долу
    J("closeModal();openAreaForm('car','k1')"); w8(150); assert J("document.querySelectorAll('#afColors button').length") == 8 and J("[...modalBody.querySelectorAll('button')].filter(b=>b.offsetParent).slice(-2).map(b=>b.innerText.trim())") == ['Запази', 'Изтрий']
    J("()=>{document.querySelectorAll('#afColors button')[2].click();[...modalBody.querySelectorAll('button')].find(b=>b.innerText.trim()==='Запази').click()}"); w8(120); assert J("loadState().cars[0].color===AREA_COLORS[2]")
    assert J("emo102('🔧 TÜV')") == ['🔧 ', 'TÜV'] and J("emo102('TÜV')") == ['', 'TÜV']
    assert J("[fmtCur(5,'TRY'),fmtCur(5,'USDT'),fxOf('USDT')===fxOf('USD')]") == ['5,00 ₺', '5,00 USDT', True]
'''
exec(pre + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b102'})
print('✓ 3.02')
