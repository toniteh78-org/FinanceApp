# 2.86: джоб с категория, подкатегория, за какво и таг; редакция на стар. 2.87: „+“ в Джобове, „Започва от“, без „Купих го“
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
    assert p.locator('#n86Sub .n80-c.ic .a91').count() == 2 and p.locator('#n86Tags svg').count() == 0   # икони само в подкатегориите
    p.fill('#n86Nm', 'ТВ'); assert p.evaluate("n86Icon(loadState())") == '📺'
    p.fill('#n86Nm', 'Баня'); assert p.evaluate("n86Icon(loadState())") == '🛁'
    p.fill('#n86Nm', 'ТВ'); p.evaluate("n86SubPick('Ремонт');n86NewTag()"); p.fill('#n86TagQ', 'хол'); p.evaluate("n86TagOk();n86DlSet('2028-01-05');N86.wal=loadState().wallets[0].id;n86Save()")
    d = p.evaluate("loadState().pockets[1]")
    assert (d['name'], d['target'], d['category'], d['sub'], d['tags'], d['icon'], d['deadline'], d['balance']) == ('ТВ', 800.5, 'housing', 'Ремонт', ['хол'], '📺', '2028-01-05', 0) and 'auto' not in d, d
    # стар джоб: всичко си остава, само се допълва
    p.evaluate("openPocketQuick('st')"); p.wait_for_timeout(150); assert p.evaluate("[...document.querySelectorAll('#modalBody .set-list>*')].map(e=>e.innerText.trim())") == ['Сложи', 'Извади', 'Трансфер', 'Промени', 'Изтрий']   # 2.87: без „Купих го“
    p.evaluate("openPocketModal('st')"); p.wait_for_timeout(200); assert p.input_value('#n86Nm') == 'Почивка' and '1.500,00' in p.locator('#n80Am').inner_text()
    p.evaluate("n86Save()"); d = p.evaluate("loadState().pockets[0]"); assert d['target'] == 1500 and d['balance'] == 20 and d['monthly'] == 100 and len(d['log']) == 1 and d['color'] == '#EC4899' and 'category' not in d, d
    p.evaluate("openPocketModal('st');n86Cat('fun');n86Save()"); d = p.evaluate("loadState().pockets[0]"); assert d['category'] == 'fun' and d['balance'] == 20, d
    # 2.87: „+“ прави джоб само в отворените Джобове; навсякъде другаде — запис
    plus = lambda js: (p.evaluate("closeModal();" + js + ";appQuickAdd('plus')"), p.wait_for_timeout(250), p.evaluate("document.querySelector('#n86Nm')?'джоб':document.querySelector('#n80Cats')?'запис':'?'"))[2]
    assert plus("appShowTab('money');n73Open('pockets')") == 'джоб'
    for js in ("n73Open('')", "n73Open('wallets')", "n73Open('budgets')", "n73Open('contracts')", "n73Open('pockets');appShowTab('home')", "appShowTab('journal')", "appShowTab('stats')", "appShowTab('invest')"): assert plus(js) == 'запис', js
    p.evaluate("closeModal();appShowTab('money');n73Open('pockets')")
    # „Започва от“
    D = lambda n: p.evaluate(f"arAddDays(todayStr(),{n})")
    G = lambda n: p.evaluate("n=>loadState().pockets.find(x=>x.name===n)", n)
    def new(name, frm, every='monthly'):
        p.evaluate("openPocketModal();[...'300'].forEach(k=>n86Key(k));n86Cat('housing');n86Pane('auto')"); p.fill('#n86Nm', name); p.fill('#n88Am', '10')
        assert p.evaluate("N86.from.slice(8)") == '01' and p.evaluate("N86.from>todayStr()") and not p.locator('#paDay').is_visible() and p.locator('#n86Fr').is_visible()   # начало: 1-во число
        p.evaluate("([d,e])=>{const s=n80el('paEvery');s.value=e;s.dispatchEvent(new Event('change',{bubbles:true}));window.n74Pick=(k,c,cb)=>cb(d);n86FromPick();N86.wal=loadState().wallets[0].id}", [frm, every]); shown = p.locator('#n86Fr').inner_text(); p.evaluate("n86Save()"); p.wait_for_timeout(250)
        return shown
    d28 = lambda s: s[:8] + min(s[8:], '28')
    f = d28(D(70)); sh = new('Напред', f); g = G('Напред'); assert g['auto']['from'] == f and g['balance'] == 0 and g['auto']['day'] == int(f[8:]) and 'last' not in g['auto'], g
    assert sh.strip() == p.evaluate("d=>fmtDate(d)", f) and p.evaluate("autoNextDue(loadState().pockets.find(x=>x.name==='Напред').auto)") == f   # след 70 дни: пише точно тази дата
    assert p.evaluate("(()=>{const a=loadState().pockets.find(x=>x.name==='Напред').auto;return autoDues(a,arAddDays(a.from,-1)).length+'/'+autoDues(a,a.from).length})()") == '0/1'
    new('Седмица', D(9), 'weekly'); g = G('Седмица'); assert g['auto']['every'] == 'weekly' and p.evaluate("autoNextDue(loadState().pockets.find(x=>x.name==='Седмица').auto)") == D(9), g
    new('Назад', d28(D(-400))); g = G('Назад'); assert g['balance'] == 10 and len(g['log']) == 1, g   # минала дата: една вноска, не всички
    new('Днес', d28(D(0))); assert G('Днес')['balance'] == 10
    new('Трийсет и първи', '2031-01-31'); assert G('Трийсет и първи')['auto']['from'] == '2031-01-28'
    # стар джоб със сама вноска: запазване и смяна само на сумата не пипат графика
    p.evaluate("(()=>{const s=loadState();s.pockets[0].auto={amount:25,every:'monthly',day:15,onShort:'skip',from:'2026-01-02',last:arAddDays(todayStr(),-1)};s.pockets[0].balance=20;saveState(s)})()"); old = p.evaluate("loadState().pockets[0]")
    p.evaluate("openPocketModal('st');n86Save()"); assert p.evaluate("loadState().pockets[0]") == old
    p.evaluate("openPocketModal('st');n86Pane('auto')"); assert p.evaluate("N86.from.slice(8)") == '15'; p.fill('#n88Am', '30'); p.evaluate("n86Save()"); g = p.evaluate("loadState().pockets[0]"); assert g['auto'] == {**old['auto'], 'amount': 30} and g['balance'] == 20, g
    p.evaluate("openPocketModal('st');n86Pane('auto');n80el('paOn').click();n86Save()"); g = p.evaluate("loadState().pockets[0]"); assert g['auto']['off'] and g['balance'] == 20
    p.evaluate("openPocketModal('st')"); assert 'До кога' in p.locator('#n86F3').inner_text() and 'Срок' not in p.locator('#n86F3').inner_text(); p.evaluate("closeModal()")
    # нищо не излиза отстрани
    p.evaluate("openPocketModal('st')"); p.wait_for_timeout(200); assert p.evaluate("document.querySelector('.n86').scrollWidth<=document.querySelector('.n86').clientWidth+33 && document.documentElement.scrollWidth<=innerWidth")
    assert not errs, errs
    print('OK t_b86')
'''
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 'x'})
