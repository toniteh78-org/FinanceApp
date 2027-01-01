# 3.13: прозорецът на маршрута стои, градът се отбелязва, км, заредих другаде, винетки натам и на връщане с дати и известия, изтриване, нови цени
import json, os, sys
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
src = open(os.path.join(T, 't_b110.py'), encoding='utf-8').read()
ns = {'__file__': os.path.join(T, 't_b110.py'), '__name__': 'x'}
exec(src[:src.index('probe = r"""')], ns)
root = os.path.join(T, '..'); D = json.load(open(os.path.join(root, 'data', 'tolls.json'), encoding='utf-8')); H = open(os.path.join(root, 'FinanceApp', 'Web', 'index.html'), encoding='utf-8').read()
assert json.dumps(D, ensure_ascii=False, separators=(',', ':')) in H, 'data/tolls.json и вграденият файл са различни'
assert len({r['id'] for r in D['roads']}) == len(D['roads'])
# телефонът: градове → линия; станции край пътя; сменя цената, когато му кажем
R12 = r"""
{const G={'Мюнхен':[48.137,11.575],'Виена':[48.2,16.37],'Белград':[44.80,20.45],'София':[42.70,23.32],'Истанбул':[41.02,28.95],'Измир':[38.42,27.14],'Щутгарт':[48.78,9.18],'Видин':[43.99,22.87],'Крайова':[44.32,23.8],'Русе':[43.85,25.97],'Букурещ':[44.43,26.10],'Загреб':[45.80,15.95],'Сплит':[43.52,16.45]};
const V={'Мюнхен>Виена':[[47.86,12.1],[47.8,13.0],[48.2,14.25],[48.2,15.6]],'Виена>Белград':[[47.95,17.1],[47.69,17.6],[47.45,19.05],[46.9,19.7],[46.25,20.05],[46.1,19.75],[45.806,19.689],[45.25,19.9],[45.03,20.13]],'Белград>София':[[44.421,21.064],[43.568,21.682],[43.32,21.95],[43.18,22.58],[42.9,23.0]],'София>Истанбул':[[42.15,24.7],[41.75,26.3],[41.39,27.37],[41.2,28.4]],'Истанбул>Измир':[[41.004,28.995],[40.85,29.3],[40.755,29.516],[40.2,29.0],[39.72,27.97]],'Крайова>Видин':[[44.0,22.945]],'Русе>Букурещ':[[43.89,26.005]],'Букурещ>Русе':[[43.89,26.005]],'Виена>Букурещ':[[47.5,19.05],[46.2,21.3],[45.3,24.3]],'Русе>Истанбул':[[43.0,26.5],[41.75,26.3],[41.39,27.37]],'Щутгарт>Мюнхен':[[48.4,10.0]],'Мюнхен>Загреб':[[47.8,13.0],[47.17,13.45],[46.6,13.85],[46.466,14.009],[46.05,14.5]],'Загреб>Сплит':[[45.263,15.275],[44.097,15.481],[43.811,15.919]]};
const enc=P=>{let a=0,b=0,o='';const p=v=>{v=v<0?~(v<<1):v<<1;while(v>=32){o+=String.fromCharCode((32|(v&31))+63);v>>=5}o+=String.fromCharCode(v+63)};for(const q of P){const x=Math.round(q[0]*1e5),y=Math.round(q[1]*1e5);p(x-a);p(y-b);a=x;b=y}return o};
const km=(a,b)=>Math.hypot((b[1]-a[1])*Math.cos((a[0]+b[0])/2*Math.PI/180)*111.32,(b[0]-a[0])*111.2);
const old=window.webkit.messageHandlers.fuel.postMessage;Object.assign(window.FU,{price:0,go:null,here:[48.137,11.575],tolls:null,bad:''});
window.webkit.messageHandlers.fuel.postMessage=async m=>{const F=window.FU;
 if(['find','plan','names','along','where','tolls','roadStart','roadStop'].includes(m.action))F.calls.push(m);
 if(m.action==='plan'){if(F.bad)throw new Error(F.bad);const C=m.cities.map(c=>{const g=G[c.n];if(!g)throw new Error('city|'+c.n);return{n:c.n,lat:g[0],lng:g[1],sub:''}}),legs=[],lines=[];for(let i=1;i<C.length;i++){const a=C[i-1],b=C[i],P=[[a.lat,a.lng],...(V[a.n+'>'+b.n]||[]),[b.lat,b.lng]],Q=[];let L=0;for(let j=1;j<P.length;j++){const n=Math.ceil(km(P[j-1],P[j])/2);L+=km(P[j-1],P[j]);for(let k=0;k<n;k++)Q.push([P[j-1][0]+(P[j][0]-P[j-1][0])*k/n,P[j-1][1]+(P[j][1]-P[j-1][1])*k/n])}Q.push(P.at(-1));legs.push(L*1.12);lines.push(enc(Q))}return{cities:C,legs,lines}}
 if(m.action==='find'){if(F.bad)throw new Error(F.bad);const g=G[m.n];if(!g)throw new Error('city|'+m.n);return{n:m.n,lat:g[0],lng:g[1],sub:'',cc:({'Мюнхен':'DE','Щутгарт':'DE','Виена':'AT','Белград':'RS','София':'BG','Загреб':'HR','Сплит':'HR','Видин':'BG','Русе':'BG','Крайова':'RO','Букурещ':'RO'})[m.n]||'TR'}}
 if(m.action==='names')return{names:m.pts.map((_,i)=>['Дьор','Белград','Пловдив'][i]||'')};
 if(m.action==='along'){if(!F.keys.g&&m.src==='g')throw new Error('auth|');if(m.src==='at')return{list:[],at:Date.now(),part:false};const at=Date.now(),L=[],c=m.pts[Math.floor(m.pts.length/2)];
  const S=[['MOL','Дьор',.004,619+F.price,0],['OMV','Дьор',.012,624,2],['Shell','Татабаня',.02,610,80],['Далечна','Нищо',.2,500,0]];S.forEach(([n,t,d,p,h],i)=>L.push({id:m.src+i,name:n,addr:'M1',city:t,lat:c[0]+d,lng:c[1],open:true,cur:m.src==='g'?'HUF':'EUR',[m.fuel]:m.src==='g'?p:p/366.7,upd:{[m.fuel]:at-h*36e5}}));return{list:L,at,part:false}}
 if(m.action==='where')return{lat:F.here[0],lng:F.here[1]};
 if(m.action==='tolls'){if(!F.tolls)throw new Error('net|');return{json:F.tolls}}
 if(m.action==='roadStart'){F.go=m;return{ok:true}}if(m.action==='roadStop'){F.go=null;return{ok:true}}
 return old(m)}}
"""
MOCK = ns['MOCK'] + R12
probe = r"""
    import datetime, json, re
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812}); SH = os.environ.get('SHOTS')
    p.clock.set_system_time(datetime.datetime(2027, 1, 5, 14, 20))
    READY = lambda: J("()=>{MODAL_LOCK=false;closeModal();window.CF=[];window.confirm=m=>{CF.push(m);return true};const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();localStorage.setItem('finance_fx',JSON.stringify({rates:{HUF:380,RON:5.1,TRY:50,USD:1.1},at:Date.now()}))}")
    READY()
    def SET(fr='2027-08-01', to='2027-08-20', car='c'):
        J('''([a,b,car])=>{const s=loadState();s.pockets=[];s.contracts=[];s.reminders=[];s.carParts=[];s.planned=[];s.wallets=[{id:'w',name:'Сметка',icon:'🏦',balance:900}];s.cars=[{id:'c',make:'VW',model:'Golf',fuel:'diesel'}];s.defCar='c';s.trips=[{id:'t',name:'България, лято',from:a,to:b,car,budget:1500,color:'#14B8A6',icon:'🚗'}];
         s.transactions=[['2026-12-01',78,91000,48],['2026-12-20',73.7,91700,45.5]].map((t,i)=>({id:'f'+i,type:'expense',category:'car',walletId:'w',tags:[],date:t[0],amount:t[1],car:{id:'c',kind:'fuel',km:t[2],liters:t[3],full:true}}));saveState(s);render()}''', [fr, to, car])
    TX = lambda q='#modalBody': J("q=>(document.querySelector(q)?.textContent||'').replace(/\\s+/g,' ')", q)
    RT = lambda: J("loadState().trips[0].route")
    CL = lambda a: J("a=>FU.calls.filter(x=>x.action===a)", a)
    def click(t, box='#modalBody'): J("([t,b])=>{const e=[...document.querySelectorAll(b+' button')].find(x=>x.textContent.replace(/\\s+/g,' ').trim().startsWith(t));if(!e)throw new Error('няма бутон '+t);e.click()}", [t, box]); w8(200)
    def SHOT(n):
        if SH: w8(500); p.screenshot(path=f'{SH}/{n}.png')
    def FILL(cities, **d):
        J("()=>{how113('city');while(F112.cities.length>2)F112.cities.pop();draw112()}")
        for _ in cities[2:]: J("add112()")
        J('''([c,d])=>{[...modalBody.querySelectorAll('[data-c]')].forEach((e,i)=>e.value=c[i]);for(const k in d)modalBody.querySelector('[data-n='+k+']').value=d[k]}''', [cities, d])

    near = lambda a, b, e=.011: abs(a - b) <= e
    ids = lambda: {x['id']: x for x in RT()['tolls']}
    BOX = lambda: J("(()=>{const r=document.querySelector('#modal .modal-content').getBoundingClientRect();return [Math.round(r.top),Math.round(r.height)]})()")
    # --- градът се търси сам: зелена отметка, държава, километри; грешният казва
    SET(fr='2027-01-05', to='2027-02-02'); J("form112('t')"); w8(200); J("how113('city')"); w8(100); J("()=>{modalBody.querySelector('[data-c=\"0\"]').value='Мюнхен';city113()}"); w8(150); assert J("document.querySelectorAll('.ok113.on').length") == 1 and 'Германия · тръгваш оттук' in TX(), TX(); assert J("km113.hidden")
    J("()=>{modalBody.querySelector('[data-c=\"1\"]').value='Ааааа';city113()}"); w8(150); assert 'не го намирам' in TX() and J("document.querySelectorAll('.ok113.on').length") == 1; n = len(CL('find')); J("city113()"); w8(100); assert len(CL('find')) == n   # не се търси пак същото
    J("FU.bad='net|'"); J("()=>{modalBody.querySelector('[data-c=\"1\"]').value='София';city113()}"); w8(150); assert 'няма връзка' in TX(); J("FU.bad=''"); J("city113()"); w8(150); assert J("document.querySelectorAll('.ok113.on').length") == 2 and 'целият маршрут' in TX(), TX()
    FILL(['Мюнхен', 'Виена', 'Белград', 'София'], tank='50'); J("city113()"); w8(300); assert J("document.querySelectorAll('.ok113.on').length") == 4; one = J("F112.cities.slice(1).reduce((a,c,i)=>a+LG113[key113(F112.cities[i],c)].km,0)"); assert f"~{round(one):,}".replace(',', '.') in TX(), TX(); J("bk112()"); w8(50); assert f"~{round(2*one):,}".replace(',', '.') in TX() and 'обратно' in TX(); SHOT('a1')
    # --- чертичките: прозорецът не мърда, редът се сменя, километрите са за новия ред; с пръст
    J("document.querySelector('.dr112').scrollIntoView({block:'center'})"); w8(50); b0 = BOX(); y0 = J("document.querySelector('#modal .modal-content').scrollTop"); q = J("[...document.querySelectorAll('.dr112')].map(e=>{const r=e.getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]})")
    J('''q=>{const h=document.querySelectorAll('.dr112')[1],mk=(t,y)=>{const o=new Touch({identifier:1,target:h,clientX:q[0],clientY:y});h.dispatchEvent(new TouchEvent(t,{bubbles:true,cancelable:true,touches:t==='touchend'?[]:[o],changedTouches:[o]}))};mk('touchstart',q[1]);window.TM=[];for(let i=1;i<9;i++){mk('touchmove',q[1]+i*14);TM.push(document.querySelector('#modal .modal-content').style.transform)}mk('touchend',q[1]+112)}''', q[1]); assert set(J("TM")) == {''}, J("TM")
    p.mouse.move(*q[1]); p.mouse.down(); p.mouse.move(q[1][0], q[1][1] + 75, steps=8); assert BOX() == b0; SHOT('a2'); p.mouse.up(); w8(350); assert J("F112.cities.map(c=>c.n)") == ['Мюнхен', 'Белград', 'Виена', 'София'], J("F112.cities.map(c=>c.n)"); assert J("[...document.querySelectorAll('#cl112 .nn110')].map(e=>e.textContent)") == ['1', '2', '3', '4'] and BOX() == b0 and J("document.querySelectorAll('.ok113.on').length") == 4 and J("[...document.querySelectorAll('#cl112 input')].map(e=>e.value)") == ['Мюнхен', 'Белград', 'Виена', 'София']; two = J("F112.cities.slice(1).reduce((a,c,i)=>a+LG113[key113(F112.cities[i],c)].km,0)"); assert two > one + 50
    # пръст по самите редове не сваля прозореца
    J('''()=>{const h=document.querySelector('.rf112 h4'),r=h.getBoundingClientRect(),mk=(t,y)=>{const o=new Touch({identifier:1,target:h,clientX:80,clientY:y});h.dispatchEvent(new TouchEvent(t,{bubbles:true,cancelable:true,touches:t==='touchend'?[]:[o],changedTouches:[o]}))};document.querySelector('#modal .modal-content').scrollTop=0;mk('touchstart',r.y);for(let i=1;i<9;i++)mk('touchmove',r.y+i*30);window.TM=document.querySelector('#modal .modal-content').style.transform;mk('touchend',r.y+240)}'''); assert J("TM") == '' and J("modal.classList.contains('show')")
    # --- дата на връщане в рамките на пътуването
    FILL(['Мюнхен', 'Виена', 'Белград', 'София'], tank='50'); assert 'Тръгваш обратно' in TX() and '02.02.2027' in TX(); J("()=>{F112.ret='2027-01-30';read112();draw112()}"); assert '30.01.2027' in TX(); click('Сметни'); w8(400); r = RT(); assert r['ret'] == '2027-01-30' and near(r['km'], one, .05), r['km']; t = TX(); assert '~' in t and 'натам' in t and 'Изтрий маршрута' in t and 'Заредих другаде' in t; SHOT('a3')
    # --- винетки: само едната посока, срок от-до, после втората остава
    E = ids(); assert E['v:AT']['days'] == 10 and E['v:AT:2']['days'] == 10 and E['v:BG']['dir'] == 0 and E['v:BG']['days'] == 30, E; J("tol112('t')"); w8(150); t = TX(); assert 'Натам' in t and 'На връщане, 30.01.2027' in t and t.index('Натам') < t.index('На връщане') and t.count('Сърбия') == 2, t; SHOT('a4'); S0 = J("sum112(loadState().trips[0].route)")
    N = lambda: J("notif113(loadState())"); x = N(); assert [(i['date'], i['hour'], i['title'], i['go']) for i in x] == [('2027-01-29', 10, 'Купи винетка за връщането', 'vig:t')] and 'Австрия' in x[0]['body'] and '30.01.2027' in x[0]['body'], x
    J("pay112('t','v:AT')"); w8(150); t = TX(); assert 'Важи от' in t and 'Важи до' in t and J("[F98.d.from,F98.d.to,F98.d.vd,F98.d.sum]") == ['2027-01-05', '2027-01-14', 10, 13], J("F98.d"); SHOT('a5'); J("set98f('vd',60)"); assert J("[F98.d.to,F98.d.sum]") == ['2027-03-05', 32.6]; J("set98f('vd',1)"); assert J("[F98.d.to,F98.d.sum]") == ['2027-01-05', 9.8]; J("set98f('vd',10)"); J("set98f('from','2027-01-06')"); assert J("F98.d.to") == '2027-01-15'
    J("()=>{F98.d.wal='w';payS112()}"); w8(250); E = ids(); assert E['v:AT']['own'] and E['v:AT']['to'] == '2027-01-15' and E['v:AT']['e'] == 13 and not E['v:AT:2'].get('own'); t = TX(); assert 'важи 06.01. – 15.01.2027' in t and 'платено' in t, t; SHOT('a6'); assert J("loadState().wallets[0].balance") == 887
    x = N(); assert [(i['date'], i['title']) for i in x] == [('2027-01-14', 'Винетката за Австрия свършва'), ('2027-01-29', 'Купи винетка за връщането')], x; J("()=>{window.PN=[];window.webkit.messageHandlers.finance={postMessage:m=>PN.push(m)}}"); J("()=>{delete notifyKeys.vig;try{postNotify('vig',notif113(loadState()))}catch(e){PN.push(String(e))}}"); assert J("PN.find(x=>x.group==='vig')?.items?.length") == 2, J("PN")
    # смяна на датите; дълга винетка покрива и връщането: втората изчезва
    J("vig113('t','v:AT')"); w8(100); J("()=>{F98.d.to='2027-02-05';vigS113()}"); w8(100); assert 'v:AT:2' not in ids() and ids()['v:AT']['to'] == '2027-02-05'; J("vig113('t','v:AT')"); J("()=>{F98.d.to='2027-01-15';vigS113()}"); w8(100); assert 'v:AT:2' in ids()
    J("pay112('t','v:AT:2')"); w8(100); assert J("F98.d.from") == '2027-01-30'; J("have113()"); w8(100); assert ids()['v:AT:2']['have'] and ids()['v:AT:2']['e'] == 0 and 'имам я' in TX(); assert all('Австрия' not in i['body'] for i in N() if 'връщането' in i['title']), N(); assert J("loadState().wallets[0].balance") == 887
    p.clock.set_system_time(datetime.datetime(2027, 1, 14, 9, 0)); assert [i['t'] for i in J("n59Alerts(loadState()).filter(x=>x.id.startsWith('vig')).map(x=>({t:x.t}))")] == ['Винетката свършва: Австрия']; p.clock.set_system_time(datetime.datetime(2027, 1, 5, 14, 20))
    # изтрит запис: винетката пак чака; „Махни отметката“
    J("()=>{const s=loadState(),i=s.transactions.findIndex(t=>t.name==='Австрия, винетка');s.transactions.splice(i,1);s.wallets[0].balance+=13;saveState(s);tol112('t')}"); w8(100); assert not ids()['v:AT'].get('own'); J("vig113('t','v:AT:2')"); J("vigX113()"); w8(100); assert not ids()['v:AT:2'].get('own'); assert near(J("sum112(loadState().trips[0].route).t"), S0['t'])
    J("closeModal()"); J("appNotifGo('vig:t')"); w8(600); assert J("!!document.getElementById('tl112')")
    # --- заредих другаде: влиза в пътуването, следващото зареждане тръгва от него, изтрито се връща
    J("res112('t')"); w8(100); A = RT()['stops']; click('+ Заредих другаде'); w8(200); assert J("F98.d.trip") == 't' and not J("F98.d.st") and 'Количество' in TX(); J("()=>{Object.assign(F98.d,{sum:30,l:20,name:'Bei Oma',full:false,wal:'w'});addS98()}"); w8(300); B = RT()['stops']; assert B[0]['tx'] and near(B[0]['l'], 20) and near(B[0]['p'], 1.5) and near(B[0]['km'], A[0]['km'], .01) and B[1]['km'] < A[1]['km'] and near(sum(q['l'] for q in B), sum(q['l'] for q in A), .05), (A, B)
    J("res112('t')"); w8(100); assert 'заредено' in TX(); SHOT('a7'); J("openTrip('t')"); w8(100); assert '30,00 €' in TX(); J("sts112('t',1)"); w8(200); assert 'Заредих другаде' in TX()
    J("()=>{const s=loadState();s.transactions.pop();saveState(s);open112('t')}"); w8(150); assert not any('tx' in q for q in RT()['stops']) and near(RT()['stops'][0]['l'], A[0]['l'])
    # --- очакваното преди първото плащане остава за накрая
    assert near(RT()['e0']['all'], S0['all'], .03), (RT()['e0'], S0)
    # --- изтриване: пътуването и парите остават, „Върни“ го връща
    n = J("loadState().transactions.length"); J("res112('t')"); click('Изтрий маршрута'); w8(200); assert 'Да изтрия ли маршрута?' in J("CF.at(-1)") and not RT() and J("loadState().trips.length") == 1 and J("loadState().transactions.length") == n and 'добави градове' in TX(); J("n80Undo()"); w8(200); assert RT()['cities'][0]['n'] == 'Мюнхен'
    # --- Дунав мост: Видин 6 € на минаване, Русе само към Румъния; Румъния по Евро клас
    J("form112('t')"); w8(100); J("()=>{F112.back=true;draw112()}"); FILL(['Крайова', 'Видин']); click('Сметни'); w8(300); E = ids(); assert 'bg-vidin' in E, (RT()['cities'], RT()['km'], J("(()=>{const r=loadState().trips[0].route;return [road112(r).C,near112(r,[44.0,22.945]),pass113(r,td112().roads.find(x=>x.id==='bg-vidin'))]})()"), J('CF'), TX()[:300]); assert E['bg-vidin']['e'] == 12 and E['bg-vidin']['e1'] == 6 and E['bg-vidin']['e2'] == 6, E; assert near(E['v:RO']['e'], 50 / 5.1) or E['v:RO']['p'] == 31, E['v:RO']
    J("form112('t')"); w8(100); FILL(['Русе', 'Букурещ']); click('Сметни'); w8(300); E = ids(); assert E['bg-ruse']['e'] == 2 and E['bg-ruse']['N'] == [1, 0], E; J("form112('t')"); FILL(['Букурещ', 'Русе']); click('Сметни'); w8(300); E = ids(); assert E['bg-ruse']['N'] == [0, 1], E; J("tol112('t')"); w8(100); assert 'Евро 0–3' in TX() and 'за Евро 6' in TX(); a = E['v:RO']['p']; J("eur113('t','0')"); w8(100); assert ids()['v:RO']['p'] == {50: 65, 31: 41}[a] and RT()['euro'] == '0' and 'за Евро 6' not in TX(); SHOT('a8')
    J("form112('t')"); FILL(['Букурещ', 'Русе']); J("()=>{F112.back=false;draw112()}"); click('Сметни'); w8(300); assert 'bg-ruse' not in ids()
    # --- път, минат два пъти в една посока, се плаща два пъти; Турция има цена по най-близкия град
    J("form112('t')"); J("()=>{F112.back=true;draw112()}"); FILL(['София', 'Истанбул', 'Измир'], tank='20'); click('Сметни'); w8(300); E = ids(); assert E['tr-edirne']['p'] == 430 and not J("sum112(loadState().trips[0].route).miss.length"), E; T_ = [q for q in RT()['stops'] if q['cc'] == 'TR']; assert T_ and all(q['p'] and 'цената в' in q['k'] for q in T_) and near(J("price112(loadState(),null,'diesel','TR',[38.0,27.3]).p"), 85.7 / 50, 1e-6) and near(J("price112(loadState(),null,'e10','TR',[40.0,32.0]).p"), 78.4 / 50, 1e-6), T_; SHOT('a9')
    # --- платена в 3.12 винетка (само paid) остава платена; стар маршрут без новите полета се отваря
    J("()=>{const s=loadState(),r=s.trips[0].route;s.transactions.push({id:'old',type:'expense',category:'car',walletId:'w',tags:[],date:'2027-01-05',amount:39.8,trip:'t',car:{id:'c',kind:'parking'}});r.paid={'v:BG':'old'};delete r.vig;delete r.ret;delete r.euro;delete r.e0;r.cities.forEach(c=>{delete c.cc;delete c.f});saveState(s);tol112('t')}"); w8(100); assert 'платено' in TX(); J("form112('t')"); w8(200); assert J("document.querySelectorAll('.ok113.on').length") == 3
    # --- побира се на трите езика
    for L in ('bg', 'de', 'en'):
        J("l=>localStorage.setItem('finance_lang',l)", L); p.reload(); w8(1300); READY(); J("()=>{FU.keys={g:1}}"); SET(fr='2027-01-05', to='2027-02-02'); J("form112('t')"); w8(100); J("()=>{F112.back=true;draw112()}"); FILL(['Мюнхен', 'Виена', 'Букурещ', 'Русе', 'Истанбул'], tank='50'); J("calc112()"); w8(500); assert RT(), L; J("()=>{pay112('t','v:AT');have113()}"); w8(100)
        if L != 'bg':
            for v in ("form112('t')", "tol112('t')", "res112('t')", "pay112('t','v:AT:2')", "vig113('t','v:AT')"): J("()=>{" + v + "}"); w8(150); x = re.sub('Мюнхен|Виена|Букурещ|Русе|Истанбул|Дьор|Белград|Пловдив|България, лято|Сметка', '', TX('#modal')); assert not re.search('[а-яА-Я]{3}', x), (L, v, x)
        for W, Z in ((375, 110), (430, 110), (375, 140), (320, 100)):
            p.set_viewport_size({'width': W, 'height': 812}); J("z=>{const a=a11yGet();a.zoom=z;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()}", Z)
            for v in ("form112('t')", "res112('t')", "tol112('t')", "pay112('t','v:RO:2')", "pay112('t','v:AT:2')", "vig113('t','v:AT')", "sts112('t',0)"):
                J("()=>{" + v + "}"); w8(200); b = J("(()=>{const m=document.querySelector('#modal .modal-content'),R=m.getBoundingClientRect().right;return [...modalBody.querySelectorAll('.x98 *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('svg,.way112')&&(r.right>R+1||(/^(BUTTON|B|STRONG)$/.test(e.tagName)&&e.scrollWidth>e.clientWidth+2&&e.clientWidth)||(e.matches('.q,.n57-t')&&e.offsetWidth<70))}).map(e=>e.tagName+':'+e.textContent.slice(0,40))})()"); assert not b, (L, W, Z, v, b[:5])
        J("closeModal()")
"""
exec(ns['pre'] + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b113', 'MOCK': MOCK})
