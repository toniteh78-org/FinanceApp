# 3.01: „Как се получава“, проценти над 200 %, редът за месеца, пътувания само със своите записи, „дължи още / уредено“
import os, re
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    J("()=>{MODAL_LOCK=false;closeModal()}")
    tx = lambda q: ' '.join((J("q=>document.querySelector(q)?.innerText||''", q)).split())
    SEED = """()=>{const s=loadState(),w=s.wallets[0].id,D=todayStr(),d=new Date();d.setDate(1);d.setMonth(d.getMonth()-1);const P=localDate(d);s.transactions=[];s.contracts=[];s.budgets={};s.reminders=[];s.planned=[];s.splitRules=[];s.pets=[];s.customStats=[];
      s.cars=[{id:'k1',make:'VW',model:'Golf'},{id:'n',name:'Neti'}];s.contacts=[{id:'x:a',name:'Ани'}];s.wallets[0].balance=1000;delete s.wallets[0].currency;
      s.trips=[{id:'t1',name:'Гърция',from:'2026-08-10',to:'2026-08-20',color:'#EC4899',car:'k1'}];
      const A=(id,date,amount,category,x={},type='expense')=>s.transactions.push({id,type,date,amount,category,name:id,walletId:w,tags:[],...x});
      A('sal',D,2000,'salary',{},'income');A('fun',D,300,'fun');A('food',D,100,'food');A('sal0',P,1000,'salary',{},'income');A('fun0',P,5,'fun');A('food0',P,100,'food');
      A('fly','2026-06-02',180,'travel',{trip:'t1'});A('hot','2026-08-10',300,'travel',{trip:'t1',split:{'x:a':150}});A('lid','2026-08-12',120,'food',{trip:'t1',split:{'x:a':60}});A('mus','2026-08-12',24,'fun',{trip:'t1',split:{'x:a':24}});A('gas','2026-08-13',60,'car',{trip:'t1',car:{id:'k1',kind:'fuel'}});A('late','2026-09-02',11,'travel',{trip:'t1'});A('net','2026-08-12',55,'housing');
      A('oil',D,15,'car',{car:{id:'n',kind:'repair'},split:{'x:a':15}});
      s.assets=[{id:'a1',name:'Bitcoin',symbol:'BTC',type:'crypto',currentPrice:60000}];s.assetTxs=[{id:'b1',assetId:'a1',type:'buy',date:'2026-01-10',qty:.05,price:52000,walletId:w},{id:'v1',assetId:'a1',type:'sell',date:D,qty:.02,price:61000,walletId:w}];s.history=[];saveState(s);render()}"""
    J(SEED); w8(1500)
    # проценти: до 200 % е процент, над това сумата, 0 е без промяна
    assert [J("([a,b])=>ch101(a,b)", x).replace('\xa0', ' ') for x in ([117, 100], [300, 5], [100, 100], [70, 100], [300, 100])] == ['▲ 17 %', '▲ +295,00 €', 'без промяна', '▼ 30 %', '▲ 200 %'] and J("p1_101(10.14)") == '10,1 %'
    AN = lambda i: (J("i=>{for(let k=0;k<4&&AN_SEC;k++)anClose();closeModal();goView('stats');anOpen(i)}", i), w8(500))
    AN('sec-stats'); b = tx('#anBody'); assert '▲ +295,00 €' in b and 'без промяна' in b and not re.search(r'\d{3,}\s?%', b.replace('100 %', '')) and not re.search(r'\d%', b), b
    # редът за месеца е новият и работи: назад, избор, напред е спрян
    assert J("document.querySelectorAll('#anBody .st-nav').length") == 0 and J("document.querySelector('#anBody .nv101 button:last-child').disabled"); l0 = tx('#anBody .nv101 .t'); J("document.querySelector('#anBody .nv101 button').click()"); w8(150); assert tx('#anBody .nv101 .t') != l0
    J("document.querySelector('#anBody .nv101 button:last-child').click()"); w8(150); assert tx('#anBody .nv101 .t') == l0; J("document.querySelector('#anBody .nv101 .t').click()"); w8(200); assert J("!!document.querySelector('#n74pk .n74-ms')"); J("closeModal();closeSheet();document.querySelector('#n74pk')?.click()")
    # групите: „Скрий“ и „Детайли“ се сменят
    AN('sec-stats'); g = "document.querySelector('#anBody details.g101')"; assert 'Скрий' in J(g + ".querySelector('summary').innerText"); J(g + ".querySelector('summary').click()"); w8(150); q = J(g + ".querySelector('summary').innerText"); assert 'Детайли' in q and 'Скрий' not in q, q; J(g + ".querySelector('summary').click()")
    # четирите карти
    CARD = lambda i: (J("i=>document.querySelectorAll('#anBody .st-card')[i].click()", i), w8(150))
    for i in (2, 3): CARD(i); m = tx('#modalBody'); assert all(x in m for x in ('+1.600,00 €', '80 %', '+2.000,00 €', '−400,00 €', '+895,00 €')), m; J("closeModal()")
    AN('sec-invstats'); assert 'jsdelivr' not in J("document.getElementById('anBody').innerHTML"); CARD(2); m = tx('#modalBody'); assert '−1.220,00 €' in m and '1 сделка' in m, m; J("closeModal()")
    CARD(3); m = tx('#modalBody'); assert all(x in m for x in ('+180,00 €', '17,3 %', '1.220,00 €', '−1.040,00 €', '0,02 BTC')), m; J("closeModal()")
    AN('x:cats'); assert '▲ +295,00 €' in tx('#anBody'); J("for(let k=0;k<4&&AN_SEC;k++)anClose()")
    # Начало и Портфолио
    J("goView('home')"); w8(200); assert J("document.querySelector('.n74-l').tagName") == 'BUTTON'; J("document.querySelector('.n74-l').click()"); w8(150); assert '+1.600,00 €' in tx('#modalBody') and tx('#modalTitle') == 'Спестени'; J("closeModal()")
    J("unr101()"); w8(100); m = tx('#modalBody'); assert '1.800,00 €' in m and '−1.560,00 €' in m and '+240,00 €' in m, m; J("closeModal();openAssetDetails('a1')"); w8(250); assert J("document.querySelectorAll('#modalBody .n89-g.go').length") == 2
    J("document.querySelectorAll('#modalBody .n89-g')[1].click()"); w8(300); assert '+180,00 €' in tx('#shBody') and 'Bitcoin' in tx('#modalTitle'); J("closeSheet();closeModal()")
    # пътуване: цялата сума, твоят дял, преди и след, колко още се дължи
    TR = lambda: (J("openTrip('t1')"), w8(200)); TR(); m = tx('#modalBody'); assert all(x in m for x in ('695,00 €', 'твой дял 461,00 €', 'твой дял 341,00 €', 'твой дял 0,00 €', 'Преди пътуването', '180,00 €', 'След пътуването', '11,00 €', 'Ани дължи още 234,00 €')) and '444' not in m, m
    ROWS = lambda: sorted(J("[...document.querySelectorAll('#transactionsList .tx-row')].map(e=>e.dataset.txid)")); CHIP = lambda: J("document.querySelector('.n59-on')?.innerText.trim()||''")
    def GO(sel, t=''): TR(); J("([s,t])=>[...document.querySelectorAll('#modalBody '+s)].find(e=>e.innerText.includes(t)).click()", [sel, t]); w8(300); return ROWS()
    assert GO('.n66-ct', '491') == ['fly', 'hot', 'late'] and CHIP().startswith('Гърция · ')
    assert GO('.n66-ct', 'кола') == ['gas'] and GO('.n66-sum') == ['fly', 'gas', 'hot', 'late', 'lid', 'mus'] and CHIP().startswith('Гърция') and GO('.bt101', 'Преди') == ['fly'] and GO('.bt101', 'След') == ['late'] and GO('.n66-car', 'VW Golf') == ['gas']
    assert GO('.n66-who>div') == ['fly', 'gas', 'hot', 'late', 'lid', 'mus']
    TR(); J("[...document.querySelectorAll('#modalBody .n66-bars button')][2].click()"); w8(300); assert ROWS() == ['lid', 'mus'], ROWS()   # без интернета вкъщи
    J("document.querySelector('.n59-on').click()"); w8(200); assert J("TXF.ar") is None and 'net' in ROWS()
    # уреждане: остатъкът пада, после „уредено“ — и при пътуването, и при колата
    J("()=>{asOf('car').ent='all';asOf('car').period='year';open98('car')}"); w8(250); assert 'Ани дължи още 15,00 €' in tx('#anBody .n75-c'), tx('#anBody .n75-c'); J("n75Area('car','ent','n')"); w8(150); assert 'Ани дължи още 15,00 €' in tx('#anBody .y98'); J("n75Close()")
    PAY = lambda a, f: J("([a,f])=>{const s=loadState();s.transactions.push({id:'p'+a,type:'income',date:todayStr(),amount:a,category:'debt',name:'x',walletId:s.wallets[0].id,tags:[],settle:{from:'x:a',to:ME(),for:f}});saveState(s);render()}", [a, f])
    PAY(100, {'hot|x:a': 100}); TR(); assert 'Ани дължи още 134,00 €' in tx('#modalBody'), tx('#modalBody'); PAY(149, {'hot|x:a': 50, 'lid|x:a': 60, 'mus|x:a': 24, 'oil|x:a': 15}); TR(); m = tx('#modalBody'); assert 'уредено' in m and 'дължи' not in m, m
    J("closeModal();open98('car')"); w8(250); assert 'уредено' in tx('#anBody .n75-c'); J("n75Close()")
    J("PRIV_MASK=true"); J("sav101('home')"); assert '1.600' not in tx('#modalBody'); J("closeModal();unr101()"); assert '1.800' not in tx('#modalBody'); J("closeModal()"); TR(); assert '695' not in tx('#modalBody') and '134' not in tx('#modalBody'); J("PRIV_MASK=false;closeModal()")
'''
exec(pre + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b101', 're': re})
print('✓ 3.01')
