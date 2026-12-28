# 2.97: Договори — „За какво“ и „Вид“, четирите числа, редакция и изтриване без промяна на салдата, договор преди началото си
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    J("()=>{const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();MODAL_LOCK=false;closeModal();window.confirm=m=>{window.CF=m;return true}}"); w8(200)
    J("""()=>{const s=loadState(),o=s.family.members.find(m=>m.id!==ME()).id,t=todayStr(),ym=t.slice(0,7),w=s.wallets[0].id,d=new Date(),nm=localDate(new Date(d.getFullYear(),d.getMonth()+1,20)),yr=localDate(new Date(d.getFullYear()-1,d.getMonth()+3,10));window.YM=ym;
      const K=(id,name,amount,category,start,period,x)=>({id,name,amount,day:+start.slice(8),period:period||'monthly',category,walletId:w,start,active:true,...x});
      s.transactions=[{id:'r1',type:'expense',amount:800,category:'housing',name:'Наем',date:ym+'-01',walletId:w},{id:'g1',type:'expense',amount:50,category:'car',name:'Гориво',date:ym+'-01',walletId:w},{id:'f1',type:'expense',amount:9,category:'pets',name:'Храна',date:ym+'-01',walletId:w}];
      s.contracts=[K('a1','Наем',800,'housing',ym+'-01'),K('a2','Ток',100,'housing',t,'',{split:{[o]:50}}),K('a3','Интернет',40,'other',t),K('b1','Teilkasko',30,'insurance',nm),K('b2','ADAC',120,'other',yr,'yearly'),K('c1','Haftpflicht',10,'pets',nm),K('d1','iCloud',3,'other',t)];
      s.recurring=[];s.budgets={};s.planned=[];s.cars=[];s.pets=[];s.wallets.forEach(w=>{w.currency='EUR';w.balance=1000;delete w.fx});BY97='g';OP97=new Set();saveState(s);render();goTo('money','sec-contracts')}"""); w8(500)
    B = "loadState().wallets.map(w=>w.balance)"; W = J(B); X = "document.getElementById('contractsBox')"
    N = lambda: J(X + ".innerText.replace(/\\s+/g,' ')")
    G = J("Object.fromEntries(loadState().contracts.map(c=>[c.name,for97(loadState(),c)+' '+typ97(loadState(),c)]))")
    assert G == {'Наем': 'home bills', 'Ток': 'home bills', 'Интернет': 'home bills', 'Teilkasko': 'car ins', 'ADAC': 'car subs', 'Haftpflicht': 'pet ins', 'iCloud': 'subs subs'}, G
    # договор преди началото си не се дължи, дори да има разход с близка сума
    assert J("['b1','c1'].map(i=>contractStatus(loadState(),loadState().contracts.find(c=>c.id===i)))") == [None, None]
    t = N(); assert '1 от 4 платени' in t and 'Платено 800,00 €' in t and '143,00 €' in t and 'Общо 993,00 €' in t and 'Моята част 943,00 €' in t, t
    s4 = "[...document.querySelectorAll('.g7')].reduce((a,g)=>a+num96(g.querySelector('.s b').textContent),0)"; assert J(s4) == 993; J("by97('t')"); assert J(s4) == 993 and J("[...document.querySelectorAll('.g7 .t b')].map(b=>b.textContent)") == ['Сметки', 'Застраховки', 'Абонаменти']
    J("op97('tins')"); w8(100); assert J("document.querySelectorAll('.g7.op .r7').length") == 2 and '40,00' in J("document.querySelector('.g7.op .s b').textContent")
    # „Къща“: всичко за нея; „Платено всички“ пита кога и плаща само чакащите
    J("by97('g');op97('ghome')"); w8(100); assert J("[...document.querySelectorAll('.g7.op .r7 .q')].length") == 3 and J("document.querySelectorAll('.g7.op .ok96').length") == 2 and '800,00' in J("document.querySelector('.a7 b').textContent")
    p.click('.g7.op .all96'); w8(300); assert J(B) == W; p.click('.dq96 button:nth-child(1)'); w8(400); assert J(B)[0] == W[0] - 140 and '3 от 4 платени' in N(), N()
    W = J(B)
    # редакция: категория и сума се сменят, платеното и салдото остават
    J("openContractModal('a1')"); w8(300); J("()=>{ctCat.value='insurance';ctCat.dispatchEvent(new Event('change'));ctAmount.value='1500';saveContract('a1')}"); w8(300)
    assert J(B) == W and J("contractStatus(loadState(),loadState().contracts.find(c=>c.id==='a1')).st") == 'paid' and J("loadState().contracts.find(c=>c.id==='a1').amount") == 1500 and J("loadState().transactions.find(t=>t.id==='r1').amount") == 800
    # ръчно „За какво“ и „Вид“; „Автоматично“ връща
    J("openContractModal('d1')"); w8(200); J("()=>{ctGrp.value='car';ctTyp.value='ins';saveContract('d1')}"); assert J("(c=>[for97(loadState(),c),typ97(loadState(),c)])(loadState().contracts.find(c=>c.id==='d1'))") == ['car', 'ins']
    J("openContractModal('d1')"); w8(200); J("()=>{ctGrp.value='';ctTyp.value='';saveContract('d1')}"); assert J("(c=>[for97(loadState(),c),c.grp])(loadState().contracts.find(c=>c.id==='d1'))") in (['subs', None], ['subs'])
    # изтриване: записите и салдото остават
    n = J("loadState().transactions.length"); J("stopContract('a2')"); w8(200); assert J("loadState().contracts.length") == 6 and J("loadState().transactions.length") == n and J(B) == W and 'салдата остават същите' in J("CF")
    # разходите за колата броят и плащането на нейния договор, веднъж
    J("()=>{const s=loadState();s.transactions.push({id:'k1',type:'expense',amount:30,category:'insurance',name:'Teilkasko',date:todayStr(),walletId:s.wallets[0].id,contractId:'b1'});saveState(s);render()}"); assert J("sumAmt(spend97(loadState(),'car',YM+'-01',YM+'-31'))") == 80 and J("contractStatus(loadState(),loadState().contracts.find(c=>c.id==='b1')).st") == 'paid'
    J("spend97Open('home')"); w8(200); assert 'Интернет' in J("modalBody.textContent"); J("closeModal()")
    # Начало: всичко за плащане е един ред, която и да е категорията
    J("()=>{const s=loadState();s.contracts.push({id:'e1',name:'Netflix',amount:12,day:+todayStr().slice(8),period:'monthly',category:'fun',walletId:s.wallets[0].id,start:todayStr(),active:true});saveState(s);appShowTab('home');render()}"); w8(300)
    assert J("document.querySelectorAll('#attnBox .gr96').length") == 1 and J("document.querySelector('#attnBox .gr96 .t').innerText.replace(/\\s+/g,' ')").startswith('За плащане 2 договора'); J("grp96Go('due')"); w8(100); assert J("document.querySelectorAll('#attnBox .gl96 .ok96').length") == 2
'''
exec(pre + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b97'})
print('✓ 2.97')
