# 3.21, 3.22: целият маршрут в навигацията: Apple и Google взимат всички точки, TomTom пътя до края и станциите една по една
import os, sys
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
src = open(os.path.join(T, 't_b123.py'), encoding='utf-8').read()
ns0 = {'__file__': os.path.join(T, 't_b123.py'), '__name__': 'x'}
exec(src[:src.index('\nprobe = ')], ns0)
MOCK = ns0['MOCK'] + r"""
{const old=window.webkit.messageHandlers.fuel.postMessage;window.NAV=[];window.NOK={};window.webkit.messageHandlers.fuel.postMessage=async m=>{if(m.action!=='nav')return old(m);NAV.push(m);return{ok:!NOK[m.app]}}}
"""
probe = src[src.index('\nprobe = r"""') + 13:src.index("    LIST = lambda")] + r"""
    near2 = lambda a, b: abs(a[0] - b[0]) < .02 and abs(a[1] - b[1]) < .02
    BTN = lambda t: J("t=>{const e=[...document.querySelectorAll('#modalBody button')].find(x=>x.textContent.replace(/\\s+/g,' ').trim().startsWith(t));if(!e)throw new Error('няма '+t);e.click()}", t)
    LAST = lambda: J("NAV.at(-1)"); NN = lambda: J("NAV.length"); PTS = lambda: J("pts121(loadState().trips[0].route).map(x=>[x.t,x.n,Math.round(x.km)])")
    def CITY(tank=40):
        SET(60); J("()=>{for(const k in SC112)delete SC112[k];FU.one='';EX119='';NAV.length=0;NOK={}}"); FORM(); N('tank', str(tank)); J("calc112()"); w8(900)
    def WAY(n, tank=40):
        SET(60); J("()=>{for(const k in SC112)delete SC112[k];EX119='';NAV.length=0;NOK={};open112('t')}"); w8(250); J("how113('map')"); w8(150); J("()=>{F112.cities=[{n:'Schwendi',lat:48.17,lng:9.97},{n:'София',lat:42.7,lng:23.32}];draw112();live113(F112)}"); w8(300); N('tank', str(tank)); J("calc112()"); w8(900); J("n=>document.querySelectorAll('.wy113')[n].click()", n); w8(200); J("take113()"); w8(600)
    def PICK(i, cc, f): J("([i,cc])=>sts112('t',i,0,cc)", [i, cc]); w8(400); J("f=>fav119(f)", f); w8(400)
    def CLIP(): return J("(()=>{const m=document.querySelector('#modal .modal-content'),R=m.getBoundingClientRect().right;return [...modalBody.querySelectorAll('.x98 *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('svg')&&(r.right>R+1||(/^(BUTTON|B|SPAN)$/.test(e.tagName)&&e.scrollWidth>e.clientWidth+2&&e.clientWidth))}).map(e=>e.tagName+':'+e.textContent.slice(0,40))})()")

    # --- през градове: бутонът вече го има; градовете и станцията са по реда на пътя, без избрана станция е само точка
    CITY(); t = TX(); assert 'Отвори в навигация' in t and 'Промени маршрута' in t and 'Изтрий маршрута' in t; BTN('Отвори в навигация'); w8(200); P = PTS(); assert [x[1] for x in P if x[0] == 'c'] == ['Мюнхен', 'Виена', 'Белград', 'София'] and [x[2] for x in P] == sorted(x[2] for x in P) and sum(x[0] == 'x' for x in P) == len(RT()['stops']) and not any(x[0] == 'v' for x in P), P; assert 'няма избрана станция, само точка на пътя' in TX(); SHOT('c1')
    PICK(1, 'HU', 'gF3'); J("nav121('t')"); w8(200); P = PTS(); assert [x[1] for x in P if x[0] != 'x'] == ['Мюнхен', 'Виена', 'MOL Kecskemét', 'Белград', 'София'], P
    # --- Apple: всички точки наведнъж, с координатите на самата станция; данните не се пипат
    b = J("localStorage.getItem('finance_data')||JSON.stringify(loadState())"); BTN('AApple Карти'); w8(200); m = LAST(); assert m['app'] == 'a' and near2(m['to'], [42.7, 23.32]) and near2(m['from'], [48.137, 11.575]) and len(m['via']) == len(P) - 2 and [46.905, 19.712] in m['via'] and 'pids' not in m, m; assert f"всички {len(P)} точки наведнъж" in TX()
    BTN('GGoogle Maps'); w8(200); m = LAST(); assert m['app'] == 'g' and len(m['via']) == len(P) - 2, m; assert J("localStorage.getItem('finance_data')||JSON.stringify(loadState())") == b
    # Google: най-много 9 междинни, станциите остават; номерата отиват само ако ги имат всички
    assert J("go121([0,...Array.from({length:14},(_,i)=>({t:i%3?'c':'s'})),0],'g').map(x=>x.t)").count('s') == 5 and J("go121([0,...Array.from({length:14},(_,i)=>({t:i%3?'c':'s'})),0],'g').length") == 9
    # --- TomTom GO: пътят до края и първата точка в клипборда; следващите с докосване, без да се пуска нов път
    BTN('TTomTom GO'); w8(250); m = LAST(); assert m['app'] == 'go' and near2(m['to'], [42.7, 23.32]) and m['copy'] == '48.20000, 16.37000' and 'via' not in m, m; t = TX(); assert 'Пътят в TomTom GO' in t and 'До София' in t and 'Точките по ред' in t and t.count('копирана') == 1 and t.count('Копирай') == 2 and 'Добавяне към текущия маршрут' in t and 'без избрана станция' in t, t; SHOT('c2')
    J("cp121(1)"); w8(200); m = LAST(); assert m == {'action': 'nav', 'app': 'copy', 'copy': '46.90500, 19.71200'} and 'Мини в TomTom GO' in TOAST(), m; assert TX().count('копирана') == 2 and J("document.querySelector('.cp121.on').closest('button').textContent").startswith('Белград') or 'Белград' in J("document.querySelector('.cp121.on').closest('button').textContent")
    J("modalBackBtn.click()"); w8(250); assert 'Отвори в' in TX() and 'Google Maps' in TX()
    # --- безплатният: само копира, приложението не се сменя
    BTN('TTomTomбезплатният'); w8(250); m = LAST(); assert m['app'] == 'fr' and m['copy'] and near2(m['to'], [42.7, 23.32]), m; assert 'Лупата' in TX() and 'Плюсът до станцията' in TX(); J("cp121(1)"); w8(200); assert LAST() == {'action': 'nav', 'app': 'copy', 'copy': '46.90500, 19.71200'} and 'Мини в TomTom' in TOAST()
    # --- няма го на телефона: казва го и се връща при избора
    J("NOK={go:1}"); J("tt121('t','go')"); w8(300); assert 'TomTom GO не се отвори' in TOAST() and 'Google Maps' in TX(); J("NOK={}")
    # --- 3.22: от карта през Румъния: Надлак, Дробета, Калафат и Видин по реда им, на самия път; през Сърбия ги няма
    J('''()=>{const W=FU.W,K=(a,b)=>Math.hypot((b[1]-a[1])*Math.cos((a[0]+b[0])/2*Math.PI/180)*111.32,(b[0]-a[0])*111.2),enc=P=>{let a=0,b=0,o='';const p=v=>{v=v<0?~(v<<1):v<<1;while(v>=32){o+=String.fromCharCode((32|(v&31))+63);v>>=5}o+=String.fromCharCode(v+63)};for(const q of P){const x=Math.round(q[0]*1e5),y=Math.round(q[1]*1e5);p(x-a);p(y-b);a=x;b=y}return o};
      window.ROAD=[[48.137,11.575],[48.2,14.25],[48.2,16.37],[47.69,17.6],[47.5,19.05],[46.25,20.15],[46.2,20.70],[46.17,21.3],[45.75,21.2],[45.4,22.2],[44.7,22.4],[44.64,22.64],[44.62,22.70],[44.3,23.05],[44.02,22.95],[44.0,22.94],[43.985,22.86],[43.6,22.7],[43.2,23.5]];
      FU.W=m=>{const L=W(m);if(L[2]){const P=[m.a,...ROAD,m.b];let d=0;for(let i=1;i<P.length;i++)d+=K(P[i-1],P[i]);L[2]={...L[2],km:d*1.12,line:enc(P)}}return L}}''')
    V = lambda: [x[1] for x in PTS() if x[0] == 'v']; RO4 = ['Надлак', 'Дробета-Турну Северин', 'Калафат', 'Видин']
    WAY(2); P = PTS(); assert V() == RO4 and [x[2] for x in P] == sorted(x[2] for x in P), P; J("nav121('t')"); w8(200); t = TX(); assert 'През Румъния' not in t and 'Дробета-Турну Северин' in t, t; SHOT('r1'); J("tt121('t','go')"); w8(250); SHOT('r2'); assert 'Точките по ред' in TX()
    O = J("(()=>{const r=loadState().trips[0].route;return pts121(r).filter(x=>x.t==='v').map(x=>near112(r,[x.lat,x.lng]).d)})()"); assert max(O) < .05, O   # на пътя, не в центъра
    J("all121('t','a')"); w8(150); assert len(LAST()['via']) == len(P) - 2
    # станция или град на същото място: не се повтаря
    J("()=>{const s=loadState(),r=s.trips[0].route,q=r.stops[0];Object.assign(q,{km:pts121(r).find(x=>x.n==='Видин').km,cc:'BG',st:{id:'v',name:'Лукойл Видин',lat:43.991,lng:22.873,km:pts121(r).find(x=>x.n==='Видин').km,p:1.3}});saveState(s)}"); assert V() == RO4[:3], PTS()
    # обратно по същия път: наобратно; Надлак е градът, защото линията на магистралата е за другата посока
    WAY(2); J("()=>{const s=loadState(),r=s.trips[0].route;r.back=true;plan112(s,s.trips[0]);r.go=Date.now();r.pos=Math.round(r.km);saveState(s)}"); assert V() == RO4[::-1], PTS(); assert J("(()=>{const x=pts121(loadState().trips[0].route).find(x=>x.n==='Надлак');return [x.lat,x.lng]})()") == [46.1667, 20.75]
    # на път след Дробета остават само следващите
    WAY(2); J("()=>{const s=loadState(),r=s.trips[0].route;r.go=Date.now();r.pos=Math.round(pts121({...r,go:0}).find(x=>x.n.startsWith('Дробета')).km)+20;saveState(s)}"); assert V() == RO4[2:], PTS()
    # през Русе: Гюргево и Русе; другаде през Румъния: една точка по средата, както досега
    J("()=>{ROAD.splice(7,12,[46.17,21.3],[45.8,24.1],[44.43,26.10],[43.91,25.98],[43.885,26.01],[43.85,26.0],[43.2,25.6])}"); WAY(2); assert V() == ['Надлак', 'Гюргево', 'Русе'], PTS()
    J("()=>{ROAD.splice(5,99,[47.5,21.5],[46.77,23.6],[45.0,23.9],[43.75,23.95],[43.2,23.6])}"); WAY(2); J("()=>{const s=loadState(),r=s.trips[0].route;r.stops=r.stops.filter(q=>q.cc!=='RO');saveState(s)}"); assert V() == ['Румъния'] and J("(()=>{const r=loadState().trips[0].route,v=pts121(r).find(x=>x.t==='v');return cc112([v.lat,v.lng])})()") == 'RO', PTS(); J("nav121('t')"); w8(150); assert 'През Румъния' in TX()
    WAY(0); assert not any(x[0] == 'v' for x in PTS()), PTS()
    # --- на път: от мястото ти, само каквото е напред; записаното зареждане го няма
    CITY(); J("()=>{const s=loadState();s.trips[0].from='2027-01-05';s.trips[0].to='2027-01-20';s.trips[0].route.go=Date.now();saveState(s);FU.here=[47.69,17.6];go112('t',1)}"); w8(1200); assert 'Отвори в навигация' in TX() and 'Заредих другаде' in TX() and 'Пристигнах' in TX(), TX(); BTN('Отвори в навигация'); w8(200); P = PTS(); assert P[0][1] == 'Моето място' and 'Виена' not in [x[1] for x in P] and P[-1][1] == 'София' and 'Белград' in [x[1] for x in P], P; SHOT('g1'); BTN('AApple Карти'); w8(150); assert 'from' not in LAST()
    J("modalBackBtn.click()"); w8(500); assert 'Пауза' in TX()
    # --- и обратно: преди тръгване само натам; след стигането само обратният път
    CITY(12); J("()=>{const s=loadState(),r=s.trips[0].route;r.back=true;plan112(s,s.trips[0]);saveState(s)}"); P = PTS(); k = RT()['km']; assert P[0][1] == 'Мюнхен' and P[-1][1] == 'София' and all(x[2] <= k + 1 for x in P), P
    J("()=>{const s=loadState(),r=s.trips[0].route;r.go=Date.now();r.pos=Math.round(r.km);saveState(s)}"); P = PTS(); assert P[0][1] == 'Моето място' and [x[1] for x in P if x[0] == 'c'][1:] == ['Белград', 'Виена', 'Мюнхен'] and [x[2] for x in P] == sorted(x[2] for x in P), P
    # --- „Път дотам“: TomTom GO е първи; „Покажи в карти“ е както преди
    J("()=>{maps114({lat:48.2,lng:9.8,id:'x'},'JET')}"); w8(300); O = J("[...document.querySelectorAll('#n61sl [data-i]')].map(b=>b.textContent)"); assert O == ['TomTom GO', 'Google Maps', 'Apple Карти'], O; J("document.querySelector('#n61sl [data-i]').click()"); w8(200); assert LAST() == {'action': 'nav', 'app': 'go', 'to': [48.2, 9.8]}, LAST()
    J("()=>{maps114({lat:48.2,lng:9.8,id:'x'},'JET',1)}"); w8(300); assert J("[...document.querySelectorAll('#n61sl [data-i]')].map(b=>b.textContent)") == ['Google Maps', 'Apple Карти']; J("document.getElementById('n61sl').classList.remove('on')")
    # --- три езика, тесни екрани, голям шрифт; дълги имена
    for lg in ('de', 'en', 'bg'):
        J("l=>localStorage.setItem('finance_lang',l)", lg); p.reload(); w8(1300); J("()=>{MODAL_LOCK=false;closeModal();FU.keys={g:1};NB110.keys={g:true}}"); CITY(); PICK(1, 'HU', 'gF3'); J("()=>{const s=loadState();s.trips[0].route.stops.find(q=>q.st).st.name='OMV Tankstelle Mosonmagyaróvár Autobahn M1 Nord';saveState(s)}")
        for W, Z in ((375, 110), (430, 110), (375, 140), (320, 100)):
            p.set_viewport_size({'width': W, 'height': 812}); ZOOM(Z)
            for v in ("nav121('t')", "tt121('t','go')", "tt121('t','fr')"): J("()=>{" + v + "}"); w8(200); b = CLIP(); assert not b, (lg, W, Z, v, b[:5])
        p.set_viewport_size({'width': 375, 'height': 812}); ZOOM(110)
"""
exec(ns0['ns0']['ns']['pre'] + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b124', 'MOCK': MOCK})
