# 2.77: дълги списъци на части, лентата след прозореца, „Запази“ не е закрит, скрити цени под 1 €, Face ID без мигащ бутон
import os
T = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(T)
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.set_viewport_size({'width': 390, 'height': 797})
    p.evaluate("""()=>{const s=loadState();s.assets=[{id:'a1',name:'Bitcoin',symbol:'BTC',type:'crypto',currentPrice:60000},{id:'a2',name:'Luna',symbol:'LUNC',type:'crypto',currentPrice:.00005}];
      s.assetTxs=[{id:'l1',assetId:'a2',type:'buy',date:'2025-11-13',qty:5000,price:.0001,place:'Bitget'}];
      for(let i=0;i<300;i++){const d=new Date(2026,11,20-i);s.assetTxs.push({id:'q'+i,assetId:'a1',type:'buy',date:localDate(d),qty:.001,price:50000+i,place:'Strike'})} saveState(s)}""")
    p.reload(); p.wait_for_timeout(1800); p.evaluate("MODAL_LOCK=false;closeModal();window.confirm=()=>true"); p.wait_for_timeout(500)
    rows = "document.querySelectorAll('#modalBody button[onclick^=\"delAssetTx\"]').length"
    p.evaluate("openAssetDetails('a1')"); p.wait_for_timeout(500)
    assert p.evaluate(rows) == 20 and p.evaluate("modalBody.querySelectorAll('*').length") < 1200
    q = p.locator('#modalBody .n76-as').inner_text(); assert '0,3 BTC' in q and '15.044,85' in q, q   # сборът е от всички 300
    more = p.locator('#modalBody > div:not(.tax-coin) .n77-more').first; assert '280' in more.inner_text()
    more.evaluate("b=>b.click()"); assert p.evaluate(rows) == 70 and '230' in more.inner_text()
    for _ in range(5): more.evaluate("b=>b.click()")
    assert p.evaluate(rows) == 300 and p.evaluate("new Set([...document.querySelectorAll('#modalBody button[onclick^=\"delAssetTx\"]')].map(b=>b.getAttribute('onclick'))).size") == 300
    p.wait_for_timeout(300); assert not p.evaluate("/[✏️📦📝🟢]/u.test(modalBody.textContent)")   # и новите редове са без емоджи
    p.evaluate("placeAction('a1','Strike',.3)"); p.wait_for_timeout(300); assert p.locator('#modalBody .n77-more').count() == 2 and p.evaluate("modalBody.querySelectorAll('*').length") < 700
    p.evaluate("closeModal()"); p.wait_for_timeout(300)
    # лентата: съобщението идва след нарисуван прозорец, и само последното състояние
    p.evaluate("()=>{window.__m=[];webkit.messageHandlers.finance.postMessage=m=>{if(m.type==='overlay')__m.push([m.on,modal.classList.contains('show'),window.__f])};window.__f=0;const k=()=>{window.__f++;requestAnimationFrame(k)};requestAnimationFrame(k)}"); p.wait_for_timeout(100)
    assert p.evaluate("(()=>{window.__f=0;openAssetDetails('a2');return __m.length})()") == 0; p.wait_for_timeout(300)
    m = p.evaluate("__m.splice(0)"); assert len(m) == 1 and m[0][:2] == [True, True] and m[0][2] >= 1, m
    p.evaluate("closeModal()"); p.wait_for_timeout(300); m = p.evaluate("__m.splice(0)"); assert len(m) == 1 and m[0][:2] == [False, False], m
    p.evaluate("openAssetDetails('a2');closeModal()"); p.wait_for_timeout(300); m = p.evaluate("__m.splice(0)"); assert all(x[0] is False for x in m), m
    # скрито съобщение не пречи на бутона
    p.evaluate("toast('Записано');openTxModal()"); p.wait_for_timeout(3700)
    assert p.evaluate("(()=>{const r=document.getElementById('toast').getBoundingClientRect(),e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return !e||e.id!=='toast'})()")
    p.evaluate("closeModal()")
    # скрити суми: и цена под 1 €
    p.evaluate("(()=>{PRIV_MASK=true;openAssetDetails('a2')})()"); p.wait_for_timeout(300); t = p.locator('#modalBody').inner_text(); assert '0,0001' not in t and '0,00005' not in t, t
    p.evaluate("(()=>{PRIV_MASK=false;openAssetDetails('a2')})()"); p.wait_for_timeout(300); assert '0,0001' in p.locator('#modalBody').inner_text()
    assert not errs, errs
'''
exec(pre + probe)
a = open(os.path.join(ROOT, 'FinanceApp', 'FinanceApp.swift'), encoding='utf-8').read(); assert 'showButton: lock.locked && lock.failed' in a and 'value: covered' in a
print('OK')
