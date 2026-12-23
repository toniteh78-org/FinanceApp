# 2.75: % в Начало = Статистика (твоят дял, еднакви дни, без бъдещи записи), суми със стотинки навсякъде, скрити суми, изглед А/Б,
# коли с периоди, прозорецът в Анализ върви с пръста, трансферът се побира на един екран
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.clock.install(time='2026-12-22T12:00:00') if hasattr(p, 'clock') else None
    p.set_viewport_size({'width': 375, 'height': 762})
    p.evaluate("""()=>{const s=loadState();
      s.wallets=['Таргобанк','Виза златна','Револют','Кеш','Спестявания','TG PAY','PayPal','Wise','Strike','Кредит'].map((n,i)=>({id:'w'+(i+1),name:n,icon:'🏦',balance:1000.37*(i+1),type:'bank'}));
      s.budgets={food:{amount:200.5,period:'monthly'},car:{amount:900,period:'yearly'}}; s.contracts=[]; s.pockets=[];
      s.cars=[{id:'c1',name:'Peugeot 508',color:'#4C3BB8',fuel:'diesel'},{id:'c2',name:'Neti',color:'#EC4899',fuel:'petrol'}]; s.carDefault='c1';
      s.pets=[{id:'p1',name:'Айра',kind:'dog'}]; s.customStats=[{id:'k1',name:'Подаръци',icon:'🎁',ico:'gift',color:'#22C55E',cats:['fun'],tags:[]}];
      const e=(id,d,c,a,x={})=>({id,type:'expense',name:id,category:c,amount:a,date:d,walletId:'w1',...x}), i=(id,d,a)=>({id,type:'income',name:id,category:'salary',amount:a,date:d,walletId:'w1'});
      s.transactions=[i('i1','2026-12-01',2200.4),i('i0','2026-11-01',2000.4),
        e('a1','2026-12-03','food',100.5),e('a2','2026-12-22','food',60.25,{split:{m1:30.25,m2:30}}),e('a3','2026-12-30','food',500.5),   // чужд дял и бъдещ запис
        e('b1','2026-11-05','food',100.5),e('b2','2026-11-22','fun',20.25),e('b3','2026-11-28','food',900.5),   // след 22 ноември
        e('c1','2026-12-10','car',70.4,{car:{id:'c1',km:100000,kind:'fuel',liters:40,full:true}}),e('c2','2026-06-10','car',61.6,{car:{id:'c1',km:99000,kind:'fuel',liters:39,full:true}}),
        e('c3','2026-06-12','car',300.3,{car:{id:'c2',km:50000,kind:'repair'}}),e('c4','2025-06-12','car',150.3,{car:{id:'c2',km:49000,kind:'repair'}}),e('d1','2026-12-05','pets',45.5,{pet:{id:'p1',kind:'food'}})];
      delete s.family.x; saveState(s); localStorage.setItem('finance_views','{}')}""")
    p.reload(); p.wait_for_timeout(1800); p.evaluate("MODAL_LOCK=false;closeModal()"); p.wait_for_timeout(300)
    N = lambda x: x.replace('\xa0', ' ').replace('\u202f', ' ')
    tx = lambda sel: N(p.locator(sel).first.inner_text())
    # --- Начало: само моят дял, 1–22 дек срещу 1–22 ное, бъдещото не влиза в %
    p.evaluate("appShowTab('home')"); p.wait_for_timeout(300)
    mine = 100.5 + 30.25 + 70.4 + 45.5; pr = 100.5 + 20.25; pct = round((mine / pr - 1) * 100)
    h = tx('.n74-h')
    assert '−246,65 €' in h and f'+{pct} %' in h and 'ноември: 120,75 €' in h and '+10 %' in h and '1–22 декември спрямо 1–22 ноември' in h and '−500,50 €' in h, (h, pct)
    # миналият месец: цял срещу цял
    p.evaluate("n74HomeSet('step',-1)"); assert '−1.021,25 €' in tx('.n74-h') and '1–22' not in tx('.n74-h'); p.evaluate("n74HomeSet('step',1)")
    # Статистика и Категории показват същото
    p.evaluate("appShowTab('stats');ST.type='expense';ST.period='month';ST.anchor=new Date();anOpen('sec-stats')"); p.wait_for_timeout(500)
    q = tx('#statsBox'); assert '−246,65 €' in q and f'{pct}% спрямо 1–22 ноември' in q and '120,75 €' in q, q
    assert tx('#anFull .n75-hd b') == 'Статистика'
    p.evaluate("anOpen('x:cats')"); p.wait_for_timeout(300); q = tx('#anBody'); assert '−246,65 €' in q and f'{pct}% спрямо 1–22 ноември' in q, q
    p.evaluate("anOpen('x:cat:expense:food')"); p.wait_for_timeout(200); assert '−130,75 €' in tx('#anBody'); assert p.locator('#anFull .n59-chg').count() == 0
    p.evaluate("n75Close()"); assert p.evaluate("AN_SEC") is None and not p.locator('#anFull').is_visible()
    # sameDay: 29 февруари и къси месеци
    # --- прозорецът върви с пръста: малко → връща се; много → затваря се; скролнат списък → не тръгва
    drag = """([dy,back,sc])=>{const f=document.getElementById('anFull'),b=document.getElementById('anBody'),h=f.querySelector(sc?'#anBody *':'.n75-hd b');if(sc)b.scrollTop=60;
      const ev=(t,y)=>{const o=new Touch({identifier:1,target:h,clientX:100,clientY:y});h.dispatchEvent(new TouchEvent(t,{bubbles:true,cancelable:true,touches:t==='touchend'?[]:[o],changedTouches:[o]}))};
      ev('touchstart',60);for(let i=1;i<=8;i++)ev('touchmove',60+dy*i/8);const mid=f.style.transform;if(back)for(let i=7;i>=0;i--)ev('touchmove',60+dy*i/8);ev('touchend',60+(back?0:dy));return mid}"""
    p.evaluate("anOpen('sec-cars')"); p.wait_for_timeout(500)
    assert p.evaluate(drag, [300, True, False]) == 'translateY(300px)'; p.wait_for_timeout(400); assert p.evaluate("AN_SEC") == 'sec-cars' and p.evaluate("document.getElementById('anFull').style.transform") == ''
    assert p.evaluate(drag, [300, False, True]) == ''; assert p.evaluate("AN_SEC") == 'sec-cars'
    p.evaluate("document.getElementById('anBody').scrollTop=0"); p.evaluate(drag, [300, False, False]); p.wait_for_timeout(500)
    assert p.evaluate("AN_SEC") is None and not p.locator('#anFull').is_visible() and p.evaluate("document.getElementById('sec-cars').closest('#anFull')") is None
    # --- коли: всички, по една, периоди и стрелки
    p.evaluate("asOf('car').ent='all';asOf('car').period='year';anOpen('sec-cars')"); p.wait_for_timeout(400)
    q = tx('#anBody'); assert all(x in q for x in ['Всички', 'Peugeot 508', 'Neti', '432,30 €', '300,30 €', '69 %', '31 %', 'Гориво', 'Ремонти']), q
    p.locator('#anBody .n75-k', has_text='Neti').click(); p.wait_for_timeout(300)
    assert tx('#anFull .n75-hd b') == 'Neti' and p.locator('#anFull .n75-hd .o').count() == 2 and '300,30 €' in tx('#anBody .n75-g')
    p.locator('#anBody .n74-nav button').first.click(); p.wait_for_timeout(200); assert '2025' in tx('#anBody .n74-nav') and '150,30 €' in tx('#anBody .n75-g')
    p.locator('#anBody .n74-nav .t').click(); p.wait_for_timeout(200); p.locator('#n74pk .n74-ms button', has_text='2026').click(); p.wait_for_timeout(200); assert '300,30 €' in tx('#anBody .n75-g')
    for k in ['month', '3m', 'all']: p.evaluate(f"n75Area('car','per','{k}')"); p.wait_for_timeout(80)
    assert '450,60 €' in tx('#anBody .n75-g') and p.locator('#anBody .n74-nav').count() == 0
    p.evaluate("n75Area('car','per','year')")
    p.locator('#anFull .n75-hd .n75-vb').click(); p.wait_for_timeout(300); assert p.locator('#n75pk .n75-2>div').count() == 2
    p.locator('#n75pk .n75-2>div').nth(1).click(); p.wait_for_timeout(300)
    assert p.locator('#anBody .n75-g').count() == 0 and '+100 % спрямо 1.01 – 22.12.2025' in tx('#anBody .n75-h'), tx('#anBody')
    p.evaluate("n75Close()")
    # --- Анализ: цели думи, една икона, списък
    p.evaluate("appShowTab('stats')"); p.wait_for_timeout(400)
    for v in ['b', 'a']:
        p.evaluate(f"n75Set('an','{v}')"); p.wait_for_timeout(300)
        r = p.evaluate("[...document.querySelectorAll('#anTiles .sum-card')].map(c=>[c.querySelector('.nm')?.textContent,c.querySelectorAll('.l svg').length,[...c.querySelectorAll('.nm,.v')].every(e=>e.scrollWidth<=e.clientWidth+1)])")
        assert all(x[0] and x[1] == 1 and x[2] for x in r) and 'Айра' in [x[0] for x in r], r
    # --- Дневник · Седмица: двата изгледа, без втори стрелки
    p.evaluate("appShowTab('journal');n57TxGo('week')"); p.wait_for_timeout(400)
    assert p.locator('#transactionsList .n75-7 button').count() == 7 and p.locator('#transactionsList .n57-calhead').count() == 0
    assert '−60,25 €' in tx('#transactionsList .n75-h') and '60 €' in tx('#transactionsList .n75-7 .hot')
    assert p.evaluate("new Set([...document.querySelectorAll('#transactionsList .n75-7 b')].map(b=>Math.round(b.getBoundingClientRect().top))).size") == 1
    p.locator('#transactionsList .n75-vb').click(); p.wait_for_timeout(200); p.locator('#n75pk [data-v=b]').click(); p.wait_for_timeout(300)
    assert p.locator('#transactionsList .n75-d').count() == 1 and p.locator('#transactionsList .n75-em button').count() == 6
    p.reload(); p.wait_for_timeout(1500); p.evaluate("MODAL_LOCK=false;closeModal()"); assert p.evaluate("[n75v('week'),n75v('car'),n75v('an')]") == ['b', 'b', 'a']
    # --- Настройки › Изглед
    p.evaluate("openSettings()"); p.wait_for_timeout(400); p.locator('.n75-si').click(); p.wait_for_timeout(300)
    assert p.locator('.n75-vl').count() == 5
    p.locator('.n75-vl[data-k=week] [data-v=a]').click(); p.locator('.n75-vl[data-k=bud] [data-v=b]').click(); assert p.evaluate("[n75v('week'),n75v('bud')]") == ['a', 'b']
    p.evaluate("closeModal();goTo('money','sec-budgets')"); p.wait_for_timeout(500); q = tx('#budgetsList')
    assert p.locator('#budgetsList.n75-bc .n74-b em').count() == 2 and 'Нов бюджет' in q and p.locator('.n73-head .n75-vb').count() == 1, q
    # --- Трансфер: 10 + 10 карти и бутонът на един екран; сумата се пише горе; същата сметка → разменят се
    p.evaluate("openTransferModal()"); p.wait_for_timeout(600)
    assert p.evaluate("(()=>{const m=document.querySelector('.modal-content'),B=[...document.querySelectorAll('#modalBody .n60-wc button')];return B.length===20&&B.every(b=>{const r=b.getBoundingClientRect();return r.top>=0&&r.bottom<=762&&r.right<=375})&&m.scrollHeight<=m.clientHeight+2})()")
    assert p.locator('#modalBody .n60-swap:visible').count() == 0
    p.locator('.n75-tr .a').click(); assert p.evaluate("document.activeElement.id") == 'tAmount'
    p.keyboard.type('12.5'); p.locator('#modalBody .n60-wc').nth(1).locator('button').nth(0).click(); p.wait_for_timeout(100)
    assert p.evaluate("[tFrom.value,tTo.value,tAmount.value]") == ['w2', 'w1', '12.5']
    p.evaluate("n75Set('tr','b')"); p.locator('.n75-big .n75-w').nth(1).click(); p.wait_for_timeout(200); assert p.locator('#n75tp .n75-w').count() == 10
    p.locator('#n75tp [data-w=w7]').click(); p.wait_for_timeout(200); assert 'PayPal' in tx('.n75-big')
    b0 = p.evaluate("loadState().wallets[6].balance"); p.evaluate("saveTransfer()"); p.wait_for_timeout(300); assert abs(p.evaluate("loadState().wallets[6].balance") - b0 - 12.5) < .001
    # --- навсякъде стотинки (без клетките под дните); скритите суми са скрити навсякъде
    SC = [('home', "appShowTab('home')", 'body'), ('money', "appShowTab('money')", 'body'), ('stats', "appShowTab('stats')", 'body'), ('invest', "appShowTab('invest')", 'body'), ('budgets', "goTo('money','sec-budgets')", 'body'), ('wallets', "goTo('money','sec-wallets')", 'body')]
    SC += [('j-' + m, f"appShowTab('journal');n57TxGo('{m}')", 'body') for m in ['day', 'week', 'month', 'year']]
    SC += [('m' + str(i), js, '#modal') for i, js in enumerate(["openDebts()", "openWalletPage('w1')", "openEntPage('car','c1')", "openExport()"])]
    SC += [(i, f"appShowTab('stats');anOpen('{i}')", '#anFull') for i in ['x:cats', 'sec-stats', 'sec-cars', 'sec-pets', 'cs:k1']]
    J = r"""([root,mode])=>{const R=document.querySelector(root),o=[],w=document.createTreeWalker(R,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const e=n.parentElement;if(!e||!e.offsetParent||/SCRIPT|STYLE|OPTION/.test(e.tagName)||e.closest('.n60-qa,.n75-7,.tc-wk,.car-bars,svg,.hist-bars'))continue;
      const t=n.textContent.replace(/[\u00a0\u202f]/g,' ');if(t.length>90)continue;if(mode==='cents'){for(const m of t.matchAll(/(\d[\d.,]*) €/g))if(!/,\d\d\d?$/.test(m[1]))o.push(t.trim())}else if(/\d ?€|246|130,7|1\.021|432|300,3/.test(t))o.push(t.trim())}return o.slice(0,5)}"""
    def walk(mode):
        for v in ['a', 'b']:
            p.evaluate(f"['week','car','an','bud'].forEach(k=>n75Set(k,'{v}'))")
            for n, js, root in SC if v == 'a' else [x for x in SC if x[0] in ('stats', 'budgets', 'j-week', 'sec-cars', 'sec-pets')]:
                p.evaluate("closeSheet();closeModal();n75Close()"); p.wait_for_timeout(230); p.evaluate(js); p.wait_for_timeout(350)
                r = p.evaluate(J, [root, mode]); assert not r, (mode, v, n, r)
        p.evaluate("closeModal();n75Close()")
    walk('cents')
    p.evaluate("PRIV_MASK||togglePrivacy(true)"); p.wait_for_timeout(300); assert p.evaluate("PRIV_MASK"); walk('mask')
    # картинките в избора също не издават суми
    for k in ['week', 'car', 'an', 'bud']: p.evaluate(f"n75Pick('{k}')"); assert not p.evaluate("/\\d[\\d.]*,\\d\\d\\s*€/.test(document.getElementById('n75pk').textContent)"), k
    p.evaluate("n75PickClose();togglePrivacy(true)")
    assert not errs, errs
    print('OK t_b75')
'''
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 'x'})
