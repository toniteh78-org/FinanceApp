# 2.62: стъкло на всяка цветна иконка; нищо не излиза встрани; плочките вляво и без рязане; кръгът цял;
# Дневник (период и ‹ ›), Отчет (период, от–до), договор (мрежа), всичко следва пръста, черните плочки, снимка в Анализ
import json, os, sys
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'t_b61.py')
src=open(SRC,encoding='utf-8').read()
exec(src.split("R={'bad':{}}")[0])
st['consent']={'v':'L1','at':'x'}
R={'glass':{},'wide':{},'cut':{},'left':{}}
GLASS="""(()=>{const out=[];const vis=e=>{if(!e.offsetParent&&getComputedStyle(e).position!=='fixed')return false;for(let x=e;x&&x.nodeType===1;x=x.parentElement){const c=getComputedStyle(x);if(c.display==='none'||c.visibility==='hidden'||c.opacity==='0')return false}const r=e.getBoundingClientRect();return r.width>0&&r.bottom>0&&r.top<innerHeight};
  const sat=c=>{const m=c.match(/rgba?\\(([\\d.]+),\\s*([\\d.]+),\\s*([\\d.]+)(?:,\\s*([\\d.]+))?/);if(!m)return false;const [r,g,b]=[+m[1],+m[2],+m[3]],a=m[4]==null?1:+m[4];return a>0.85&&Math.max(r,g,b)-Math.min(r,g,b)>60};
  document.querySelectorAll('body *').forEach(e=>{if(!e.querySelector(':scope > svg, :scope > span > svg')||e.closest('svg'))return;const r=e.getBoundingClientRect();if(r.width<14||r.width>66||Math.abs(r.width-r.height)>2)return;
    const c=getComputedStyle(e);if(parseFloat(c.borderRadius)<4||!sat(c.backgroundColor))return;if(!vis(e))return;
    if(!/inset/.test(c.boxShadow))out.push((e.className||e.tagName)+'|'+(e.closest('[id]')||{}).id)});return out.slice(0,6)})()"""
WIDE="""(()=>{const out=[];const m=document.querySelector('#modal.show .modal-content');if(m){const x0=m.scrollLeft;m.scrollLeft=50;if(m.scrollLeft>0)out.push('modal scrolls x '+m.scrollWidth+'>'+m.clientWidth);m.scrollLeft=x0}
  const b=document.querySelector('#modal.show #modalBody');if(b)b.querySelectorAll('*').forEach(e=>{const r=e.getBoundingClientRect(),q=b.getBoundingClientRect();if(r.width>0&&r.right>q.right+2&&!e.closest('.n57-chips,.chips,.n60-qa,.n59-act,.n57-wk,[style*="overflow-x"],[style*="overflow:auto"]')&&getComputedStyle(e).position!=='absolute'&&(()=>{for(let x=e.parentElement;x&&x!==b;x=x.parentElement){if(getComputedStyle(x).overflowX!=='visible')return false}return true})())out.push((e.className||e.tagName).toString().slice(0,30)+' '+Math.round(r.right-q.right))});return out.slice(0,4)})()"""
CUT="""(()=>{const out=[],left=[];document.querySelectorAll('#summaryBox .sum-card:not(.sz-name):not(.sz-icon),#anTiles .sum-card').forEach(c=>{if(!c.offsetParent)return;const cr=c.getBoundingClientRect();
  ['.l','.v','.s'].forEach(k=>{const e=c.querySelector(k);if(!e)return;if(e.scrollWidth>e.clientWidth+2)out.push(k+':'+e.textContent.trim().slice(0,24));const r=e.getBoundingClientRect();if(r.right>cr.right+1)out.push(k+' out:'+e.textContent.trim().slice(0,24));
    if(e.textContent.trim()&&k!=='.v'){const rg=document.createRange();rg.selectNodeContents(e);const rr=rg.getBoundingClientRect();if(rr.left-cr.left>30)left.push(k+':'+e.textContent.trim().slice(0,20))}});
  if(!c.querySelector('.l .n62-gi'))out.push('no glass head:'+(c.dataset.id||''))});return [out.slice(0,6),left.slice(0,6)]})()"""
TOUCH="""([sel,x0,y0,dx,dy,keep])=>{const g=document.querySelector(sel);const mk=(x,y)=>new Touch({identifier:7,target:g,clientX:x,clientY:y});
  g.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,cancelable:true,touches:[mk(x0,y0)],changedTouches:[mk(x0,y0)]}));
  for(let k=1;k<=8;k++){const x=x0+dx*k/8,y=y0+dy*k/8;g.dispatchEvent(new TouchEvent('touchmove',{bubbles:true,cancelable:true,touches:[mk(x,y)],changedTouches:[mk(x,y)]}))}
  if(keep)return;g.dispatchEvent(new TouchEvent('touchend',{bubbles:true,cancelable:true,touches:[],changedTouches:[mk(x0+dx,y0+dy)]}));}"""
with sync_playwright() as pw:
    br=pw.chromium.launch(); p=br.new_context(viewport={'width':390,'height':844},has_touch=True).new_page()
    errs=[]; p.on('pageerror',lambda e: errs.append(str(e)[:200])); p.on('dialog',lambda x: x.dismiss())
    p.add_init_script(INIT); import _route; p.route('**/*',_route.handler(B,STUB))
    p.goto(B); p.wait_for_timeout(300)
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st)); localStorage.setItem('finance_family_me','m1')}", st)
    p.reload(); p.wait_for_timeout(1500); p.evaluate("MODAL_LOCK=false;closeModal()")
    for tab in ['home','money','stats','invest','journal']:
        p.evaluate(f"goView('{tab}')"); p.wait_for_timeout(350)
        for y in (0,700,1400,2100):
            p.evaluate(f"scrollTo(0,{y})"); p.wait_for_timeout(60)
            g=p.evaluate(GLASS)
            if g: R['glass']['tab:'+tab]=g
        c,l=p.evaluate(CUT)
        if c: R['cut']['tab:'+tab]=c
        if l: R['left']['tab:'+tab]=l
    p.evaluate("scrollTo(0,0)")
    for c in CALLS+['openExport()','openContractModal()']:
        try:
            p.evaluate("MODAL_LOCK=false;closeModal();closeSheet();try{closeDrawer()}catch(e){};try{anClose()}catch(e){};try{ovClose()}catch(e){}")
            p.evaluate(c); p.wait_for_timeout(260)
            g=p.evaluate(GLASS)
            if g: R['glass'][c]=g
            w=p.evaluate(WIDE)
            if w: R['wide'][c]=w
        except Exception as ex: R['glass'][c]='ERR '+str(ex)[:120]
    p.evaluate("MODAL_LOCK=false;closeModal();closeSheet();try{closeDrawer()}catch(e){};try{anClose()}catch(e){}")
    # тъмни плочки
    p.evaluate("n62SetTiles('black');goView('home')"); p.wait_for_timeout(200)
    R['black']=p.evaluate("[document.documentElement.dataset.tiles, getComputedStyle(document.querySelector('#summaryBox .sum-card')).backgroundImage.includes('gradient')]")
    p.evaluate("n62SetTiles('color')")
    # кръгът в Начало е цял
    R['ring']=p.evaluate("""(()=>{const h=document.querySelector('.n59-hh'),s=h.querySelector('svg.sp');if(!s)return [!h.querySelector('.n57-ring'),true];const r=s.getBoundingClientRect(),c=h.getBoundingClientRect(),vb=s.getAttribute('viewBox');return [!!vb, r.left>=c.left-1&&r.right<=c.right+1&&r.top>=c.top-1&&r.bottom<=c.bottom+1]})()""")
    # Дневник: превключвателят горе следва периода; ‹ › мести
    p.evaluate("goView('journal')"); p.wait_for_timeout(300)
    J={}
    for i,k in enumerate(['day','week','month','year']):
        p.evaluate(f"document.querySelectorAll('#n59jt .n57-seg button')[{i}].click()"); p.wait_for_timeout(250)
        J[k]=p.evaluate("[n57TxMode(), [...document.querySelectorAll('#n59jt .n57-seg button')].findIndex(b=>b.classList.contains('on')), document.querySelector('#n59jt .n62-navl')?.textContent.trim()]")
    p.evaluate("document.querySelectorAll('#n59jt .n57-seg button')[2].click()"); p.wait_for_timeout(200)
    a=p.evaluate("document.querySelector('#n59jt .n62-navl').textContent.trim()")
    R['txicons']=p.evaluate("[document.querySelectorAll('#transactionsList .tx-row .n62-tm').length, [...document.querySelectorAll('#transactionsList .tx-desc > span')].filter(x=>x.querySelector('.n59-i')&&!x.textContent.trim()).length]")
    p.evaluate("n62JStep(-1)"); p.wait_for_timeout(250)
    b=p.evaluate("[document.querySelector('#n59jt .n62-navl').textContent.trim(), n57TxMode()]")
    R['journal']=[J,a,b]
    # Отчет: Месец назад, Година, Избери
    p.evaluate("closeModal();openExport()"); p.wait_for_timeout(250)
    e0=p.evaluate("document.querySelector('.n57-paper b').textContent")
    p.evaluate("n62ExSet('step',-1)"); p.wait_for_timeout(200)
    e1=p.evaluate("[document.querySelector('.n57-paper b').textContent, n57ExRange()]")
    p.evaluate("n62ExSet('mode','custom');n62ExSet('f','2026-10-01');n62ExSet('t','2026-11-15')"); p.wait_for_timeout(200)
    e2=p.evaluate("[document.querySelector('.n57-paper b').textContent, n57ExRange(), n57ExName('pdf')]")
    p.evaluate("n62ExSet('mode','month')")
    R['report']=[e0,e1,e2]
    # договор: денят като мрежа
    p.evaluate("closeModal();openContractModal('k1')"); p.wait_for_timeout(300)
    R['days']=p.evaluate("(()=>{const d=document.querySelector('#modalBody .n60-days');return [getComputedStyle(d).display, d.querySelectorAll('button').length, d.scrollWidth<=d.clientWidth+1, d.getBoundingClientRect().width>250]})()")
    # прозорецът: надолу следва пръста и се затваря
    p.evaluate("closeModal();openExport()"); p.wait_for_timeout(300)
    p.evaluate(TOUCH,['#modal .modal-header',200,90,0,120,True]); p.wait_for_timeout(50)
    mid=p.evaluate("getComputedStyle(document.querySelector('#modal .modal-content')).transform")
    p.evaluate("(()=>{const g=document.querySelector('#modal .modal-header');const t=new Touch({identifier:7,target:g,clientX:200,clientY:300});g.dispatchEvent(new TouchEvent('touchend',{bubbles:true,cancelable:true,touches:[],changedTouches:[t]}))})()"); p.wait_for_timeout(400)
    R['modal down']=[mid, p.evaluate("modal.classList.contains('show')")]
    p.evaluate("openExport()"); p.wait_for_timeout(250)
    p.evaluate(TOUCH,['#modal .modal-header',200,90,0,40,False]); p.wait_for_timeout(400)
    R['modal small']=p.evaluate("[modal.classList.contains('show'), document.querySelector('#modal .modal-content').style.transform]")
    # назад от левия ръб: следва пръста
    p.evaluate("closeModal();openSettings()"); p.wait_for_timeout(250)
    p.evaluate("(()=>{const it=[...document.querySelectorAll('#modalBody [onclick]')].find(x=>/openThemeModal|openLangModal/.test(x.getAttribute('onclick')));it&&it.click()})()"); p.wait_for_timeout(300)
    hasBack=p.evaluate("!!MODAL_BACK")
    p.evaluate(TOUCH,['#modal .modal-content',12,400,160,0,True]); p.wait_for_timeout(50)
    bmid=p.evaluate("document.querySelector('#modal .modal-content').style.transform")
    p.evaluate("(()=>{const g=document.querySelector('#modal .modal-content');const t=new Touch({identifier:7,target:g,clientX:172,clientY:400});g.dispatchEvent(new TouchEvent('touchend',{bubbles:true,cancelable:true,touches:[],changedTouches:[t]}))})()"); p.wait_for_timeout(450)
    R['edge back']=[hasBack, bmid, p.evaluate("modalTitle.textContent")]
    # страничното меню: от ръба следва пръста
    p.evaluate("MODAL_LOCK=false;closeModal();goView('home')"); p.wait_for_timeout(250)
    p.evaluate(TOUCH,['.app',8,400,120,4,True]); p.wait_for_timeout(50)
    dmid=p.evaluate("document.querySelector('#drawer .dr-panel').style.transform")
    p.evaluate("(()=>{const g=document.querySelector('.app');const t=new Touch({identifier:7,target:g,clientX:128,clientY:404});g.dispatchEvent(new TouchEvent('touchend',{bubbles:true,cancelable:true,touches:[],changedTouches:[t]}))})()"); p.wait_for_timeout(400)
    o1=p.evaluate("document.getElementById('drawer').classList.contains('show')")
    p.evaluate(TOUCH,['#drawer .dr-panel',250,400,-200,0,False]); p.wait_for_timeout(400)
    o2=p.evaluate("document.getElementById('drawer').classList.contains('show')")
    R['drawer']=[dmid,o1,o2]
    # календарът отдолу: надолу затваря, нагоре разпъва
    p.evaluate("closeDrawer();openTxModal()"); p.wait_for_timeout(300)
    p.evaluate("(()=>{const i=document.querySelector('#modalBody input[type=date]');if(i)n60DateOpen(i)})()"); p.wait_for_timeout(300)
    ov=p.evaluate("(()=>{const o=document.querySelector('.n60-ov.on');return o?o.id:''})()")
    if ov:
        p.evaluate(TOUCH,[f'#{ov} .n60-grab',195,0,0,-200,False]); p.wait_for_timeout(300)
        up=p.evaluate(f"document.querySelector('#{ov} .n60-sheet').classList.contains('n62-full')")
        p.evaluate(TOUCH,[f'#{ov} .n60-grab',195,0,0,500,False]); p.wait_for_timeout(400)
        R['ov']=[ov,up,p.evaluate(f"document.getElementById('{ov}').classList.contains('on')")]
    else: R['ov']=['none']
    # Анализ: снимка отгоре
    p.evaluate("MODAL_LOCK=false;closeModal();goView('stats');anOpen('sec-cars')"); p.wait_for_timeout(400)
    R['hero']=p.evaluate("[!!document.querySelector('#anFull .n75-hd .n62-gi'), document.querySelector('#anFull .n75-hd b')?.textContent]")
    p.evaluate("anClose()")
    R['errs']=errs[:10]
    br.close()
print(json.dumps(R,ensure_ascii=False)[:4000])
assert not R['glass'], R['glass']
assert not R['wide'], R['wide']
assert not R['cut'], R['cut']
assert not R['left'], R['left']
assert R['black']==['black',True], R['black']
assert R['ring']==[True,True], R['ring']
J,a,b=R['journal']
assert all(J[k][0]==k and J[k][1]==i and J[k][2] for i,k in enumerate(['day','week','month','year'])), J
assert b[0]!=a and b[1]=='month', R['journal']
assert R['txicons'][0]>=3 and R['txicons'][1]==0, R['txicons']
e0,e1,e2=R['report']
assert e1[0]!=e0 and e1[1][0][5:7]!=e0, R['report']
assert e2[1]==['2026-10-01','2026-11-15'] and '2026-10-01_2026-11-15' in e2[2] and '01.10' in e2[0].replace('/','.'), R['report']
assert R['days'][0]=='grid' and R['days'][1]==31 and R['days'][2] and R['days'][3], R['days']
assert 'matrix' in R['modal down'][0] and R['modal down'][1] is False, R['modal down']
assert R['modal small'][0] is True, R['modal small']
assert R['edge back'][0] and 'translateX' in R['edge back'][1], R['edge back']
assert 'translateX' in R['drawer'][0] and R['drawer'][1] is True and R['drawer'][2] is False, R['drawer']
assert R['ov'][0]!='none' and R['ov'][1] is True and R['ov'][2] is False, R['ov']
assert R['hero'][0] and R['hero'][1], R['hero']
assert not R['errs'], R['errs']
print('OK t_b62')
