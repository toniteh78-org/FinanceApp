# 2.89: „готово през“ казва истината, пропусната вноска, старият план, цветът на джоба; Портфолио — нереализирана и реализирана печалба, една сметка навсякъде, актив без цена
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    J = p.evaluate; p.set_viewport_size({'width': 430, 'height': 932}); body = lambda: p.locator('#modalBody').inner_text().replace('\xa0', ' ')
    D = lambda n: J("n=>addDays(todayStr(),n)", n)
    # --- джобове ---
    J("""()=>{const s=loadState(),w=s.wallets[0],t=todayStr(),n=addDays(t,20).slice(0,8)+'20';s.wallets=[{...w,id:'w0',name:'Основна',balance:5000},{...w,id:'w1',name:'Спестявания',balance:3}];
      const A=x=>({every:'monthly',day:20,onShort:'skip',from:n,...x}),Y=+t.slice(0,4)+1;window._dl=Y+'-12-25';
      s.pockets=[{id:'a',name:'ТВ',icon:'📺',target:3000,walletId:'w0',balance:0,color:'#2f6fd0',monthly:25,deadline:window._dl,auto:A({amount:6.5})},
        {id:'f',name:'План',icon:'🎯',target:900,walletId:'w0',balance:50,monthly:70,log:[{date:addDays(t,-5),amount:10}]},
        {id:'e',name:'Спрян',icon:'🎯',target:900,walletId:'w0',balance:50,log:[{date:addDays(t,-5),amount:10}],auto:A({amount:33,off:true})},
        {id:'c',name:'Стига',icon:'🎯',target:20,walletId:'w0',balance:0,deadline:window._dl,auto:A({amount:10})}];saveState(s);render()}""")
    got = J("pkSim(loadState().pockets[0],window._dl).bal"); miss = J("v=>fmtEur2(v)", 3000 - got).replace('\xa0', ' ')
    J("openPocketQuick('a')"); t = body(); assert 'няма да стигне, липсват ' + miss in t and 'готово през' not in t and 'По план: 25,00 € на месец' in t, t
    assert J("getComputedStyle(document.querySelector('#modalTitle .n57-sq')).getPropertyValue('--sc')").strip() == '#2f6fd0'   # цветът от списъка
    J("closeModal();openPocketModal('a')"); assert miss in p.locator('#n86Note').inner_text().replace('\xa0', ' ')
    J("closeModal();openPocketQuick('f')"); q = body(); J("closeModal();openPocketModal('f')"); n = p.locator('#n86Note').inner_text(); m = n.split('готово през ')[1].strip()
    assert m.lower() in q.lower() and 'по план' in q, (q, n)   # двата прозореца — един и същ месец
    J("closeModal();openPocketQuick('e')"); assert 'Вноската е спряна' in body() and 'готово през' not in body(); J("closeModal();openPocketModal('e')"); assert 'вноската е спряна' in p.locator('#n86Note').inner_text()
    p.evaluate("n86Pane('auto');n80el('paOn').click()"); assert 'готово през' in p.locator('#n86Note').inner_text()   # пуснеш ли я — пак смята
    J("closeModal();openPocketQuick('c')"); assert 'готово през' in body() and 'По план' not in body(); J("closeModal()")
    # пропусната вноска: истинският път — в сметката няма пари
    J("""()=>{const s=loadState(),t=todayStr(),dd=Math.min(28,+t.slice(8)),d=t.slice(0,8)+String(dd).padStart(2,'0');window._d=d;s.pockets=[{id:'g',name:'Гуми',icon:'🚗',target:400,walletId:'w1',balance:0,auto:{amount:40,every:'monthly',day:dd,onShort:'skip',from:d}},
      {id:'p',name:'Почивка',icon:'🎯',target:1200,walletId:'w0',balance:100,auto:{amount:100,every:'monthly',day:dd,onShort:'skip',from:d}}];saveState(s);runAutoPockets();appShowTab('money');n73Open('pockets')}""")
    m = J("n88Month(loadState())"); assert (m['done'], m['miss'], m['left'], m['sum']) == (100, 40, 0, 140), m
    t = p.locator('#sec-pockets .n88-c').inner_text().replace('\xa0', ' '); assert 'пропуснати 40,00 €' in t and '140,00 €' in t and 'Следваща' in t, t
    J("n88Open()"); t = body(); assert 'пропусната' in t and 'в „Спестявания“ нямаше достатъчно' in t and 'сложена' in t, t; J("closeModal()")
    # минала начална дата: слага се само последната вноска, старите не са „пропуснати“
    J("""()=>{const s=loadState(),t=todayStr(),a={amount:5,every:'weekly',day:new Date(t+'T12:00').getDay(),onShort:'skip'};n86AutoFrom(a,addDays(t,-21));s.pockets=[{id:'w',name:'Седмичен',icon:'🎯',target:500,walletId:'w0',balance:0,auto:a}];saveState(s);runAutoPockets()}""")
    assert J("loadState().pockets[0].balance") == 5 and J("n89Miss(loadState().pockets[0],todayStr().slice(0,7))") == []
    # целите са събрани, няма друга вноска
    J("""()=>{const s=loadState(),t=todayStr();s.pockets=[{id:'g',name:'Гуми',icon:'🚗',target:40,walletId:'w0',balance:40,log:[{date:t,amount:40,auto:t}],auto:{amount:40,every:'monthly',day:5,onShort:'skip',from:addDays(t,-60),last:t}}];saveState(s);render();n73Open('pockets')}""")
    t = p.locator('#sec-pockets .n88-c').inner_text().replace('\xa0', ' '); assert 'Всичко е сложено' in t and '40,00 €' in t, t; p.locator('#sec-pockets .n88-c').click(); assert 'По дати' in body() and 'Още трябват' not in body(); J("closeModal()")
    # --- портфолио ---
    J("""()=>{window._T=(id,assetId,type,date,qty,price,x)=>({id,assetId,type,date,qty,price,place:'Bitget',...x});window._S=(assets,txs,hist,per)=>{const s=loadState();s.assets=assets.map(a=>({id:a[0],name:a[1],type:a[2],symbol:a[3],currentPrice:a[4]}));s.assetTxs=txs;s.history=hist.map(([n,v])=>({date:addDays(todayStr(),n),netWorth:v,cash:0,invest:v,months:1}));PF_PER=per||'month';saveState(s);goView('invest');render()}}""")
    chip = lambda: p.locator('.pf-chg').first.inner_text().replace('\xa0', ' '); two = lambda: [x.inner_text().replace('\xa0', ' ') for x in p.locator('#allocBox .n89-g').all()]
    # цените не мърдат: покупка и продажба не са печалба
    J("()=>_S([['b','Bitcoin','crypto','BTC',60000]],[_T('1','b','buy',addDays(todayStr(),-200),.05,60000),_T('2','b','buy',addDays(todayStr(),-1),500/60000,60000)],[[-28,3000],[-2,3000]])"); assert '+0,00 €' in chip(), chip()
    J("()=>_S([['b','Bitcoin','crypto','BTC',60000]],[_T('1','b','buy',addDays(todayStr(),-200),.05,60000),_T('2','b','sell',addDays(todayStr(),-1),.02,60000)],[[-28,3000],[-2,3000]])"); assert '+0,00 €' in chip() and 'загуба' not in chip(), chip()
    # примерът от рисунката
    EX = "()=>_S([['b','Bitcoin','crypto','BTC',60000],['e','ETF Свят','etf','ETF',110],['h','Ethereum','crypto','ETH',2400],['o','Solana','crypto','SOL',120]],[_T('1','b','buy',addDays(todayStr(),-290),.07,45000),_T('2','e','buy',addDays(todayStr(),-289),15,90),_T('3','h','buy',addDays(todayStr(),-268),.6,2000),_T('4','o','buy',addDays(todayStr(),-265),10,100),_T('5','o','sell',addDays(todayStr(),-103),10,112),_T('6','e','buy',addDays(todayStr(),-16),5,100),_T('7','h','sell',addDays(todayStr(),-11),.1,2500)],[[-30,6900],[-20,7050],[-15,7550],[-5,7500]],'%s')"
    J(EX % 'month'); t = two(); assert '+450,00 € печалба за 1 месец · +6,3 %' in chip(), chip(); assert '+400,00 €' in t[0] and 'още не си продал' in t[0] and '+50,00 €' in t[1] and 'вече си продал' in t[1], t
    p.locator('#allocBox .n89-g.go').last.click(); assert '250,00 €' in body() and 'ETH' in body() and 'SOL' not in body(), body(); J("closeModal()")
    J(EX % 'all'); t = two(); assert '+1.770,00 € печалба общо · +24,6 %' in chip(), chip(); assert '+1.600,00 €' in t[0] and '+170,00 €' in t[1], t
    J(EX % 'year'); assert 'печалба от ' + J("fmtDate(addDays(todayStr(),-30))") in chip(), chip()   # снимки има само от месец
    assert J("Math.round(pfGain(loadState(),loadState().history.filter(h=>h.date<todayStr()).slice(-1)).total)") == 100   # „днес“
    # внесени стари сделки (скок без сделка в периода) не са печалба
    J("()=>_S([['b','Bitcoin','crypto','BTC',60000]],[_T('1','b','buy',addDays(todayStr(),-200),.2,50000)],[[-28,1000],[-10,1010],[-9,12000],[-1,12000]])"); assert '+10,00 €' in chip(), chip()
    J("()=>_S([['b','Bitcoin','crypto','BTC',60000]],[_T('1','b','buy',addDays(todayStr(),-200),.05,50000)],[[-28,2900]])"); t = two(); assert '0,00 €' in t[1] and 'няма продажби' in t[1] and p.locator('#allocBox .n89-g.go').count() == 1, t   # 3.01: „Нереализирана“ се отваря винаги
    # една сметка: горе и в данъчния срок; най-старите на същото място излизат първи
    ETH = "x=>_S([['h','Ethereum','crypto','ETH',2400]],[_T('1','h','buy',addDays(todayStr(),-600),.6,1000),_T('2','h','buy',addDays(todayStr(),-260),.6,3000,x||{}),_T('3','h','sell',addDays(todayStr(),-11),.6,2500)],[],'all')"
    J(ETH, None); J("openAssetDetails('h')"); t = body(); assert '+540,00 € печалба общо · +22,5 %' in t and '−360,00 €' in t and '+900,00 €' in t and '1.800,00 €' in t and '3.000,00 €' in t and '-360,00 €' in t and '+240' not in t, t
    assert J("Math.round(cryptoTax(loadState()).coins[0].lockedGain)") == -360 == J("Math.round(calcPortfolio(loadState()).details.h.pnl)")
    J("closeModal()"); J(ETH, {'place': 'Ledger'}); assert J("Math.round(calcPortfolio(loadState()).details.h.totalCost)") == 1800
    J("()=>{const s=loadState();s.assetTxs[2].place='Ledger';saveState(s)}"); assert J("Math.round(calcPortfolio(loadState()).details.h.totalCost)") == 600   # продадено от другото място → остават по-старите
    # без продажби числата са като преди
    J("()=>_S([['h','Ethereum','crypto','ETH',2400]],[_T('1','h','buy',addDays(todayStr(),-600),.6,1000,{fee:3}),_T('2','h','buy',addDays(todayStr(),-260),.6,3000)],[],'all')"); d = J("calcPortfolio(loadState()).details.h"); assert abs(d['totalCost'] - 2403) < 1e-6 and abs(d['qty'] - 1.2) < 1e-9, d
    # актив без цена
    J("()=>_S([['b','Bitcoin','crypto','BTC',60000],['n','Нова монета','crypto','XYZ',0]],[_T('1','b','buy',addDays(todayStr(),-200),.07,45000),_T('2','n','buy',addDays(todayStr(),-80),100,3)],[],'all')"); assert '+1.050,00 €' in chip(), chip()
    p.locator('text="Крипто"').first.click(); p.wait_for_timeout(400); t = p.locator('#n69').inner_text(); assert 'няма цена' in t and 'не влиза' in t and '100,0 %' not in t, t
    J("openAssetDetails('n')"); t = body(); assert 'не влиза в печалбата' in t and t.count('няма цена') >= 4 and '100.0' not in t and '-300' not in t and 'Купено за' in t and '300,00 €' in t, t; J("closeModal()")
    # едър текст: нищо не излиза от полетата; скрити суми
    J(EX.replace('45000', '4500').replace('.07,', '7,') % 'all'); J("(()=>{const a=a11yGet();a.text=2;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();render()})()"); p.wait_for_timeout(300)
    c = J("[...document.querySelectorAll('.n89-g *,.pf-chg')].filter(e=>e.offsetParent&&e.clientWidth&&e.scrollWidth>e.clientWidth+1).map(e=>e.textContent)"); assert not c, c
    J("(()=>{const a=a11yGet();a.text=0;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();render();PRIV_MASK=true;const s=loadState(),q=calcPortfolio(s);renderAllocationChart(s,q.details,q.totalAssetValue)})()"); assert '•' in two()[0] and '•' in chip(); J("PRIV_MASK=false")
    # немски и английски: няма български думи
    for l in ('de', 'en'):
        J("l=>localStorage.setItem('finance_lang',l)", l); p.reload(); p.wait_for_timeout(1500)
        t = J("pfWord({total:1,base:2},'')+pfTwo({unreal:1,real:1,sold:1},'x')+pfTwo({unreal:1,real:0,sold:0},'')+pfNo()+pkLess({deadline:'2099-01-01'},5)+pkLess({deadline:'2020-01-01'},5)"); assert not __import__('re').search('[а-яА-Я]', t), t
    assert not errs, errs
    print('OK t_b89')
'''
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 'x'})
