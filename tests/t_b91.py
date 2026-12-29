# 2.91: цветните икони (64, по теми; старите се сменят сами, данните не се пипат), икони на сметките,
# друга валута в „Кеш“ (обмяна, покупка, среден курс, връщане, изтриване назад), символът от часовника, активите на стъкло
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    J = p.evaluate; p.set_viewport_size({'width': 430, 'height': 932}); OUT = os.environ.get('SHOTS')
    shot = lambda n: OUT and (p.wait_for_timeout(350), p.screenshot(path=f'{OUT}/{n}.png'))
    w8 = p.wait_for_timeout; keys = lambda t: [p.click(f'#n80Pad [data-k="{k}"]') for k in t]
    FIT = "q=>{const m=document.querySelector(q),R=m.getBoundingClientRect();return [...m.querySelectorAll('*')].every(e=>e.getBoundingClientRect().right<=R.right+1.5&&(!/^(SPAN|B|SMALL)$/.test(e.tagName)||e.scrollWidth<=e.clientWidth+1||getComputedStyle(e).display==='inline'))}"
    text = lambda z, zoom=100: J("([t,z])=>{const a=a11yGet();a.text=t;a.zoom=z;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()}", [z, zoom])

    # --- рисунките: 65 (с цигарите от 2.92) + злато, „Без“, отметка; всяка се рисува, всяка е в избора, всяка има свое емоджи
    r = J("""async()=>{const T=A91T.flatMap(t=>Object.keys(t[1])),bad=[];for(const [k,v] of Object.entries(A91)){const i=new Image();i.src='data:image/svg+xml,'+encodeURIComponent(v);try{await i.decode()}catch{bad.push(k)}}
      return {n:T.length,u:new Set(T).size,all:Object.keys(A91).filter(k=>!/^[st]_/.test(k)).length,bad,miss:T.filter(k=>!A91[k]||a91key(A91C[k])!==k),emo:new Set(Object.values(A91C)).size}}""")
    assert r == {'n': 65, 'u': 65, 'all': 68, 'bad': [], 'miss': [], 'emo': 65}, r
    # старите 74 емоджита и старите имена на подкатегории водят до рисунка
    old = J("()=>[N60EMO.filter(e=>!a91key(e)),Object.values(A91N).filter(k=>!A91[k])]")
    assert set(old[0]) <= {'🌿', '🤝', '💍', '✉️'} and old[1] == [], old
    # подкатегориите от рисунката
    want = {'Магазин': 'groc', 'Пазар': 'market', 'Пекарна': 'bread', 'Наем': 'key', 'Ток': 'bolt', 'Вода': 'water', 'Парно': 'fire', 'Интернет': 'wifi', 'Ремонт': 'tools', 'Телефон': 'phone', 'ТВ': 'tv', 'Абонаменти': 'subs', 'Билет': 'ticket', 'Такси': 'taxi', 'Влак': 'train', 'Ресторант': 'rest', 'Кафе': 'coffee', 'Кино': 'movie', 'Пътуване': 'plane', 'Кола': 'car', 'Здраве': 'health', 'Дом': 'home', 'Живот': 'kids', 'Балкон': '',
            'Miete': 'key', 'Strom': 'bolt', 'Wasser': 'water', 'Heizung': 'fire', 'Reparatur': 'tools', 'Supermarkt': 'groc', 'Markt': 'market', 'Bäckerei': 'bread', 'Bahn': 'train', 'Auto': 'car', 'Gesundheit': 'health', 'Haus': 'home', 'Leben': 'kids', 'Reise': 'plane', 'Handy': 'phone', 'Abos': 'subs', 'Rent': 'key', 'Electricity': 'bolt', 'Heating': 'fire', 'Supermarket': 'groc', 'Bakery': 'bread', 'Cinema': 'movie', 'Travel': 'plane', 'Subscriptions': 'subs', 'Гледач': 'hotel'}
    got = {n: J("n=>a91key(n64Auto(n))", n) for n in want}; assert got == want, {k: (got[k], want[k]) for k in want if got[k] != want[k]}
    kinds = J("Object.fromEntries(Object.entries(N64GRP).map(([k,e])=>[k,a91key(e)]))")
    assert kinds == {'fuel': 'fuel', 'repair': 'tools', 'tuv': 'tuv', 'insurance': 'insure', 'tax': 'tax', 'tyres': 'tyre', 'care': 'clean', 'parking': 'park', 'parts': 'parts', 'other': 'other', 'vignette': 'ticket', 'toll': 'road', 'food': 'bowl', 'vet': 'vet', 'meds': 'pill', 'grooming': 'hair', 'toys': 'toy', 'sitter': 'hotel', 'training': 'study'}, kinds

    # --- данните не се пипат: стари и чужди икони остават записани, показва се рисунка или „Други“
    J("""()=>{const s=loadState(),t=todayStr();s.wallets=[{id:'w1',name:'Кеш',icon:'💰',group:'cash',balance:340,currency:'EUR',color:'#22C55E'},{id:'w2',name:'Sparkasse',icon:'🏦',group:'bank',balance:1850.4,color:'#0EA5E9'},{id:'w3',name:'Долари',icon:'📈',group:'bank',balance:100,currency:'USD'}];
      s.catMeta={'expense:food':{icon:'🥦',color:'#5fb0e0'},'expense:X':{icon:'🦄',color:'#ff0000'}};s.subcats={'expense:food':['Пазар','Стара','Балкон']};s.subIcons={'expense:food:Стара':{icon:'wifi',color:'#5fb0e0'}};
      s.pockets=[{id:'p1',name:'Стар джоб',icon:'💍',balance:10,target:100,walletId:'w2'}];s.recurring=[];s.contracts=[];
      s.transactions=[{id:'a',type:'expense',date:t,walletId:'w1',amount:3,name:'Нещо',category:'other',src:'watch',needCat:true},{id:'b',type:'expense',date:t,walletId:'w1',amount:4,name:'Lidl',category:'food',sub:'Стара',src:'watch'},{id:'c',type:'expense',date:t,walletId:'w2',amount:5,name:'Еднорог',category:'X'}];
      s.assets=[['BTC','Bitcoin','crypto',.05,60000,48000],['VWCE.DE','Vanguard','etf',12,138,110],['GC=F','Злато','gold',.3,2500,2050],['B','Облигации','bond',1,100,100]].map((d,i)=>({id:'q'+i,symbol:d[0],name:d[1],type:d[2],currentPrice:d[4],walletId:'w2',priceAt:Date.now()}));
      s.assetTxs=s.assets.map((a,i)=>({id:'t'+i,assetId:a.id,type:'buy',qty:[.05,12,.3,1][i],price:[48000,110,2050,100][i],date:'2025-10-0'+(i+1),walletId:'w2'}));saveState(s);closeModal();render()}"""); w8(400)
    keep = lambda: J("()=>{const s=loadState();return JSON.stringify([s.catMeta,s.subIcons,s.pockets.map(p=>p.icon),s.wallets.map(w=>[w.icon,w.balance])])}"); k0 = keep()
    assert J("()=>{const s=loadState();return [catInfo(s,'expense','food').icon,catInfo(s,'expense','X').icon,a91key(n63SubInfo(s,'expense','food','Стара').icon),n63SubInfo(s,'expense','food','Балкон').icon]}") == ['🛒', '📦', 'wifi', '🛒']
    J("appShowTab('journal')"); w8(400)
    jr = J("""()=>Object.fromEntries([...document.querySelectorAll('#sec-transactions .tx-row[data-txid]')].filter(r=>/^[abc]$/.test(r.dataset.txid)).map(r=>[r.dataset.txid,[r.querySelector('.st-mark .a91')?.className.split('a91-')[1]||'',r.querySelectorAll('.tx-date .n91-wm').length,!!r.querySelector('.n63-fill'),/от часовника/.test(r.textContent)]]))""")
    assert jr == {'a': ['other', 1, True, False], 'b': ['wifi', 1, False, False], 'c': ['other', 0, False, False]}, jr
    J("render()"); w8(200); assert J("document.querySelectorAll('[data-txid=a] .n91-wm').length") == 1; shot('jr')
    for tb, ms in (('money', 'wallets'), ('money', 'pockets'), ('money', 'budgets'), ('invest', ''), ('stats', '')): J("([t,m])=>{appShowTab(t);if(m)n73Open(m)}", [tb, ms]); w8(250)
    assert keep() == k0
    J("appShowTab('invest')"); w8(300)
    a = J("()=>loadState().assets.map(a=>{const d=document.createElement('div');d.innerHTML=n65AssetIco(a,44);const e=d.firstChild;return [e.classList.contains('gl91'),!!d.querySelector('.a91-gold'),e.textContent.trim()]})")
    assert a == [[True, False, '₿'], [True, False, 'VWCE'], [False, True, ''], [True, False, '']], a
    assert J("()=>loadState().assets.map(a91Coin)") == ['#F7931A', '#10B981', 'gold', None]

    # рисунката никога не излиза от плочката си — по всички екрани и прозорци
    for js in ("appShowTab('home')", "()=>{appShowTab('money');n73Open('contracts')}", "()=>{appShowTab('money');n73Open('budgets')}", "()=>{appShowTab('stats');anOpen('x:cats')}", "openCatManager('expense')", "openWatchCfg()", "n80Find()", "openBudgetModal()", "openNotifs()", "openWalletPage('w1')", "openContractModal()", "openTripForm()", "openTxModal('b')", "openSettings()"):
        J(js); w8(300); big = J("()=>[...document.querySelectorAll('.a91,.a91p')].filter(e=>e.getBoundingClientRect().width>90).map(e=>e.className+'|'+e.parentElement.className)"); assert not big, (js, big)
        J("()=>{try{closeSheet()}catch{};closeModal()}"); w8(150)
    # --- изборът: теми, големи икони, запис и „По подразбиране“
    for z, zm in ((0, 100), (2, 100), (1, 120)):
        text(z, zm); J("openCatMeta('expense','food')"); w8(300)
        assert J("[document.querySelectorAll('#modalBody .a91t button').length,document.querySelector('#modalBody .a91t .on').textContent,document.querySelector('#modalBody .a91g .on').dataset.k,!!document.querySelector('#modalTitle .a91-groc')]") == [8, 'Храна', 'groc', True]
        n = 0
        for i in range(8): p.click(f'#modalBody .a91t [data-t="{i}"]'); n += J("document.querySelectorAll('#modalBody .a91g button').length"); assert J("()=>{const m=document.querySelector('#modalBody');return m.scrollWidth<=m.clientWidth+1}"), (z, zm, i)
        assert n == 65; shot(f'pick_{z}_{zm}')
        p.click('#modalBody .a91t [data-t="3"]'); p.click('#modalBody .a91g [data-k="pill"]'); assert J("document.getElementById('cmIcon').value") == '💊'
        J("closeModal()"); w8(200)
    text(1)
    J("openCatMeta('expense','food')"); w8(200); p.click('#modalBody .a91g [data-k="rest"]'); J("saveCatMeta('expense','food')"); w8(200); assert J("loadState().catMeta['expense:food'].icon") == '🍽️'
    J("openSubManager('expense','food')"); w8(200); J("n63SubIcon('expense','food',0)"); w8(300); assert J("document.querySelector('.n63-pk .on[data-k]').dataset.k") == 'market'
    p.click('.n63-pk [data-t="1"]'); p.click('.n63-pk [data-k="sofa"]'); J("n63SubIconSave()"); w8(200); assert J("loadState().subIcons['expense:food:Пазар'].icon") == '🛋️'; J("closeModal()"); w8(200)
    J("n64NewSub('expense','food',()=>{})"); w8(200); p.fill('#n64nsName', 'Кафе'); assert J("document.querySelector('#n64nsGrid .a91g .on').dataset.k") == 'coffee'; p.fill('#n64nsName', 'Влак'); assert J("document.querySelector('#n64nsGrid .a91g .on').dataset.k") == 'train'; J("n64NsClose(true)")
    J("n65NewCat('expense',()=>{})"); w8(200); p.fill('#n65ncName', 'Дрехи'); assert J("document.querySelector('#n65ncGrid .a91g .on').dataset.k") == 'clothes'; J("n65NcClose(true)")
    J("n86Open('p1')"); w8(300); J("n86Icons()"); w8(200); p.click('#n86ic [data-t="2"]'); p.click('#n86ic [data-k="beach"]'); assert J("[N86.icon,N86.own,document.querySelector('#n86ic .a91g .on').dataset.k]") == ['🏖️', True, 'beach']; J("document.getElementById('n86ic').classList.remove('on');closeModal()"); w8(200)
    print('икони ✓')

    # --- сметка: от името, с цвета; старата си пази иконата
    J("openWalletModal()"); w8(300)
    for n, k in (('Кеш', 'cash'), ('Sparkasse', 'bank'), ('Trading 212', 'chart'), ('Strike', 'crypto'), ('Кредитна карта', 'card'), ('Спестявания', 'pig'), ('Сметка в лири', 'TRY'), ('Обща с Ани', 'shared'), ('Tether', 'USDT'), ('Нещо', 'card')):
        p.fill('#wName', n); assert J("[document.querySelector('.n60-icp .on').dataset.w,n60ColorOf('wCol')===W91E[document.querySelector('.n60-icp .on').dataset.w][1]]") == [k, True], n
    assert J("document.querySelectorAll('.n60-icp [data-w]').length") == 20; shot('wal')
    p.click('.n60-icp [data-w="safe"]'); p.fill('#wName', 'Sparkasse 2'); assert J("document.getElementById('wIcon').value") == '🔐'   # избраната на ръка не се сменя от името
    J("saveWallet('')"); w8(200); assert J("(()=>{const w=loadState().wallets.pop();return [w.icon,w.color,w.name]})()") == ['🔐', '#64748B', 'Sparkasse 2']
    J("openWalletModal('w1')"); w8(200); assert J("[document.querySelector('.n60-icp .on').dataset.old,document.getElementById('wIcon').value]") == ['1', '💰']; p.fill('#wName', 'Кеш банка'); J("saveWallet('w1')"); w8(200)
    assert J("(()=>{const w=loadState().wallets[0];return [w.icon,w.color,w.balance,w.name]})()") == ['💰', '#22C55E', 340, 'Кеш банка']; J("()=>{const s=loadState();s.wallets[0].name='Кеш';s.wallets.pop();s.transactions=[];saveState(s);render()}")
    print('сметки ✓')

    # --- валута в „Кеш“
    W = lambda i='w1': J("i=>{const w=loadState().wallets.find(x=>x.id===i);return [w.balance,w.fx||{}]}", i); last = lambda: J("loadState().transactions.slice(-1)[0]")
    def exch(cur, a, b, frm='w1', back=False):
        J("openTransferModal()"); w8(250); J("f=>n80Tr('tFrom',f)", frm); J("n80PadShow(true)")
        if not back: keys(a)
        p.click(f'#n91Row [onclick="n91Open(\'{cur}\')"]'); w8(100)
        if back: p.click('#n91X .sw')
        if back and a: p.click('#n91X .n91-x>button:first-child'); keys(a); p.click('#n91X .n91-x>button:nth-child(2)')
        keys(b)
    def buy(q, name, cat='food'):
        J("openTxModal()"); w8(250); J("n80Wal('w_w1')")
        if J("N80.cur||''") != 'TRY': J("n91Pick('TRY')")
        keys(q); J("c=>n80Cat(c)", cat); J("n=>n80el('txName').value=n", name); p.click('#n80Go'); w8(300)
    J("openTxModal()"); w8(250); J("n80Wal('w_w1')"); assert J("document.getElementById('n91Cur').textContent") == ''; J("closeModal()"); w8(200)   # без валута няма превключвател
    exch('TRY', '100', '5000'); assert '50,00' in p.locator('.n91-r').inner_text(); shot('ex'); p.click('#n80Go'); w8(300); assert W() == [340, {'TRY': {'q': 5000, 'c': 100}}], W()
    buy('250', 'Дюнер'); t = last(); assert W() == [335, {'TRY': {'q': 4750, 'c': 95}}] and (t['amount'], t['cur'], t['curAmt']) == (5, 'TRY', 250), (W(), t); d1 = t['id']
    J("openTxModal()"); w8(150); J("n80Wal('w_'+loadState().transactions.at(-1).walletId)"); w8(100); assert J("N80.cur") == 'TRY' and '= 0,00' in p.locator('#n91Cur').inner_text(); keys('99999'); J("n80Cat('food')"); p.click('#n80Go'); w8(200); assert W()[0] == 335 and J("modal.classList.contains('show')"); J("closeModal()"); w8(200)   # повече, отколкото има
    # смяна на името не пипа еврото, смяна на сумата го смята по същия курс
    exch('TRY', '100', '4000'); p.click('#n80Go'); w8(300); assert W() == [335, {'TRY': {'q': 8750, 'c': 195}}], W()   # втора обмяна: среден курс
    J("i=>openTxModal(i)", d1); w8(300); assert J("[N80.cur,N80.fxA]") == ['TRY', 250]; J("n80el('txName').value='Дюнер голям'"); p.click('#n80Go'); w8(300); assert J("i=>{const t=loadState().transactions.find(x=>x.id===i);return [t.amount,t.curAmt,t.name]}", d1) == [5, 250, 'Дюнер голям'] and W() == [335, {'TRY': {'q': 8750, 'c': 195}}], W()
    J("i=>openTxModal(i)", d1); w8(300); J("n80PadShow(true)"); [p.click('#n80Pad [data-k="del"]') for _ in range(3)]; keys('450'); J("n80PadShow(false)"); p.click('#n80Go'); w8(300); g = W(); assert abs(g[0] - 330) < .02 and g[1]['TRY']['q'] == 8550 and abs(g[0] - 340 + J("i=>loadState().transactions.find(x=>x.id===i).amount", d1)) < .001, g
    # Дневник и Сметки
    J("appShowTab('journal')"); w8(300); j = p.locator('#transactionsList').inner_text().replace('\u00a0', ' '); assert '450,00 ₺ · Кеш' in j and 'Обмяна в лири' in j and '4.000,00 ₺ · Кеш' in j, j
    J("()=>{appShowTab('money');n73Open('wallets')}"); w8(300); j = p.locator('.n91-two').inner_text().replace('\u00a0', ' '); assert '8.550,00 ₺' in j and p.locator('.n91-two').count() == 1, j; shot('acc')
    # обмяна, от която е похарчено, се трие само ако валутата стига
    ex1 = J("loadState().transactions.find(t=>t.fx).id"); b0 = W(); J("()=>{const s=loadState();s.wallets[0].fx.TRY={q:4000,c:90};saveState(s)}"); J("i=>n80Del(i)", ex1); assert J("i=>loadState().transactions.some(t=>t.id===i)", ex1); J("f=>{const s=loadState();s.wallets[0].fx=f;saveState(s)}", b0[1])
    # връщане на част и на всичко, със загуба; „Върни“ след изтриване
    c0 = W(); exch('TRY', '550', '10', back=True); assert 'загуба' in p.locator('.n91-r').inner_text(); shot('back'); p.click('#n80Go'); w8(300); g = W(); t = last(); assert g[1]['TRY']['q'] == 8000 and abs(g[0] - (c0[0] + 10 + t['fx']['c'])) < .001, (c0, g, t)
    exch('TRY', '', '170', back=True); assert 'всички лири' in p.locator('#n91X').inner_text(); p.click('#n80Go'); w8(300); g = W(); assert g[1] == {} and J("document.querySelectorAll('.n91-two').length") == 0, g
    J("n80Del(loadState().transactions.slice(-1)[0].id)"); w8(100); assert W()[1]['TRY']['q'] == 8000; J("n80Undo()"); w8(200); assert W() == g
    for i in J("loadState().transactions.map(t=>t.id).reverse()"): J("i=>n80Del(i)", i)
    assert W() == [340, {}] and J("loadState().transactions.length") == 0, W()   # всичко изтрито → точно както в началото
    # от банката: еврото излиза от нея, лирите отиват в „Кеш“
    exch('TRY', '200', '9000', frm='w2'); p.click('#n80Go'); w8(300); assert W() == [540, {'TRY': {'q': 9000, 'c': 200}}] and W('w2')[0] == 1650.4; J("n80Del(loadState().transactions[0].id)"); assert W() == [340, {}] and W('w2')[0] == 1850.4
    # паунди с дребен курс и редакция на обмяната
    exch('GBP', '100', '85,5'); assert '0,855' in p.locator('.n91-r').inner_text(); p.click('#n80Go'); w8(300); x = last()['id']; J("i=>openTxModal(i)", x); w8(300); p.click('#n91X .n91-x>button:nth-child(2)'); keys('86'); p.click('#n80Go'); w8(300); assert W() == [340, {'GBP': {'q': 86, 'c': 100}}] and J("loadState().transactions.length") == 1, W()
    # много покупки: сборът винаги излиза до цент
    J("""()=>{const s=loadState();s.wallets[0].balance=340;s.wallets[0].fx={TRY:{q:5000,c:103.37}};s.transactions=[];saveState(s)}""")
    J("""()=>{let n=0;for(let i=0;i<60;i++){const s=loadState(),f=n91List(s.wallets[0]).find(x=>x.cur==='TRY');if(!f)break;const q=i===59?f.q:Math.min(f.q,r2(7+i*2.37)),t={id:'m'+i,type:'expense',date:todayStr(),walletId:'w1',category:'food',name:'',cur:'TRY',curAmt:q,amount:n91Cost(f,q)};n80Fx(s,t,1);s.transactions.push(t);saveState(s)}}""")
    m = J("()=>{const s=loadState();return [r2(s.transactions.reduce((a,t)=>a+t.amount,0)),r2(s.transactions.reduce((a,t)=>a+t.curAmt,0)),s.wallets[0].balance,s.wallets[0].fx||0]}"); assert m == [103.37, 5000, 236.63, 0], m
    # бекъп и общата сума; долари-сметката не получава валута; нулиране чисти и валутата
    J("""()=>{const s=loadState();s.transactions=[];s.wallets[0].balance=340;s.wallets[0].fx={TRY:{q:100,c:2}};saveState(s)}"""); st2 = J("JSON.parse(JSON.stringify(loadState()))"); assert st2['wallets'][0]['fx'] == {'TRY': {'q': 100, 'c': 2}}
    J("openTransferModal()"); w8(200); J("n80Tr('tFrom','w3')"); J("n91Open('TRY')"); assert J("N80.fx.w") == 'w1'; J("closeModal()"); w8(200)
    for z, zm in ((2, 100), (1, 120)):
        text(z, zm); J("openTransferModal()"); w8(300); assert J(FIT, '#n91Row'), J(FIT, '#n91Row'); J("n80Tr('tFrom','w1');n91Open('TRY')"); J("n91Swap()"); keys('1'); w8(150); shot(f'big_{z}_{zm}'); assert J("()=>{const g=document.querySelector('#n80Go').getBoundingClientRect(),k=document.querySelector('#n80Pad').getBoundingClientRect();return g.bottom<=k.top+2}") and J(FIT, '#n91X'), (z, zm); J("closeModal()"); w8(200)
    assert not errs, errs
    print('валута ✓')
'''
exec(pre.replace("p.on('dialog',lambda x: x.dismiss())", "p.on('dialog',lambda x: x.accept())") + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b91'})
print('✓ 2.91')
