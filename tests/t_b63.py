# 2.63: уреждане (за какво, сума, сметка, карта); семейство (кръгчетата отварят човека, махане);
# стъкло по картите, седмицата, бутоните и месеците; подкатегории с иконки; часовник (ред, „Без категория“, „от часовника“)
import json, os, sys
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'t_b61.py')
src=open(SRC,encoding='utf-8').read()
exec(src.split("R={'bad':{}}")[0])
st['consent']={'v':'L1','at':'x'}
d=st['transactions'][-1]['date'] if st['transactions'] else '2026-12-21'
# още две общи неща с Ани (m2), за да има какво да се избира
st['transactions'].append({"id":"t30","type":"expense","name":"Кино","category":"fun","amount":48,"date":"2026-12-10","walletId":"w2","_by":"m1","split":{"m1":24,"m2":24}})
st['transactions'].append({"id":"t31","type":"expense","name":"Пазар","category":"food","amount":47.4,"date":"2026-12-15","walletId":"w2","_by":"m1","split":{"m1":23.7,"m2":23.7},"sub":"Пазар"})
st['subcats']={'expense:food':['Пазар','Пекарна']}; st['n64seed']=1   # 2.64: без подкатегориите по подразбиране тук
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844},has_touch=True).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e)[:200])); p.on('dialog',lambda x: x.dismiss())
    p.add_init_script(INIT); import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st)); localStorage.setItem('finance_family_me','m1')}", st)
    p.reload(); p.wait_for_timeout(1500); p.evaluate("MODAL_LOCK=false;closeModal()")
    # --- уреждане: избирам само „Пазар“ (23,70), плащане 30 € в Карта
    p.evaluate("openSettle('m2')"); p.wait_for_timeout(300)
    R['items']=p.evaluate("[...document.querySelectorAll('#n63Items .n63-it')].map(b=>b.querySelector('.n63-tx b').textContent+'|'+b.classList.contains('on'))")
    p.evaluate("n63Sel('none')"); p.wait_for_timeout(50)
    k=p.evaluate("(()=>{const D=n63Items(loadState(),'m2');return D.items.find(x=>x.t.id==='t31').k})()")
    p.evaluate(f"n63Sel('{k}')"); p.wait_for_timeout(50)
    R['auto']=p.evaluate("document.getElementById('stlAmount').value")
    p.evaluate("n63Amt('30')"); p.wait_for_timeout(50)
    R['left']=p.evaluate("document.getElementById('n63Left').textContent")
    p.evaluate("n63Amt('500')"); R['over']=p.evaluate("[document.getElementById('n63Go').disabled, document.getElementById('n63Left').textContent]")
    p.evaluate("n63Amt('30')")
    w0=p.evaluate("(()=>{const s=loadState(),w=s.wallets.find(x=>x.id==='w2');return [w.id,wEur(w,s)]})()")
    p.evaluate(f"n63Wal('{w0[0]}')"); R['btn']=p.evaluate("document.getElementById('n63Go').textContent")
    p.evaluate("doSettle('m2')"); p.wait_for_timeout(400)
    R['after']=p.evaluate("""(()=>{const s=loadState(),L=ledger(s).m2,it=Object.fromEntries(L.items.map(x=>[x.t.id,x.amt])),w=s.wallets.find(x=>x.id==='w2');return {net:L.net,it,w:wEur(w,s),last:s.lastSettleW,img:(document.getElementById('n63Prev')?.src||'').length,txt:document.querySelector('.n63-txt')?.textContent}})()""")
    R['w0']=w0
    # --- семейство: кръгчетата отварят човека; махане (записите остават)
    p.evaluate("closeModal();openFamily()"); p.wait_for_timeout(300)
    R['famclick']=p.evaluate("[...document.querySelectorAll('#modalBody .fam-av, #modalBody .n59-avb')].every(a=>/n59Member|n60AddWho/.test(a.getAttribute('onclick')||''))")
    nt=p.evaluate("loadState().transactions.length")
    p.evaluate("n59Member('m3')"); p.wait_for_timeout(250)
    R['delbtn']=p.evaluate("!!document.querySelector('#modalBody .n63-del')")
    p.evaluate("n63RemoveMember('m3')"); p.wait_for_timeout(150); p.evaluate("n63RemoveMemberOk('m3')"); p.wait_for_timeout(300)
    R['removed']=p.evaluate(f"[loadState().family.members.some(m=>m.id==='m3'), loadState().transactions.length==={nt}]")
    p.evaluate("n59Member('m1')"); p.wait_for_timeout(200); R['noself']=p.evaluate("!document.querySelector('#modalBody .n63-del')")
    # --- стъкло по картите, стълбчетата, бутоните, месеците
    p.evaluate("closeModal();goView('home')"); p.wait_for_timeout(300)
    G="sel=>[...document.querySelectorAll(sel)].filter(e=>e.offsetParent).map(e=>/inset/.test(getComputedStyle(e).boxShadow)&&getComputedStyle(e,'::before').content!=='none')"
    R['g_wc']=p.evaluate(G,'.n59-wc button'); R['g_wb']=p.evaluate(G,'.n59-wb button')
    p.evaluate("goView('money');n73Open('wallets')"); p.wait_for_timeout(250); R['g_mt']=p.evaluate(G,'.mtile.wallet-card')
    p.evaluate("goView('journal')"); p.wait_for_timeout(250); R['g_add']=p.evaluate(G,'.btn-add')
    p.evaluate("document.querySelectorAll('#n59jt .n57-seg button')[3].click()"); p.wait_for_timeout(300)
    R['g_yr']=p.evaluate(G,'.n57-yr button')
    R['months']=p.evaluate("[...document.querySelectorAll('.n57-yr button small')].map(x=>x.textContent.trim())")
    # --- подкатегории: иконка и цвят, в Дневник
    p.evaluate("document.querySelectorAll('#n59jt .n57-seg button')[2].click();openSubManager('expense','food')"); p.wait_for_timeout(250)
    R['subrows']=p.evaluate("document.querySelectorAll('#modalBody .cm-row .n63-sic').length")
    p.evaluate("n63SubIcon('expense','food',0)"); p.wait_for_timeout(200)
    p.evaluate("N63SI.icon='☕';N63SI.color='#ec4f86';n63SubIconSave()"); p.wait_for_timeout(250)
    p.evaluate("closeModal();goView('journal')"); p.wait_for_timeout(300)
    R['subtx']=p.evaluate("(()=>{const m=document.querySelector('.tx-row[data-txid=\"t31\"] .st-mark');return m?getComputedStyle(m).backgroundColor:''})()")
    p.evaluate("subRename=subRename")
    # --- часовник: ред и „Без категория“ стигат до часовника
    p.evaluate("window.__m=[];window.webkit={messageHandlers:{finance:{postMessage:m=>window.__m.push(m)}}}")
    p.evaluate("openWatchCfg()"); p.wait_for_timeout(250)
    R['wcrows']=p.evaluate("document.querySelectorAll('#n63Wl .n63-row').length")
    p.evaluate("N63WC.order=['transport','food',...N63WC.order.filter(k=>k!=='transport'&&k!=='food')];N63WC.on=new Set(['transport','food']);N63WC.noCat=false;n63WcSave()"); p.wait_for_timeout(200)
    p.evaluate("lastWidgetKey='';syncWidget(loadState(), computeBase ? computeBase(loadState()) : undefined)") if p.evaluate("typeof computeBase==='function'") else p.evaluate("lastWidgetKey='';render()")
    p.wait_for_timeout(300)
    R['wq']=p.evaluate("(()=>{const m=[...window.__m].reverse().find(x=>x.type==='widget');return m?[m.data.quick.map(q=>q.key),m.data.quickNoCat]:null})()")
    p.evaluate("closeModal();openSettings()"); p.wait_for_timeout(400)
    R['wset']=p.evaluate("!!document.querySelector('.n63-wset')")
    p.evaluate("delete window.webkit;closeModal()")
    # запис от часовника без категория
    n0=p.evaluate("loadState().transactions.length")
    p.evaluate("appWatchAdd({amount:8,cat:'_none'})"); p.wait_for_timeout(500)
    R['watchtx']=p.evaluate(f"(()=>{{const s=loadState(),t=s.transactions[s.transactions.length-1];return [s.transactions.length-{n0}, t.src, !!t.needCat, t.category]}})()")
    p.evaluate("closeModal();goView('home')"); p.wait_for_timeout(300)
    R['attn']=p.evaluate("[...document.querySelectorAll('#attnBox .attn')].some(a=>/часовника/.test(a.textContent))")
    p.evaluate("goView('journal')"); p.wait_for_timeout(300)
    R['mark']=p.evaluate("[!!document.querySelector('.tx-row .n63-src'), !!document.querySelector('.tx-row .n63-fill')]")
    tid=p.evaluate("loadState().transactions.slice(-1)[0].id")
    p.evaluate(f"openTxModal('{tid}')"); p.wait_for_timeout(300); p.evaluate(f"saveTx('{tid}')"); p.wait_for_timeout(300)
    R['filled']=p.evaluate(f"!loadState().transactions.find(t=>t.id==='{tid}').needCat")
    R['errs']=errs[:8]
    br.close()
print(json.dumps(R,ensure_ascii=False)[:3500])
assert len(R['items'])==3 and all(x.endswith('|true') for x in R['items']), R['items']
assert R['auto'] in ('23,70','23.70'), R['auto']
assert 'остават' in R['left'] and '65,70' in R['left'].replace('\xa0',' '), R['left']
assert R['over'][0] is True and 'Повече' in R['over'][1], R['over']
assert 'Запиши 30,00' in R['btn'].replace('\xa0',' ') and 'в ' in R['btn'], R['btn']
A=R['after']
assert abs(A['net']-65.7)<0.01, A
assert 't31' not in A['it'], A      # избраното е уредено изцяло
assert abs(A['it'].get('t30',0)-17.7)<0.01 or abs(A['it'].get('t20',0)-41.7)<0.01, A   # остатъкът 6,30 — по най-старото от другите
assert abs(A['w']-(R['w0'][1]+30))<0.01 and A['last']==R['w0'][0], A
assert A['img']>2000 and 'Остават още' in (A['txt'] or ''), A
assert R['famclick'] and R['delbtn'] and R['noself'], R
assert R['removed']==[False,True], R['removed']
for k in ('g_wc','g_wb','g_mt','g_add','g_yr'): assert (R[k] or k=='g_add') and all(R[k]), (k,R[k])
assert len(R['months'])==12 and all(len(m)<=4 and 'пик' not in m for m in R['months']), R['months']
assert R['subrows']==2, R['subrows']
assert R['subtx'] in ('rgb(236, 79, 134)',), R['subtx']
assert R['wcrows']>=4 and R['wset'], R
assert R['wq'] and R['wq'][0][:2]==['transport','food'] and len(R['wq'][0])==2 and R['wq'][1] is False, R['wq']
assert R['watchtx'][0]==1 and R['watchtx'][1]=='watch' and R['watchtx'][2] is True, R['watchtx']
assert R['attn'] and R['mark']==[True,True] and R['filled'], R
assert not R['errs'], R['errs']
print('OK t_b63')
