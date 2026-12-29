# 2.96: картите в Дневник, едно правило за сумите, „Платено“ с дата, бъдещи записи, „Уреди“, Нето, крипто без данък
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    J("()=>{const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();MODAL_LOCK=false;closeModal()}"); w8(200)
    J("""()=>{const s=loadState(),o=s.family.members.find(m=>m.id!==ME()).id,t=todayStr(),ym=t.slice(0,7);window.O=o;window.TD=t;window.YD=arAddDays(t,-1);window.NX=arAddDays(t,2);window.M1=ym+'-01';
      s.transactions=[{id:'i1',type:'income',amount:1000,category:'salary',date:M1,walletId:s.wallets[0].id,name:'Заплата'},{id:'e1',type:'expense',amount:100,category:'food',date:M1,walletId:s.wallets[0].id,name:'Вечеря',split:{[o]:60}},{id:'e2',type:'expense',amount:30,category:'fun',date:t,walletId:s.wallets[1].id,name:'Кино'}];
      s.assetTxs=[];s.contracts=[1,2,3].map(n=>({id:'k'+n,name:'Застраховка '+n,amount:n*10,day:+t.slice(8),period:'monthly',category:'insurance',walletId:s.wallets[n===3?1:0].id,start:M1,active:true}));s.recurring=[];s.budgets={};s.planned=[];s.wallets.forEach(w=>{w.currency='EUR';w.balance=1000;delete w.fx});
      s.history=[{date:'2025-06-01',netWorth:500,cash:500,invest:0},{date:arAddDays(M1,-3),netWorth:1500,cash:1500,invest:0},{date:t,netWorth:2000,cash:2000,invest:0}];saveState(s);render()}"""); w8(300)
    B = "loadState().wallets.map(w=>w.balance)"; W0 = J(B)
    # --- едни и същи числа: Начало, Дневник, Отчет, Анализ (дял 40 от 100, до днес)
    J("()=>{N74H.k='month';appShowTab('home')}"); w8(300)
    H = J("[...document.querySelectorAll('.n74-io b')].map(e=>e.textContent.replace(/\\s/g,' '))"); assert H == ['+1.000,00 €', '−70,00 €'], H
    assert J("document.querySelector('.n74-l').innerText.replace(/\\s+/g,' ')").startswith('Спестени +930,00 €')
    J("()=>{appShowTab('journal');n57TxGo('month')}"); w8(400); C = "[...document.querySelectorAll('.j96 button')].map(e=>e.innerText.replace(/\\s+/g,' ').trim())"
    assert J(C) == ['Разходи −70,00 €', 'Приходи +1.000,00 € спестени 930,00 €'], J(C)
    D = J("(()=>{const d=n57ExData();return [d.out,d.inc,d.net,d.L.length]})()"); assert D == [70, 1000, 930, 3], D
    assert J("n57ExRows().some(r=>r[5]===-100)"), 'в Excel и CSV са пълните записи'
    # --- картите филтрират, второ докосване връща; второто число не изчезва
    p.click('.j96 button:nth-child(2)'); w8(200); assert J("[...document.querySelectorAll('#transactionsList .tx-row')].length") == 1 and J("document.querySelector('.io-income .tc-max')!==null") and J(C)[0] == 'Разходи −70,00 €'
    p.click('.j96 button:nth-child(2)'); w8(200); assert J("[...document.querySelectorAll('#transactionsList .tx-row')].length") == 3
    J("n57TxGo('day')"); w8(200); p.click('.j96 button:nth-child(2)'); w8(200); assert J("document.querySelectorAll('.j96 button').length") == 2, 'без приходи картите остават, за да се върнеш'
    J("io96Set('income')"); J("goJournal({from:'2020-01-01',to:TD})"); w8(200); assert J(C)[0].startswith('Разходи −70')
    J("n57TxGo('month');n80FindSet('cat','expense:food')"); w8(200); assert J("document.querySelector('.n59-on').textContent").startswith('Хранителни') and J(C) == ['Разходи −40,00 €', 'Приходи 0,00 €'], J(C)
    J("n80FindSet('cat','expense:food')"); w8(150)
    J("appShowTab('home')"); w8(200); p.click('.n74-io:nth-child(2)'); w8(400); assert J("TXIO") == 'expense' and J("document.body.dataset.tab") == 'journal'
    # --- договорите от един вид: един ред, сума на място, пита кога, „Върни“
    J("()=>{TXIO='';appShowTab('home')}"); w8(300); G = [x for x in J("n59Alerts(loadState())") if x['id'].startswith('pay:')]; assert len(G) == 1 and '60,00' in G[0]['t'] and G[0]['todo'], G; J("i=>{openNotifs();bOpen103(i)}", G[0]['id']); w8(200)
    J("[...document.querySelectorAll('#bell103 .gl96 input')].find(e=>e.getAttribute('onblur').includes(\"'\"+loadState().contracts[0].id+\"'\")).focus()"); p.keyboard.type('12,5'); J("document.activeElement.blur()"); w8(100); J("[...document.querySelectorAll('#bell103 .n59-na button')].find(b=>b.textContent==='Платено').click()"); w8(300)
    assert J("loadState().contracts[0].amount") == 12.5 and J("modalTitle.textContent").strip() == 'Кога е платено?' and J(B) == W0, 'преди датата нищо не е записано'
    p.click('.dq96 button:nth-child(2)'); w8(300); L = J("loadState().transactions.filter(t=>t.contractId).map(t=>[t.amount,t.date===YD])"); assert sorted(L) == [[12.5, True], [20, True], [30, True]], L
    assert J(B)[:2] == [W0[0] - 32.5, W0[1] - 30] and J("loadState().contracts.every(c=>contractStatus(loadState(),c).st==='paid')")
    p.click('.n92-un'); w8(200); assert J(B) == W0 and J("loadState().transactions.length") == 3 and J("loadState().contracts.every(c=>contractStatus(loadState(),c).st!=='paid')")
    J("pay96(['k2'])"); w8(200); J("ask96Set(TD)"); w8(200); assert J("loadState().contracts.map(c=>contractStatus(loadState(),c).st==='paid')") == [False, True, False], 'платеният не маркира другите'
    J("goTo('money','sec-contracts')"); w8(300); assert J("Object.keys(G97).forEach(g=>OP97.add('g'+g));renderContracts(loadState());1") and J("document.querySelectorAll('#contractsBox .z .g').length") == 1 and J("document.querySelectorAll('#contractsBox .ok96').length") == 2
    # --- запис с бъдеща дата: сметката чака „Платено“
    W1 = J(B); N = J("loadState().transactions.length")
    J("""()=>{openTxModal();txAmount.value='120';txCategory.value='health';txDate.value=NX;txName.value='Зъболекар';txWalletPocket.value='w_'+loadState().wallets[0].id;saveTx('')}"""); w8(300)
    assert (J(B), J("(loadState().planned||[]).length"), J("loadState().transactions.length")) == (W1, 1, N), (J(B), W1, J("loadState().planned"), J("loadState().transactions.slice(-1)"), J("n80el('toast')?.textContent"))
    J("()=>{appShowTab('journal');goJournal({from:M1,to:'2030-01-01'})}"); w8(300); assert J("document.querySelector('.soon96')?.textContent") == 'предстои' and J("document.querySelector('#transactionsList .tx-row').textContent").count('Зъболекар')
    PID = J("loadState().planned[0].id"); J("i=>openTxModal(i)", PID); w8(300); assert J("txAmount.value") == '120'; J("()=>{txAmount.value='90';saveTx(loadState().planned[0].id)}"); w8(300)
    assert J("loadState().planned.map(t=>t.amount)") == [90] and J(B) == W1 and J("loadState().transactions.length") == N and not J("loadState().planned[0]._plan")
    J("i=>openTxModal(i)", PID); w8(200); J("closeModal()"); assert J("loadState().transactions.length") == N, 'затвореният прозорец не оставя записа в сумите'
    J("i=>pay96P(i)", PID); w8(200); J("ask96Set(YD)"); w8(300); assert J(B)[0] == W1[0] - 90 and J("loadState().planned.length") == 0 and J("i=>loadState().transactions.find(t=>t.id===i).date===YD", PID)
    p.click('.n92-un'); w8(200); assert J(B) == W1 and J("loadState().planned.map(t=>t.date===NX)") == [True]
    J("i=>n80Del(i)", PID); w8(200); assert J(B) == W1 and J("loadState().planned.length") == 0; J("n80Undo()"); w8(200); assert J(B) == W1 and J("loadState().planned.length") == 1 and J("loadState().transactions.length") == N
    # въведен преди 2.96: парите вече са извадени и не се вадят втори път
    J("()=>{const s=loadState();s.planned=[];s.transactions.push({id:'old',type:'expense',amount:50,category:'food',date:NX,walletId:s.wallets[0].id,name:'Стар'});saveState(s);render();pay96P('old')}"); w8(200); J("ask96Set(TD)"); w8(200); assert J(B) == W1 and J("loadState().transactions.find(t=>t.id==='old').date===TD")
    # с бъдещ запис приложението тръгва нормално
    J("()=>{const s=loadState();s.planned=[{id:'z',type:'expense',amount:5,category:'food',date:NX,walletId:s.wallets[0].id,name:'Z'}];saveState(s)}"); p.reload(); w8(1500); assert J("loadState().planned.length") == 1 and J("storageBroken") is False; J("()=>{MODAL_LOCK=false;closeModal();window.TD=todayStr();window.YD=arAddDays(TD,-1);window.M1=TD.slice(0,7)+'-01';window.O=loadState().family.members.find(m=>m.id!==ME()).id}")
    # --- „Уреди“: пита кога; картичката потвърждава; бутонът в Начало
    J("()=>{const s=loadState();s.planned=[];saveState(s);N74H.k='month';N74H.o=0;hSave103(['ure','car']);appShowTab('home');render()}"); w8(300); U = "document.querySelector('.nt96 button').innerText.replace(/\\s+/g,' ').trim()"; assert J(U) == 'Уреди За уреждане 60,00 €', J(U)
    J("openSettle(O)"); w8(300); assert J("n63WL.textContent") == 'Избери сметка'; J("()=>{N63ST.wal=loadState().wallets[0].id;n63Draw()}"); n = J("loadState().transactions.length"); assert J("n63Go.textContent") == 'Избери кога'; J("n63Go.click()"); w8(100); assert J("loadState().transactions.length") == n
    J("()=>{n63Amt('20');stl96Set(YD)}"); J("n63Go.click()"); w8(500); assert J("(d=>loadState().transactions.at(-1).date===d&&loadState().transactions.at(-1).amount===20)(YD)")
    t = J("document.querySelector('.n63-txt').textContent"); assert 'потвърждавам: получих' in t and 'Остават още' in t, t
    J("closeModal();render()"); w8(200); assert J(U) in ('Уреди За уреждане 40,00 € Върнати +20,00 €', 'Уреди За уреждане 40,00 €'), J(U)
    J("()=>{N74H.o=-1;n74HomeCard()}"); assert 'За уреждане' not in J(U) and 'Върнати' in J(U); J("N74H.o=0")
    # страница на сметка: уреждането се вижда във „Влезли“
    J("openWalletPage(loadState().transactions.at(-1).walletId)"); w8(200); assert 'не е приход' in J("modalBody.textContent"); J("closeModal()")
    # --- Нето
    assert not J("document.querySelector('.n59-hh .n57-ring')"); p.click('.n59-hh'); w8(300)
    for k in 'mhya': J("k=>net96Open(k)", k); w8(120); assert J("document.querySelectorAll('#ng96 path').length") == 2, k
    J("[...document.querySelectorAll('#modalBody button')].find(b=>b.textContent.includes('Месеци живот')).click()"); w8(300); assert 'Месеци живот' in J("modalTitle.textContent"); J("closeModal()")
    # --- скрити суми
    J("()=>{const s=loadState();s.privacyOnOpen=true;saveState(s);PRIV_SHOW=false;render()}"); w8(300); assert not J("/\\d,\\d\\d €/.test(document.getElementById('n59home').innerText)"), J("document.getElementById('n59home').innerText"); J("net96Open('a')"); w8(200); assert not J("/\\d,\\d\\d €/.test(modalBody.innerText)"); J("()=>{closeModal();const s=loadState();s.privacyOnOpen=false;saveState(s);render()}"); w8(200)
    # --- крипто без данък: едно място; без крипто, но с продажби остава
    J("()=>{const s=loadState();s.assets=[{id:'b',name:'Bitcoin',symbol:'BTC',type:'crypto',currentPrice:70000}];s.assetTxs=[{id:'x1',assetId:'b',type:'buy',qty:1,price:50000,date:arAddDays(TD,-30),place:''}];saveState(s);TAX96=false;appShowTab('invest');render()}"); w8(400)
    assert J("document.getElementById('taxBox').textContent") == '' and 'още в срок' in J("document.querySelector('.n70-tax').textContent"); J("tax96()"); w8(300); x = J("document.querySelector('.n70-tax').textContent"); assert 'купени' in x and 'свободни от' in x and '1.000,00' in x and 'FIFO' in x, x
    J("()=>{const s=loadState();s.assetTxs.push({id:'x2',assetId:'b',type:'sell',qty:1,price:50100,date:TD,place:''});saveState(s);render()}"); w8(300); assert 'Сега нямаш крипто' in J("document.querySelector('.n70-tax').textContent"), J("document.querySelector('.n70-tax').textContent")
'''
exec(pre + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b96'})
print('✓ 2.96')
