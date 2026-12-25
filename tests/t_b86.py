# 2.86: джоб с категория, подкатегория, за какво и таг; редакция на стар; „Купих го“
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.evaluate("(()=>{const s=loadState();s.pockets=[{id:'st',name:'Почивка',icon:'🎯',target:1500,walletId:s.wallets[0].id,balance:20,color:'#EC4899',monthly:100,log:[{date:todayStr(),amount:20}]}];s.subcats={...s.subcats,'expense:housing':['Ток','Ремонт']};saveState(s);render()})()")
    p.evaluate("closeModal();openPocketModal()"); p.wait_for_timeout(300)
    p.evaluate("n86Save()"); assert p.evaluate("loadState().pockets.length") == 1   # без сума не се записва
    p.evaluate("['8','0','0',',','5'].forEach(k=>n86Key(k));n86Save()"); assert p.evaluate("loadState().pockets.length") == 1   # без категория също
    p.evaluate("n86Cat('housing')"); p.wait_for_timeout(100)
    assert p.locator('#n86Sub .n80-c.ic svg').count() == 2 and p.locator('#n86Tags svg').count() == 0   # икони само в подкатегориите
    p.fill('#n86Nm', 'ТВ'); assert p.evaluate("n86Icon(loadState())") == '📺'
    p.fill('#n86Nm', 'Баня'); assert p.evaluate("n86Icon(loadState())") == '🛁'
    p.fill('#n86Nm', 'ТВ'); p.evaluate("n86SubPick('Ремонт');n86NewTag()"); p.fill('#n86TagQ', 'хол'); p.evaluate("n86TagOk();n86DlSet('2028-01-05');n86Save()")
    d = p.evaluate("loadState().pockets[1]")
    assert (d['name'], d['target'], d['category'], d['sub'], d['tags'], d['icon'], d['deadline'], d['balance']) == ('ТВ', 800.5, 'housing', 'Ремонт', ['хол'], '📺', '2028-01-05', 0) and 'auto' not in d, d
    # стар джоб: всичко си остава, само се допълва
    p.evaluate("openPocketQuick('st')"); p.wait_for_timeout(150); assert p.locator('.n86-buy').count() == 1
    p.evaluate("openPocketModal('st')"); p.wait_for_timeout(200); assert p.input_value('#n86Nm') == 'Почивка' and '1.500,00' in p.locator('#n80Am').inner_text()
    p.evaluate("n86Save()"); d = p.evaluate("loadState().pockets[0]"); assert d['target'] == 1500 and d['balance'] == 20 and d['monthly'] == 100 and len(d['log']) == 1 and d['color'] == '#EC4899' and 'category' not in d, d
    p.evaluate("openPocketModal('st');n86Cat('fun');n86Save()"); d = p.evaluate("loadState().pockets[0]"); assert d['category'] == 'fun' and d['balance'] == 20, d
    # „Купих го“
    p.evaluate("(()=>{const s=loadState();s.pockets[1].balance=300;saveState(s)})()"); n = p.evaluate("loadState().transactions.length"); id = p.evaluate("loadState().pockets[1].id")
    p.evaluate(f"n86Buy('{id}')"); p.wait_for_timeout(300); p.evaluate("n80Save()"); p.wait_for_timeout(300)
    t = p.evaluate("loadState().transactions.at(-1)"); assert p.evaluate("loadState().transactions.length") == n + 1 and (t['amount'], t['category'], t['sub'], t['tags'], t['name'], t['pocketId']) == (300, 'housing', 'Ремонт', ['хол'], 'ТВ', id), t
    assert p.evaluate("loadState().pockets[1].balance") == 0 and p.evaluate(f"openPocketQuick('{id}');document.querySelectorAll('.n86-buy').length") == 0
    # нищо не излиза отстрани
    p.evaluate("openPocketModal('st')"); p.wait_for_timeout(200); assert p.evaluate("document.querySelector('.n86').scrollWidth<=document.querySelector('.n86').clientWidth+33 && document.documentElement.scrollWidth<=innerWidth")
    assert not errs, errs
    print('OK t_b86')
'''
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 'x'})
