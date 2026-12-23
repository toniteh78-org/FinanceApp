# 2.76: копието се възстановява, Нето е с големи цифри, активът без съкращения, преместване с избор на място
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    import json
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.set_viewport_size({'width': 375, 'height': 762})
    p.evaluate("""()=>{const s=loadState(), b=(id,a,d,q,pr,pl)=>({id,assetId:a,type:'buy',date:d,qty:q,price:pr,place:pl});
      s.wallets=[{id:'w1',name:'Таргобанк',icon:'🏦',balance:34907.42,type:'bank'},{id:'w2',name:'Strike',icon:'📈',balance:150,group:'crypto'}]; s.contracts=[]; s.pockets=[];
      s.assets=[{id:'a1',name:'Bitcoin',symbol:'BTC',type:'crypto',currentPrice:98765.43},{id:'a2',name:'Pepe',symbol:'PEPE',type:'crypto',currentPrice:.00001234}];
      s.assetTxs=[b('t1','a1','2025-03-02',.12345678,81234.56,'Bitget'),b('t2','a1','2026-05-02',.04,92345.67,'Ledger'),b('t3','a2','2026-05-02',1000,.00002,'Bitget')]; saveState(s)}""")
    p.reload(); p.wait_for_timeout(1800); p.evaluate("MODAL_LOCK=false;closeModal();window.confirm=()=>true"); p.wait_for_timeout(300)
    N = lambda x: x.replace('\xa0', ' ').replace('\u202f', ' ')
    tx = lambda sel: N(p.locator(sel).first.inner_text())
    toast = lambda: p.evaluate("document.getElementById('toast').textContent")
    # --- Нето: никога под 24 и никога извън мястото си, при всеки размер на текста и при скрити → показани суми
    net = "(()=>{const e=document.querySelector('.n59-hh>div:not(.n57-ring)>b'),r=document.createRange();r.selectNodeContents(e);const h=e.closest('.n59-hh').getBoundingClientRect(),t=e.getBoundingClientRect(),g=document.querySelector('.n59-hh .n57-ring').getBoundingClientRect();return [parseFloat(getComputedStyle(e).fontSize),e.scrollWidth<=e.clientWidth+1]})()"
    for z in (85, 100, 110, 125, 150):
        for bal in (120.5, 34907.42, 1234567.89):
            p.evaluate(f"(()=>{{const s=loadState();s.wallets[0].balance={bal};saveState(s);document.documentElement.style.setProperty('--uiz','{z/100}');appShowTab('money');appShowTab('home');render()}})()"); p.wait_for_timeout(120)
            r = p.evaluate(net); assert r[0] >= 24 and r[1], (z, bal, r)
    p.evaluate("document.documentElement.style.setProperty('--uiz','1');(()=>{const s=loadState();s.wallets[0].balance=34907.42;saveState(s);render()})()"); p.wait_for_timeout(200)
    assert p.evaluate(net)[0] == 34
    # --- актив: четири реда, нищо съкратено, дребните цени не са 0,00
    p.evaluate("openAssetDetails('a1')"); p.wait_for_timeout(500); q = tx('#modalBody .n76-as')
    assert all(x in q for x in ['0,16345678 BTC', '13.722,78 €', '83.953,59 €', '98.765,43 €']), q
    assert p.evaluate("[...document.querySelectorAll('.n76-as b')].every(e=>e.scrollWidth<=e.clientWidth+1)")
    p.evaluate("openAssetDetails('a2')"); p.wait_for_timeout(300); q = tx('#modalBody .n76-as'); assert '0,00001234 €' in q and '0,00002' in q, q
    p.evaluate("n76Sell('a1')"); p.wait_for_timeout(300); assert p.evaluate("document.getElementById('txAssetType').value") == 'sell'
    # --- преместване: само местата, които ги има; избор с пръст
    p.evaluate("n70Move('a1')"); p.wait_for_timeout(300)
    assert p.locator('#n76f button').count() == 2 and [N(x).split('\n')[0] for x in p.locator('#n76t button').all_inner_texts()] == ['Ledger', 'Strike', '+ Ново']
    p.locator('#modalBody .btn-primary').click(); assert 'към къде' in toast()
    p.locator('#n76t button', has_text='Strike').click(); p.locator('.n76-qa button', has_text='50 %').click()
    assert 'Bitget → Strike' in tx('#n76s'); p.locator('#modalBody .modal-actions .btn-primary').click(); p.wait_for_timeout(400)
    assert p.evaluate("placesOf(loadState(),'a1').map(x=>[x[0],+x[1].toFixed(8)]).sort()") == [['Bitget', .06172839], ['Ledger', .04], ['Strike', .06172839]]
    # от „Къде ми е“ и от „Нова сделка › Преместване“ се отваря същото; ново място; повече от наличното не минава
    p.evaluate("placeMove('a1','Ledger',0.04)"); p.wait_for_timeout(300); assert p.locator('#n76f .on').inner_text().startswith('Ledger') and p.locator('#txAssetQty').input_value() == '0,04'
    p.locator('#txAssetQty').fill('0,05'); p.locator('#n76t .nw').click(); p.locator('#n76i').fill('Trezor'); p.locator('#modalBody .modal-actions .btn-primary').click(); assert 'само' in toast()
    p.locator('.n76-qa button').last.click(); p.locator('#modalBody .modal-actions .btn-primary').click(); p.wait_for_timeout(400)
    assert 'Trezor' in p.evaluate("placesOf(loadState(),'a1').map(x=>x[0])") and 'Ledger' not in p.evaluate("placesOf(loadState(),'a1').map(x=>x[0])")
    p.evaluate("openAssetTxModal('a1')"); p.wait_for_timeout(200); p.evaluate("(()=>{const t=document.getElementById('txAssetType');t.value='move';t.dispatchEvent(new Event('change'))})()"); p.wait_for_timeout(300); assert p.locator('#n76t').count() == 1
    p.evaluate("closeModal()"); p.wait_for_timeout(200)
    # --- копие: показва какво има, записва, екранът се обновява, предишните се връщат
    base = json.loads(p.evaluate("JSON.stringify(loadState())")); mod = json.loads(json.dumps(base)); mod['wallets'][0]['balance'] = 7777.5
    f = lambda raw: (p.set_input_files('#importFile', files=[{'name': 'finance.json', 'mimeType': 'application/json', 'buffer': raw.encode('utf-8')}]), p.wait_for_timeout(400))
    nul = dict(mod); nul.update(history=None, wishlist=None, assetTxs=None, budgets=[])
    J = lambda o: json.dumps(o, ensure_ascii=False)
    for raw in [J(mod), '\ufeff' + J(mod), J({'saved': 1, 'state': mod}), J({'data': {'state': mod}}), J(J(mod)), J(nul)]:
        p.evaluate("(()=>{const s=loadState();s.wallets[0].balance=1;saveState(s);render()})()"); f(raw)
        assert 'Копието е наред' in tx('#modalBody') and p.evaluate("loadState().wallets[0].balance") == 1, tx('#modalBody')
        p.locator('#rsGo').click(); p.wait_for_timeout(400); assert 'Възстановено' in toast(), toast()
        p.evaluate("appShowTab('home')"); p.wait_for_timeout(150); assert p.evaluate("loadState().wallets[0].balance") == 7777.5 and '.' in tx('.n59-hh>div:not(.n57-ring)>b')
    p.evaluate("openCopies()"); p.wait_for_timeout(300); p.locator('#modalBody', has_text='Върни предишните данни').count(); p.evaluate("undoRestore()"); p.wait_for_timeout(300); p.locator('#rsGo').click(); p.wait_for_timeout(300)
    assert p.evaluate("loadState().wallets[0].balance") == 1
    for raw, msg in [('', 'празен'), ('{"wallets":[', 'прекъснат'), ('FBK1xx', 'шифрован'), ('{"a":1}', 'няма сметки')]:
        f(raw); assert msg in toast(), (raw, toast()); assert p.evaluate("loadState().wallets[0].balance") == 1
    # няма място → данните остават както преди
    p.evaluate("(()=>{window.alert=()=>{};const o=Storage.prototype.setItem;window.__o=o;Storage.prototype.setItem=function(k,v){if(String(v).includes('7777.5'))throw new DOMException('q','QuotaExceededError');return o.call(this,k,v)}})()")
    more = json.loads(J(mod)); more['transactions'].append(dict(id='zz', type='expense', name='x', category='food', amount=1, date='2026-01-01', walletId='w1'))
    f(J(more)); p.locator('#rsGo').click(); p.wait_for_timeout(300); assert 'както преди' in toast(), toast(); assert p.evaluate("loadState().wallets[0].balance") == 1
    assert not errs, errs
    print('OK t_b76')
'''
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 'x'})
