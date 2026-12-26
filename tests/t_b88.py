# 2.88: прозорецът на джоба (едната сума, слайд със сметки, стоящи ленти, срок) и вноските за месеца в „Джобове“
import os, datetime
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    J = p.evaluate; p.set_viewport_size({'width': 375, 'height': 729})
    J("""()=>{const s=loadState(),w=s.wallets[0];s.wallets=['Основна','Спестявания','Почивка 2027','Обща сметка','Карта','В брой','Много дълга обща семейна сметка за къщата'].map((n,i)=>({...w,id:'w'+i,name:n,type:'eur',balance:5000}));
      s.subcats={...s.subcats,'expense:housing':['Сметка','Ремонт','Ток','Интернет','Вода']};s.customTags=['хол','подарък','семейство','лято'];
      s.pockets=[{id:'a',name:'ТВ',icon:'📺',target:300,walletId:'w0',balance:0,category:'housing',color:'#2f6fd0',monthly:25,deadline:'2099-12-25',auto:{amount:6.5,every:'monthly',day:20,onShort:'skip',from:'2099-01-20'}}];saveState(s);render()}""")
    sim = lambda q, u: J("([q,u])=>pkSim(q,u)", [q, u])
    A = lambda **k: {'every': 'monthly', 'day': 20, 'onShort': 'skip', 'from': '2099-01-20', **k}
    # срокът спира вноските; „готово през“ е от истинската вноска
    P = {'target': 300, 'balance': 0, 'deadline': '2099-12-25', 'auto': A(amount=6.5)}
    q = sim(P, '2139-01-01'); assert len(q['L']) == 12 and q['bal'] == 78 and q['done'] == '', q
    assert J("q=>pkDone(q)", P) == '2102-11-20'
    assert J("q=>autoAmount(q,'2099-12-26')", P) == 0 and J("q=>autoAmount(q,'2099-12-25')", P) == 6.5
    # „колкото трябва“ стига точно до целта на срока, месечно и седмично
    for k in ({'amount': 'need'}, {'amount': 'need', 'every': 'weekly', 'day': 1}):
        q = sim({'target': 250, 'balance': 60, 'deadline': '2099-12-20', 'auto': A(**k)}, '2099-12-31'); assert q['bal'] == 250 and q['done'] <= '2099-12-20' and max(x['amt'] for x in q['L']) - q['L'][-1]['amt'] < 1, q['L'][-3:]
    # изтекъл срок: нищо не влиза; преди срока влиза както досега
    J("""()=>{const s=loadState(),y=n=>arAddDays(todayStr(),n),d=Math.min(28,+y(-3).slice(8));s.pockets.push({id:'x',name:'Изтекъл',icon:'🎯',target:500,walletId:'w1',balance:10,deadline:y(-2),auto:{amount:5,every:'weekly',day:new Date(y(-1)+'T12:00').getDay(),onShort:'skip',from:y(-6)}},
      {id:'z',name:'Още тече',icon:'🎯',target:500,walletId:'w1',balance:10,deadline:y(30),auto:{amount:5,every:'weekly',day:new Date(y(-1)+'T12:00').getDay(),onShort:'skip',from:y(-6)}});saveState(s);runAutoPockets()}""")
    assert J("['x','z'].map(i=>loadState().pockets.find(x=>x.id===i).balance)") == [10, 15]
    J("openPocketQuick('x')"); assert 'спря на' in p.locator('#modalBody').inner_text(); J("closeModal();(()=>{const s=loadState();s.pockets.length=1;saveState(s);render()})()")
    J("openPocketQuick('a')"); assert 'няма да стигне' in p.locator('#modalBody').inner_text() and '222,00' in p.locator('#modalBody').inner_text(), p.locator('#modalBody').inner_text()   # 2.89: срокът идва преди целта
    # прозорецът
    old = J("loadState().pockets[0]"); J("closeModal();openPocketModal('a')"); p.wait_for_timeout(250)
    assert '222,00' in p.locator('#n86Note').inner_text()
    f3 = p.locator('#n86F3').inner_text(); assert 'До 25.12.2099' in f3 and 'ще събереш' in f3 and '78,00' in f3 and 'Вноска' in f3 and 'мес' not in f3 and 'Сама' not in p.locator('#n80').inner_text(), f3
    assert p.locator('#n86F3 button.on').count() == 0; J("n86Pane('auto')"); p.wait_for_timeout(250); assert p.locator('#n86F3 button.on').count() == 1 and 'Вноска' in p.locator('#n86F3 button.on').inner_text()
    assert p.input_value('#n88Am').replace('\xa0', ' ') == '6,50 €' and p.locator('#n86MonI').count() == 0
    # лентите стоят: името и × горе, „Запази“ долу
    for top in (300, 99999):
        J("t=>{document.querySelector('#modal .modal-content').scrollTop=t}", top); p.wait_for_timeout(150)
        g = J("(()=>{const c=document.querySelector('#modal .modal-content').getBoundingClientRect(),h=document.querySelector('.n88-hd').getBoundingClientRect(),x=document.querySelector('.n88-hd .n80-x').getBoundingClientRect(),b=document.querySelector('#n80Bt').getBoundingClientRect(),e=(x,y)=>document.elementFromPoint(x,y);return [h.top-c.top,!!e(x.left+20,x.top+20)?.closest('.n80-x'),c.bottom-b.bottom,!!e(200,b.top+30)?.closest('#n80Bt'),getComputedStyle(document.querySelector('.n88-hd')).backgroundColor,document.querySelector('#n88Hn').offsetWidth>0]})()")
        assert abs(g[0]) < 3 and g[1] and -2 <= g[2] < 3 and g[3] and g[4] != 'rgba(0, 0, 0, 0)' and g[5], g
    # нищо не е отрязано: в трите големини на текста, на всяка страница от слайда
    cut = """()=>{const v=document.querySelector('.n88-v').getBoundingClientRect();return [...document.querySelectorAll('#n86F3 *,.n88-sg,.n88-sg button,.n88-in:not(input),.n88-m *,.n88-sw *,#n86Sub button,#n86Tags button')].filter(e=>e.offsetParent&&e.clientWidth&&e.scrollWidth>e.clientWidth+1).map(e=>e.outerHTML.slice(0,90)).concat([...document.querySelectorAll('.n88-v .n80-w')].filter(t=>{const r=t.getBoundingClientRect();return r.right>v.left+4&&r.left<v.right-4&&(r.left<v.left-1||r.right>v.right+1)}).map(t=>'сметка '+t.innerText),[...document.querySelectorAll('#n80 button')].filter(b=>b.offsetParent&&!b.closest('.n88-v,.n80-pad')&&(b.getBoundingClientRect().right>innerWidth||b.getBoundingClientRect().left<0)).map(b=>'вън '+b.innerText))}"""
    for t in (0, 1, 2):
        J("t=>{const a=a11yGet();a.text=t;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();closeModal();openPocketModal('a');n86Pane('auto')}", t); p.wait_for_timeout(250); seen = []
        assert 'on' in p.locator('.n88-v .pg').first.locator('.n80-w').first.get_attribute('class')   # избраната се вижда
        for i in range(8):
            c = J(cut); assert not c, (t, i, c); m = p.locator('.n88-m').inner_text(); seen.append(m)
            J("document.querySelector('.n88-v').scrollLeft=(+document.querySelector('.n88-m').dataset.i+1)*document.querySelector('.n88-v').clientWidth"); p.wait_for_timeout(120)
            if 'начало' in m: break
        n = [int(x.split()[0]) for x in seen[:-1]]; assert 'начало' in seen[-1] and n == sorted(n, reverse=True) and n[0] == 7 - J("document.querySelector('.n88-v .pg').children.length"), seen
    J("(()=>{const a=a11yGet();a.text=0;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()})()")
    J("closeModal();openPocketModal('a')"); p.wait_for_timeout(200); p.click('.n88-m'); p.wait_for_timeout(900); assert J("document.querySelector('.n88-m').dataset.i") == '1'; x = J("document.querySelector('.n88-v').scrollLeft")
    J("n86WalPick('w3')"); assert J("document.querySelector('.n88-v').scrollLeft") == x and J("[...document.querySelectorAll('.n88-v .on')].map(e=>e.dataset.w)") == ['w3']   # изборът не мести слайда
    # само отваряне и запис не променя нищо (и двете различни суми остават, каквито са били)
    J("closeModal();openPocketModal('a');n86Pane('auto');n86Save()"); assert J("loadState().pockets[0]") == old
    J("openPocketModal('a');n86Pane('auto')"); p.fill('#n88Am', '12,5'); p.keyboard.press('Enter'); assert p.input_value('#n88Am').replace('\xa0', ' ') == '12,50 €' and '150,00' in p.locator('.n88-sum').inner_text()
    J("n86Save()"); g = J("loadState().pockets[0]"); assert g['auto'] == {**old['auto'], 'amount': 12.5} and g['monthly'] == 12.5, g
    # седмична: „На седмица“; колкото трябва със срок — без поле за сума
    J("openPocketModal('a');n86Pane('auto');n88Set('paEvery','weekly')"); assert p.locator('#n88AmL').inner_text() == 'На седмица'
    J("n88Set('paMode','need')"); assert not p.locator('#n88Am').is_visible() and '300,00' in p.locator('.n88-sum').inner_text(); J("n86DlSet('');n86Pane('auto')"); assert p.locator('#n88Am').is_visible() and p.locator('#n88AmL').inner_text() == 'На месец' and p.locator('.n88-sum').count() == 0
    J("n88Set('paShort','partial');n86Save()"); g = J("loadState().pockets[0]"); assert g['auto']['amount'] == 'need' and g['auto']['every'] == 'weekly' and g['auto']['onShort'] == 'partial' and g['monthly'] == 12.5 and 'deadline' not in g, g
    # стар джоб само с „На месец“: сумата остава, ключето е изключено; нов — включва се
    J("(()=>{const s=loadState();s.pockets=[{id:'m',name:'План',icon:'🎯',target:1000,walletId:'w0',balance:100,monthly:50}];saveState(s);render()})()"); old = J("loadState().pockets[0]")
    J("openPocketModal('m');n86Pane('auto')"); assert not J("n80el('paOn').checked") and p.input_value('#n88Am').startswith('50,00') and 'готово през' in p.locator('#n86Note').inner_text()
    J("n86Save()"); assert J("loadState().pockets[0]") == old
    J("openPocketModal('m');n86Pane('auto')"); p.fill('#n88Am', '80'); J("n86Save()"); g = J("loadState().pockets[0]"); assert g['monthly'] == 80 and 'auto' not in g, g
    J("openPocketModal();[...'300'].forEach(k=>n86Key(k));n86Cat('housing');n86Pane('auto')"); assert J("n80el('paOn').checked"); J("n86Pane('auto')"); assert not J("n80el('paOn').checked")   # без сума се изключва пак
    # скрити суми: и в полето, и „ще събереш“
    J("(()=>{const s=loadState();s.pockets=[{id:'a',name:'ТВ',icon:'📺',target:300,walletId:'w0',balance:0,deadline:'2099-12-25',auto:{amount:6.5,every:'monthly',day:20,onShort:'skip',from:'2099-01-20'}}];saveState(s);render();PRIV_MASK=true;openPocketModal('a');n86Pane('auto')})()")
    assert '•' in p.input_value('#n88Am') and '•' in p.locator('.n88-sum').inner_text(); p.focus('#n88Am'); assert p.input_value('#n88Am') == '6,5'; J("PRIV_MASK=false;closeModal()")
    # --- вноските за месеца ---
    J("""()=>{const t=todayStr(),M=addMonthsStr(t.slice(0,8)+'01',1).slice(0,8);window._M=M;const s=loadState(),P=(id,name,target,w,a,x)=>({id,name,icon:'🎯',color:'#2f6fd0',target,walletId:w,balance:0,auto:{every:'monthly',onShort:'skip',from:M+'01',...a},...x});
      s.pockets=[P('a','Почивка',1200,'w0',{amount:100,day:1}),P('b','Гуми',400,'w4',{amount:40,day:15}),P('c','ТВ',300,'w0',{amount:6.5,day:15}),P('d','Спрян',300,'w0',{amount:99,day:15,off:true}),{id:'e',name:'План',icon:'🎯',target:900,walletId:'w0',balance:5,monthly:70}];saveState(s);render();appShowTab('money')}""")
    m = J("n88Month(loadState())"); assert m['sum'] == 146.5 and m['done'] == 0 and m['M'] == J("_M.slice(0,7)"), m   # този месец няма нищо → следващият
    assert '146,50' in p.locator('.n73-t[data-msec=pockets]').inner_text()
    J("n73Open('pockets')"); c = p.locator('#sec-pockets .n88-c'); t = c.inner_text(); assert c.count() == 1 and '146,50' in t and 'Следваща 1 ' in t and 'Почивка' in t and p.locator('#pocketsList .n73-pk').count() == 5, t
    c.click(); p.wait_for_timeout(250); t = p.locator('#modalBody').inner_text().replace('\xa0', ' '); assert 'Гуми' in t and '46,50 €' in t and '106,50 €' in t and '40,00 €' in t and 'Спрян' not in t and 'План' not in t and p.locator('.n88-d').count() == 2, t
    # всички на една дата
    J("(()=>{const s=loadState();s.pockets[0].auto.day=15;saveState(s);closeModal();render();n73Open('pockets')})()"); t = p.locator('#sec-pockets .n88-c').inner_text(); assert 'Всички на 15 ' in t and '3 джоба' in t, t
    # сложени + остават, седмичната се брои колкото пъти я има
    J("""()=>{const t=todayStr(),s=loadState(),nx=arAddDays(t,1);s.pockets=[{id:'a',name:'Седмица',icon:'🎯',target:5000,walletId:'w0',balance:10,log:[{date:t,amount:10,auto:t},{date:t,amount:77}],auto:{amount:10,every:'weekly',day:new Date(nx+'T12:00').getDay(),onShort:'skip',from:t,last:t}}];saveState(s);render()}""")
    m = J("n88Month(loadState())"); left = J("(()=>{const t=todayStr(),M=t.slice(0,7);let n=0;for(let d=arAddDays(t,1);d.startsWith(M);d=arAddDays(d,7))n++;return n})()")
    assert (m['done'], m['left']) == (10, left * 10) if left else m['done'] == 0, (m['done'], m['left'], left)
    # няма автоматични → няма поле и ред; скрити суми; едър шрифт — сумите в плочките са цели
    J("(()=>{const s=loadState();s.pockets=[{id:'e',name:'План',icon:'🎯',target:900,walletId:'w0',balance:5,monthly:70}];saveState(s);render();n73Open('pockets')})()"); assert p.locator('.n88-c').count() == 0; J("n73Open('')"); assert p.locator('.n88-tl').count() == 0
    J("(()=>{const s=loadState();s.wallets[0].balance=117582.19;saveState(s);const a=a11yGet();a.text=2;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();render();appShowTab('money')})()"); p.wait_for_timeout(150)
    c = J("[...document.querySelectorAll('#sec-mhub .n73-t>strong')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.textContent)"); assert not c, c
    J("(()=>{const a=a11yGet();a.text=0;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()})()")
    assert not errs, errs
    print('OK t_b88')
'''
Y = datetime.date.today().year + 1   # датите са винаги догодина
for a, b in (('2099', Y), ('2102', Y + 3), ('2139', Y + 10)): probe = probe.replace(a, str(b))
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 'x'})
