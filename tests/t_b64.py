# 2.64: подкатегории по подразбиране (веднъж, твоите остават) с икона от името; „+ Нова“ с име и икона;
# формата без двойни редове; „Какво“ при кола като чипове; километраж с камера и бележка; иконата и в Дневника.
import json, os, sys
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'t_b61.py')
src=open(SRC,encoding='utf-8').read()
exec(src.split("R={'bad':{}}")[0])
st['consent']={'v':'L1','at':'x'}
st.pop('n64seed',None)
st['subcats']={'expense:housing':['Наем','Сметки']}
st['transactions'].append({"id":"t40","type":"expense","name":"Telekom","category":"housing","amount":40,"date":"2026-12-20","walletId":"w2","sub":"Интернет"})
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844},has_touch=True).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e)[:200])); p.on('dialog',lambda x: x.dismiss())
    p.add_init_script(INIT); import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st)); localStorage.setItem('finance_family_me','m1')}", st)
    p.reload(); p.wait_for_timeout(1500); p.evaluate("MODAL_LOCK=false;closeModal()")
    # --- подкатегории по подразбиране: твоите първи, допълнени; при кола/любимец — нищо
    R['seed']=p.evaluate("(()=>{const s=loadState();return {h:s.subcats['expense:housing'],car:s.subcats['expense:car']||null,pets:s.subcats['expense:pets']||null,flag:s.n64seed,bills:(s.subcats['expense:bills']||[]).length}})()")
    # само веднъж: махам „Ток“, презареждам → не се връща
    p.evaluate("(()=>{const s=loadState();s.subcats['expense:housing']=s.subcats['expense:housing'].filter(x=>x!=='Ток');saveState(s)})()")
    p.reload(); p.wait_for_timeout(1200); p.evaluate("MODAL_LOCK=false;closeModal()")
    R['once']=p.evaluate("loadState().subcats['expense:housing'].includes('Ток')")
    # --- икона от името
    R['auto']=p.evaluate("['Интернет','Ток','Вода','Парно','Наем','Ремонт','Сметки','Телефон','Гориво','Гуми','Паркинг','Ветеринар','Кафе','Strom','Internet','нещо странно'].map(n=>a91key(n64Auto(n)))")
    R['info']=p.evaluate("(()=>{const s=loadState();return [n63SubInfo(s,'expense','housing','Интернет'),catInfo(s,'expense','housing').color]})()")
    # --- формата: един ред за категория и подкатегория; чипове с икони
    p.evaluate("openTxModal();const c=document.getElementById('txCategory');c.value='housing';c.dispatchEvent(new Event('change',{bubbles:true}))"); p.wait_for_timeout(300)
    R['dup']=p.evaluate("['txCategory','txSub'].map(id=>{const sel=document.getElementById(id),n=sel.nextElementSibling;return n&&n.classList.contains('n61-sel')?n.offsetHeight:0})")
    R['chips']=p.evaluate("[...document.querySelectorAll('#txSubChips .n64-chip')].map(b=>[b.textContent.trim(),!!b.querySelector('.n57-sq .a91')])")
    # --- „+ Нова“: иконата се предлага от името; избрана на ръка → пази се
    p.evaluate("document.querySelector('#txSubChips .n64-new').click()"); p.wait_for_timeout(300)
    R['nsopen']=p.evaluate("document.getElementById('n64ns').classList.contains('on')")
    p.fill('#n64nsName','Газ'); p.wait_for_timeout(100)
    R['nsauto']=p.evaluate("[N64NS.icon, document.getElementById('n64nsHint').textContent.length>0]")
    p.evaluate("n64NsSave()"); p.wait_for_timeout(200)
    R['nssaved']=p.evaluate("(()=>{const s=loadState();return [s.subcats['expense:housing'].includes('Газ'),document.getElementById('txSub').value,(s.subIcons||{})['expense:housing:Газ']||null]})()")
    p.evaluate("document.querySelector('#txSubChips .n64-new').click()"); p.wait_for_timeout(300)
    p.fill('#n64nsName','Гараж'); p.evaluate("document.querySelector('#n64nsGrid [data-t=\"2\"]').click(); document.querySelector('#n64nsGrid [data-k=car]').click(); n64NsSave()"); p.wait_for_timeout(200)
    R['nspick']=p.evaluate("(loadState().subIcons||{})['expense:housing:Гараж']")
    p.evaluate("document.querySelector('#txSubChips .n64-new').click()"); p.wait_for_timeout(300); p.evaluate("n64NsClose(false)"); p.wait_for_timeout(100)
    R['nscancel']=p.evaluate("document.getElementById('txSub').value")
    # --- кола: „Какво“ като чипове, без отделни подкатегории; километраж с камера и бележка
    p.evaluate("const c=document.getElementById('txCategory');c.value='car';c.dispatchEvent(new Event('change',{bubbles:true}));n80Cat('car');n80PadShow(false)"); p.wait_for_timeout(300)
    R['car']=p.evaluate("""(()=>{const k=document.getElementById('arKind');return {sub:getComputedStyle(document.getElementById('txSubWrap')).display,
      chips:document.querySelectorAll('#n64Kind .n64-chip').length,opts:k.options.length,on:(document.querySelector('#n64Kind .on')||{}).dataset?.v,
      kindHidden:k.classList.contains('sel-hidden'),dupKind:(k.nextElementSibling&&k.nextElementSibling.classList.contains('n61-sel'))?k.nextElementSibling.offsetHeight:0,
      cam:!!document.querySelector('.n64-kmrow .n64-cam .n57-sq :is(svg,.a91-t_cam)'),gauge:!!document.querySelector('#carKm').closest('.field').querySelector('label svg')}})()""")
    p.evaluate("document.querySelector('#n64Kind [data-v=repair]').click()"); p.wait_for_timeout(100)
    R['kindset']=p.evaluate("[document.getElementById('arKind').value, getComputedStyle(document.getElementById('carFuelBox')).display, (document.querySelector('#n64Kind .on')||{}).dataset?.v]")
    p.evaluate("document.querySelector('#n64Kind [data-v=fuel]').click()"); p.wait_for_timeout(100)
    last=p.evaluate("carLastKm(loadState(), document.getElementById('arSel').value)||0")
    p.fill('#carKm', str(last+1240)); p.wait_for_timeout(100)
    R['note']=p.evaluate("document.getElementById('n64KmNote').textContent")
    R['pick']=p.evaluate(f"[n64KmPick(['ODO 211 240 km','12:45','21°C'],{last}), n64KmPick(['148.300','trip 512'],148000), n64KmPick([],0)]")
    R['last']=last
    # --- „Пълен резервоар“: името на един ред
    R['full']=p.evaluate("(()=>{const sp=document.querySelector('#carFuelBox .sw-row>span'),sm=sp.querySelector('small');return sm?getComputedStyle(sm).display:'none'})()")
    # --- Дневник: записът с подкатегория показва нейната икона
    p.evaluate("closeModal();goView('transactions')"); p.wait_for_timeout(600)
    R['jmark']=p.evaluate("(()=>{const r=document.querySelector('#transactionsList .tx-row[data-txid=t40] .st-mark');return r?[r.classList.contains('n62-tm'),!!r.querySelector('.a91'),r.dataset.n63||'']:null})()")
    # --- редакция на подкатегория: същите икони
    p.evaluate("openSubManager('expense','housing')"); p.wait_for_timeout(300)
    R['mgr']=p.evaluate("[...document.querySelectorAll('#modalBody .cm-row .n63-sic .a91')].length")
    p.evaluate("document.querySelector('#modalBody .n63-sic').click()"); p.wait_for_timeout(300)
    R['sig']=p.evaluate("(()=>{n63SubIcon('expense','housing',0);let n=0;for(let i=0;i<8;i++){document.querySelector(`.n63-pk [data-t='${i}']`).click();n+=document.querySelectorAll('.n63-pk .a91g .a91').length}return n})()")
    R['errs']=errs
    br.close()
S=R['seed']
assert S['h'][:2]==['Наем','Сметки'] and all(x in S['h'] for x in ['Ток','Вода','Парно','Интернет','Ремонт']) and len(S['h'])==len(set(S['h'])), S
assert S['car'] is None and S['pets'] is None and S['flag']==1 and S['bills']==4, S
assert R['once'] is False, R['once']
assert R['auto']==['wifi','bolt','water','fire','key','tools','bills','phone','fuel','tyre','park','vet','coffee','bolt','wifi',''], R['auto']
assert R['info'][0]['icon']=='📶' and R['info'][0]['color']==R['info'][1], R['info']
assert R['dup']==[0,0], R['dup']
assert len(R['chips'])>=6 and all(c[1] for c in R['chips']), R['chips']
assert R['nsopen'] and R['nsauto']==['🔥',True], R
assert R['nssaved'][0] and R['nssaved'][1]=='Газ' and R['nssaved'][2] is None, R['nssaved']   # иконата е от името → не се пази отделно
assert R['nspick'] and R['nspick']['icon']=='🚗', R['nspick']
assert R['nscancel']!='__new', R['nscancel']
C=R['car']
assert C['sub']=='none' and C['chips']==C['opts']>=5 and C['on']=='fuel' and C['kindHidden'] and C['dupKind']==0 and C['cam'] and C['gauge'], C
assert R['kindset']==['repair','none','repair'], R['kindset']
assert '+1.240 km' in R['note'] or '+1240 km' in R['note'], R['note']
assert R['pick'][0]==211240 and R['pick'][1]==148300 and R['pick'][2]==0, R['pick']
assert R['full']=='block', R['full']
assert R['jmark'] and R['jmark'][0] and R['jmark'][1] and R['jmark'][2].startswith('📶'), R['jmark']
assert R['mgr']>=6 and R['sig']==65, R
assert not R['errs'], R['errs']
print('OK t_b64')
