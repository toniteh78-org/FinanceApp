# 2.74: бърз избор на месец/година навсякъде, Начало по периоди, трансфер с всички сметки, прозорци до долу, „Запиши“ в полето
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.set_viewport_size({'width': 375, 'height': 762})
    p.evaluate("""()=>{const s=loadState(),t=todayStr(),y=+t.slice(0,4),pm=n74Range('month',-1).a;
      s.wallets=['Таргобанк','Виза златна','Револют','Кеш','Спестявания','TG PAY','PayPal'].map((n,i)=>({id:'w'+(i+1),name:n,icon:'🏦',balance:100*(i+1),type:'bank'}));
      s.budgets={food:{amount:200,period:'monthly'},car:{amount:900,period:'yearly'}};
      s.transactions=[{id:'a',type:'income',amount:2000,category:'salary',date:t,walletId:'w1'},{id:'b',type:'expense',amount:150,category:'food',date:t,walletId:'w1'},{id:'c',type:'expense',amount:50,category:'car',date:t,walletId:'w1'},
        {id:'d',type:'expense',amount:400,category:'food',date:pm,walletId:'w1'},{id:'e',type:'expense',amount:77,category:'food',date:(y-2)+'-03-10',walletId:'w1'}];saveState(s)}""")
    p.reload(); p.wait_for_timeout(2000)
    # Начало: периоди, без „Накратко“, без стълбове
    p.evaluate("appShowTab('home')"); p.wait_for_timeout(300)
    h = p.locator('.n74-h').inner_text().replace('\xa0', ' ')
    assert '+2.000,00 €' in h and '−200,00 €' in h and '1.800,00 €' in h and '90 %' in h and '75 %' in h and '−50 %' in h, h
    assert not p.locator('#sec-summary').is_visible() and p.locator('.n59-wb').count() == 0
    p.evaluate("n74HomeSet('step',-1)"); assert '−400,00 €' in p.locator('.n74-h').inner_text().replace('\xa0', ' ')
    p.evaluate("n74HomePick()"); p.wait_for_timeout(200)
    y2 = p.evaluate("String(+todayStr().slice(0,4)-2)")
    p.locator('#n74pk .n74-ys button', has_text=y2).click(); p.locator('#n74pk .n74-ms button').nth(2).click(); p.wait_for_timeout(200)
    h = p.locator('.n74-h').inner_text().replace('\xa0', ' ')
    assert '−77,00 €' in h and y2 in h and not p.locator('#n74pk.on').count(), h
    for k in ['day', 'week', 'year', 'month']:
        p.evaluate(f"n74HomeSet('k','{k}')"); assert '+2.000,00 €' in p.locator('.n74-h').inner_text().replace('\xa0', ' '), k
    # категорията отваря Дневник със същия период
    p.locator('.n74-h [data-c]').first.click(); p.wait_for_timeout(500)
    assert p.evaluate("[document.body.dataset.tab, TXF.cat]") == ['journal', 'expense:food']
    # Дневник: име на месеца → година и месец
    p.evaluate("appShowTab('journal');n57TxGo('month')"); p.wait_for_timeout(300)
    p.locator('#n59jt .n62-navl').click(); p.wait_for_timeout(200)
    p.locator('#n74pk .n74-ys button', has_text=y2).click(); p.locator('#n74pk .n74-ms button').nth(2).click(); p.wait_for_timeout(300)
    assert p.evaluate("n62JYm()") == y2 + '-03'
    p.evaluate("n57TxGo('year')"); p.wait_for_timeout(200); p.locator('#n59jt .n62-navl').click(); p.wait_for_timeout(200)
    p.locator('#n74pk .n74-ms button', has_text=y2).click(); p.wait_for_timeout(300)
    assert p.evaluate("n62JLabel(n57TxMode())") == y2
    p.locator('#n59jt .n62-navl').click(); p.wait_for_timeout(200); p.locator('#n74pk .n74-rg').click(); p.wait_for_timeout(400)
    assert p.locator('#trFrom').count() == 1
    p.evaluate("closeModal()"); p.wait_for_timeout(200)
    # календарът за дата: година с едно натискане, после месец и ден
    p.evaluate("openTxModal()"); p.wait_for_timeout(400); p.evaluate("document.querySelector('#modalBody .n60-date').click()"); p.wait_for_timeout(200)
    p.locator('#n60dp .n74-nav button').first.click()
    assert p.evaluate("N60DP.ym") == p.evaluate("(+todayStr().slice(0,4)-1)+todayStr().slice(4,7)")
    p.locator('#n60dp .n74-nav .t').click(); p.locator('#n60dp .n74-ys button', has_text=y2).click(); p.locator('#n60dp .n74-ms button').nth(4).click(); p.locator('#n60dp .n60-dg button').nth(8).click(); p.wait_for_timeout(200)
    assert p.evaluate("document.getElementById('txDate').value") == y2 + '-05-09'
    p.evaluate("closeModal()"); p.wait_for_timeout(200)
    # Отчет и Анализ
    p.evaluate("openExport()"); p.wait_for_timeout(300); p.locator('#modalBody .n62-navl').click(); p.wait_for_timeout(200)
    p.locator('#n74pk .n74-ys button', has_text=y2).click(); p.locator('#n74pk .n74-ms button').nth(2).click(); p.wait_for_timeout(300)
    assert p.evaluate("n57ExRange()[0]") == y2 + '-03-01'
    p.evaluate("closeModal();ST.period='month';ST.anchor=new Date();renderStats(loadState())"); p.wait_for_timeout(200)
    p.evaluate("document.querySelector('#statsBox .st-nav .st-label').click()"); p.wait_for_timeout(200)
    p.locator('#n74pk .n74-ys button', has_text=y2).click(); p.locator('#n74pk .n74-ms button').nth(2).click(); p.wait_for_timeout(300)
    assert p.evaluate("localDate(stRange()[0])") == y2 + '-03-01'
    # трансфер: всички сметки се виждат по ширина, „Към“ се избира с пръст, описанието е прибрано
    p.evaluate("openTransferModal()"); p.wait_for_timeout(500)
    assert p.evaluate("[...document.querySelectorAll('#modalBody .n60-wc button')].length===14&&[...document.querySelectorAll('#modalBody .n60-wc button')].every(b=>{const r=b.getBoundingClientRect();return r.left>=0&&r.right<=375})")
    p.locator('#modalBody .n60-wc').nth(1).locator('button').nth(6).click()
    assert p.evaluate("document.getElementById('tTo').value") == 'w7' and not p.locator('#tName').is_visible()
    p.locator('.n74-more').click(); assert p.locator('#tName').is_visible()
    # долният бутон е цял и в прозореца; прозорецът стига до долу
    r = p.evaluate("(()=>{const b=document.querySelector('#modalBody .modal-actions .btn-primary').getBoundingClientRect(),c=document.querySelector('.modal-content').getBoundingClientRect();return [b.bottom<=c.bottom-8,c.bottom>=740]})()")
    assert r == [True, True], r
    p.evaluate("closeModal()"); p.wait_for_timeout(200)
    # „Запиши“ е вътре в полето
    p.evaluate("openPlus()"); p.wait_for_timeout(500)
    assert p.evaluate("(()=>{const b=document.querySelector('.n59-say button').getBoundingClientRect(),c=document.querySelector('.n59-say').getBoundingClientRect();return b.right<=c.right&&b.left>=c.left})()")
    p.evaluate("closeSheet()"); p.wait_for_timeout(300)
    # бюджети: по един на ред, без „+ Бюджет“ отдолу
    p.evaluate("goTo('money','sec-budgets')"); p.wait_for_timeout(500)
    assert p.locator('#budgetsList .n74-b').count() == 2 and p.locator('#budgetsList .n57-ring:visible').count() == 0 and not p.locator('#sec-budgets .btn-add').is_visible()
    assert not errs, errs
    print('OK t_b74')
'''
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 'x'})
