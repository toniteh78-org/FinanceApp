# 2.81: календарът в еднакъв блок, без джобове в новия запис, темата навсякъде, данните към часовника
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.evaluate("closeModal();appShowTab('journal')"); p.wait_for_timeout(400)
    G = "(()=>{const r=document.querySelector('.n81-g').getBoundingClientRect();return [Math.round(r.top+scrollY),Math.round(r.height)]})()"
    seen = set()
    for m in ['day', 'week', 'month', 'year']:
        p.evaluate(f"n57TxGo('{m}')"); p.wait_for_timeout(450); seen.add(tuple(p.evaluate(G)))
        assert p.locator('#transactionsList .tc-sum b').count() == 2
    assert len(seen) == 1, seen
    # процентите: всеки под своята сума, без нищо отрязано
    p.evaluate("(()=>{const s=loadState(),w=s.wallets[0].id,f=n57Mon(todayStr());s.transactions.push({id:'w1a',type:'expense',amount:40,name:'сега',category:'food',date:f,walletId:w},{id:'w1b',type:'expense',amount:9000,name:'преди',category:'food',date:arAddDays(f,-7),walletId:w},{id:'w1c',type:'income',amount:98765.43,name:'приход',category:'salary',date:f,walletId:w});saveState(s);n57TxGo('week')})()"); p.wait_for_timeout(500)
    I = p.evaluate("[...document.querySelectorAll('.n81 .tc-sum>button')].map(d=>d.querySelector('.n81-i').innerText)"); assert ' % спрямо ' in I[0] and I[1].startswith('спестени'), I
    assert p.evaluate("[...document.querySelectorAll('.n81-i')].every(e=>e.scrollWidth<=e.clientWidth+1)") and p.locator('.n81>.n75-vb').count() == 1
    assert p.evaluate("[...document.querySelectorAll('#transactionsList details.grp>summary>span:first-child')].every(e=>e.scrollWidth<=e.clientWidth+1)")
    # Ден: целият месец, избраният ден е отбелязан, сумата е само за него
    p.evaluate("(()=>{const s=loadState();s.transactions.push({id:'d81',type:'expense',amount:11.5,name:'проба',category:'food',date:todayStr(),walletId:s.wallets[0].id});saveState(s);n57TxGo('month')})()"); p.wait_for_timeout(300)
    n = p.locator('.n81-g .tc-d').count(); p.locator('.n81-g .tc-today').click(); p.wait_for_timeout(400)
    assert p.locator('.n81-g .tc-d').count() == n and p.locator('.n81-g .tc-sel').count() == 1
    assert p.evaluate("n57TxMode()") == 'day' and p.locator('#transactionsList details.grp').count() == 1
    # празен ден: календарът пак стои
    p.evaluate("txCalDay('2001-01-02')"); p.wait_for_timeout(300)
    assert p.locator('.n81-g .tc-d').count() == 31 and p.locator('.n81-g .tc-sel').count() == 1
    # нов запис: само сметки; стар запис от джоб си пази джоба
    p.evaluate("(()=>{const s=loadState();s.pockets=[{id:'pk81',name:'Джоб81',icon:'🎯',target:100,walletId:s.wallets[0].id,balance:50}];s.transactions.push({id:'p81',type:'expense',amount:3,name:'от джоб',category:'food',date:todayStr(),walletId:s.wallets[0].id,pocketId:'pk81'});saveState(s);render();openPlus()})()"); p.wait_for_timeout(500)
    L = lambda: p.evaluate("N80.W.map(w=>w.p)")
    assert not any(L()) and len(L()) == p.evaluate("loadState().wallets.length") and p.evaluate("txWalletPocket.value.startsWith('w_')")
    p.evaluate("n80Type('income')"); p.wait_for_timeout(200); assert 'Джоб81' not in p.locator('#n80Wal').inner_text()
    p.evaluate("closeModal();openTxModal('p81')"); p.wait_for_timeout(400); assert L().count(True) == 1 and p.evaluate("txWalletPocket.value") == 'p_pk81'
    p.evaluate("closeModal()"); p.wait_for_timeout(200)
    # темата: избраният бутон е в нейния цвят
    C = "getComputedStyle(document.querySelector('#n59jt .n57-seg button.on')).backgroundImage"
    v = p.evaluate(C); p.evaluate("setTheme({accent:'forest'});closeModal()"); p.wait_for_timeout(300); f = p.evaluate(C); assert v != f and '4, 120, 87' in f, f
    p.evaluate("setTheme({accent:'violet'});closeModal()"); assert p.evaluate(C) == v
    # монетите за часовника
    assert p.evaluate("[n81Coin({symbol:'ETH',type:'crypto'}),n81Coin({symbol:'USDC',type:'crypto'}),n81Coin({symbol:'VWCE.DE',type:'etf'})]") == ['#627EEA', '#2775CA', '']
    assert not errs, errs
    print('OK t_b81')
'''
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 'x'})
