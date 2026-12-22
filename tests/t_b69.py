# 2.69: часовникът чака телефона · графика · плочки Крипто / Trading 212 · данни от Trading 212
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    # часовник: потвърждение и без двоен запис
    o = "({amount:8,cat:'food',wid:'w-1'})"
    n = p.evaluate("loadState().transactions.length")
    assert p.evaluate("appWatchTake" + o) == 'ok'
    assert p.evaluate("appWatchTake" + o) == 'ok'
    assert p.evaluate("loadState().transactions.length") == n + 1
    assert p.evaluate("appWatchTake({text:'нищо',wid:'w-2'})") == 'bad'
    # Trading 212 → пазени данни, без да пипат сметките
    bal = p.evaluate("JSON.stringify(loadState().wallets.map(w=>w.balance))")
    p.evaluate("""()=>{const s=loadState();s.assets=[{id:'b',name:'Bitcoin',symbol:'BTC',type:'crypto',currentPrice:70000},{id:'a',name:'Apple',symbol:'AAPL',type:'stock',currentPrice:200,isin:'US0378331005'}];
      s.assetTxs=[{id:'t1',assetId:'b',type:'buy',date:'2026-01-02',qty:0.02,price:60000,walletId:''},{id:'t2',assetId:'a',type:'buy',date:'2026-01-03',qty:5,price:150,walletId:''}];saveState(s);
      t212Apply([{broker:'t212',holdings:[{kind:'stock',ticker:'AAPL_US_EQ',isin:'US0378331005',qty:5}],extra:{sum:{cur:'EUR',free:180},
        pies:[{id:1,name:'Пай <b>1</b>',value:600,invested:500,inst:[{t:'AAPL_US_EQ',q:3,share:1}]}],
        orders:[{id:'o1',side:'BUY',t:'AAPL_US_EQ',name:'Apple',q:1,price:200,cur:'USD',net:180,netCur:'EUR',date:'2026-12-12'}],
        divs:[{id:'d1',t:'AAPL_US_EQ',name:'Apple',amt:3.5,cur:'EUR',date:'2026-11-01'}],
        tx:[{id:'i1',type:'INTEREST_ON_FREE_CASH',amt:1.25,cur:'EUR',date:'2026-12-01'},{id:'i2',type:'DEPOSIT',amt:100,cur:'EUR',date:'2026-12-01'}]}}]);
      goView('invest')}""")
    p.wait_for_timeout(1200)
    assert p.evaluate("JSON.stringify(loadState().wallets.map(w=>w.balance))") == bal
    assert p.evaluate("loadState().assetTxs.length") == 2
    assert p.evaluate("loadState().t212.filter(x=>x.k==='i').length") == 1
    assert p.evaluate("Object.keys(toRecords(loadState())).filter(k=>k.startsWith('t212/')).length") >= 6
    assert p.locator('.n69-tile').count() == 2
    p.evaluate("PF_OPEN='';render()"); p.wait_for_timeout(500)
    p.locator('.n69-tile[data-k="t212"]').click(); p.wait_for_timeout(700)
    body = p.locator('#n69').inner_text()
    for w in ['Пайове', 'Пай <b>1</b>', 'Отделни покупки', 'Свободни пари', 'Дивиденти', 'Лихви', 'Купил Apple']:
        assert w in body, (w, body)
    if os.environ.get('SHOT'): p.screenshot(path=os.environ['SHOT'], full_page=True)
    p.locator('.n69-tile[data-k="t212"]').click(); p.wait_for_timeout(700)
    assert 'Пайове' not in p.locator('#n69').inner_text()
    assert p.locator('.n69-leg > span').count() == 2
    p.evaluate("()=>{PF_PER='week';const s=loadState();s.history=[0,1,2,3,4,5].map(i=>({date:arAddDays(todayStr(),i-6),netWorth:1,invest:[2000,2200,2450,2460,2600,2300][i],cash:0,months:0}));localStorage.setItem('finance_dashboard_v16',JSON.stringify(s));closeSheet&&closeSheet();render()}")
    p.wait_for_timeout(900)
    assert p.locator('.n69-ch svg.pf-line').count() == 1
    bb = p.locator('.n69-plot').bounding_box()
    p.mouse.move(bb['x'] + bb['width'] * 0.6, bb['y'] + bb['height'] / 2); p.wait_for_timeout(200)
    assert p.locator('.n69-tip').is_visible()
    if os.environ.get('SHOT'): p.screenshot(path=os.environ['SHOT'])
    # на друг език преводачът не пипа кода на страницата
    p.evaluate("localStorage.setItem(LANG_KEY,'de')"); p.reload(); p.wait_for_timeout(2500)
    assert p.evaluate("[LANG, typeof window.appWatchTake, typeof n69Portfolio]") == ['de', 'function', 'function']
    assert not errs, errs
    print('OK t_b69')
'''
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 'x'})
