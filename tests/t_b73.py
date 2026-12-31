# 2.73: „Пари“ на плочки, джобове по един на ред, бързи действия, „Платено“, „Внос“, бюджет, меню, отложено рисуване
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.set_viewport_size({'width': 390, 'height': 844})
    p.evaluate("""()=>{const s=loadState();s.wallets=[{id:'w1',name:'Sparkasse',balance:5000,type:'bank',icon:'🏦'},{id:'w2',name:'Кеш',balance:160,type:'cash',icon:'💵'}];
      s.pockets=[{id:'p1',name:'Застраховка кола',icon:'🚗',walletId:'w1',balance:310,target:420},{id:'p2',name:'Лятна почивка Гърция',icon:'🏖️',walletId:'w1',balance:1240,target:2500}];
      s.contracts=[{id:'c1',name:'Наем',amount:780,period:'monthly',day:1,category:'rent',walletId:'w1',active:true,start:'2026-01-01'}];
      s.transactions=[{id:'t1',type:'expense',amount:12,category:'food',date:todayStr(),walletId:'w1'}];saveState(s)}""")
    p.reload(); p.wait_for_timeout(2000)
    vis = "()=>[...document.querySelectorAll('section[data-tab=money]')].filter(e=>e.offsetParent).map(e=>e.id)"
    p.evaluate("appShowTab('money')"); p.wait_for_timeout(500)
    assert p.evaluate(vis) == ['sec-mhub'], p.evaluate(vis)
    keys = p.evaluate("[...document.querySelectorAll('#sec-mhub [data-msec]')].map(e=>e.dataset.msec)")
    assert keys == ['wallets', 'pockets', 'contracts', 'budgets', 'trips', 'debts'], keys
    assert '5.160,00' in p.locator('.n73-total').inner_text()
    for k in ['wallets', 'pockets', 'contracts', 'budgets', 'trips']:
        p.evaluate(f"n73Open('{k}')"); p.wait_for_timeout(250)
        assert p.evaluate(vis) == ['sec-' + k], (k, p.evaluate(vis))
        transfer = p.locator(f'#sec-{k} button:visible', has_text='Трансфер').count()
        assert transfer == (1 if k in ('wallets', 'pockets') else 0), (k, transfer)
        if k == 'pockets':
            assert p.locator('.n73-pk').count() == 2 and p.locator('#pocketsList .n57-ring').count() == 0 and p.locator('#n66Pk').count() == 0
            assert 'Лятна почивка Гърция' in p.locator('#pocketsList').inner_text()
    p.locator('#sec-trips .n73-x').click(); p.wait_for_timeout(250)
    assert p.evaluate(vis) == ['sec-mhub']
    p.evaluate("goTo('money','sec-contracts')"); p.wait_for_timeout(250)
    assert p.evaluate(vis) == ['sec-contracts']
    # бутонът +
    p.evaluate("appShowTab('home');openPlus()"); p.wait_for_timeout(500)
    assert p.locator('.n80-seg button').count() == 3 and p.locator('#n80Cam').count() == 1   # 2.80: един прозорец, един бутон с камера
    p.evaluate("closeModal();openPocketActionModal('p1','add')"); p.wait_for_timeout(500)
    assert p.locator('#paAmount').count() == 1 and p.locator('.n73-chips button').count() == 2
    p.evaluate("closeModal()"); p.wait_for_timeout(300)
    # „Платено“ направо на Начало
    p.evaluate("appShowTab('home')"); p.wait_for_timeout(400)
    assert p.evaluate("n59Alerts(loadState()).filter(x=>x.id==='pay:'+todayStr().slice(0,8)+'01'&&x.todo&&x.acts.some(a=>a[0]==='Платено')).length") == 1   # 3.03: в камбанката; в края на месеца има и карта за следващото плащане
    p.evaluate("openNotifs()"); p.wait_for_timeout(300); p.locator('#bell103 .n59-na .p').first.click(); p.wait_for_timeout(400)
    assert p.locator('#modal .dq96 button').count() == 4   # 2.96: пита само кога
    p.evaluate("closeModal()"); p.wait_for_timeout(300)
    # „Внос“ без „undefined“
    p.evaluate("openImportList()"); p.wait_for_timeout(400)
    t = p.locator('#modal').inner_text()
    assert 'undefined' not in t and 'Файл от банката' in t, t
    p.evaluate("closeModal()"); p.wait_for_timeout(300)
    # нов бюджет: една решетка с категории
    p.evaluate("openBudgetModal()"); p.wait_for_timeout(600)
    assert p.locator('#modal .n60-cg:visible').count() == 1 and p.locator('#modal .csh-grid:visible').count() == 0 and p.locator('#bCat:visible').count() == 0
    p.evaluate("closeModal()"); p.wait_for_timeout(300)
    # меню
    p.evaluate("openDrawer()"); p.wait_for_timeout(400)
    m = p.locator('#drBody').inner_text()
    assert 'Сметки' not in m and 'Договори' not in m and 'Коли' in m and 'Внос' in m, m
    p.evaluate("closeDrawer()"); p.wait_for_timeout(300)
    assert p.evaluate("document.querySelector('meta[name=finance-version]').content") == '3.10'
    # скрит екран не се рисува веднага, а при отваряне е свеж
    p.evaluate("appShowTab('home')"); p.wait_for_timeout(1500)
    p.evaluate("(()=>{const s=loadState();s.transactions.push({id:'t2',type:'expense',amount:77.77,category:'food',date:todayStr(),walletId:'w1'});saveState(s);render();appShowTab('journal')})()")
    p.wait_for_timeout(50)
    assert '77,77' in p.locator('#transactionsList').inner_text()
    assert not errs, errs
    print('OK t_b73')
'''
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 'x'})
