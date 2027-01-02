# 3.19: резервоарът при колата; при зареждането най-горе са всичките любими от държавата; избраната остава и зарежданията се смятат от нея
import os, sys
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
src = open(os.path.join(T, 't_b115.py'), encoding='utf-8').read()
ns0 = {'__file__': os.path.join(T, 't_b115.py'), '__name__': 'x'}
exec(src[:src.index('\nprobe = ')], ns0)
# станциите са истински точки край пътя; „цената на една станция“ се пита с радиус 1 km
MOCK = ns0['MOCK'] + r"""
{const old=window.webkit.messageHandlers.fuel.postMessage,d=(a,b)=>Math.hypot((a[1]-b[1])*Math.cos(a[0]*Math.PI/180)*111.3,(a[0]-b[0])*111.2);
window.ST122=[['g1','Shell','Cegléd',47.17,19.42,631],['gF3','MOL Kecskemét','Kecskemét',46.905,19.712,624],['g3','Avia','Kiskunfélegyháza',46.72,19.77,0],['gF2','OMV Győr','Győr',47.692,17.63,634],['gF4','NIS Petrol Ниш','Niš',43.335,21.93,722]];
window.webkit.messageHandlers.fuel.postMessage=async m=>{if(m.action!=='along')return old(m);window.FU.calls.push(m);if(m.r===1)await new Promise(r=>setTimeout(r,150));if(window.FU.one&&m.r===1)throw new Error(window.FU.one);return{at:Date.now(),part:false,gLeft:27,list:ST122.filter(s=>m.pts.some(p=>d(p,[s[3],s[4]])<=m.r)).map(s=>({id:s[0],name:s[1],addr:s[2],city:s[2],lat:s[3],lng:s[4],open:true,cur:'HUF',...(s[5]?{[m.fuel]:s[5],upd:{[m.fuel]:Date.now()-36e5}}:{})}))}}}
"""
probe = r"""
    import datetime
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812}); SH = os.environ.get('SHOTS')
    p.clock.set_system_time(datetime.datetime(2027, 1, 5, 14, 20))
    ZOOM = lambda z: J("z=>{const a=a11yGet();a.zoom=z;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()}", z)
    J("()=>{MODAL_LOCK=false;closeModal();window.confirm=()=>true;FU.keys={g:1};NB110.keys={g:true};localStorage.setItem('finance_fx',JSON.stringify({rates:{HUF:380,RON:5.1,TRY:50,USD:1.1},at:Date.now()}))}"); ZOOM(110)
    TX = lambda q='#modalBody': J("q=>(document.querySelector(q)?.textContent||'').replace(/\\s+/g,' ')", q)
    TOAST = lambda: J("document.getElementById('toast')?.textContent||''"); RT = lambda: J("loadState().trips[0].route"); CAR = lambda: J("loadState().cars[0]")
    def SHOT(n):
        if SH: J("document.getElementById('toast')?.classList.remove('show')"); w8(450); p.screenshot(path=f'{SH}/{n}.png')
    def SET(tank=None, fuel='diesel', liters=(48, 32)):
        J('''([tk,fu,L])=>{const s=loadState();s.pockets=[];s.contracts=[];s.reminders=[];s.carParts=[];s.planned=[];s.wallets=[{id:'w',name:'Сметка',icon:'🏦',balance:900}];s.cars=[{id:'c',make:'VW',model:'Golf',fuel:fu,...(tk?{tank:tk}:{})}];s.defCar='c';s.trips=[{id:'t',name:'България, лято',from:'2027-08-01',to:'2027-08-20',car:'c',budget:1500,color:'#14B8A6',icon:'🚗'}];
         s.transactions=L.map((l,i)=>({id:'f'+i,type:'expense',category:'car',walletId:'w',tags:[],date:'2026-12-1'+i,amount:l*1.6,car:{id:'c',kind:'fuel',km:91000+Math.round(i*l/.065),liters:l,full:true}}));
         s.favst=[['gF1','JET Linz',48.33,14.28],['gF2','OMV Győr',47.692,17.63],['gF5','Shell Budapest',47.46,18.97],['gF3','MOL Kecskemét',46.905,19.712],['gF6','MOL Szeged',46.27,20.09],['gF4','NIS Petrol Ниш',43.335,21.93]].map(f=>({id:f[0],name:f[1],lat:f[2],lng:f[3]}));saveState(s);render();F112=null}''', [tank, fuel, list(liters)])
    def FORM(): J("open112('t')"); w8(200); J("how113('city')"); J("()=>{F112.cities=['Мюнхен','Виена','Белград','София'].map(n=>({n}));draw112();live113(F112)}"); w8(300)
    N = lambda k, v: J("([k,v])=>{modalBody.querySelector('[data-n='+k+']').value=v}", [k, v])
    near = lambda a, b, d=.6: abs(a - b) <= d
    KM = lambda: [(round(x['km']), round(x['l'], 1), (x.get('st') or {}).get('name', '')) for x in RT()['stops']]

    # --- колата: полето, запис, изтриване, електрическа
    SET(); J("openAreaForm('car','c')"); w8(250); assert 'Резервоар, пълен' in TX() and J("afTank.value") == '' and J("afTankF.offsetHeight") > 0
    J("()=>{afTank.value='50,5';saveAreaEnt('car','c')}"); w8(100); assert CAR()['tank'] == 50.5 and CAR()['make'] == 'VW' and CAR()['fuel'] == 'diesel', CAR()
    J("openAreaForm('car','c')"); w8(250); assert J("afTank.value") == '50,5'; SHOT('a1'); J("()=>{afFuel.value='ev';afFuel.dispatchEvent(new Event('change',{bubbles:true}))}"); assert J("afTankF.offsetHeight") == 0; J("()=>{afFuel.value='diesel';afFuel.dispatchEvent(new Event('change',{bubbles:true}));afTank.value='';saveAreaEnt('car','c')}"); w8(100); assert 'tank' not in CAR()

    # --- маршрутът без записан резервоар: пита веднъж, пише с какво смята
    SET(); FORM(); t = TX(); assert 'Колко побира резервоарът?' in t and 'смятам с 48 л, най-голямото ти зареждане' in t and J("modalBody.querySelector('[data-n=tank]').value") == '', t; SHOT('a2')
    J("calc112()"); w8(100); assert 'Колко литра има' in TOAST() and not RT()
    N('tank', '20'); J("calc112()"); w8(900); assert RT()['stops'] and 'tank' not in CAR() and near(RT()['stops'][0]['l'] + 20 - RT()['stops'][0]['km'] * .065, 48, .2), KM()   # празно: смята с най-голямото зареждане, както преди
    SET(); FORM(); N('tank', '60'); N('full', '50'); J("calc112()"); w8(100); assert 'Резервоарът побира 50 л, написал си 60' in TOAST() and not RT() and 'tank' not in CAR()
    N('tank', '20'); J("calc112()"); w8(900); assert CAR()['tank'] == 50 and RT(), CAR(); J("form112('t')"); w8(300); t = TX(); assert 'от 50 л' in t and 'Колко побира' not in t and not J("!!modalBody.querySelector('[data-n=full]')"), t; SHOT('a3')
    SET(fuel='ev'); FORM(); assert 'Колко побира' not in TX()

    # --- сметката с 50 л
    def READY3(): SET(50); J("()=>{for(const k in SC112)delete SC112[k];FU.calls=[];FU.one='';EX119=''}"); FORM(); N('tank', '20'); J("calc112()"); w8(900)
    READY3(); k = KM(); assert len(k) == 3 and near(k[0][1], 40.4) and near(k[1][0], 723, 2) and near(k[1][1], 36.5), k; SHOT('b1')
    # --- зареждането в Унгария: най-горе всичките ми любими там, другите отдолу
    J("sts112('t',1)"); w8(500); t = TX(); i = [t.index(x) for x in ('Любими в Унгария', 'OMV Győr', 'Shell Budapest', 'MOL Kecskemét', 'MOL Szeged', 'По маршрута', 'Avia')]; assert i == sorted(i) and 'JET Linz' not in t and 'NIS' not in t and t.count('MOL Kecskemét') == 1 and 'средна' in t and 'най-близка' in t and 'Заредих другаде' in t and 'Следващо зареждане' in t, t; SHOT('b2')
    # --- избрана извън участъка: смята се от нея, цената идва след това
    J("fav119('gF2')"); assert 'Търся цената' in TX() and 'средна' in TX(), TX(); w8(400); t = TX(); assert 'Избрана за маршрута' in t and 'Търся' not in t and '1,668' in t and '41,8' in t, t; SHOT('b3')
    k = KM(); assert near(k[1][0], 547, 2) and k[1][2] == 'OMV Győr' and near(k[1][1], 25.1) and near(k[2][0], 1109, 3) and near(k[2][1], 16.1) and near(RT()['stops'][1]['p'], 634 / 380, .001), k
    one = [c for c in J("FU.calls.filter(c=>c.action==='along')") if c['r'] == 1]; assert len(one) == 1 and len(one[0]['pts']) == 1, one
    J("open112('t')"); w8(200); assert 'OMV Győr' in TX() and 'не стигаш' not in TX(); SHOT('b4'); J("sts112('t',1)"); w8(500); t = TX(); assert t.index('OMV Győr') < t.index('избрана') < t.index('Shell Budapest'), t
    # --- няма връзка за цената: пак е избрана, със средната
    READY3(); J("FU.one='net|'"); J("sts112('t',1)"); w8(500); J("fav119('gF5')"); w8(300); t = TX(); assert 'средна' in t and 'Търся' not in t and KM()[1][2] == 'Shell Budapest' and RT()['stops'][1]['st']['p'] is None and RT()['stops'][1]['p'] > 1, t
    # --- не стига направо: едно зареждане преди нея, с един ред; изборът остава
    READY3(); J("sts112('t',1)"); w8(500); J("fav119('gF6')"); w8(400); t = TX(); k = KM(); assert k[2][2] == 'MOL Szeged' and near(k[1][0], 723, 2) and k[1][2] == '' and 'До MOL Szeged не стигаш направо, сложих зареждане преди нея, на km 723' in t, (k, t); SHOT('b5'); J("open112('t')"); w8(200); assert 'не стигаш направо' in TX(); SHOT('b6')
    # --- следващата избрана остава, като сменя по-ранна; изтеглят се литрите
    READY3(); J("sts112('t',2)"); w8(500); assert 'Любими в Сърбия' in TX(); J("fav119('gF4')"); w8(400); assert KM()[2][2] == 'NIS Petrol Ниш'; J("sts112('t',1)"); w8(500); J("fav119('gF3')"); w8(300); k = KM(); assert [x[2] for x in k] == ['', 'MOL Kecskemét', 'NIS Petrol Ниш'] and near(k[1][1], 38.8), k; SHOT('b7')
    J("()=>{const s=loadState();s.trips[0].route.tank=30;plan112(s,s.trips[0]);saveState(s)}"); assert [x[2] for x in KM() if x[2]] == ['MOL Kecskemét', 'NIS Petrol Ниш'], KM()
    # --- записано зареждане с други литри: избраните по-нататък остават, смята се от истинските
    READY3(); J("sts112('t',1)"); w8(500); J("fav119('gF2')"); w8(400); J("man113('t',0)"); w8(200); J("()=>{Object.assign(F98.d,{sum:60,l:36,name:'OMV Линц',full:false,wal:'w'});addS98()}"); w8(300); k = KM(); assert k[0][1] == 36 and RT()['stops'][0]['tx'] and k[1][2] == 'OMV Győr' and near(k[1][1], 50 - (20 + 36 - 547 * .065), .6), k
    assert J("loadState().wallets[0].balance") == 840
    # --- на път: избраната не се сменя с най-близката
    J("()=>{const s=loadState();s.trips[0].from='2027-01-05';s.trips[0].to='2027-01-20';s.trips[0].route.go=Date.now();saveState(s);FU.here=[48.2,14.25];go112('t',1)}"); w8(900); assert KM()[1][2] == 'OMV Győr' and J("FU.go.stops.map(x=>x.name)")[0] == 'OMV Győr', KM(); SHOT('b8')
    # --- отиване и връщане: на връщане станцията е на обратния път
    READY3(); J("()=>{const s=loadState(),r=s.trips[0].route;r.back=true;r.tank=12;plan112(s,s.trips[0]);saveState(s)}"); i = J("(()=>{const r=loadState().trips[0].route;return r.stops.findIndex(q=>q.km>r.km&&q.cc==='HU')})()"); assert i > 0; J("i=>sts112('t',i)", i); w8(500); J("fav119('gF2')"); w8(400); r = RT(); q = [x for x in r['stops'] if x.get('st')]; assert len(q) == 1 and near(q[0]['km'], 2 * r['km'] - 547, 3), (r['km'], q)
    # --- трите езика, голям шрифт: нищо не излиза встрани
    for lg, h, a in (('de', 'Favoriten: Ungarn', 'Tank, voll'), ('en', 'Favourites: Hungary', 'Tank, full'), ('bg', 'Любими в Унгария', 'Резервоар, пълен')):
        J("l=>localStorage.setItem('finance_lang',l)", lg); p.reload(); w8(1300); J("()=>{MODAL_LOCK=false;closeModal();FU.keys={g:1};NB110.keys={g:true}}"); READY3()
        for W, Z in ((320, 100), (375, 110), (430, 140)):
            p.set_viewport_size({'width': W, 'height': 932}); ZOOM(Z)
            for js, x in (("sts112('t',1)", h), ("fav119('gF6')", 'MOL Szeged'), ("open112('t')", 'MOL Szeged'), ("openAreaForm('car','c')", a)):
                J(js); w8(450); t = TX(); assert x in t or x in TX('#modal'), (lg, x, t)
                bad = J('''()=>[...modalBody.querySelectorAll('.k98,.wr98,.n57-row:not(.one),.pr,.field,.f98,.tk119 em')].filter(e=>e.offsetWidth&&(e.getBoundingClientRect().right>innerWidth+1||e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).overflow!=='hidden')).map(e=>e.className+':'+e.textContent.slice(0,40))'''); assert not bad, (lg, W, Z, js, bad)
"""
exec(ns0['ns']['pre'] + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b122', 'MOCK': MOCK})
