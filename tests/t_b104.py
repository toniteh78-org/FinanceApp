# 3.04: „Карти и подредба“ с раздели; без „Смени“; графиката в „Портфолио“; задържане върху графика; местене в „Портфолио“ и „Биткойн Стандарт“
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    J("()=>{MODAL_LOCK=false;closeModal();window.confirm=()=>true;window.fetch=()=>Promise.reject(new Error('off'));const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()}")
    TXT = lambda q: J("q=>(document.querySelector(q)?.innerText||'').replace(/\\s+/g,' ').trim()", q); TOAST = lambda: J("document.getElementById('toast').innerText"); OPEN = lambda: J("()=>!!OV||modal.classList.contains('show')")
    XY = lambda q, fx=.5, fy=.5: J("([q,fx,fy])=>{const r=document.querySelector(q).getBoundingClientRect();return [r.left+r.width*fx,r.top+r.height*fy]}", [q, fx, fy])
    def hold(q, fx=.5, fy=.5, ms=800):
        a = XY(q, fx, fy); p.mouse.move(*a); p.mouse.down(); w8(ms); return a
    SEED="""()=>{const s=loadState(),D=n=>addDays(todayStr(),-n);s.assets=[{id:'a1',name:'Bitcoin',type:'crypto',symbol:'BTC',currentPrice:60000},{id:'a3',name:'Ethereum',type:'crypto',symbol:'ETH',currentPrice:2100},{id:'a2',name:'Vanguard FTSE All-World',type:'etf',symbol:'VWCE',currentPrice:120},{id:'a4',name:'Gold',type:'commodity',symbol:'XAU',currentPrice:3500}];
s.assetTxs=[{id:'x1',assetId:'a1',type:'buy',date:D(300),qty:0.05,price:50000,walletId:'w1'},{id:'x3',assetId:'a3',type:'buy',date:D(200),qty:0.5,price:1900,walletId:'w1'},{id:'x2',assetId:'a2',type:'buy',date:D(150),qty:10,price:104,walletId:'w1'}];
s.assets.pop();const v=[];for(let i=300;i>=0;i--)v.push({date:D(i),netWorth:5000+(300-i)*3,cash:1110,invest:3900+(300-i)*3.2+Math.sin(i/9)*170+Math.sin(i/3)*40,cost:3000+(i<200?950:0)+(i<150?1040:0)});s.history=v;
s.btcPrice=60000;const q={};for(let i=360;i>=0;i--)q[D(i)]=52000+(360-i)*22+Math.sin(i/14)*2600+Math.sin(i/4)*500;BM103={at:Date.now(),p:q};localStorage.setItem(BH103,JSON.stringify(BM103));
s.wishlist=[['w1','iPhone',1199],['w2','Велосипед',600],['w3','Почивка',1800],['w4','Телевизор',750]].map(([id,name,e])=>({id,name,priceEur:e,history:[{date:D(29),sats:Math.round(e/56000*1e8)},{date:D(1),sats:Math.round(e/59500*1e8)}]}));saveState(s);render()}"""
    J(SEED); J("()=>{const s=loadState();s.order={...(s.order||{}),home:['ure','car','btc'],homeTop:false};s.hiddenSecs=['sec-assets'];saveState(s);render();goView('home')}"); w8(400)
    # 1. прозорецът: Начало, до четири, поне една; Пари и Анализ
    ROWS = lambda: J("[...document.querySelectorAll('#hl103 .hr103')].map(e=>[e.dataset.k,e.querySelector('input').checked,e.classList.contains('dim')])")
    J("openCards()"); w8(300); assert TXT('#modalTitle') == 'Карти и подредба' and [b.inner_text() for b in p.locator('.cs104 button').all()] == ['Начало', 'Пари', 'Анализ'], TXT('#modalTitle')
    assert [r[0] for r in ROWS()] == ['ure', 'car', 'btc', 'con', 'pig', 'bud', 'pf', 'trip', 'pet'] and sum(r[1] for r in ROWS()) == 3 and 'Избрани са 3 от 4' in TXT('#hl103')
    p.locator('.hr103[data-k=con] input').click(); w8(80); assert J("loadState().order.home") == ['ure', 'car', 'btc', 'con'] and [r[2] for r in ROWS()] == [False] * 4 + [True] * 5 and '4 от 4' in TXT('#hl103')
    p.locator('.hr103[data-k=pig] input').click(); w8(80); assert len(J("loadState().order.home")) == 4 and not dict((r[0], r[1]) for r in ROWS())['pig'] and 'четири' in TOAST()
    for k in ('ure', 'car', 'btc', 'con'): p.locator(f'.hr103[data-k={k}] input').click()
    assert J("loadState().order.home") == ['con'] and dict((r[0], r[1]) for r in ROWS())['con'] and 'Поне една' in TOAST()
    J("cdTab104('money')"); assert [r[0] for r in ROWS()] == ['sec-wallets', 'sec-pockets', 'sec-contracts', 'sec-budgets'] and all(r[1] for r in ROWS()) and 'Местиш' not in TXT('#hl103')
    p.locator('.hr103[data-k=sec-budgets] input').click(); w8(60); assert 'sec-budgets' in J("loadState().hiddenSecs"); J("closeModal();goView('money')"); w8(300); assert not J("document.querySelector('#sec-mhub [data-msec=budgets]')")
    J("cards103();cdTab104('money')"); assert not ROWS()[3][1]; p.locator('.hr103[data-k=sec-budgets] input').click(); J("cdTab104('an')"); assert [r[0] for r in ROWS()] == ['sec-stats', 'sec-invstats', 'sec-cars', 'sec-pets'] and 'Местиш' in TXT('#hl103')
    assert J("document.querySelectorAll('#modalBody [onclick*=moveCard]').length") == 0; J("closeModal()")
    # 2. скрито „Портфолио“ от преди не оставя празен екран; картата е като в „Биткойн Стандарт“
    J("goView('invest')"); w8(700); assert J("document.getElementById('sec-assets').offsetHeight") > 900
    assert J("[document.querySelectorAll('.pf104 .per104 button').length,!!document.querySelector('.pf104 .sc104 svg.ch'),document.querySelector('.pf104 .per104 .on').innerText]") == [4, True, '1М']
    assert J("(()=>{const e=document.querySelector('.pf-chg');return e.scrollWidth<=e.clientWidth+1&&e.offsetHeight<34})()"), 'печалбата е на един ред'
    base = [TXT('.pf104>b'), TXT('.pf-chg')]; hold('.sc104', .6, .5, 900); assert not OPEN() and J("!N80A") and TXT('.pf104>b') != base[0] and TXT('.pf-chg')[:2].isdigit() and '%' in TXT('.pf-chg'), TXT('.pf-chg')
    e = XY('.sc104', .995); p.mouse.move(*e); assert TXT('.pf104>b') == base[0] and TXT('.pf-chg').split('· ')[1] == base[1].split('· ')[1], (TXT('.pf-chg'), base)   # днес: същият процент като горе
    p.mouse.up(); assert [TXT('.pf104>b'), TXT('.pf-chg')] == base and J("document.querySelector('.pf104 .fin103').hasAttribute('hidden')")
    # покупка не е печалба и по дни
    J("()=>{const s=loadState();s._k=JSON.stringify([s.assetTxs,s.history]);s.assetTxs=[{id:'q1',assetId:'a1',type:'buy',date:addDays(todayStr(),-200),qty:.05,price:50000},{id:'q2',assetId:'a1',type:'buy',date:addDays(todayStr(),-10),qty:.05,price:60000}];s.history=[[-20,3000],[-15,3000],[-9,6000],[-1,6000]].map(([d,v])=>({date:addDays(todayStr(),d),netWorth:v,invest:v}));saveState(s);render()}"); w8(300)
    assert J("(()=>{const d=addDays(todayStr(),-9),x=G104[d];return Math.abs(x[0])<.01&&x[1]===6000})()"), J("G104")
    J("()=>{const s=loadState(),k=JSON.parse(s._k);s.assetTxs=k[0];s.history=k[1];delete s._k;saveState(s);render()}"); w8(300)
    J("()=>{PF_PER='all';render()}"); w8(200); hold('.sc104', .5, .5, 200); assert '%' not in TXT('.pf-chg'); p.mouse.up(); J("()=>{PF_PER='month';render()}"); w8(200)
    # 3. местене в „Портфолио“: ред, запазване, прерисуване; името на „Крипто“ още се сменя със задържане
    IDS = lambda: J("[...document.querySelectorAll('#n59pf>.b104')].map(e=>e.dataset.id)"); assert IDS() == ['acc', 'sell', 'dist', 'tax', 'tools', 'tr']
    J("document.querySelector('.b104[data-id=tax]').scrollIntoView({block:'center'})"); w8(200); hold('.b104[data-id=tax]', .5, .7); assert not OPEN() and J("N80A?.kind") == 'pf' and 'Подреди' in TXT('#n59pf .n80-ab')
    b = XY('.b104[data-id=dist]', .5, .5); p.mouse.move(b[0], b[1] + 30, steps=6); p.mouse.move(*b, steps=4); w8(120); p.mouse.up(); w8(300); assert J("loadState().order.pf") == ['acc', 'sell', 'tax', 'dist', 'tools', 'tr'] == IDS(), IDS()
    J("render()"); w8(200); assert IDS()[2] == 'tax' and J("N80A.kind") == 'pf'; J("document.querySelector('.b104[data-id=tr] .n57-row,.b104[data-id=tr] [onclick]').click()"); assert not OPEN()   # докато подреждаш, нищо не се отваря
    p.click('#n59pf .n80-ab button'); w8(700); assert J("!N80A") and not J("document.querySelector('#n59pf .n80-ab')")
    J("document.querySelector('.b104[data-id=tools] button').click()"); w8(200); assert OPEN(); J("closeModal()")
    J("n69Open('crypto')"); w8(300); assert IDS() == ['acc', 'sell', 'tax', 'dist', 'tools', 'tr'] and 'Крипто' in TXT('.b104[data-id=dist]') and J("document.querySelectorAll('#n69').length") == 1 and J("document.querySelectorAll('#n59pf .n70-tax').length") == 1; J("n69Open('crypto')"); w8(200)
    J("scrollTo(0,0)"); w8(200); J("()=>{window._pr=0;window.prompt=()=>{window._pr++;return null}}"); hold('.n69-tile[data-k=crypto]', .5, .5, 900); p.mouse.up(); w8(200); assert J("!N80A") and J("window._pr") == 1 and not OPEN()
    # 4. „Биткойн Стандарт“
    J("goView('bitcoin')"); w8(700); hold('.sc103', .6, .5, 900); assert not OPEN() and '·' in TXT('.top103 .h small'); p.mouse.up(); w8(100); p.mouse.move(5, 300); p.mouse.down(); w8(700); p.mouse.up(); assert not OPEN()
    hold('.tl103[data-id=w3]'); assert J("N80A?.kind") == 'wish' and not OPEN(); J("tick103()"); b = XY('.tl103[data-id=w1]'); p.mouse.move(b[0] + 8, b[1] + 8, steps=6); w8(80); p.mouse.up(); w8(300); assert J("loadState().order.wishlist") == ['w3', 'w1', 'w2', 'w4'], J("loadState().order.wishlist")
    p.mouse.click(*XY('.tl103[data-id=w1]')); assert J("W103.sel") == ''; p.click('.gd103 .n80-ab button'); w8(700); assert J("[...document.querySelectorAll('.tl103')].map(e=>e.dataset.id)") == ['w3', 'w1', 'w2', 'w4']
    p.click('.tl103[data-id=w1]'); w8(100); assert J("W103.sel") == 'w1'; J("sel103('')")
    # 5. скрити суми, загуба, без история
    J("()=>{const s=loadState();s.history=s.history.filter(h=>h.date<todayStr()).map(h=>({...h,invest:h.invest+3000}));saveState(s);goView('invest');render()}"); w8(300); assert J("getComputedStyle(document.querySelector('.pf104')).getPropertyValue('--c').trim()") == '#FB7185'
    J("()=>{const s=loadState();s.history=[];saveState(s);render()}"); w8(200); assert not J("document.querySelector('.sc104')") and J("document.querySelectorAll('.per104 button').length") == 4 and '%' in TXT('.pf-chg')
'''
exec(pre + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b104'})
print('✓ 3.04')
