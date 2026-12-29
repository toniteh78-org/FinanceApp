# 2.98: колата — един прозорец от три места, история с фактури, струва ми, покупка/продажба извън разходите, оферти, лизинг с край, годишен бюджет, копие с фактурите
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    J("()=>{const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();MODAL_LOCK=false;closeModal();window.CFM=[];window.confirm=m=>{CFM.push(m);return true}}"); w8(200)
    J("""()=>{const s=loadState(),t=todayStr(),w=s.wallets[0].id,d=n=>arAddDays(t,-n);window.W=w;window.D=d;
      const X=(id,k,a,n,x)=>({id,type:'expense',date:d(n),amount:a,category:'car',name:x.nm||'',walletId:w,tags:[],car:{id:'k1',kind:k,...x.c}});
      s.transactions=[X('f1','fuel',70,40,{c:{km:60000,liters:44,full:true}}),X('f2','fuel',72,0,{c:{km:60700,liters:45,full:true}}),X('r1','repair',300,0,{nm:'Спирачки',c:{km:60650}}),{id:'x1',type:'expense',date:t,amount:30,category:'insurance',name:'Teilkasko',walletId:w,contractId:'c1',tags:[]},{id:'i1',type:'income',date:t,amount:1000,category:'salary',name:'',walletId:w}];
      s.contracts=[{id:'c1',name:'Teilkasko',amount:30,day:1,period:'monthly',category:'insurance',walletId:w,start:t.slice(0,8)+'01',active:true}];
      s.cars=[{id:'k1',make:'VW',model:'Golf',fuel:'diesel',color:'#3b82f6'}];s.carDefault='k1';s.pets=[{id:'p1',name:'Рекс',species:'dog'}];s.reminders=[{id:'m1',area:'car',ent:'k1',title:'TÜV',kind:'tuv',group:'tuv',months:24,last:d(300),on:true}];
      s.recurring=[];s.planned=[];s.budgets={car:{amount:100,period:'monthly'}};s.trash=[];delete s.carOffers;delete s.bud98;s.wallets.forEach(w=>{w.currency='EUR';w.balance=20000;delete w.fx});saveState(s);N74H.k='month';N74H.o=0;appShowTab('home');render()}"""); w8(500)
    B = lambda: J("loadState().wallets[0].balance"); X = "document.querySelector('#anBody .x98')"; TX = lambda: J(X + ".innerText.replace(/\\s+/g,' ')")
    SET = lambda k, v: J("([k,v])=>{const e=document.querySelector(`#modalBody [data-k=\"${k}\"]`);if(!e)return set98f(k,v);e.focus();e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.blur()}", [k, v])
    MT = lambda: J("modalBody.innerText.replace(/\\s+/g,' ')")
    # същото число и същият прозорец от Начало, Договори и Анализ
    tot = J("areaCalc(shareView(loadState(),'mine'),AREAS.car,todayStr().slice(0,8)+'01',todayStr(),'all').total")
    J("()=>{hSave103(['ure','car']);n74HomeCard()}"); p.click('.nt96 button:nth-child(2)'); w8(400); a = J("[...document.querySelectorAll('.nt96 b')].at(-1).textContent"); h1 = J(X + ".querySelector('.y98 b').textContent"); assert h1 == a and J("fmtEur2(%r)" % tot) == a, (h1, a)
    assert J("[...document.querySelectorAll('.tb98 button')].map(b=>b.textContent)") == ['Разходи', 'История', 'Струва ми'] and 'без покупката' in TX() and 'Средна цена на литър' in TX() and '1,600 €/л' in TX(), TX()
    J("n75Close()"); J("spend97Open('car')"); w8(200); assert J(X + ".querySelector('.y98 b').textContent") == h1; J("n75Close();anOpen('sec-cars')"); w8(200); assert J("asOf('car').period") == 'year'
    # Ден от Начало → точно този ден
    J("n75Close();n74HomeSet('k','day');open98('car','home')"); w8(200); assert '402,00' in J(X + ".querySelector('.y98 b').textContent"), TX(); J("n75Area('car','per','month')"); assert J("C98") is None
    # нов разход: пари, километри, сервиз, фактури; „Върни“
    J("()=>{window.RCX={};window.webkit=window.webkit||{};webkit.messageHandlers=webkit.messageHandlers||{};webkit.messageHandlers.receipts={postMessage:async m=>{if(m.action==='save'){RCX[m.tx]=m;return{ok:true}}if(m.action==='get')return{image:'',kind:'jpg'};if(m.action==='delete'){delete RCX[m.tx];return{ok:true}}if(m.action==='stat')return{n:m.ids.length,bytes:5e6}}}}")
    b0 = B(); J("add98('k1','tyres')"); SET('sum', '425,00'); SET('name', 'Зимни гуми'); SET('km', '60.800'); SET('shop', 'Мюлер'); J("F98.d.wal='w1';F98.d.inv=[{id:'q1',k:'jpg'},{id:'q2',k:'pdf'}];addS98()"); w8(200)
    t = J("loadState().transactions.at(-1)"); assert B() == b0 - 425 and t['car'] == {'id': 'k1', 'kind': 'tyres', 'km': 60800, 'shop': 'Мюлер'} and len(t['rc']) == 2, t
    J("tab98('hist')"); w8(100); assert 'Зимни гуми' in TX() and '2 фактури' in TX() and 'Спирачки' in TX(); J("find98();find98('мюлер')"); assert J("document.querySelectorAll('#hl98 .r98').length") == 1; J("find98()")
    J("n80Undo()"); w8(100); assert B() == b0; 
    # отчет: редовете и фактурите в същия ред; пълен PDF път
    J("()=>{const s=loadState();s.transactions.find(t=>t.id==='r1').receipt=1;s.transactions.find(t=>t.id==='r1').rc=[{id:'r1-2',k:'pdf'}];saveState(s)}")
    r = J("repHtml98(loadState(),loadState().cars[0],{who:'buyer',sums:true,inv:true,fuel:false,off:{}})"); assert [f['id'] for f in r['files']] == ['r1', 'r1-2'] and '300,00 €' in r['html'] and '60.650' in r['html'] and 'Колко ми струва' not in r['html']
    assert 'Колко ми струва' in J("repHtml98(loadState(),loadState().cars[0],{who:'me',sums:true,inv:true,fuel:true,off:{}}).html") and J("repHtml98(loadState(),loadState().cars[0],{who:'buyer',sums:false,inv:false,off:{r1:true}}).files.length") == 0
    # съществуваща кола: парите не излизат от сметката
    J("new98('k1')"); SET('date', J("D(400)")); SET('km', '50000'); SET('price', '9.400'); SET('before', '1500'); J("newS98('k1')"); w8(200); assert B() == b0
    c = J("cost98(loadState(),loadState().cars[0])"); assert abs(c['total'] - (9400 + 1500 + 472 - c['val'])) < .01 and c['known'] and c['km'] == 10700, c
    assert 'приблизително' in TX() and 'Сега струва около' in TX()
    # калкулаторът
    S = lambda o: J("o=>sol98(o)", o); q = dict(price=24900, down=4000, rate=329, n=48)
    assert abs(S({**q, 'j': 3.99})['last'] - 7373.72) < .02 and abs(S({**q, 'last': 8500})['j'] - 5.8) < .06 and S(q)['min'] == 5108 and abs(S({**q, 'last': 8500, 'j': 3.99})['bad'] - 1126.28) < .02 and 'bad' not in S({**q, 'last': 7373.72, 'j': 3.99})
    assert abs(S(dict(price=24900, down=4000, n=48, j=3.99, last=7373.72))['rate'] - 329) < .01
    # оферта: липсващото се вижда, пази се, сравнява се, купува се
    J("offer98()"); [SET(k, v) for k, v in dict(make='VW', model='Neu', price='24900', down='4000', rate='329', last='8500').items()]; w8(500); assert 'поне' in MT() and MT().count('липсва') == 6 and len(J("loadState().carOffers")) == 1, MT()
    J("Object.assign(F98.d,{ins:936,tax:96,tuv:155,km98:824,tyres:{set:640,y:56},fuel:{t:'petrol',l100:5.9,ppl:1.59},svc:{mode:'sub',sub:25,mo:12,km:15000,one:340}});draw98()"); assert 'липсва' not in MT() and '548,9' in J("modalBody.querySelector('.y98 b').textContent"), MT()
    J("cmp98()"); assert 'Стара или нова?' in J("modalTitle.textContent") and 'по-евтина на месец' in MT(); J("offers98()"); assert 'Твоят Golf' in MT()
    J("offDel98(loadState().carOffers[0].id)"); assert not J("loadState().carOffers.length"); J("n92Back(loadState().trash[0].id)"); assert J("loadState().carOffers.length") == 1 and not J("loadState().trash.length")
    sp = J("sumAmt(shareView(loadState()).transactions.filter(t=>t.type==='expense'))"); J("offer98(loadState().carOffers[0].id);buy98();F98.d.wal='w1';buyS98()"); w8(300)
    assert B() == b0 - 4000 and J("sumAmt(shareView(loadState()).transactions.filter(t=>t.type==='expense'))") == sp and len(J("loadState().cars")) == 2
    L = J("loadState().contracts.filter(c=>c.area?.id===loadState().cars[1].id).map(c=>[c.amount,c.period,c.area.kind,!!c.until,c.category])"); assert L == [[329, 'monthly', 'rate', True, 'car'], [936, 'yearly', 'insurance', False, 'car'], [25, 'monthly', 'repair', True, 'car']], L
    assert J("loadState().budgets.car.period") == 'yearly' and J("loadState().budgets.car.prev") == {'amount': 100, 'period': 'monthly'} and J("loadState().reminders.filter(r=>r.ent===loadState().cars[1].id).map(r=>r.kind)") == ['service', 'tuv', 'leaseEnd']
    assert 'Кое за коя кола е?' in J("modalTitle.textContent"); J("set98f('c1','*');twoS98()"); assert J("areaCalc(loadState(),AREAS.car,'2000-01-01',todayStr(),'k1').groups.insurance") in (15, 30) and J("areaCalc(loadState(),AREAS.car,'2000-01-01',todayStr(),'all').groups.insurance") == 30
    # договорът спира сам след последната вноска
    J("""()=>{const s=loadState(),e=s.cars[1],c=s.contracts.find(c=>c.id===e.fin.contractId),m=todayStr().slice(0,8)+'01';window.LC=c.id;c.start=arAddMonths(m,-2);c.day=1;c.until=m;s.transactions.push({id:'lp',type:'expense',date:m,amount:329,category:'car',name:c.name,walletId:W,contractId:c.id,tags:[]});saveState(s);render()}""")
    assert J("loadState().contracts.find(c=>c.id===LC).active") is False and J("areaCalc(loadState(),AREAS.car,'2000-01-01',todayStr(),loadState().cars[1].id).groups.rate") == 329
    # удължаване и изкупуване на вноски
    J("()=>{const s=loadState();window.NC=s.cars[1].id;ext98(NC);F98.d.rate=265;extS98(NC)}"); assert J("fin98n(loadState().cars[1].fin)") == 60 and J("loadState().contracts.filter(c=>c.area?.kind==='rate').length") == 2
    J("()=>{buyout98(NC);F98.d.wal='w1';F98.d.j=6.9;F98.d.sum=8500;buyoutS98(NC)}"); assert abs(J("loadState().cars[1].fin.buy.rate") - 379.38) < .02 and J("own98(loadState().cars[1])") and J("loadState().contracts.filter(c=>c.area?.kind==='rate').length") == 3
    # продажба: приходът не влиза в месеца, колата и историята остават; връщане
    b1 = B(); inc = J("sumAmt(shareView(loadState()).transactions.filter(t=>t.type==='income'))"); J("sell98('k1');F98.d.wal='w1';F98.d.sum=6800;sellS98('k1')"); w8(200)
    assert B() == b1 + 6800 and J("sumAmt(shareView(loadState()).transactions.filter(t=>t.type==='income'))") == inc and J("carsOf(loadState()).length") == 1 and len(J("loadState().cars")) == 2 and J("done98(loadState(),loadState().cars[0]).length") >= 1
    assert J("loadState().budgets.car") == {'amount': 100, 'period': 'monthly'}, J("loadState().budgets")
    J("openTxModal('f1')"); w8(200); assert J("document.getElementById('arSel').value") == 'k1'; J("closeModal();unsell98('k1')"); assert B() == b1 and J("carsOf(loadState()).length") == 2
    # връщане на лизинг: километрите отгоре
    J("()=>{const s=loadState(),e=s.cars[1];delete e.fin.buy;e.fin.kmOver=.08;e.fin.kmY=12000;saveState(s);ret98(NC)}"); SET('km', '70000'); assert '800,00 €' in J("[...modalBody.querySelectorAll('[data-k]')].map(e=>e.value).join(' ')"); b2 = B(); J("F98.d.wal='w1';retS98(NC)"); w8(200); assert B() == b2 - 800
    # годишен бюджет с едно питане
    J("()=>{const s=loadState();delete s.bud98;saveState(s);n75Close();closeModal();goTo('money','sec-budgets');render()}"); w8(300); assert J("!!document.querySelector('.bq98')"); J("budY98(1)"); w8(200); assert J("loadState().budgets.car.amount") == 1200 and not J("!!document.querySelector('.bq98')") and 'по план' in J("document.getElementById('budgetsList').innerText")
    # копие с всичко: фактурите се връщат
    assert set(J("allRc98(loadState())")) >= {'r1', 'r1-2'}; J("backup98()"); w8(200); assert 'Едно копие с всичко' in MT()
    J("()=>{const s=loadState();RCX={};const d=readBackup(JSON.stringify({state:s,receipts:{r1:{k:'jpg',d:'QQ=='},'r1-2':{k:'pdf',d:'QQ=='},'../x':{k:'jpg',d:'QQ=='}}}));const R=RCIN98;applyImport(d);return putRc98(R)}"); w8(500)
    assert J("Object.keys(RCX)") == ['r1', 'r1-2'] and J("RCX['r1-2'].kind") == 'pdf' and J('loadState().transactions.some(t=>t.id==="r1")')
    # картата в Анализ
    J("closeModal();appShowTab('stats')"); w8(400); assert 'тази година' in J("document.querySelector('#anTiles [data-id=\"sec-pets\"]')?.innerText||'тази година'") and 'тази година' in J("document.querySelector('#anTiles [data-id=\"sec-cars\"]').innerText")
'''
exec(pre + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b98'})
print('✓ 2.98')
