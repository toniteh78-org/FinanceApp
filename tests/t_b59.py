# 2.59: без емоджита в бутоните, горна лента с известия и „+“, „+“ с 4 плочки/един клик/глас, център за известия, меню по групи,
# Дневник отгоре, начало, портфолио, актив, нова карта с икона, член със снимка, карта за уреждане, коли като карти, дългове, копия, период, търсене
import json, os, datetime
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'t_b57.py'),encoding='utf-8').read().split("R={}")[0])
st['assets']=[{"id":"a1","name":"Bitcoin","type":"crypto","symbol":"BTC","currentPrice":60000}]
st['assetTxs']=[{"id":"x1","assetId":"a1","type":"buy","date":d,"qty":0.01,"price":50000,"walletId":"w1"}]
st['cars'].append({"id":"c2","make":"Audi","model":"A4","color":"#0e7490","fuel":"diesel"})
st['customStats']=[{"id":"cs1","name":"Lidl","icon":"📊","cats":["food"],"tags":[],"card":True}]
st['contracts']=[{"id":"k1","name":"Netflix","amount":13.99,"day":int(T.day),"period":"monthly","category":"subscriptions","walletId":"w2","start":"2026-01-01","active":True}]
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e)+' | '+(e.stack or '')[:300])); p.on('dialog',lambda x: x.accept())
    p.add_init_script(INIT); import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st)); localStorage.setItem('finance_family_me','m1')}", st)
    p.reload(); p.wait_for_timeout(1300); p.evaluate("MODAL_LOCK=false;closeModal()")
    R['hdr']=p.evaluate("[!!document.getElementById('bellBtn'), !!document.getElementById('plusBtn'), getComputedStyle(document.getElementById('settingsBtn')).display]")
    p.evaluate("openPlus()"); p.wait_for_timeout(200)
    R['plus']=p.evaluate("[document.querySelectorAll('.n80-seg button').length, document.querySelectorAll('#n80Cam').length, !!document.getElementById('n80Mic')]")
    p.evaluate("n80Mic()"); p.fill('#n80SayQ','12,50 netto кеш'); p.evaluate("n80Say()"); p.wait_for_timeout(300); p.evaluate("n80Save()"); p.wait_for_timeout(300)
    R['say']=p.evaluate("(()=>{const t=loadState().transactions.find(x=>x.amount===12.5);return t?[t.walletId,t.category]:null})()")
    p.evaluate("closeModal()"); p.wait_for_timeout(300)
    R['one']=p.evaluate("loadState().transactions.length")
    p.evaluate("closeSheet();openNotifs()"); p.wait_for_timeout(200)
    R['notif']=p.evaluate("[document.querySelectorAll('#modalBody .n59-nt').length, document.querySelectorAll('#modalBody .n57-chip').length]")
    p.screenshot(path='/tmp/t59_notif.png')
    p.evaluate("closeModal();openDrawer()"); p.wait_for_timeout(250)
    R['menu']=p.evaluate("[document.querySelectorAll('#drBody .dr-grid4').length, document.querySelectorAll('#drBody .dr-mini').length, [...document.querySelectorAll('#drBody .dr-item')].some(b=>b.innerText.includes('Настройки'))]")
    p.screenshot(path='/tmp/t59_menu.png')
    p.evaluate("closeDrawer();goView('journal')"); p.wait_for_timeout(300)
    R['jt']=p.evaluate("[!!document.querySelector('#n59jt .n80-jq') && !!document.querySelector('#n59jt .n80-jp'), [document.querySelectorAll('#transactionsList .n80-sw').length,document.querySelectorAll('#transactionsList .tx-row').length,document.querySelectorAll('.tc-d').length,n57TxMode()], getComputedStyle(document.getElementById('txFilters')).display]")
    p.screenshot(path='/tmp/t59_journal.png')
    p.evaluate("goView('home')"); p.wait_for_timeout(300)
    R['home']=p.evaluate("[!!document.querySelector('#n59home .n59-hh'), document.querySelectorAll('#n59home .n59-wc button').length, document.querySelectorAll('#n59home .n74-h .n57-seg button').length]")
    p.screenshot(path='/tmp/t59_home.png')
    p.evaluate("goView('invest')"); p.wait_for_timeout(300)
    R['pf']=p.evaluate("[!!document.querySelector('#n59pf'), document.querySelectorAll('#n59pf .n65-alist .n65-at').length]")   # 2.65: активите като плочки
    p.screenshot(path='/tmp/t59_pf.png', full_page=True)
    p.evaluate("openAssetDetails('a1')"); p.wait_for_timeout(200)
    R['asset']=p.evaluate("document.querySelectorAll('#modalBody .n57-acts button').length")
    p.evaluate("closeModal();openCustomStat('cs1')"); p.wait_for_timeout(200)
    p.evaluate("document.querySelector('#csIco button[data-k=gas]').click(); saveCustomStat('cs1')"); p.wait_for_timeout(300)
    R['cs']=p.evaluate("(loadState().customStats||[])[0].ico")
    p.evaluate("closeModal();openFamily()"); p.wait_for_timeout(300)
    R['fam']=p.evaluate("document.querySelectorAll('#modalBody .n59-avb').length")
    p.evaluate("n59Member('m2')"); p.wait_for_timeout(150)
    p.evaluate("document.getElementById('mName').value='Ани Б'; n59MemberSave('m2')"); p.wait_for_timeout(300)
    R['mem']=p.evaluate("loadState().family.members[1].name")
    p.evaluate("closeModal();openArea('car')"); p.wait_for_timeout(200)
    R['cars']=p.evaluate("document.querySelectorAll('#anBody .n75-c .n75-k:not(.w)').length"); p.evaluate('n75Close()')
    p.screenshot(path='/tmp/t59_cars.png')
    p.evaluate("closeModal();openCopies()"); p.wait_for_timeout(150)
    R['copies']=p.evaluate("document.querySelectorAll('#modalBody .n57-row').length")
    p.evaluate("closeModal();openDebts()"); p.wait_for_timeout(150)
    R['debts']=p.evaluate("!!document.querySelector('#modalBody .n57-stats')")
    p.evaluate("closeModal();openSettings()"); p.wait_for_timeout(200)
    R['set']=p.evaluate("(()=>{const l=document.querySelector('#modalBody .set-list .n92-g');return l?getComputedStyle(l).display:''})()")
    p.screenshot(path='/tmp/t59_settings.png')
    R['emo']=p.evaluate("[...document.querySelectorAll('#modalBody button.set-item .ic')].filter(e=>/\\p{Extended_Pictographic}/u.test(e.textContent)).length")
    p.evaluate("closeModal();openSettle&&ledger(loadState())['m2']&&openSettle('m2')"); p.wait_for_timeout(150)
    br.close()
print(json.dumps(R,ensure_ascii=False)); print('ERR',errs)
assert not errs, errs
assert R['hdr'][0] and not R['hdr'][1] and R['hdr'][2]!='none', R   # 2.60: настройките са обратно горе, „+“ е само долу
assert R['plus']==[3,1,True], R
assert R['say']==['w1','food'] and R['one']>=6, R
assert R['notif'][0]>=1 and R['notif'][1]==4, R
assert R['menu'][0]>=2 and R['menu'][1]==5 and R['menu'][2], R
assert R['jt'][0] and R['jt'][1][0]>=3 and R['jt'][2]=='none', R
assert R['home'][0] and R['home'][1]==3 and R['home'][2]==4, R
assert R['pf'][0] and R['pf'][1]==1 and R['asset']==3, R
assert R['cs']=='gas' and R['fam']==4 and R['mem']=='Ани Б' and R['cars']==2 and R['copies']>=3 and R['debts'], R
assert R['set']=='grid', R
print('OK t_b59')
