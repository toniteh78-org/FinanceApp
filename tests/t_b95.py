# 2.95: календарът, картичките, сделките, „История“, скритите суми, версия и билд в „Какво ново“
import os, struct, json
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(T, '..')
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
def png(f): b = open(os.path.join(R, f), 'rb').read(); return struct.unpack('>II', b[16:24])
for n in ('wicon', 'wicon-mono'): assert max(png(f'FinanceWidget/Assets.xcassets/{n}.imageset/{n}.png')) <= 90, 'часовникът отказва по-голяма картинка на циферблата'
sw = open(os.path.join(R, 'FinanceWidget/FinanceWidget.swift'), encoding='utf-8').read()
for k in ('out', 'in', 'pie', 'cal', 'hour', 'btc', 'other', 'car', 'groc'): assert os.path.exists(os.path.join(R, f'WidgetArts/Arts.xcassets/art-{k}.imageset/{k}.png')), k
assert 'CFBundleVersion' in open(os.path.join(R, 'FinanceApp/FinanceWebView.swift'), encoding='utf-8').read()
probe = r'''
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    J("()=>{const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();MODAL_LOCK=false;closeModal()}"); w8(300)
    FULL = ['Януари','Февруари','Март','Април','Май','Юни','Юли','Август','Септември','Октомври','Ноември','Декември']
    # „Какво ново“: версия и билд, само от 2.95 нататък; номерът се помни за следващите версии
    J("window.FINANCE_BUILD_NO='147';openNews(true)"); w8(200); H = J("[...document.querySelectorAll('#modalBody .v95')].map(e=>e.textContent)"); assert H == ['Версия 3.22 · билд 147', 'Версия 3.21', 'Версия 3.20', 'Версия 3.19', 'Версия 3.18', 'Версия 3.17', 'Версия 3.16', 'Версия 3.15', 'Версия 3.14', 'Версия 3.13', 'Версия 3.12', 'Версия 3.11', 'Версия 3.10', 'Версия 3.09', 'Версия 3.08', 'Версия 3.07', 'Версия 3.06', 'Версия 3.05', 'Версия 3.04', 'Версия 3.03', 'Версия 3.02', 'Версия 3.01', 'Версия 3.00', 'Версия 2.99', 'Версия 2.98', 'Версия 2.97', 'Версия 2.96', 'Версия 2.95'], H
    assert J("NEWS.filter(n=>n.v).every(n=>parseFloat(n.v)>=2.95)") and J("NEWS[0].v===FINANCE_VERSION")
    J("window.FINANCE_BUILD_NO=undefined"); assert J("build95('3.22')") == '147'
    # Дневник: цяло име на месеца, кошчето до „Година“, работи
    J("closeModal();appShowTab('journal');n57TxGo('month','2026-09')"); w8(500)
    assert J("document.querySelector('#n59jt .n62-navl span').textContent") == 'Септември 2026'
    assert J("()=>{const s=document.querySelector('#n59jt .n62-navl span');return s.scrollWidth<=s.clientWidth+1&&parseFloat(getComputedStyle(s).fontSize)>=13}")
    r = J("()=>{const t=document.querySelector('#n59jt .n57-seg>.n92-tb').getBoundingClientRect(),y=[...document.querySelectorAll('#n59jt .n57-seg>button')].find(b=>b.textContent==='Година').getBoundingClientRect();return [t.left>y.right,t.right<=375*1.01,t.width>40]}"); assert all(r), r
    p.click('#n59jt .n92-tb'); w8(300); assert J("!!document.getElementById('n92Tr')"); J("closeSheet()"); w8(200)
    J("n57TxGo('week','2026-08-31')"); w8(400); assert J("document.querySelector('#n59jt .n62-navl span').textContent") == '31 авг. – 6 септ.'
    J("n57TxGo('year')"); w8(400); assert J("[...document.querySelectorAll('.n57-yr small span')].map(e=>e.textContent)") == FULL
    J("n57TxGo('month')"); w8(300)
    assert J("getComputedStyle(document.querySelector('.n81-g')).backgroundImage.includes('74, 59, 131')")
    # изборът на месец и дата е същият отвсякъде: Начало, Дневник, форма
    J("appShowTab('home');n74HomePick()"); w8(300); assert J("[...document.querySelectorAll('#n74pk .n74-ms button')].map(e=>e.textContent)") == FULL
    assert J("getComputedStyle(document.querySelector('#n74pk .n60-sheet')).backgroundImage.includes('59, 47, 109')"); J("n74PickClose()")
    J("openContractModal('c1')" if J("!!loadState().contracts?.find(c=>c.id==='c1')") else "openTxModal()"); w8(300)
    # сделки
    J("""()=>{MODAL_LOCK=false;closeModal();const s=loadState();s.assets=[{id:'b',name:'Bitcoin',symbol:'BTC',type:'crypto',currentPrice:70000}];s.assetTxs=[{id:'x1',assetId:'b',type:'buy',qty:1,price:50000,date:'2025-01-05',place:'Bitget'},{id:'x2',assetId:'b',type:'move',qty:.5,date:'2026-02-05',place:'Bitget',toPlace:'Ledger'},{id:'x3',assetId:'b',type:'send',qty:.1,date:'2026-03-05',place:'Ledger',to:'Иван'},{id:'x4',assetId:'b',type:'receive',qty:.2,date:'2026-04-05',place:'Ledger'},{id:'x5',assetId:'b',type:'sell',qty:.1,price:60000,date:'2026-05-05',place:'Bitget'}];saveState(s);render();appShowTab('invest')}"""); w8(600)
    L = J("[...document.querySelectorAll('.n70-tr .n57-row b:first-child')].map(e=>e.textContent)"); assert L == ['Продал Bitcoin', 'Получил Bitcoin', 'Изпратил Bitcoin', 'Преместил Bitcoin'], L
    J("[...document.querySelectorAll('.n70-tr a')].find(a=>a.textContent==='Всички').click()"); w8(300); assert J("modal.classList.contains('show')&&modalTitle.textContent.includes('05.01.2025')&&document.querySelectorAll('#modalBody .history-row .n57-sq').length") == 2
    J("openAssetDetails('b')"); w8(300); assert J("[...document.querySelectorAll('#modalBody .tx95')].map(r=>r.querySelector('.a91').className.split('a91-')[1].trim())") == ['t_sell', 't_get', 't_send', 't_swap', 't_buy'] and J("document.querySelectorAll('#modalBody .tx95 .action-btns button').length") == 10
    # форма: петте вида са бутони, полетата следват вида, записът е същият
    J("openAssetTxModal('b')"); w8(300); V = "()=>[...document.querySelectorAll('#modalBody .field')].filter(f=>f.offsetWidth).map(f=>f.querySelector('label').textContent)"
    assert J("[...document.querySelectorAll('#k95 button')].map(b=>b.textContent)") == ['Купи', 'Продай', 'Премести', 'Изпрати', 'Получи'] and J("document.querySelector('#k95 .on').dataset.v") == 'buy'
    assert len(J(V)) == 8, J(V)
    p.click('#k95 [data-v=send]'); w8(200); assert J("txAssetType.value") == 'send' and 'На кого' in J(V) and 'От/Към сметка' not in J(V), J(V)
    J("()=>{txAssetQty.value='0.05';txTo.value='Мира';document.getElementById('txPlace').value='Ledger'}"); J("saveAssetTx('b','')"); w8(300)
    t = J("loadState().assetTxs.at(-1)"); assert t['type'] == 'send' and t['qty'] == .05 and t['to'] == 'Мира' and t['place'] == 'Ledger', t
    J("openAssetTxModal('b','x2')"); w8(200); assert J("document.querySelector('#k95 .on').dataset.v") == 'move' and J("txToPlace.value") == 'Ledger'
    J("closeModal();openAssetTxModal('b')"); w8(200); p.click('#k95 [data-v=move]'); w8(300); assert J("modalTitle.textContent.includes('Премести')")
    # „История“: същите избори; скрити суми крият и количеството
    J("()=>{closeModal();const s=loadState();s.btcPrice=70000;s.wishlist=[{id:'w9',name:'Телефон',priceEur:1899,history:[{date:'2026-12-14',sats:3000000},{date:'2026-12-20',sats:2800000}]}];saveState(s);goView('bitcoin');renderWishlist(loadState())}"); w8(400)
    assert J("document.querySelectorAll('#sec-wishlist h2 .a91-btc').length") == 1
    J("()=>{const s=loadState();s.privacyOnOpen=true;saveState(s);PRIV_SHOW=false;render()}"); w8(400); assert J("PRIV_MASK") is True
    J("openWishDetails('w9')"); w8(300); assert '•••• €' in J("document.querySelector('.top103').textContent") and '1.899' not in J("document.getElementById('wishlistContainer').textContent")
    J("()=>{closeModal();appShowTab('invest')}"); w8(400); assert not J("/\\d BTC/.test(document.getElementById('n59pf').textContent)"), J("document.getElementById('n59pf').textContent")
    J("()=>{const s=loadState();s.privacyOnOpen=false;saveState(s);render()}"); w8(300)
    # картичката за дълг: всяко плащане, колкото и да са
    C = "async n=>{await pre95();const s=loadState(),o=s.family.members.find(m=>m.id!==ME()).id;s.transactions=s.transactions.filter(t=>!/^q/.test(t.id));for(let i=0;i<n;i++)s.transactions.push({id:'q'+i,type:'expense',name:'Плащане '+i,category:'food',amount:20,walletId:s.wallets[0].id,date:'2026-11-'+String(1+i%28).padStart(2,'0'),split:{[ME()]:10,[o]:10}});saveState(s);const i=new Image();i.src=debtCardPng(s,o);await i.decode();const items=ledger(s)[o].items.length;return [i.width,i.height,items]}"
    a = J(C, 10); b = J(C, 30); c = J(C, 90); assert b[1] - a[1] == 20 * 92 and c[0] == 540 and c[1] * c[0] < 16e6, (a, b, c)
    # отчет: всички категории
    assert J("async()=>{await pre95();const n=n57ExData().cats.length,i=new Image();i.src=n57ExCard();await i.decode();return [n,i.height===370+130+(n?n*112+40:0)+220]}")[1]
    # всеки прозорец има рисунка до името; нито един знак с чертички при основните бутони
    for f in ('openAssetModal()', 'openWalletModal()', 'openBudgetModal()', 'openContractModal()', 'openExport()', 'openRunway()', 'openWatchCfg()', 'openBalancesModal()', 'openWishModal()'):
        J("f=>{MODAL_LOCK=false;closeModal();return eval(f)}", f); w8(300); assert J("!!document.querySelector('#modalTitle :is(.n57-tic,.n57-sq,.n65-coin)')"), f
        assert J("document.querySelectorAll('#modalBody .btn-sm,#modalBody .chip,#modalBody .n57-chip').length===0||[...document.querySelectorAll('#modalBody :is(.btn-sm,.chip,.n57-chip)')].filter(e=>e.offsetWidth).every(e=>getComputedStyle(e).boxShadow!=='none')"), f
    J("closeModal();appShowTab('journal')"); w8(400); S = J("[...document.querySelectorAll('header svg,#n59jt svg')].filter(e=>e.getClientRects().length).map(e=>e.outerHTML.slice(0,90))"); assert S == [], S
    assert not errs, errs
'''
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b95'})
print('✓ 2.95')
