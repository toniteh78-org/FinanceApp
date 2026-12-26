# 2.90: джобовете се местят на място (с пръст), „По срок / Ръчно / По %“, прозорецът от заглавието е по един на ред, цветът стои при джоба
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    J = p.evaluate; p.set_viewport_size({'width': 430, 'height': 932}); cdp = p.context.new_cdp_session(p); OUT = os.environ.get('SHOTS')
    def T_(t, x=0, y=0): cdp.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': [] if t == 'touchEnd' else [{'x': x, 'y': y}]})
    def hold(x, y, ms=600): T_('touchStart', x, y); p.wait_for_timeout(ms); T_('touchEnd'); p.wait_for_timeout(350)
    def drag(x, y, x2, y2, ms=500, n=14, mid=None):
        T_('touchStart', x, y); p.wait_for_timeout(ms)
        for i in range(1, n + 1): T_('touchMove', x + (x2 - x) * i / n, y + (y2 - y) * i / n); p.wait_for_timeout(20)
        p.wait_for_timeout(260); r = mid() if mid else None; T_('touchEnd'); p.wait_for_timeout(450); return r
    shot = lambda n: OUT and p.screenshot(path=f'{OUT}/{n}.png')
    SET = """()=>{const s=loadState(),w=s.wallets[0],t=todayStr();s.pockets=[['a','ТВ',300,20,400],['b','Почивка на море с децата и баба',1200,400,150],['c','Гуми',400,400,0],['d','Ремонт',900,50,0],['e','Подаръци',200,120,20],['f','Резерв',3000,900,0],['g','Лаптоп',1500,10,0],['h','Зъболекар',600,100,0]].map(x=>({id:x[0],name:x[1],icon:'🎯',target:x[2],balance:x[3],...(x[4]?{deadline:addDays(t,x[4])}:{}),walletId:w.id}));s.order={...(s.order||{})};delete s.order.pockets;delete s.order.pocketsMode;saveState(s);closeModal();render();appShowTab('money');n73Open('pockets')}"""
    ids = lambda q='#pocketsList .pk-tile[data-id]': J("q=>[...document.querySelectorAll(q)].map(e=>e.dataset.id).join('')", q)
    order = lambda: J("[loadState().order?.pocketsMode||'',(loadState().order?.pockets||[]).join('')]")
    rect = lambda q: J("q=>{const r=document.querySelector(q).getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2,r.width,r.height,r.left,r.right]}", q)
    tile = lambda i: rect(f'#pocketsList .pk-tile[data-id="{i}"]'); on = lambda: J("[...document.querySelectorAll('.n90-seg button')].map(b=>b.classList.contains('on')?b.textContent:'').join('')")
    cols = lambda: J("Object.fromEntries([...document.querySelectorAll('#pocketsList .pk-tile[data-id]')].map(e=>[e.dataset.id,e.style.getPropertyValue('--c')]))"); isopen = lambda: J("document.getElementById('modal').classList.contains('show')")
    clean = lambda: J("JSON.stringify(loadState().pockets)")
    for tx, zz in ((0, 100), (1, 100), (2, 100), (1, 120)):
        J("([t,z])=>{const a=a11yGet();a.text=t;a.zoom=z;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()}", [tx, zz]); J(SET); p.wait_for_timeout(350); base = clean(); c0 = cols(); tag = f'{tx}_{zz}'
        assert ids() == 'ebacdfgh'
        # кратко натискане отваря джоба; бързо плъзгане само превърта
        r = tile('b'); p.touchscreen.tap(r[0], r[1]); p.wait_for_timeout(300); assert isopen() and 'Почивка' in p.locator('#modalTitle').inner_text(); J("closeModal()"); p.wait_for_timeout(300)
        r = tile('a'); y0 = J("scrollY"); drag(r[0], r[1], r[0], r[1] - 160, ms=20); assert J("scrollY") > y0 and not J("!!N80A") and ids() == 'ebacdfgh' and not isopen(); J("scrollTo(0,0)"); p.wait_for_timeout(500)
        # задържане: режимът тръгва, нищо не се отваря, редът е същият
        r = tile('b'); hold(r[0], r[1]); assert J("N80A&&N80A.kind") == 'pockets' and not isopen() and on() == 'По срок' and p.locator('#pocketsList .n80-ab').is_visible() and order() == ['', ''], (on(), order()); shot('mode_' + tag)
        J("n80AEnd()"); p.wait_for_timeout(600); assert J("document.querySelectorAll('.n80-ab,.n90-seg').length") == 0
        # задръж и премести: „ТВ“ над първия
        r, t = tile('a'), tile('e')
        def mid():
            shot('drag_' + tag); L = rect('#pocketsList .n80-lift'); q = J("(()=>{const a=document.querySelector('.n90-seg').getBoundingClientRect(),h=document.querySelector('.n80-ab>b').getBoundingClientRect();return a.top>=h.bottom-1})()"); assert q; assert J("getComputedStyle(document.querySelector('#pocketsList .n80-lift')).position") == 'absolute' and abs(L[1] - t[1]) < L[3] / 2 + 4, (L, t); return L
        L = drag(r[0], r[1], t[0], t[1], mid=mid); box = rect('#pocketsList'); y = tile('a')
        assert L[4] >= box[4] - 12 and L[5] <= box[5] + 12, (tag, L, box)   # вдигнатият джоб не излиза от екрана
        assert ids() == 'aebcdfgh' and order() == ['manual', 'aebcdfgh'] and on() == 'Ръчно', (tag, ids(), order(), on()); shot('after_' + tag)
        assert cols() == c0 and clean() == base   # цветовете и джобовете са същите
        # изборът горе
        p.locator('.n90-seg button', has_text='По срок').tap(); p.wait_for_timeout(150); assert ids() == 'ebacdfgh' and on() == 'По срок' and J("!!N80A") and order() == ['deadline', 'aebcdfgh']
        p.locator('.n90-seg button', has_text='По %').tap(); p.wait_for_timeout(150); assert ids()[:2] == 'ce' and on() == 'По %'
        p.locator('.n90-seg button', has_text='Ръчно').tap(); p.wait_for_timeout(150); assert ids() == 'aebcdfgh'; p.locator('.n90-seg button', has_text='По срок').tap(); p.wait_for_timeout(150)
        p.locator('#pocketsList .n80-ab>button').tap(); p.wait_for_timeout(700); assert not J("!!N80A") and J("document.querySelectorAll('.n80-ab,.n90-seg').length") == 0
        J("()=>{const s=loadState();s.pockets.push({id:'n',name:'Нов',icon:'🎯',target:100,balance:0,deadline:addDays(todayStr(),5),walletId:s.wallets[0].id});saveState(s);render()}"); assert ids()[0] == 'n'   # по срок новият си идва на мястото
        r = tile('b'); p.touchscreen.tap(r[0], r[1]); p.wait_for_timeout(300); assert isopen(); J("closeModal()"); p.wait_for_timeout(300)
        # прозорецът от заглавието: по един на ред, цели имена, нищо не стърчи
        J(SET); p.wait_for_timeout(300); r = J("(()=>{const h=[...document.querySelectorAll('#sec-pockets *')].find(e=>e.offsetParent&&!e.children.length&&/^\\s*Джобове/.test(e.textContent)).getBoundingClientRect();return [h.left+h.width/2,h.top+h.height/2]})()"); hold(r[0], r[1], 700); p.wait_for_timeout(300)
        assert J("!!OV") and [x.strip() for x in p.locator('#ovSeg button').all_inner_texts()] == ['Елементи', 'Блокове'] and 'Готово' in p.locator('#ovDone').inner_text(); shot('ov_' + tag)
        bad = J("[...document.querySelectorAll('#ovBody .ov-tile')].filter(e=>{const r=e.getBoundingClientRect(),n=e.querySelector('.pk-nm').getBoundingClientRect(),a=e.querySelector('.n73-am').getBoundingClientRect();return r.width<innerWidth*.8||n.width<90||n.right>a.left+1||a.right>r.right||r.right>innerWidth}).map(e=>e.dataset.id)"); assert bad == [], (tag, bad)
        a, b = rect('#ovBody [data-id="a"]'), rect('#ovBody [data-id="e"]'); drag(a[0], a[1], b[0], b[1] - b[3] * .3, mid=lambda: shot('ovdrag_' + tag)); assert order() == ['manual', 'aebcdfgh'], order()
        p.locator('#ovSeg button', has_text='Блокове').tap(); p.wait_for_timeout(300); assert p.locator('#ovBody .ov-row').count() > 2; p.locator('#ovDone').tap(); p.wait_for_timeout(300); assert ids() == 'aebcdfgh' and cols() == c0
    # изход от раздела докато подреждаш: режимът спира; свой цвят не се пипа; един джоб — няма какво да се мести
    J("()=>{const a=a11yGet();a.text=1;a.zoom=100;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()}"); J(SET); J("n80AStart('pockets');n73Open('')"); assert not J("!!N80A"); J("n73Open('pockets')"); assert J("document.querySelectorAll('.n80-ab,.n90-seg').length") == 0
    J("()=>{const s=loadState();s.pockets[3].color='#2f6fd0';saveState(s);render()}"); assert cols()['d'] == '#2f6fd0'
    # лентата „Подреди“ залепва горе и редовете не прозират под нея; горе е без фон
    J("()=>{n80AStart('pockets');scrollTo(0,0)}"); p.wait_for_timeout(200); assert not J("!!document.querySelector('.n80-ab.st')"); J("scrollTo(0,500)"); p.wait_for_timeout(300); assert J("!!document.querySelector('.n80-ab.st')"); shot('stuck'); J("n80AEnd()"); p.wait_for_timeout(600)
    # до самия край: списъкът се превърта сам
    J("scrollTo(0,0)"); p.wait_for_timeout(300); r = tile('e'); T_('touchStart', r[0], r[1]); p.wait_for_timeout(500)
    for k in range(1, 15): T_('touchMove', r[0], r[1] + (890 - r[1]) * k / 14); p.wait_for_timeout(20)
    p.wait_for_timeout(1600); T_('touchEnd'); p.wait_for_timeout(400); assert ids()[-1] == 'e', ids(); J("n80AEnd()"); p.wait_for_timeout(600)
    J("()=>{const s=loadState();s.pockets=[s.pockets[0]];saveState(s);render();scrollTo(0,0)}"); p.wait_for_timeout(300); r = tile('a'); hold(r[0], r[1]); assert not J("!!N80A"); J("closeModal()")
    # Бюджети: същият жест, вдигнатата плочка е колкото останалите и при едър текст
    J("()=>{const a=a11yGet();a.text=2;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();const s=loadState();s.budgets={food:300,fun:100,transport:80};saveState(s);render();appShowTab('money');n73Open('budgets')}"); p.wait_for_timeout(400)
    if J("document.querySelectorAll('#budgetsList .mtile[data-id]').length") > 1:
        r = rect('#budgetsList .mtile[data-id]'); T_('touchStart', r[0], r[1]); p.wait_for_timeout(500); L = rect('#budgetsList .n80-lift'); T_('touchEnd'); assert abs(L[2] / r[2] - 1.03) < .02, (L, r); p.wait_for_timeout(300); J("n80AEnd()"); print('бюджети ✓')
    assert not errs, errs
'''
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b90'})
print('✓ 2.90')
