# 3.20: при зареждането се избира държава от пътя; първо любимите там, после станциите по целия път през нея; избраната мести зареждането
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

    LIST = lambda: J("[...document.querySelectorAll('#sl112 .gs110')].map(k=>[(k.querySelector('h4')||{}).textContent||'',...[...k.querySelectorAll('.n57-t b')].map(e=>e.textContent)])")
    CC = lambda: J("[...document.querySelectorAll('.cc120 button')].map(e=>(e.classList.contains('on')?'*':'')+e.textContent)")
    ALONG = lambda: J("FU.calls.filter(c=>c.action==='along')")
    def GO(back=False, tank=12):   # второто зареждане пада в Сърбия, Унгария е само транзит
        SET(60); J("()=>{for(const k in SC112)delete SC112[k];FU.one='';EX119='';const s=loadState();s.favst=s.favst.filter(f=>f.id!=='gF4');saveState(s)}"); FORM(); N('tank', str(tank)); J("calc112()"); w8(900)
        if back: J("()=>{const s=loadState(),r=s.trips[0].route;r.back=true;plan112(s,s.trips[0]);saveState(s)}")
        J("FU.calls=[]")
    GO(tank=40); k = KM(); assert J("loadState().trips[0].route.stops[1].cc") == 'RS', (k, RT()['stops']); SHOT('p1')
    # --- държавите по пътя, свети тази на зареждането; без докосване се търси само в участъка, както преди
    J("sts112('t',1)"); w8(500); assert CC() == ['Германия', 'Австрия', 'Унгария', '*Сърбия', 'България'], CC(); assert not any('Любими' in x[0] for x in LIST()), LIST(); n = len(ALONG()); SHOT('p2')
    # --- Унгария: първо любимите там, после станциите от целия път през нея, без сръбските
    J("[...document.querySelectorAll('.cc120 button')].find(e=>e.textContent==='Унгария').click()"); w8(500); assert CC()[2] == '*Унгария' and not any('*' in x for x in CC()[:2] + CC()[3:]), CC(); L = LIST(); assert L[0] == ['Любими в Унгария', 'OMV Győr', 'Shell Budapest', 'MOL Kecskemét', 'MOL Szeged'] and L[1][0] == 'По маршрута' and sorted(L[1][1:]) == ['Avia', 'Shell'], L; SHOT('p3')
    pts = [q for c in ALONG()[n:] for q in c['pts']]; assert 1 <= len(pts) <= 5 and all(J("p=>cc112(p)", q) == 'HU' for q in pts), pts
    assert KM()[1][2] == '' and KM()[1][0] == k[1][0]   # само гледане: планът не се пипа
    # --- избира: зареждането се мести в Унгария, следващото се смята от нея; списъкът остава на Унгария
    J("fav119('gF3')"); w8(300); q = KM(); assert q[1][2] == 'MOL Kecskemét' and near(q[1][0], 758, 2) and RT()['stops'][1]['cc'] == 'HU', q; J("open112('t')"); w8(250); SHOT('p4'); J("sts112('t',1)"); w8(500); assert CC()[2] == '*Унгария' and LIST()[0][0] == 'Любими в Унгария' and 'избрана' in TX() and 'NIS' not in TX(), (CC(), LIST())
    # --- и обратно в Сърбия; държава без любими: само станциите по пътя
    J("pick120('RS')"); w8(500); assert CC()[3] == '*Сърбия' and not any('Любими' in x[0] for x in LIST()) and 'NIS Petrol Ниш' in TX() and 'избрана' not in TX(), LIST(); J("one112('gF4')"); w8(300); assert KM()[1][2] == 'NIS Petrol Ниш' or KM()[2][2] == 'NIS Petrol Ниш', KM()
    # --- две бързи докосвания: остава последното
    GO(tank=40); J("sts112('t',1)"); w8(400); J("()=>{const o=window.webkit.messageHandlers.fuel.postMessage;window.webkit.messageHandlers.fuel.postMessage=async m=>{if(m.action==='along'&&m.src!=='at')await new Promise(r=>setTimeout(r,200));return o(m)};pick120('HU');pick120('AT')}"); w8(700); assert CC()[1] == '*Австрия' and LIST()[0] == ['Любими в Австрия', 'JET Linz'] and 'Avia' not in TX(), LIST()
    # --- записано зареждане: вече минатите държави ги няма
    GO(tank=40); J("man113('t',0)"); w8(200); J("()=>{Object.assign(F98.d,{sum:60,l:36,name:'OMV',full:false,wal:'w'});addS98()}"); w8(300); J("sts112('t',1)"); w8(500); c = CC(); assert 'Германия' not in c and '*' in ''.join(c) and 'Унгария' in ''.join(c), c
    # --- връщане: гледа се обратният път
    GO(back=True); i = J("(()=>{const r=loadState().trips[0].route;return r.stops.findIndex(q=>q.km>r.km)})()"); assert i > 0; J("i=>sts112('t',i)", i); w8(400); J("pick120('HU')"); w8(500); r = RT(); J("fav119('gF2')"); w8(400); z = [x for x in RT()['stops'] if x.get('st')]; assert len(z) == 1 and near(z[0]['km'], 2 * r['km'] - 547, 3), z
    # --- на път избраната държава не пречи
    GO(tank=40); J("sts112('t',1)"); w8(300); J("pick120('HU')"); w8(300); J("()=>{const s=loadState();s.trips[0].from='2027-01-05';s.trips[0].to='2027-01-20';s.trips[0].route.go=Date.now();saveState(s);FU.here=[45.2,20.0];go112('t',1)}"); w8(900); assert J("V112.cc") == '' and not J("!!document.querySelector('.cc120')")
    # --- три езика, тесен екран и голям шрифт
    for lg, h in (('de', 'Ungarn'), ('en', 'Hungary'), ('bg', 'Унгария')):
        J("l=>localStorage.setItem('finance_lang',l)", lg); p.reload(); w8(1300); J("()=>{MODAL_LOCK=false;closeModal();FU.keys={g:1};NB110.keys={g:true}}"); GO(tank=40)
        for W, Z in ((320, 100), (375, 110), (430, 140)):
            p.set_viewport_size({'width': W, 'height': 932}); ZOOM(Z); J("sts112('t',1)"); w8(400); J("pick120('HU')"); w8(450); assert '*' + h in CC(), CC()
            bad = J("()=>[...modalBody.querySelectorAll('.cc120 button,.k98,.n57-row,.pr')].filter(e=>e.offsetWidth&&(e.getBoundingClientRect().right>innerWidth+1||e.getBoundingClientRect().left<0||e.scrollWidth>e.clientWidth+2)).map(e=>e.className+':'+e.textContent.slice(0,40))"); assert not bad, (lg, W, Z, bad)
"""
exec(ns0['ns']['pre'] + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b123', 'MOCK': MOCK})
