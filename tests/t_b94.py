# 2.94: рисунките във всички прозорци, едно търсене, плътно заглавие, „Уреди“ с обяснение
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    J("()=>{const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();MODAL_LOCK=false;closeModal()}"); w8(300)
    # менюто: едно поле, без втора лупа; полето отваря „Търси“
    J("openDrawer()"); w8(300)
    assert J("[...document.querySelectorAll('#drBody .dr-item')].some(b=>/^Търсене$/.test(b.textContent.trim()))") is False
    for k in ('Коли', 'Любимци', 'Семейство', 'Отчет', 'Биткойн', 'Желания', 'Месеци', 'Настройки', 'Внос', 'Копия', 'Помощ', 'Доклад'): assert J("k=>[...document.querySelectorAll('#drBody .dr-item')].some(b=>b.textContent.trim()===k)", k), k
    p.click('#drQ'); w8(400); assert J("document.activeElement.id") == 'gsQ' and not J("document.getElementById('drawer').classList.contains('show')")
    # едно търсене за всичко: раздели, настройки, действия от менюто
    HIT = "()=>[...document.querySelectorAll('#gsRes .set-item')].map(b=>b.querySelector('span:last-child').textContent.trim())"
    for q, want in (('език', 'Език'), ('шрифт', 'Размер на текста'), ('копия', 'Копия'), ('отчет', 'Отчет'), ('семейство', 'Семейство'), ('изглед', 'Изглед'), ('тема', 'Тема'), ('бюдж', 'Бюджети'), ('внос', 'Внос'), ('помощ', 'Помощ')):
        p.fill('#gsQ', q); w8(120); r = J(HIT); assert any(want in x for x in r), (q, r)
        assert len(r) == len(set(r)), (q, r)
    p.fill('#gsQ', 'отчет'); w8(120); J("[...document.querySelectorAll('#gsRes .set-item')].find(b=>/Отчет/.test(b.textContent)).click()"); w8(400)
    assert J("modal.classList.contains('show')&&/Отчет/.test(modalTitle.textContent)")
    # всеки прозорец: рисунка, не чертичка (остават само плюсът и иконите на сметките)
    BAD = r"""()=>[...document.querySelectorAll('#modal.show :is(.n57-sq,.n57-tic,.n60-sq,.st-ico,.set-item>.ic),#sheetRoot.show :is(.n57-sq,.n60-sq,.st-ico)')].filter(e=>e.offsetWidth&&!e.querySelector('.a91,.a91p,.w91,.wi94,img')&&!e.closest('.asset-logo')&&(e.querySelector('svg')||/\p{Extended_Pictographic}/u.test(e.textContent))&&!/M12 5v14M5 12h14|M5 12h14/.test(e.innerHTML)).map(e=>(e.parentElement.textContent||e.className).trim().slice(0,40))"""
    for f in ('openDebts()', 'openHelp()', 'openNotifySettings()', 'openTabBar()', 'openCards()', 'openSummaryCfg()', 'openCopies()', 'openExport()', 'openLangModal()', 'openThemeModal()', 'openIconPrefs()', 'n75Views()', 'openPrivacy()', "openSorter('wallets')", "openCatPage('expense','food')", 'openSettings()', 'openTaxReport()', 'openBrokers()', 'openCatManager()', 'openCatRules()', 'openA11y()', 'openWalletPage(loadState().wallets[0].id)'):
        J("f=>{try{closeSheet()}catch{};MODAL_LOCK=false;closeModal();return eval(f)}", f); w8(350); b = J(BAD); assert b == [], (f, b)
        assert J("(()=>{const h=document.querySelector('#modal .modal-header');if(!modal.classList.contains('show'))return true;const c=getComputedStyle(h);return !/rgba\\(.*, 0(\\.\\d+)?\\)$/.test(c.backgroundColor)&&c.maskImage!==undefined&&(c.webkitMaskImage||'none')==='none'})()"), ('заглавие', f)
        assert J("[...document.querySelectorAll('#modal,#modal *')].every(e=>!/auto|scroll/.test(getComputedStyle(e).overflowY)||getComputedStyle(e).scrollbarWidth==='none')"), ('лента', f)
    J("closeModal();openSettings()"); w8(500); assert J("document.querySelectorAll('#modalBody .n92-s .n92-g .set-item .a91').length") >= 15   # „Настройки“ си е същото
    J("closeModal();openIconPrefs()"); w8(200); assert 'горната лента' not in J("modalBody.textContent")
    J("closeModal();openLangModal()"); w8(200); assert J("[...document.querySelectorAll('#modalBody .set-item')].map(b=>b.children[1].textContent)") == ['Като на телефона', 'Български', 'Deutsch', 'English'] and J("document.querySelectorAll('#modalBody .a91-t_check').length") == 1
    # „Моите сметки“: три еднакви бутона, имената не се режат
    J("()=>{closeModal();const s=loadState();s.wallets[0].name='Sparkasse Köln';saveState(s);goView('wallets')}"); w8(400)
    b = J("[...document.querySelectorAll('#sec-wallets .sec-actions button')].map(b=>{const r=b.getBoundingClientRect();return [Math.round(r.top),Math.round(r.width),Math.round(r.height)]})"); assert len(b) == 3 and all(abs(x[1] - b[0][1]) < 2 and x[0] == b[0][0] and x[2] == b[0][2] for x in b), b
    assert J("[...document.querySelectorAll('#walletsList .ct-n')].every(e=>e.scrollWidth<=e.clientWidth+1)")
    # подреждането работи и помни
    J("openSorter('wallets')"); w8(300); a = J("[...document.querySelectorAll('#sorter .sort-row')].map(r=>r.dataset.id)")
    J("document.querySelectorAll('#sorter .sort-row')[1].querySelector('[aria-label=\"Нагоре\"]').click()"); assert J("[...document.querySelectorAll('#sorter .sort-row')].map(r=>r.dataset.id)")[:2] == [a[1], a[0]]
    J("saveSorter()"); w8(200); assert J("walletsInOrder(loadState()).map(w=>w.id)")[:2] == [a[1], a[0]]
    # презаписването на екрана не върти наблюдателя
    assert J("""async()=>{let n=0;const m=new MutationObserver(()=>n++);m.observe(document.body,{childList:true,subtree:true});await new Promise(r=>setTimeout(r,2500));n=0;await new Promise(r=>setTimeout(r,3000));m.disconnect();return n}""") < 5
    assert not errs, errs
'''
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b94'})
print('✓ 2.94')
