# 2.92: цигари и търсачка за икони; брояч и кошче (връщане до цент, лири, изтрита сметка); актив в пая; печалба в евро;
# „Настройки“ без нищо махнато; съкращенията на месеците; датата до версията
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    J("""()=>{const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();const s=loadState(),t=todayStr();
      s.wallets=[{id:'w1',name:'Кеш',icon:'💰',group:'cash',balance:340,currency:'EUR',fx:{TRY:{q:5000,c:100}}},{id:'w2',name:'Sparkasse',icon:'🏦',group:'bank',balance:1850.4,currency:'EUR'},{id:'w3',name:'Долари',icon:'💵',group:'bank',balance:100,currency:'USD'}];
      s.pockets=[{id:'p1',name:'Почивка',icon:'✈️',balance:50,target:100,walletId:'w2'}];s.recurring=[];s.contracts=[];s.budgets={};s.trash=[];s.catMeta={...s.catMeta,'expense:Цигари':{color:'#f472b6'}};
      s.transactions=[{id:'e',type:'expense',name:'Кафе',category:'fun',amount:3.2,walletId:'w1',date:'2026-12-05'},{id:'i',type:'income',name:'Заплата',category:'salary',amount:2150,walletId:'w2',date:'2026-12-01'},{id:'x',type:'transfer',name:'',amount:40,fromWalletId:'w2',toWalletId:'w3',date:t},{id:'l',type:'expense',name:'Чай',category:'fun',amount:5,cur:'TRY',curAmt:250,walletId:'w1',date:t},{id:'k',type:'expense',name:'Хотел',category:'travel',amount:20,walletId:'w2',pocketId:'p1',date:t},{id:'c',type:'expense',name:'Кутия',category:'Цигари',amount:9,walletId:'w1',date:t}];
      saveState(s);closeModal();render()}"""); w8(400)

    # --- цигари: сама по името, в „За мен“, старият 🚬 оживява, твоят избор остава
    assert J("['Цигари','тютюн','Zigaretten','Tabak','вейп','IQOS','Магазин за цигари'].map(n=>a91key(n64Auto(n)))") == ['smoke'] * 7
    assert J("()=>{const s=loadState();return [a91key(catInfo(s,'expense','Цигари').icon),a91key('🚬'),A91T.find(t=>t[1].smoke)[0][0]]}") == ['smoke', 'smoke', 'За мен']
    J("()=>{const s=loadState();s.catMeta['expense:Цигари'].icon='🎁';saveState(s)}"); assert J("a91key(catInfo(loadState(),'expense','Цигари').icon)") == 'gift'

    # --- търсачка
    want = {'cigari': 'smoke', 'kola': 'car', 'Lidl': 'groc', 'зъболекар': 'health', 'рестрант': 'rest', 'рест': 'rest', 'бензин': 'fuel', 'Miete': 'key', 'куче': 'pets', 'Zahnarzt': 'health', 'ток': 'bolt', 'подарак': 'gift', 'аптека': 'pill', 'заплата': 'money', 'бира': 'beer', 'doctor': 'health', 'fuel': 'fuel', 'cigarettes': 'smoke', 'Krankenhaus': 'health'}
    got = {q: J("q=>n92Find(q).hit[0]", q) for q in want}; assert got == want, {k: got[k] for k in want if got[k] != want[k]}
    assert J("n92Find('бензин').hit") == ['fuel', 'car'] and J("n92Find('цветя')") == {'hit': [], 'near': ['gift', 'market', 'home']} and J("n92Find('  ')") == {'hit': [], 'near': []}
    # всяка икона се намира с името си на трите езика
    miss = J("()=>A91T.flatMap(t=>Object.entries(t[1])).flatMap(([k,l])=>l.filter(n=>!n92Find(n).hit.slice(0,3).includes(k)).map(n=>k+':'+n))"); assert not miss, miss
    J("openCatMeta('expense','fun')"); w8(300); p.fill('.n92-q input', 'бензин'); w8(150)
    assert p.inner_text('.n92-n') == 'Намерени: 2' and J("document.activeElement.matches('.n92-q input')") and J("[...document.querySelectorAll('.n92-o .a91g button')].map(b=>b.dataset.k)") == ['fuel', 'car']
    p.fill('.n92-q input', 'cigari'); w8(100); assert p.inner_text('.n92-n') == 'Намерено: 1'; p.fill('.n92-q input', 'цветя'); w8(100); assert 'Няма икона „цветя“' in p.inner_text('.n92-n')
    J("document.querySelector('.n92-q [data-clr]').click()"); w8(100); assert J("document.querySelectorAll('.a91t button').length") == J("A91T.length") and J("a91key(catInfo(loadState(),'expense','fun').icon)") == 'beer'   # нищо не се избира само
    p.fill('.n92-q input', 'cigari'); w8(100); J("document.querySelector('.n92-o [data-k=smoke]').click()"); w8(150); assert J("document.querySelector('.a91t .on').textContent") == 'За мен' and J("document.querySelector('.a91g .on').dataset.k") == 'smoke'
    J("closeModal()"); w8(200); assert J("a91key(catInfo(loadState(),'expense','fun').icon)") == 'beer'
    print('икони ✓')

    # --- брояч: изтрива веднага, скрива се с докосване, на друг екран и сам
    snap = lambda: J("()=>{const s=loadState();return JSON.stringify([s.wallets,s.pockets,[...s.transactions].sort((a,b)=>a.id<b.id?-1:1)])}"); on = lambda: J("!!document.querySelector('#n80Undo.on')")
    S0 = snap(); J("appShowTab('journal')"); w8(300); assert J("!!document.querySelector('.n92-tb')&&!document.querySelector('.n92-tb u')")
    J("n80Del('e')"); w8(200); assert on() and J("document.querySelector('.n92-r i').textContent") in ('5', '6') and J("loadState().transactions.some(t=>t.id==='e')") is False and J("document.querySelector('.n92-tb u').textContent") == '1'
    w8(1500); assert J("+document.querySelector('.n92-r i').textContent") <= 5
    J("document.querySelector('.n92-ok').click()"); w8(100); assert not on() and J("n92Live(loadState()).length") == 1
    assert J("n92Back('e')") and snap() == S0 and J("loadState().trash.length") == 0
    J("n80Del('e')"); J("n80Undo()"); assert snap() == S0 and not on() and J("loadState().trash.length") == 0
    J("n80Del('e')"); J("appShowTab('home')"); assert not on(); J("n92Back('e')")
    J("appShowTab('journal')"); J("n80Del('e')"); w8(6300); assert not on(); J("n92Back('e')"); assert snap() == S0

    J("localStorage.setItem(FX_KEY,JSON.stringify({rates:{USD:1},at:Date.now()}))")
    # --- кошче: всичко се връща до цент, в какъвто и ред; и ако курсът се смени
    J("()=>['e','i','x','l','k'].forEach(i=>n80Del(i))"); assert J("loadState().trash.length") == 5 and snap() != S0
    p.reload(); w8(1200); J("()=>{MODAL_LOCK=false;closeModal();appShowTab('journal')}"); w8(300); assert J("document.querySelector('.n92-tb u').textContent") == '5'
    J("()=>{const f=JSON.parse(localStorage.getItem('__')||'null');window._fx=fxOf;fxOf=function(c,s){return c==='USD'?.5:_fx(c,s)}}")
    J("n92Open()"); w8(300); assert J("document.querySelectorAll('.n92-e').length") == 5 and 'още 30 дни' in p.inner_text('#n92Tr') and 'Кеш · 5 дек.' in p.inner_text('#n92Tr'), p.inner_text('#n92Tr')
    J("document.querySelectorAll('.n92-e .r')[1].click()"); w8(100); assert J("document.querySelectorAll('.n92-e .a button').length") == 2; J("document.querySelector('.n92-e .a .p').click()"); w8(200); assert J("document.querySelectorAll('.n92-e').length") == 4
    J("()=>['k','e','x','i','l'].forEach(i=>n92Undo(i))"); assert snap() == S0, (snap(), S0); J("fxOf=_fx"); w8(300); assert not J("document.getElementById('sheetRoot').classList.contains('show')")
    # обратният път по банера и делото: втори опит не дублира
    assert not J("n92Back('e')") and J("loadState().transactions.filter(t=>t.id==='e').length") == 1
    # лирите вече ги няма → казва го и нищо не пипа
    J("n80Del('l')"); J("()=>{const s=loadState();delete s.wallets[0].fx;saveState(s)}"); a = snap(); assert not J("n92Back('l')") and snap() == a and J("loadState().trash.length") == 1
    J("()=>{const s=loadState();s.wallets[0].fx={TRY:{q:5000,c:100}};saveState(s)}"); assert J("n92Back('l')")
    # изтрита сметка → пита в коя
    J("n80Del('e')"); J("()=>{const s=loadState();s.wallets=s.wallets.filter(w=>w.id!=='w1');saveState(s);n92Open()}"); w8(200); J("n92Tap('e')"); J("n92Undo('e')"); w8(200)
    assert J("document.querySelector('#n92ask.on')!==null") and 'Кеш' in p.inner_text('#n92ask') and J("loadState().trash.length") == 1; b0 = J("loadState().wallets.find(w=>w.id==='w2').balance")
    J("document.querySelector('#n92ask [data-w=w2]').click()"); w8(200); assert J("()=>{const s=loadState();return [s.transactions.find(t=>t.id==='e').walletId,s.trash.length]}") == ['w2', 0] and abs(J("loadState().wallets.find(w=>w.id==='w2').balance") - b0 + 3.2) < .001
    # завинаги, изчистване, 30 дни
    J("()=>{n80Del('e');n80Del('i');n80Del('k');const s=loadState();s.trash.find(x=>x.id==='i').at-=31*864e5;s.trash.find(x=>x.id==='k').at-=29.5*864e5;saveState(s);render()}"); w8(200); assert J("document.querySelector('.n92-tb u').textContent") == '2'
    J("n92Open()"); w8(200); assert 'още 1 ден' in p.inner_text('#n92Tr') and J("loadState().trash.length") == 2; J("n92Kill('e')"); assert J("loadState().trash.map(x=>x.id)") == ['k']; J("n92Empty()"); assert J("loadState().trash.length") == 0 and J("!document.querySelector('.n92-tb u')")
    J("n92Open()"); w8(200); assert 'празно' in p.inner_text('#n92Tr'); J("closeSheet()"); w8(200)
    # лентата горе се събира при 375
    r = J("()=>{const n=document.querySelector('#n59jt .n62-nav'),R=n.getBoundingClientRect();return [[...n.children].length,[...n.children].every(e=>e.getBoundingClientRect().right<=R.right+1),(s=>s.scrollWidth<=s.parentElement.clientWidth+1)(n.querySelector('.n62-navl span'))]}"); assert r == [5, True, True] and J("!!document.querySelector('#n59jt .n57-seg>.n92-tb')"), r   # 2.95: кошчето е до „Година“
    print('кошче ✓')

    # --- портфолио: актив в пая, евро, скрити суми
    J("""()=>{const s=loadState();s.t212=[];s.assets=[{id:'b',name:'Bitcoin',symbol:'BTC',type:'crypto',currentPrice:74800},{id:'a',name:'Apple',symbol:'AAPL',type:'stock',currentPrice:212,isin:'US0378331005'}];s.assetTxs=[['b',.032,61000],['a',5,189]].map((x,i)=>({id:'x'+i,assetId:x[0],type:'buy',date:'2026-02-04',qty:x[1],price:x[2],walletId:''}));saveState(s);
      t212Apply([{broker:'t212',holdings:[{kind:'stock',ticker:'AAPL_US_EQ',name:'Apple',isin:'US0378331005',qty:5,valueAccount:1060}],extra:{sum:{cur:'EUR',free:180},pies:[{id:1,name:'Дългосрочен',value:752,invested:720,inst:[{t:'NVDA_US_EQ',q:2,share:.2,value:328,invested:342},{t:'AAPL_US_EQ',q:2,share:.25,value:424,invested:378}]}],orders:[],divs:[],tx:[]}}]);PF_OPEN='crypto';appShowTab('invest');render()}"""); w8(500)
    tx = p.inner_text('#n69').replace('\xa0', ' '); assert '▲ +441,60 € · 22,6 %' in tx and 'спрямо средната ти цена' in tx, tx
    J("()=>{PF_OPEN='t212';N70_SUB='pie:t212-pie-1';render()}"); w8(300); tx = p.inner_text('#n69').replace('\xa0', ' '); assert '▲ +46,00 € · 12,2 %' in tx and '▼ −14,00 € · 4,1 %' in tx, tx
    J("n70Sub('own')"); w8(200); tx = p.inner_text('#n69').replace('\xa0', ' '); assert '▲ +69,00 € · 12,2 %' in tx, tx   # 3 бр. отделно: 636 − 567
    J("n70Sub('pie:t212-pie-1')"); w8(200); J("[...document.querySelectorAll('#n69 .n69-row')].find(r=>/Apple/.test(r.textContent)).click()"); w8(300); tx = p.inner_text('.n92-pie').replace('\xa0', ' '); assert 'В „Дългосрочен“: 424,00 €' in tx and '▲ +46,00 €' in tx and '2 бр.' in tx, tx
    J("closeModal()"); w8(200); J("[...document.querySelectorAll('#n69 .n69-row')].find(r=>/NVDA/.test(r.textContent)).click()"); w8(200); assert not J("modal.classList.contains('show')")   # няма го в портфолиото → само казва
    J("()=>{const s=loadState();PRIV_MASK=true;n69Portfolio()}"); tx = p.inner_text('#n69'); assert '441,60' not in tx and '46,00' not in tx and '▲ +' not in tx, tx; J("()=>{PRIV_MASK=false;render()}")
    r = J("[...document.querySelectorAll('.pf-btns button')].map(b=>[b.id,!!b.querySelector('svg,.a91p'),b.offsetWidth])"); assert len(r) == 3 and all(x[1] for x in r) and len({x[2] for x in r}) == 1, r
    print('портфолио ✓')

    # --- „Настройки“: всичко старо е там, с рисунка; търсенето работи
    J("openSettings()"); w8(400)
    js = ' '.join(J("[...modalBody.querySelectorAll('[onclick]')].map(e=>e.getAttribute('onclick'))"))
    for f in ('openThemeModal', 'openIconPrefs', 'openLangModal', 'openA11y', 'openHelp', 'showConsent', 'openCatManager', 'openCatRules', 'openDebts', 'openNotifySettings', 'openWatchCfg', 'importFile', 'exportBtn', 'openTaxReport', 'resetBtn', 'n75Views', 'togglePrivacy', 'openTextSize', 'SFX_KEY'): assert f in js, f
    r = J("[...modalBody.querySelectorAll('.n92-g>.set-item')].filter(e=>!e.querySelector('.ic .a91')).map(e=>e.textContent)"); assert r == [], r
    assert J("[...modalBody.querySelectorAll('.n92-g>.set-item b')].every(b=>b.scrollWidth<=b.parentElement.clientWidth+1&&parseFloat(getComputedStyle(b).fontSize)>=9)")
    J("setFilter('език')"); assert J("[...modalBody.querySelectorAll('.set-item')].filter(e=>e.offsetWidth).length") == 1; J("setFilter('')"); assert J("[...modalBody.querySelectorAll('.set-item')].every(e=>e.offsetWidth)"); J("closeModal()"); w8(200)
    # менюто: пълни имена с рисунки; горната лента: еднакви бутони
    J("openDrawer()"); w8(300); assert J("[...document.querySelectorAll('.dr-tile,.dr-mini')].filter(b=>!b.querySelector('.a91')).map(b=>b.textContent)") == [] and J("[...document.querySelectorAll('.dr-mini>span:last-child')].every(e=>e.scrollWidth<=e.parentElement.clientWidth+1)"); J("closeDrawer()")
    r = J("['drawerBtn','bellBtn','settingsBtn'].map(i=>document.getElementById(i)).map(e=>[e.offsetWidth,e.offsetHeight])"); assert len({tuple(x) for x in r}) == 1, r
    print('настройки ✓')

    # --- месеците, датата до версията
    J("()=>{appShowTab('journal');n57TxGo('week',n57Mon('2026-12-21'))}"); w8(300); l = J("(e=>[e.textContent,parseFloat(getComputedStyle(e).fontSize)])(document.querySelector('#n59jt .n62-navl span'))"); assert l[0] == '21 – 27 декември' and l[1] >= 10, l
    J("n57TxGo('month','2026-12')"); w8(200);    J("n74Journal()"); w8(200); assert J("[...document.querySelectorAll('.n74-ms button')].map(b=>b.textContent)")[:3] == ['Януари', 'Февруари', 'Март']; J("document.querySelector('.n60-ov.on')?.classList.remove('on')")
    assert J("[...Array(12).keys()].map(i=>mon92(i))") == ['ян.', 'февр.', 'март', 'април', 'май', 'юни', 'юли', 'авг.', 'септ.', 'окт.', 'ноем.', 'дек.']
    assert J("mfmt(new Date('2026-12-05T12:00'),{day:'numeric',month:'short'})") == '5 дек.' and J("mon92(11,true)") == 'Дек.'
    v = J("[document.querySelector('meta[name=finance-build]').content,NEWS[0].id,document.querySelector('meta[name=finance-version]').content]"); assert v[0][:8] >= v[1][:10].replace('-', ''), v
    assert f'MARKETING_VERSION: "{v[2]}"' in open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'project.yml'), encoding='utf-8').read(), v
    for lg, m in (('de', ['März', 'Sept.', 'Dez.']), ('en', ['Mar.', 'Sept.', 'Dec.'])):
        J("l=>localStorage.setItem('finance_lang',l)", lg); p.reload(); w8(1200); J("()=>{MODAL_LOCK=false;closeModal()}"); assert J("[2,8,11].map(i=>mon92(i,true))") == m
        assert J("n92Find('Zigaretten').hit[0]") == 'smoke'; J("openSettings()"); w8(300); assert J("[...modalBody.querySelectorAll('.n92-g>.set-item')].every(e=>e.querySelector('.ic .a91'))"); J("()=>{closeModal();appShowTab('journal');n92Open()}"); w8(200); assert not __import__('re').search('[а-я]{3}', p.inner_text('.n92-t')); J("closeSheet()")
    assert not errs, errs
'''
exec(pre.replace("p.on('dialog',lambda x: x.dismiss())", "p.on('dialog',lambda x: x.accept())") + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b92'})
print('✓ 2.92')
