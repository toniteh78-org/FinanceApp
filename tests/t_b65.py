# 2.65: фонът не се плъзга с прозорците; „Часовник“ при общите (не в „Опасна зона“); собствено скриване на часовника;
# нова категория с икона от името; подкатегории с икони в договор/плащане; договор — „Към област“ скрито;
# километраж — меню; Портфолио плочки с центове; „Месеци живот“; Биткойн стандарт.
import json, os, sys
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'t_b61.py')
src=open(SRC,encoding='utf-8').read()
exec(src.split("R={'bad':{}}")[0])
st['consent']={'v':'L1','at':'x'}
st['wishlist']=[{'id':'w1','name':'Iphone 18 pro Max','priceEur':1500,'history':[{'date':'2026-11-01','sats':3600000},{'date':'2026-12-01','sats':3700000}]}]
R={}
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844},has_touch=True).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e)[:200])); p.on('dialog',lambda x: x.dismiss())
    p.add_init_script(INIT); import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st)); localStorage.setItem('finance_family_me','m1')}", st)
    p.reload(); p.wait_for_timeout(1500); p.evaluate("MODAL_LOCK=false;closeModal()")
    # --- 1) фонът: докато е отворен прозорец — заключен; след затваряне — на същото място
    p.evaluate("window.scrollTo(0,400)"); p.wait_for_timeout(100)
    y0=p.evaluate("scrollY")
    p.evaluate("openSettings()"); p.wait_for_timeout(300)
    R['lock']=p.evaluate("[document.documentElement.classList.contains('n65-lock'), getComputedStyle(document.documentElement).overflow, getComputedStyle(document.querySelector('#modal .modal-content')).overscrollBehaviorY]")
    p.mouse.wheel(0,600); p.wait_for_timeout(200)
    R['y']=[y0, p.evaluate("scrollY")]
    # --- 2) „Часовник“ — преди „Данни“, не в „Опасна зона“
    R['wpos']=p.evaluate("(()=>{const b=document.querySelector('.n63-wset');let n=b,seps=[];while(n=n.nextElementSibling)if(n.classList.contains('set-sep'))seps.push(n.textContent.trim());let q=b,prev=[];while(q=q.previousElementSibling)if(q.classList.contains('set-sep'))prev.push(q.textContent.trim());return {next:seps[0],prev:prev[0]}})()")
    p.evaluate("closeModal()"); p.wait_for_timeout(200)
    R['unlock']=[p.evaluate("document.documentElement.classList.contains('n65-lock')"), p.evaluate("scrollY")]
    # --- 4) скриване само на часовника
    p.evaluate("window.__m=[];window.webkit={messageHandlers:{finance:{postMessage:m=>window.__m.push(m)}}}")
    p.evaluate("openWatchCfg()"); p.wait_for_timeout(250)
    R['wh']=p.evaluate("[!!document.getElementById('n65Wh'), document.getElementById('n65Wh').checked]")
    p.evaluate("const s=loadState();s.privacyOnOpen=true;saveState(s);n65WatchHide(false)"); p.wait_for_timeout(200)
    p.evaluate("lastWidgetKey='';render()"); p.wait_for_timeout(300)
    R['wp']=p.evaluate("(()=>{const m=[...window.__m].reverse().find(x=>x.type==='widget');return m?[m.data.privacy,m.data.watchPrivacy]:null})()")
    p.evaluate("n65WatchHide(true)"); p.wait_for_timeout(100); p.evaluate("lastWidgetKey='';render()"); p.wait_for_timeout(300)
    R['wp2']=p.evaluate("(()=>{const m=[...window.__m].reverse().find(x=>x.type==='widget');return m?m.data.watchPrivacy:null})()")
    p.evaluate("delete window.webkit;closeModal()")
    # --- 5) нова категория: икона от името, цвят; ~80 икони
    p.evaluate("openTxModal();const c=document.getElementById('txCategory');c.value='__new';c.dispatchEvent(new Event('change'))"); p.wait_for_timeout(300)
    R['ncopen']=p.evaluate("document.getElementById('n65nc').classList.contains('on')")
    p.fill('#n65ncName','Дрехи'); p.wait_for_timeout(100)
    R['ncauto']=p.evaluate("[N65NC.icon, document.querySelectorAll('#n65ncGrid button').length, document.querySelectorAll('#n65ncGrid svg').length]")
    p.evaluate("n65NcSave()"); p.wait_for_timeout(300)
    R['ncsaved']=p.evaluate("(()=>{const s=loadState();return [document.getElementById('txCategory').value, (s.catMeta||{})['expense:Дрехи']]})()")
    R['autos']=p.evaluate("['Обувки','Зъболекар','Фитнес','Градина','Кафе','Наем','Почивка','непознато'].map(n65CatAuto)")
    R['sf']=p.evaluate("['👟','💡','🔑','🛒'].map(n62Sf)")
    p.evaluate("closeModal()")
    # --- 9,10) договор: подкатегории като чипове; „Към област“ скрито; „Група“ само след избор
    p.evaluate("openContractModal()"); p.wait_for_timeout(400)
    p.evaluate("const c=document.getElementById('ctCat');c.value='housing';c.dispatchEvent(new Event('change',{bubbles:true}))"); p.wait_for_timeout(200)
    R['ct']=p.evaluate("""(()=>{const a=document.getElementById('n65Area');return {chips:document.querySelectorAll('.n65-subc .n64-chip').length,icons:document.querySelectorAll('.n65-subc .n64-chip .n57-sq svg').length,
      subHidden:document.getElementById('ctSub').classList.contains('sel-hidden'),dup:(()=>{const n=document.getElementById('ctSub').nextElementSibling;return n&&n.classList.contains('n61-sel')?n.offsetHeight:0})(),
      area:!!a,areaOn:a&&a.classList.contains('on'),boxVis:a?getComputedStyle(a.querySelector('.n65-arbox')).display:null}})()""")
    p.evaluate("n65AreaOpen(true)"); p.wait_for_timeout(100)
    R['ct2']=p.evaluate("[getComputedStyle(document.querySelector('.n65-arbox')).display, getComputedStyle(document.getElementById('n65ArKindF')).display]")
    p.evaluate("const s=document.getElementById('ctArea');s.value=s.options[1].value;s.dispatchEvent(new Event('change'))"); p.wait_for_timeout(100)
    R['ct3']=p.evaluate("getComputedStyle(document.getElementById('n65ArKindF')).display")
    p.evaluate("document.querySelector('.n65-subc [data-sub=\"Ток\"]')?.click()"); p.wait_for_timeout(100)
    R['ctsub']=p.evaluate("document.getElementById('ctSub').value")
    p.evaluate("closeModal()")
    # --- 6) километраж: меню с три избора
    p.evaluate("openTxModal();const c=document.getElementById('txCategory');c.value='car';c.dispatchEvent(new Event('change',{bubbles:true}))"); p.wait_for_timeout(300)
    p.evaluate("n64KmShot()"); p.wait_for_timeout(200)
    R['km']=p.evaluate("[document.getElementById('n65km').classList.contains('on'),[...document.querySelectorAll('.n65-kmm [data-k]')].map(b=>b.dataset.k)]")
    p.evaluate("document.querySelector('.n65-kmm [data-k=type]').click()"); p.wait_for_timeout(200)
    R['kmtype']=p.evaluate("[document.getElementById('n65km').classList.contains('on'), document.activeElement && document.activeElement.id]")
    p.evaluate("closeModal()")
    # --- 7) Портфолио: плочки, центове, стрелки в сделките
    p.evaluate("const s=loadState();s.privacyOnOpen=false;saveState(s);try{PRIV_SHOW=true;privUpdate(loadState())}catch(e){};render();goView('invest')"); p.wait_for_timeout(700)
    R['pf']=p.evaluate("""(()=>{const t=[...document.querySelectorAll('.n65-alist .n65-at')];return {n:t.length,cents:t.every(x=>/\\d,\\d\\d\\s*€/.test(x.querySelector('.n65-atv b').textContent)),
      coin:!!document.querySelector('.n65-alist .n65-coin')&&n65AssetIco({type:'crypto',symbol:'BTC'}).includes('spothq/cryptocurrency-icons@master/svg/color/btc.svg'),old:document.querySelectorAll('#n59pf .n59-ab').length,pill:document.querySelectorAll('.n65-alist .n65-pill').length}})()""")
    # --- 8) Месеци живот
    p.evaluate("openRunway()"); p.wait_for_timeout(300)
    R['rw']=p.evaluate("[!!document.querySelector('.n65-rwhero'), document.querySelectorAll('.n65-seg button').length, document.querySelectorAll('.n65-rwrow').length, !!document.querySelector('.n65-always')]")
    p.evaluate("RW.cut=20;n65RwIf()"); p.wait_for_timeout(100)
    R['rwif']=p.evaluate("document.getElementById('n65RwRes').textContent")
    p.evaluate("closeModal()")
    # --- 11) Биткойн стандарт
    p.evaluate("renderWishlist(loadState())"); p.wait_for_timeout(200)
    R['btc']=p.evaluate("""(()=>{const c=document.querySelector('#wishlistContainer .n65-wish');return {card:!!c,ico:!!(c&&c.querySelector('.n57-sq svg')),pill:c?c.querySelector('.n65-pill').textContent:'',spark:!!(c&&c.querySelector('.n65-wsp')),
      tot:!!document.querySelector('#wishlistContainer .n65-wtot .n65-pill'),sw:!!document.querySelector('#wishlistContainer .n65-satsw .n63-sw')}})()""")
    # --- никъде емоджи в новите части
    R['emo']=p.evaluate("(()=>{const re=/\\p{Extended_Pictographic}/u;return [...document.querySelectorAll('.n65-wish,.n65-wtot,.n65-at')].map(e=>e.textContent).filter(t=>re.test(t))})()")
    R['errs']=errs
    br.close()
assert R['lock'][0] and R['lock'][1]=='hidden' and R['lock'][2]=='contain', R['lock']
assert R['y'][0]==R['y'][1], R['y']
assert R['wpos']['next']=='Данни' and R['wpos']['prev']!='Опасна зона', R['wpos']
assert R['unlock'][0] is False and R['unlock'][1]==R['y'][0], R['unlock']
assert R['wh']==[True,False], R['wh']
assert R['wp']==[True,False] and R['wp2'] is True, (R['wp'],R['wp2'])
assert R['ncopen'] and R['ncauto'][0]=='👕' and R['ncauto'][1]>=70 and R['ncauto'][2]==R['ncauto'][1], R['ncauto']
assert R['ncsaved'][0]=='Дрехи' and R['ncsaved'][1]['icon']=='👕' and R['ncsaved'][1]['color'], R['ncsaved']
assert R['autos']==['👟','🦷','🏋️','🌿','☕','🔑','🏖️',''], R['autos']
assert R['sf'][0]=='shoeprints.fill' and R['sf'][1]=='lightbulb.fill' and R['sf'][2]=='key.fill' and R['sf'][3]=='cart.fill', R['sf']
C=R['ct']
assert C['chips']>=3 and C['icons']==C['chips'] and C['subHidden'] and C['dup']==0 and C['area'] and not C['areaOn'] and C['boxVis']=='none', C
assert R['ct2']==['block','none'] and R['ct3']!='none', (R['ct2'],R['ct3'])
assert R['ctsub']=='Ток', R['ctsub']
assert R['km'][0] and R['km'][1]==['cam','lib','type','x'], R['km']
assert R['kmtype'][0] is False and R['kmtype'][1]=='carKm', R['kmtype']
P_=R['pf']
assert P_['n']>=2 and P_['cents'] and P_['coin'] and P_['old']==0 and P_['pill']>=1, P_
assert R['rw']==[True,5,3,True], R['rw']
assert '→' in R['rwif'] and 'месеца' in R['rwif'], R['rwif']
B_=R['btc']
assert B_['card'] and B_['ico'] and 'sats' in B_['pill'] and B_['spark'] and not B_['tot'] and B_['sw'], B_  # една карта: без общ сбор (2.68)
assert not R['emo'], R['emo']
assert not R['errs'], R['errs']
print('OK t_b65')
