# 3.00: плочките на колата отварят точно своите записи, кола за сметка на друг, запис без кола не избира нищо сам
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    J("()=>{MODAL_LOCK=false;closeModal()}")
    SEED = """()=>{const s=loadState(),w=s.wallets[0].id,D=todayStr();s.transactions=[];s.contracts=[];s.budgets={};s.reminders=[];s.planned=[];s.splitRules=[];s.pets=[{id:'p1',name:'Айра'},{id:'p2',name:'Рекс'}];
      s.cars=[{id:'k1',make:'VW',model:'Golf',fuel:'diesel'},{id:'n',name:'Neti'}];s.carDefault='k1';s.contacts=[{id:'x:a',name:'Ани'}];s.wallets[0].balance=1000;delete s.wallets[0].currency;
      const A=(id,amount,car,x={})=>s.transactions.push({id,type:'expense',date:D,amount,category:'car',name:id,walletId:w,tags:[],...(car?{car}:{}),...x});
      A('oil',15,{id:'n',kind:'repair',km:66500},{split:{'x:a':15}});A('tyre',440,{id:'k1',kind:'tyres'});A('half',100,{id:'k1',kind:'fuel',km:1000},{split:{'x:a':50}});A('no1',157.77);A('no2',60);A('gone',7,{id:'zz',kind:'tax'});
      A('ins',30,null,{category:'insurance',contractId:'c1'});s.contracts=[{id:'c1',name:'HUK',amount:30,period:'monthly',day:1,category:'insurance',walletId:w,active:true,area:{type:'car',id:'k1',kind:'insurance'}}];
      A('pf',20,null,{category:'pets',pet:{id:'p1',kind:'food'}});A('pn',9,null,{category:'pets'});saveState(s);AS.car&&(AS.car.ent='all');AS.pet&&(AS.pet.ent='all');render()}"""
    J(SEED); OPEN = lambda t='car': (J("t=>{asOf(t).ent='all';asOf(t).period='year';open98(t)}", t), w8(250))
    TI = lambda t: J("t=>{const e=[...document.querySelectorAll('#anBody .n75-k,#anBody .t98,#anBody .n74-r')].find(e=>e.innerText.includes(t));return e&&[e.tagName,e.innerText.replace(/\\s+/g,' ')]}", t)
    def GO(t): J("t=>[...document.querySelectorAll('#anBody .n75-k,#anBody .t98,#anBody .n74-r')].find(e=>e.innerText.includes(t)).click()", t); w8(250)
    ROWS = lambda: sorted(J("[...document.querySelectorAll('#transactionsList .tx-row')].map(e=>e.dataset.txid)")); CHIP = lambda: J("document.querySelector('.n59-on')?.innerText.trim()||''")
    Y98 = lambda: ' '.join(J("document.querySelector('#anBody .y98').innerText").split())
    # 1. плочките: Neti показва платеното, „Без избрана кола“ е бутон, сумата горе е само твоят дял
    OPEN(); n = TI('Neti'); assert '15,00 €' in n[1] and 'Ани дължи още 15,00 €' in n[1] and '%' not in n[1], n
    g = TI('VW Golf'); assert '520,00 €' in g[1] and '%' in g[1], g   # 50/50 остава твоят дял
    u = TI('Без избрана кола'); assert u[0] == 'BUTTON' and '224,77' in u[1], u
    assert '744,77 €' in Y98()
    # 2–3. всяка плочка отваря точно записите зад сумата си
    for t, want, lab in (('Гуми', ['tyre'], 'Автомобил · Гуми'), ('Гориво', ['half'], 'Гориво'), ('Застраховка', ['ins'], 'Застраховка'), ('Данък', ['gone'], 'Данък'), ('Други', ['no1', 'no2'], 'Други'), ('Neti', ['oil'], 'Автомобил · Neti'), ('VW Golf', ['half', 'ins', 'tyre'], 'VW Golf'), ('Без избрана кола', ['gone', 'no1', 'no2'], 'Без избрана кола')):
        OPEN(); GO(t); assert ROWS() == want, (t, ROWS()); assert lab in CHIP(), (t, CHIP())
    assert J("!document.getElementById('anFull')||!AN_SEC")
    # списъчният вид води на същото място
    J("()=>{const s=loadState();window._v=n75v('car')}"); OPEN(); J("GTOP=n75AreaTop(Object.assign(shareView(loadState(),'mine'),{_s0:loadState()}),AREAS.car,'b')"); assert J("(GTOP.match(/k:'tyres'/g)||[]).length") == 1 and "cat:'expense" not in J("GTOP")
    # махането на избора връща всичко; друга категория и търсене по таг го махат
    OPEN(); GO('Гуми'); J("document.querySelector('.n59-on').click()"); w8(200); assert J("TXF.ar") is None and len([x for x in ROWS() if x[:3] != 'at:']) == 9 and CHIP() == '', (J('TXF'), ROWS(), CHIP())
    OPEN(); GO('Гуми'); J("searchTag('няма такъв')"); assert J("TXF.ar") is None; J("()=>{TXF.q='';goJournal({cat:'expense:car'})}"); w8(150); assert J("TXF.ar") is None and 'ins' not in ROWS() and 'tyre' in ROWS()
    OPEN(); GO('Гуми'); J("n80FindClear&&(n80Find(),n80FindClear(),closeSheet())"); assert J("TXF.ar") is None
    # 4. запис без кола: нищо не е избрано
    ON = lambda: J("[...document.querySelectorAll('#n80What .on,#n80Ent .on')].map(e=>e.innerText.trim())")
    J("openTxModal('no1')"); w8(300); assert ON() == [] and J("arSel.value+arKind.value") == '' and J("carFuelBox.style.display") == 'none', ON()
    assert '' not in J("[...document.querySelectorAll('#n80Ent button')].map(e=>e.innerText.trim())")
    J("saveTx('no1')"); w8(200); assert J("loadState().transactions.find(t=>t.id==='no1').car") is None and J("loadState().wallets[0].balance") == 1000   # без избор остава както е
    J("openTxModal('no1')"); w8(200); J("n80Pick('ar','parts')"); J("saveTx('no1')"); w8(150); assert J("document.getElementById('modal').classList.contains('active')||!!document.getElementById('arSel')") and J("loadState().transactions.find(t=>t.id==='no1').car") is None   # вид без кола: пита коя
    J("()=>{n80Set('arSel','n');n80Draw();saveTx('no1')}"); w8(200); assert J("loadState().transactions.find(t=>t.id==='no1').car.id") == 'n' and J("loadState().transactions.find(t=>t.id==='no1').car.kind") == 'parts'
    J("openTxModal('no2')"); w8(200); J("()=>{n80Set('arSel','k1');n80Draw();saveTx('no2')}"); w8(200); assert J("loadState().transactions.find(t=>t.id==='no2').car") == {'id': 'k1', 'kind': 'other'}
    J("openTxModal('tyre')"); w8(200); assert ON() == ['Гуми', 'VW Golf'], ON(); J("closeModal();openTxModal()"); w8(200); J("n80Cat('car')"); w8(100); assert ON() == ['Гориво', 'VW Golf'], ON()   # нов запис и запис с кола: както досега
    J("closeModal()"); J("openTxModal('pn')"); w8(200); assert ON() == [], ON(); J("closeModal()")
    J(SEED)
    # отвореният от Дневник запис излиза от „Без избрана кола“, щом избереш кола
    OPEN(); GO('Без избрана кола'); J("openTxModal('no2')"); w8(200); J("()=>{n80Set('arSel','k1');n80Draw();saveTx('no2')}"); w8(400); assert ROWS() == ['gone', 'no1'], ROWS()
    J(SEED)
    # 5–6. прозорецът на Neti
    OPEN(); J("n75Area('car','ent','n')"); w8(200); y = Y98(); assert all(x in y for x in ('Платено за', '15,00 €', 'твой дял 0,00 €', 'Ани дължи още 15,00 €')), y; assert '100 %' in TI('Ремонти')[1]
    J("tab98('own')"); w8(150); y = Y98(); assert all(x in y for x in ('Платено от', '15,00 €', 'твой дял 0,00 €', 'Ани дължи още 15,00 €')), y
    J("tab98('cost')"); J("n75Area('car','ent','k1')"); w8(150); y = Y98(); assert '520,00 €' in y and 'Разходи за' in y and 'твой дял' not in y, y
    assert J("cost98(loadState(),loadState().cars[1]).total") == 0   # другите сметки остават твоят дял
    # част за теб, част за друг
    J("()=>{const s=loadState();s.transactions[0].split={'x:a':10};saveState(s);render()}"); OPEN(); n = TI('Neti'); assert '15,00 €' in n[1] and 'твой дял 5,00 €' in n[1], n
    # любимците: същото правило
    OPEN('pet'); GO('Без избран любимец'); assert ROWS() == ['pn']; OPEN('pet'); GO('Айра'); assert ROWS() == ['pf'] and 'Айра' in CHIP(); J(SEED)
    # скрити суми и немски
    J("PRIV_MASK=true"); OPEN(); assert '15,00' not in TI('Neti')[1]; J("PRIV_MASK=false")
    J("localStorage.setItem('finance_lang','de')"); p.reload(); w8(3500); J("()=>{MODAL_LOCK=false;closeModal()}"); OPEN(); x = J("document.querySelector('#anBody .n75-c').innerText"); J("[...document.querySelectorAll('#anBody .t98')].find(e=>/440/.test(e.innerText)).click()"); w8(200); y = CHIP(); J("localStorage.setItem('finance_lang','bg')"); assert 'Ани schuldet noch' in x and 'Ohne Zuordnung' in x and 'Reifen' in y and not __import__('re').search('[а-я]', y), (x, y)
    J("n75Close()")
'''
exec(pre + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b100'})
print('✓ 3.00')
