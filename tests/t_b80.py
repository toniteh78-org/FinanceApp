# 2.80: нов запис, Дневник, подреждане на място, часовник, езици
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.evaluate("closeModal();appShowTab('home')"); p.wait_for_timeout(400)
    N = "loadState().transactions.length"
    n0 = p.evaluate(N)
    # нов запис: сума → категория → останалото излиза само
    p.evaluate("openPlus()"); p.wait_for_timeout(500)
    assert p.locator('.n80-seg button').count() == 3 and p.locator('#n80Cam').count() == 1 and p.locator('#n80Mic').count() == 1
    assert not p.locator('#n80Det').is_visible()
    for k in ['1', '2', ',', '3', '0']: p.locator(f'#n80Pad [data-k="{k}"]').click()
    p.locator('#n80Cats button').first.click(); p.wait_for_timeout(300)
    assert p.locator('#n80Det').is_visible() and p.locator('#n80What').is_visible() and p.locator('#n80Wal button').count() >= 1
    assert 'Още' not in p.locator('#n80').inner_text()
    p.evaluate("n80Save()"); p.wait_for_timeout(100); assert p.evaluate(N) == n0; p.evaluate("n80Wal('w_'+loadState().wallets[0].id);n80Save()"); p.wait_for_timeout(400)
    assert p.evaluate(N) == n0 + 1 and p.evaluate("loadState().transactions.at(-1).amount") == 12.3
    # Дневник: първо отваряне → всички редове са новите; натискане отваря записа; изтриване с „Върни“
    p.evaluate("appShowTab('journal')"); p.wait_for_timeout(500)
    a, b = p.evaluate("[document.querySelectorAll('#transactionsList .tx-row').length, document.querySelectorAll('#transactionsList .n80-sw > .tx-row').length]")
    assert a == b and a >= 1, (a, b)
    assert p.locator('#transactionsList .action-btns:visible').count() == 0
    p.locator('#transactionsList .tx-row').first.click(); p.wait_for_timeout(400)
    assert p.evaluate("!!N80 && !!N80.edit")
    tid = p.evaluate("N80.edit"); bal = p.evaluate("JSON.stringify(loadState().wallets.map(w=>w.balance))")
    p.evaluate("n80Del(N80.edit)"); p.wait_for_timeout(300); assert p.evaluate(f"!loadState().transactions.some(t=>t.id==='{tid}')")
    p.evaluate("n80Undo()"); p.wait_for_timeout(300)
    assert p.evaluate(f"loadState().transactions.some(t=>t.id==='{tid}')") and p.evaluate("JSON.stringify(loadState().wallets.map(w=>w.balance))") == bal
    # запис от часовника: веднъж, и изтрит не се връща
    J = "{amount:7,cat:'food',type:'expense',wid:'W-80',wallet:loadState().wallets[0].id}"
    p.evaluate("closeModal();closeSheet()"); p.wait_for_timeout(250); n1 = p.evaluate(N)
    assert p.evaluate(f"appWatchTake({J})") == 'ok' and p.evaluate(N) == n1 + 1
    p.evaluate(f"appWatchTake({J})"); assert p.evaluate(N) == n1 + 1
    p.evaluate("n80Del(loadState().transactions.at(-1).id)"); p.evaluate(f"appWatchTake({J})"); assert p.evaluate(N) == n1
    # настройки на часовника
    p.evaluate("openWatchCfg()"); p.wait_for_timeout(300)
    assert p.locator('.n80-wp > div').count() == 4
    p.evaluate("closeModal()"); p.wait_for_timeout(200)
    # немски: „Назад“ и текстове, чиято икона е махната
    p.evaluate("localStorage.setItem('finance_lang','de')"); p.reload(); p.wait_for_timeout(1500)
    assert p.evaluate("document.getElementById('modalBack').textContent") == '‹ Zurück'
    assert p.evaluate("[tr('Следващо теглене'),tr('Без данък'),tr('Без сметка (вече го притежавам)')].every(x=>!/[А-Яа-я]/.test(x))")
    for js in ["openPlus()", "openTransferModal()", "openWatchCfg()", "n80Find()", "openNotifySettings()"]:
        p.evaluate("closeModal();closeSheet()"); p.wait_for_timeout(250); p.evaluate(js); p.wait_for_timeout(350)
        t = p.evaluate("[...document.querySelectorAll('.n80-lb,.n80-bt button,.n80-seg button,.n80-f3 button,#modalBack,#modalTitle')].map(e=>e.textContent).join('|')")
        assert not __import__('re').search('[А-Яа-я]', t), (js, t)
    assert not errs, errs
    print('OK t_b80')
'''
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 'x'})
