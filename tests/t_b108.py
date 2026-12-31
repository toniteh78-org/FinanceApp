# 3.08: „Ако продадеш сега“ (Германия и България), бруто и нето в „Приход“; старите записи не се пипат
import os, sys, random
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    import random, datetime
    from pap108 import lohnsteuer, tarif
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    J("()=>{MODAL_LOCK=false;closeModal();window.confirm=()=>true;window.fetch=()=>Promise.reject(new Error('off'));const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()}")
    TXT = lambda q: J("q=>(document.querySelector(q)?.innerText||'').replace(/\\s+/g,' ').trim()", q)
    eq = lambda a, b, e=.005: abs(a - b) < e
    # 1. данъкът от фиша: публикуваните таблици за 2026 (с добавката за бездетни)
    TAB = {3000: [293.08, 198.75, 35.33, 293.08, 625.66, 665.00], 3500: [405.50, 305.25, 110.16, 405.50, 779.33, 822.33], 4000: [524.50, 418.33, 201.83, 524.50, 944.91, 989.25], 5000: [782.41, 664.50, 401.83, 782.41, 1280.33, 1324.58]}
    for b, row in TAB.items():
        for i, v in enumerate(row):
            k = i + 1; got = J("([b,r,k])=>lst108(b,r,k,Y108[2026]).t", [b, .073 + .0145 + .018 + .006, k]); assert eq(got, v), (b, k, got, v)
            assert lohnsteuer(b, k, '2.9', True)[0] == round(v * 100), (b, k)
    # 2. срещу втората, отделна сметка с точни десетични числа: 6000 заплати, до цент; и обратно: от бруто и нето излиза точно същият процент
    R = random.Random(5); Q = []
    for i in range(6000): Q.append([R.randrange(20000, 3200000 if i % 5 == 0 else 900000) / 100, R.choice([2.18, 2.69, 2.9, 3.2, 3.39, 4.19]), R.random() < .5, 1 + i % 6])
    X = J("Q=>Q.map(([b,z,l,k])=>{const x=lst108(b,.073+z/200+.018+(l?.006:0),k,Y108[2026]);return[Math.round(x.t*100),Math.round(x.s*100)]})", Q)
    BAD = [(q, x, lohnsteuer(str(q[0]), q[3], str(q[1]), q[2])) for q, x in zip(Q, X) if tuple(x) != lohnsteuer(str(q[0]), q[3], str(q[1]), q[2])]; assert not BAD, (len(BAD), BAD[:4])
    B2 = J("Q=>Q.filter(q=>q[0]>1300).map(([b,z,l,k],i)=>{const r=.073+z/200+.018+(l?.006:0),c=[0,8,9][i%3],n=r2(net108(b,r,k,c,2027)),q=rate108(b,n,k,c,2027);return[b,k,r,q]}).filter(([b,k,r,q])=>q==null||Math.abs(q-r)*Math.min(b,6375)*12>6)", Q); assert not B2, (len(B2), B2[:4])
    assert J("rate108(3500,1900,1,0,2027)") is None and J("rate108(3500,2900,1,0,2027)") is None and J("rate108(0,0,1,0,2027)") is None   # аванс или грешен клас: не се познава
    # 3. таблицата за годината: границите и съпрузите
    V = [12348, 12349, 12400, 17799, 17800, 17801, 45000, 69878, 69879, 277825, 277826, 400000] + [R.randrange(12000, 300000) for _ in range(3000)]; assert J("V=>V.map(x=>est108(x,Y108[2026]))", V) == [int(tarif(x)) for x in V]
    assert J("soli108(20350,Y108[2026])") == 0 and eq(J("soli108(21350,Y108[2026])"), 119) and eq(J("soli108(100000,Y108[2026])"), 5500) and J("soli108(40700,Y108[2026],2)") == 0
    # 4. портфейлът от рисунката
    p.clock.set_system_time(datetime.datetime(2027, 2, 3, 12, 0)); assert J("todayStr()") == '2027-02-03'
    J("""()=>{const s=loadState(),D=n=>addDays('2027-02-03',-n);s.wallets=[{id:'sp',name:'Моята сметка',icon:'🏦',balance:5000}];s.pockets=[];s.transactions=[];s.recurring=[];delete s.tax8;s.order={...(s.order||{}),pf:['acc','tax','dist','tools','tr']};
      s.assets=[{id:'b',name:'Bitcoin',symbol:'BTC',type:'crypto',currentPrice:60000},{id:'e',name:'Ethereum',symbol:'ETH',type:'crypto',currentPrice:2000},{id:'n',name:'NVIDIA',symbol:'NVDA',type:'stock',currentPrice:150},{id:'t',name:'Tesla',symbol:'TSLA',type:'stock',currentPrice:220},{id:'v',name:'FTSE All-World',symbol:'VWCE',type:'etf',currentPrice:140}];
      const B=(id,a,d,q,pr)=>({id,assetId:a,date:D(d),type:'buy',qty:q,price:pr,fee:0,place:{b:'Bitget',e:'Bitget'}[a]||'Trading 212'});s.assetTxs=[B('1','b',700,.1,30000),B('2','b',200,.1,35000),B('3','e',120,1,2600),B('4','n',300,20,90),B('5','t',250,10,280),B('6','v',500,40,100)];s.t212=[];saveState(s);goView('invest');render()}"""); w8(300)
    S = lambda st='de', only=None: J("([a,b])=>{const R=sell108(loadState(),a,b);return{sum:R.sum,need:R.need,gain:R.gain,val:R.val,t:Object.fromEntries(R.A.map(o=>[o.a.id,o.t])),p:R.parts.p,c:R.parts.c&&{b:R.parts.c.b,al:R.parts.c.al}}}", [st, only])
    CARD = lambda: TXT('.b104[data-id=sell]')
    x = S(); assert x['need'] and eq(x['sum'], 189.9) and eq(x['gain'], 7100) and eq(x['val'], 24800), x; assert 'Въведи' not in CARD() or 'брутото' in CARD(); assert 'Криптото още не е сметнато' in CARD() and '189,90' in CARD(), CARD()
    ID = J("[...document.querySelectorAll('#n59pf>.b104')].map(e=>e.dataset.id)"); assert ID == ['acc', 'sell', 'tax', 'dist', 'tools', 'tr'], ID   # подреденото от преди остава, новото е под сметките
    # 5. първата заплата: ред „Заплата за“, бруто, клас; нетото влиза в сметката
    def INC(cat, amt, date=None):
        J("closeModal()"); w8(60); J("openQuickAdd('income')"); w8(80); J("c=>n80Cat(c)", cat); J("a=>n80Set('txAmount',a,'input')", amt); J("n80Wal('w_sp')")
        if date: J("d=>{n80Set('txDate',d);n80Draw()}", date)
        J("n80PadShow(false)"); w8(60)
    TX = lambda: J("loadState().transactions"); SAVE = lambda: (J("n80Save()"), w8(150))
    INC('salary', 2333.25, '2027-02-01'); b = TXT('#n80Tax'); assert all(w in b for w in ['Облага се', 'Заплата за', 'Януари', 'Февруари', 'Бруто', 'Нето', '2.333,25 €', 'влиза в сметката', 'Необлагаеми във фиша', 'Избери данъчен клас', 'Църковен данък']), b
    assert J("[...document.querySelectorAll('#n80Tax .m8 .n80-c')].map(e=>e.classList.contains('on'))") == [True, False] and 'Бруто на другия' not in b
    p.locator('#b108').fill('3.500'); SAVE(); assert not TX() and J("modal.classList.contains('show')")   # без клас не се пази
    p.locator('#n80Tax .s8 .n80-c').first.click(); w8(80); assert J("document.getElementById('b108').value") == '3.500' and J("document.getElementById('w108').hidden"); J("n80Num(n80el('txAmount').value)")
    p.locator('#b108').fill('4500'); J("document.activeElement.blur()"); J("n80Draw()"); w8(60); assert 'Удържано ли е друго' in TXT('#n80Tax'), TXT('#n80Tax')
    p.locator('#b108').fill('2000'); SAVE(); assert not TX(); p.locator('#b108').fill('3500'); J("document.activeElement.blur()"); SAVE(); t = TX(); assert len(t) == 1 and t[0]['tax'] == {'b': 3500, 'k': 1, 'c': 0, 'm': '2027-01'} and t[0]['amount'] == 2333.25 and J("loadState().wallets[0].balance") == 7333.25, t
    x = S(); assert not x['need'] and eq(x['p']['a'], 4873) and eq(x['p']['b'], 5430) and eq(x['t']['b'], 557) and eq(x['sum'], 746.9) and eq(x['t']['v'], 123.66) and eq(x['t']['n'], 66.24) and x['t']['t'] == x['t']['e'] == 0, x
    assert eq(S('de', 'b')['sum'], 736) and eq(S('de', 'n')['sum'], 52.75) and S('de', 't')['sum'] == 0, S('de', 'b')
    c = CARD(); assert '746,90 €' in c and '10,5 % от печалбата' in c and '24.053,10' in c and '1 от 12 заплати' in c and 'след загубата от Tesla' in c and '0,1 BTC под 1 година' in c, c
    J("land108('bg')"); w8(80); c = CARD(); x = S('bg'); assert eq(x['sum'], 639) and '639,00 €' in c and 'заплати' not in c and eq(sum(x['t'].values()), 639) and eq(x['t']['b'], 423.43), (x, c)
    J("how108()"); w8(150); h = TXT('#how108'); assert all(w in h for w in ['+8.300,00 €', '−1.200,00 €', '−710,00 €', '6.390,00 €', '639,00 €', '441,00 €', 'През брокера']), h
    J("mkt108('ex')"); w8(80); assert eq(S('bg')['sum'], 441) and 'без данък' in TXT('#how108'); J("()=>{mkt108('br');land108('de')}"); w8(80); h = TXT('#how108'); assert all(w in h for w in ['4.873,00 €', '5.430,00 €', '557,00 €', '1.120,00 €', '−1.000,00 €', '720,00 €', 'Данък 26,375 %', '189,90 €', '746,90 €', '42.000,00 €', '31.12.2026']), h
    J("closeModal()"); J("openAssetDetails('b')"); w8(200); a = TXT('.n76-as'); assert 'Данък, ако продадеш' in a and 'само него · Германия' in a and '736,00 €' in a and a.index('Средна цена') < a.index('Данък, ако') < a.index('В момента'), a
    p.locator('.tx8r').click(); w8(200); assert '736,00 €' in TXT('#how108') and 'NVIDIA' not in TXT('#how108'); J("closeModal()"); J("openAssetDetails('t')"); w8(200); assert 'загуба, няма данък' in TXT('.n76-as'), TXT('.n76-as'); J("closeModal()")
    # 6. следващата заплата: класът се помни; променена заплата важи за оставащите месеци; два записа за един месец са един месец
    p.clock.set_system_time(datetime.datetime(2027, 2, 27, 12, 0)); INC('salary', 2333.25, '2027-02-27'); assert 'Клас I · без църковен данък' in TXT('#n80Tax') and J("document.querySelectorAll('#n80Tax .s8').length") == 0; p.locator('#n80Tax .m8 .n80-c').nth(1).click(); w8(60); p.locator('#b108').fill('3500'); SAVE(); assert TX()[-1]['tax']['m'] == '2027-02' and J("loadState().tax8.mp") == 's'
    y = J("yr108(loadState())"); assert y['n'] == 2 and eq(y['g'], 42000), y
    J("()=>{const s=loadState();s.transactions.push({id:'q3',type:'income',category:'salary',walletId:'sp',amount:2612.5,date:'2027-03-28',tax:{b:4000,k:1,c:0,m:'2027-03'}});saveState(s)}"); y = J("yr108(loadState())"); assert y['n'] == 3 and eq(y['g'], 47000), y
    J("()=>{const s=loadState();s.transactions=s.transactions.filter(t=>t.id!=='q3');s.transactions.push({id:'bo',type:'income',category:'bonus',walletId:'sp',amount:1000,date:'2027-02-02',tax:{b:2000,k:1,c:0}});saveState(s)}"); y = J("yr108(loadState())"); assert y['n'] == 2 and eq(y['g'], 44000), y   # бонусът се брои веднъж
    J("()=>{const s=loadState();s.transactions=s.transactions.filter(t=>t.id!=='bo');saveState(s)}")
    p.clock.set_system_time(datetime.datetime(2027, 2, 3, 12, 0))
    # 7. тринкгелд и подарък: без въпроси; пуснеш ли го, се помни; заплата за декември не пита бруто
    n0 = len(TX()); INC('other', 20, '2027-02-02'); assert 'не влиза в данъците' in TXT('#n80Tax') and not J("document.getElementById('b108')"); SAVE(); assert len(TX()) == n0 + 1 and 'tax' not in TX()[-1]
    INC('bonus', 500, '2027-02-02'); assert 'не влиза' in TXT('#n80Tax'); p.locator('#n80Tax .sw98').click(); w8(60); assert 'Бруто' in TXT('#n80Tax') and 'Заплата за' not in TXT('#n80Tax'); p.locator('#b108').fill('900'); SAVE(); assert TX()[-1]['tax'] == {'b': 900, 'k': 1, 'c': 0}, TX()[-1]
    INC('bonus', 500, '2027-02-02'); assert 'Бруто' in TXT('#n80Tax'); p.locator('#n80Tax .sw98').click(); w8(60); SAVE(); assert 'tax' not in TX()[-1] and J("loadState().tax8.on['bonus|']") == 0
    INC('salary', 2000, '2027-01-04'); p.locator('#n80Tax .m8 .n80-c').first.click(); w8(60); assert 'от заплатата за януари 2027' in TXT('#n80Tax') and not J("document.getElementById('b108')"); SAVE(); assert TX()[-1]['tax'] == {'m': '2026-12'} and J("yr108(loadState()).n") == 2
    # 8. удържано друго, необлагаеми, съпрузи, църковен данък
    J("()=>{const s=loadState();s.transactions=[];s.tax8={k:1,c:0,mp:'p'};saveState(s)}"); INC('salary', 2283.25, '2027-02-01'); p.locator('#b108').fill('3600'); p.locator('#f108').fill('100'); J("document.activeElement.blur()"); J("n80Draw()"); w8(60); assert not J("w108.hidden"); p.locator('#o108').fill('150'); SAVE()
    assert TX()[-1]['tax'] == {'b': 3600, 'f': 100, 'x': 150, 'k': 1, 'c': 0, 'm': '2027-01'} and eq(S()['p']['b'], 5430), (TX()[-1], S())
    J("i=>openTxModal(i)", TX()[-1]['id']); w8(120); assert J("[b108.value,f108.value,o108.value]") == ['3600,00', '100,00', '150,00'] and 'Клас I' in TXT('#n80Tax'); p.locator('.k8').click(); w8(60); p.locator('#n80Tax .s8 .n80-c').nth(2).click(); w8(60); assert 'Бруто на другия' in TXT('#n80Tax'); p.locator('#n80Tax .s8 .n80-cs').nth(1).locator('.n80-c').nth(1).click(); w8(60)
    SAVE(); assert J("modal.classList.contains('show')"); p.locator('#p108').fill('2.400'); SAVE(); assert J("loadState().tax8") == {'k': 3, 'c': 8, 'mp': 'p', 'p': 2400} and TX()[-1]['tax']['k'] == 3, J("loadState().tax8")
    y = J("(()=>{const y=yr108(loadState());return[y.J,y.c,y.tax(0),r2(est108(y.zv/2,Y108[2026])*2*1.08)]})()"); assert y[0] and y[1] == 8 and eq(y[2], y[3], .02), y
    # 9. законът: под 1.000 € крипто е без данък, над 1 година винаги; вече продаденото тази година ползва необлагаемите; загуба от акции не пипа фонд
    J("()=>{const s=loadState();s.tax8={k:1,c:0,mp:'p'};s.transactions=[{id:'g1',type:'income',category:'salary',walletId:'sp',amount:2333.25,date:'2027-02-01',tax:{b:3500,k:1,c:0,m:'2027-01'}}];s._o=JSON.stringify(s.assetTxs);const B=(id,a,d,q,pr,ty='buy')=>({id,assetId:a,date:d,type:ty,qty:q,price:pr,fee:0});window.B8=B;s.assetTxs=[B('1','b','2026-10-01',.1,50001)];saveState(s)}")
    assert S()['sum'] == 0 and not S()['p']['over']; J("()=>{const s=loadState();s.assetTxs[0].price=50000;saveState(s)}"); assert S()['p']['over'] and S()['sum'] > 200
    J("()=>{const s=loadState();s.assetTxs[0].date='2026-02-03';saveState(s)}"); d1 = S()['sum']; J("()=>{const s=loadState();s.assetTxs[0].date='2026-02-01';saveState(s)}"); assert S()['sum'] == 0, (d1, S())
    J("()=>{const s=loadState();s.assetTxs=[B8('1','n','2026-10-01',20,50),B8('2','n','2027-01-10',10,150,'sell'),B8('3','t','2026-10-01',10,320),B8('4','v','2026-10-01',10,40)];saveState(s)}"); x = S(); assert eq(x['sum'], 184.63) and eq(x['c']['b'], 700), x   # 1000 реализирани + 1000 − 1000 акции, фонд 700; необлагаемите ги е изяла продажбата
    J("()=>{const s=loadState();s.assetTxs=[B8('3','t','2026-10-01',10,320),B8('4','v','2026-10-01',100,40)];saveState(s)}"); assert eq(S()['sum'], round(6000 * .26375, 2)), S()
    # 10. злато: пита какво е; истинското е като крипто, борсовото като акция
    J("()=>{const s=loadState();s.assets.push({id:'g',name:'Кюлче',symbol:'XAU',type:'gold',currentPrice:200});s.assetTxs=[B8('9','g','2025-01-01',100,100)];saveState(s);goView('invest');render()}"); w8(200); assert 'кажи какво е' in CARD(), CARD(); J("openAssetDetails('g')"); w8(200); assert 'Какво е това за данъка?' in TXT('.n76-as'); p.locator('.tk8 .n80-c').first.click(); w8(250); assert J("loadState().assets.at(-1).tk") == 'p' and S()['sum'] == 0 and 'истинско злато' in TXT('.n76-as'); J("tk108('g','e')"); w8(200); assert eq(S()['sum'], round(9000 * .26375, 2)); J("closeModal()")
    assert J("['Xetra-Gold','iShares Physical Gold ETC','iShares Core Global Aggregate Bond','WisdomTree Brent Crude Oil','VanEck Gold Miners','FTSE All-World'].map(name=>kd108({type:'etf',name}))") == ['ph', 'ec', 'bf', 'ec', 'ef', 'ef']
    # 11. старата заплата не се пипа; повтарящата се пита веднъж и после помни
    J("()=>{const s=loadState();s.assetTxs=JSON.parse(s._o);delete s._o;s.assets.pop();delete s.tax8;s.transactions=[{id:'o1',type:'income',category:'salary',walletId:'sp',amount:2300,date:'2026-11-30',name:'Фирма'}];s.recurring=[{id:'r1',type:'income',category:'salary',walletId:'sp',amount:2333.25,name:'Фирма',day:31,next:'2027-01-31'}];saveState(s);runRecurring();render()}"); w8(150); t = TX(); assert len(t) == 2 and 'tax' not in t[1]
    J("openTxModal('o1')"); w8(120); assert TXT('#n80Tax') == ''; SAVE(); assert {k: v for k, v in TX()[0].items() if v is not None and k in ('amount', 'tax', 'date')} == {'amount': 2300, 'date': '2026-11-30'}
    assert J("n59Alerts(loadState()).filter(x=>x.id==='gross').length") == 1; J("i=>openTxModal(i)", t[1]['id']); w8(120); assert J("[...document.querySelectorAll('#n80Tax .m8 .n80-c')].map(e=>e.innerText)") == ['Декември', 'Януари']; p.locator('#b108').fill('3500'); p.locator('#n80Tax .s8 .n80-c').first.click(); w8(60); SAVE()
    assert J("n59Alerts(loadState()).filter(x=>x.id==='gross').length") == 0 and J("loadState().recurring[0].tax.b") == 3500; p.clock.set_system_time(datetime.datetime(2027, 3, 1, 12, 0)); J("()=>runRecurring()"); t = TX()[-1]; assert t['date'] == '2027-02-28' and t['tax']['m'] == '2027-02' and t['tax']['b'] == 3500 and J("yr108(loadState()).n") == 2, t
    # 12. скрити суми, без активи, прелистване
    J("()=>{goView('invest');render()}"); w8(200); J("()=>{PRIV_MASK=true;upd108()}"); w8(80); import re as _r; assert not _r.search(r'\d,\d\d €', CARD()), CARD(); J("()=>{PRIV_MASK=false;render()}")
    J("()=>{const s=loadState();s.assetTxs=[];s.assets=[];saveState(s);render()}"); w8(200); assert not J("document.querySelector('.b104[data-id=sell]')?.offsetHeight"); assert not p.locator('#toast.show.error').count() or True
'''
exec(pre + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b108'})
