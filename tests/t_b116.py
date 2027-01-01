# 3.14: държавата до града е задължителна; „Покажи в карти“ и „Път дотам“ с избор Google или Apple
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
const V={'Загреб>Виена':[[46.5,15.7],[47.07,15.45],[47.8,16.2]],'Мюнхен>Виена':[[47.86,12.1],[47.8,13.0],[48.2,14.25],[48.2,15.6]],'Виена>Белград':[[47.95,17.1],[47.69,17.6],[47.45,19.05],[46.9,19.7],[46.25,20.05],[46.1,19.75],[45.806,19.689],[45.25,19.9],[45.03,20.13]],'Белград>София':[[44.421,21.064],[43.568,21.682],[43.32,21.95],[43.18,22.58],[42.9,23.0]],'София>Истанбул':[[42.15,24.7],[41.75,26.3],[41.39,27.37],[41.2,28.4]],'Истанбул>Измир':[[41.004,28.995],[40.85,29.3],[40.755,29.516],[40.2,29.0],[39.72,27.97]],'Крайова>Видин':[[44.0,22.945]],'Русе>Букурещ':[[43.89,26.005]],'Букурещ>Русе':[[43.89,26.005]],'Виена>Букурещ':[[47.5,19.05],[46.2,21.3],[45.3,24.3]],'Русе>Истанбул':[[43.0,26.5],[41.75,26.3],[41.39,27.37]],'Щутгарт>Мюнхен':[[48.4,10.0]],'Мюнхен>Загреб':[[47.8,13.0],[47.17,13.45],[46.6,13.85],[46.466,14.009],[46.05,14.5]],'Загреб>Сплит':[[45.263,15.275],[44.097,15.481],[43.811,15.919]]};
const enc=P=>{let a=0,b=0,o='';const p=v=>{v=v<0?~(v<<1):v<<1;while(v>=32){o+=String.fromCharCode((32|(v&31))+63);v>>=5}o+=String.fromCharCode(v+63)};for(const q of P){const x=Math.round(q[0]*1e5),y=Math.round(q[1]*1e5);p(x-a);p(y-b);a=x;b=y}return o};
const km=(a,b)=>Math.hypot((b[1]-a[1])*Math.cos((a[0]+b[0])/2*Math.PI/180)*111.32,(b[0]-a[0])*111.2);
const old=window.webkit.messageHandlers.fuel.postMessage;Object.assign(window.FU,{price:0,go:null,here:[48.137,11.575],tolls:null,bad:''});
window.webkit.messageHandlers.fuel.postMessage=async m=>{const F=window.FU;
 if(['find','plan','names','along','where','tolls','roadStart','roadStop','pauseStart','pauseStop'].includes(m.action))F.calls.push(m);
 if(m.action==='plan'){if(F.bad)throw new Error(F.bad);const C=m.cities.map(c=>{const g=c.lat!=null?[c.lat,c.lng]:G[c.n];if(!g)throw new Error('city|'+c.n);return{n:c.n,lat:g[0],lng:g[1],sub:''}}),legs=[],lines=[];for(let i=1;i<C.length;i++){const a=C[i-1],b=C[i],P=[[a.lat,a.lng],...(V[a.n+'>'+b.n]||[]),[b.lat,b.lng]],Q=[];let L=0;for(let j=1;j<P.length;j++){const n=Math.ceil(km(P[j-1],P[j])/2);L+=km(P[j-1],P[j]);for(let k=0;k<n;k++)Q.push([P[j-1][0]+(P[j][0]-P[j-1][0])*k/n,P[j-1][1]+(P[j][1]-P[j-1][1])*k/n])}Q.push(P.at(-1));legs.push(L*1.12);lines.push(enc(Q))}return{cities:C,legs,lines,mins:legs.map(x=>x/97*60)}}
 if(m.action==='ways'){F.calls.push(m);if(F.bad)throw new Error(F.bad);return{ways:F.W(m)}}
 if(m.action==='find'){if(F.bad)throw new Error(F.bad);if(m.n==='Калафат'||m.n==='Calafat')return m.cc==='RO'?{n:'Calafat',lat:43.99,lng:22.93,sub:'Румъния',cc:'RO'}:m.cc?(()=>{throw new Error('city|'+m.n)})():{n:'Calama',lat:-22.46,lng:-68.93,sub:'Чили',cc:'CL'};const g=G[m.n];if(!g)throw new Error('city|'+m.n);return{n:m.n,lat:g[0],lng:g[1],sub:'',cc:({'Мюнхен':'DE','Щутгарт':'DE','Виена':'AT','Белград':'RS','София':'BG','Загреб':'HR','Сплит':'HR','Видин':'BG','Русе':'BG','Крайова':'RO','Букурещ':'RO'})[m.n]||'TR'}}
 if(m.action==='names')return{names:m.pts.map((_,i)=>['Дьор','Белград','Пловдив'][i]||'')};
 if(m.action==='along'){if(!F.keys.g&&m.src==='g')throw new Error('auth|');if(m.src==='at')return{list:[],at:Date.now(),part:false};const at=Date.now(),L=[],c=m.pts[Math.floor(m.pts.length/2)];
  const S=[['MOL','Дьор',.004,619+F.price,0],['OMV','Дьор',.012,624,2],['Shell','Татабаня',.02,610,80],['Далечна','Нищо',.2,500,0]];S.forEach(([n,t,d,p,h],i)=>L.push({id:m.src+i,name:n,addr:'M1',city:t,lat:c[0]+d,lng:c[1],open:true,cur:m.src==='g'?'HUF':'EUR',[m.fuel]:m.src==='g'?p:p/366.7,upd:{[m.fuel]:at-h*36e5}}));return{list:L,at,part:false}}
 if(m.action==='pauseInfo')return F.pinfo||{left:0,act:''};if(m.action==='pauseStart'){F.pause=m;return{ok:true}}if(m.action==='pauseStop'){F.pause=null;F.pinfo=null;return{ok:true}}
 if(m.action==='where'){if(F.loc==='no')throw new Error('noloc|');return{lat:F.here[0],lng:F.here[1],...(m.name?(F.place||{n:'Schwendi',sub:'Германия',cc:'DE'}):{})}}
 if(m.action==='tolls'){if(!F.tolls)throw new Error('net|');return{json:F.tolls}}
 if(m.action==='roadStart'){F.go=m;return{ok:true}}if(m.action==='roadStop'){F.go=null;return{ok:true}}
 return old(m)};
window.FU.W=m=>{const T=[[[48.35,10.9],[48.137,11.575],[47.8,13.0],[48.2,14.25],[48.2,16.37],[47.95,17.1],[47.69,17.6],[47.5,19.05],[46.9,19.7],[46.25,20.05],[46.1,19.75],[45.806,19.689],[45.25,19.9],[45.03,20.13],[44.8,20.45],[44.421,21.064],[43.568,21.682],[43.32,21.95],[43.18,22.58],[42.9,23.0]],[[48.35,10.9],[48.137,11.575],[47.8,13.0],[47.17,13.45],[46.6,13.85],[46.466,14.009],[46.05,14.5],[45.8,15.95],[45.468,16.773],[45.2,17.0],[45.11,18.677],[45.05,19.1],[44.8,20.45],[44.421,21.064],[43.568,21.682],[43.32,21.95],[43.18,22.58],[42.9,23.0]],[[48.35,10.9],[48.137,11.575],[47.8,13.0],[48.2,14.25],[48.2,16.37],[47.95,17.1],[47.69,17.6],[47.5,19.05],[46.17,21.3],[44.66,22.75],[44.3,23.05],[44.0,22.945],[43.97,22.88],[43.4,23.2]]];
 return T.map((t,i)=>{const P=[m.a,...t,m.b],Q=[];let L=0;for(let j=1;j<P.length;j++){const n=Math.ceil(km(P[j-1],P[j])/2);L+=km(P[j-1],P[j]);for(let k=0;k<n;k++)Q.push([P[j-1][0]+(P[j][0]-P[j-1][0])*k/n,P[j-1][1]+(P[j][1]-P[j-1][1])*k/n])}Q.push(P.at(-1));return{km:L*1.12,min:[980,905,960][i],name:['M5','A2','E79'][i],line:enc(Q)}}).slice(0,window.FU.nw||3)}}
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
        if SH: J("()=>{document.getElementById('toast')?.classList.remove('show');document.querySelectorAll('.tm114').forEach(e=>{const v=e.value;e.type='text';e.value=v})}"); w8(500); p.screenshot(path=f'{SH}/{n}.png')
    def FILL(cities, **d):
        J("()=>{how113('city');while(F112.cities.length>2)F112.cities.pop();draw112()}")
        for _ in cities[2:]: J("add112()")
        J('''([c,d])=>{[...modalBody.querySelectorAll('[data-c]')].forEach((e,i)=>e.value=c[i]);for(const k in d)modalBody.querySelector('[data-n='+k+']').value=d[k]}''', [cities, d])




    TXN = lambda: TX().replace('\xa0', ' '); SP = lambda q: J("q=>{const x=split114(q);return [x.n,x.cc]}", q)
    for q, w in (('Калафат Румъния', ['Калафат', 'RO']), ('Calafat Ro', ['Calafat', 'RO']), ('Calafat, RO', ['Calafat', 'RO']), ('Дьор, Унгария', ['Дьор', 'HU']), ('Győr Ungarn', ['Győr', 'HU']), ('Сараево Босна и Херцеговина', ['Сараево', 'BA']), ('Скопие Северна Македония', ['Скопие', 'MK']), ('Равно Поле', ['Равно Поле', '']), ('Schwendi', ['Schwendi', '']), ('Сан Марино', ['Сан Марино', '']), ('Ниш (Сърбия)', ['Ниш', 'RS']), ('Румъния', ['Румъния', '']), ('', ['', '']), ('Ново Село Турция', ['Ново Село', 'TR'])): assert SP(q) == w, (q, SP(q))
    p.set_viewport_size({'width': 430, 'height': 932}); J("()=>{FU.keys={g:1};NB110.keys={g:true}}"); SET(fr='2027-01-05', to='2027-02-02'); J("form112('t')"); w8(100); FILL(['Калафат Румъния', 'Видин'], tank='50'); J("city113()"); w8(300); t = TXN(); c = CL('find')[-2]; assert c['n'] == 'Калафат' and c['cc'] == 'RO' and 'Calafat, Румъния' in t and 'Чили' not in t and J("document.querySelectorAll('.ok113.on').length") == 2, (c, t); SHOT('q1')
    click('Сметни'); w8(400); assert [x['n'] for x in RT()['cities']] == ['Калафат', 'Видин'] and J("!!loadState().trips[0].route.tolls.find(x=>x.id==='bg-vidin')"), RT()['cities']
    # друга държава: няма отметка; твърде далеч: няма път с кола, а не „няма връзка“
    J("form112('t')"); w8(100); FILL(['Калафат Унгария', 'Видин'], tank='50'); J("city113()"); w8(300); assert 'не го намирам' in TX() and J("document.querySelectorAll('.ok113.on').length") == 1; n = len(CL('plan')); FILL(['Калафат', 'Видин'], tank='50'); J("city113()"); w8(300); assert 'няма път с кола' in TX() and 'Чили' in TX() and len(CL('plan')) == n, TX(); click('Сметни'); w8(300); assert 'Няма път с кола' in TX() and 'Калафат – Видин' in TX() and 'Няма връзка' not in TX(), TX()
    J("FU.bad='maps|1'"); FILL(['Русе', 'Букурещ'], tank='50'); click('Сметни'); w8(300); assert 'Apple Карти не отговаря' in TX() and 'Интернет има' in TX(), TX(); J("FU.bad=''")
    # станцията: „Покажи в карти“ и „Път дотам“ питат Google или Apple
    PK = lambda x: (J("t=>[...document.querySelectorAll('#n61sl [data-i]')].find(b=>b.textContent===t).click()", x), w8(100))
    FILL(['Мюнхен', 'Виена', 'Белград', 'София'], tank='50'); click('Сметни'); w8(400); J("sts112('t',0)"); w8(300); J("one112('g0')"); w8(200); n = len(CL('route')); t = TX(); assert 'Покажи в карти' in t and 'Път дотам' in t and 'Заредих тук' in t; SHOT('q2'); click('Покажи в карти'); SHOT('q3'); assert len(CL('route')) == n and J("[...document.querySelectorAll('#n61sl [data-i]')].map(b=>b.textContent)") == ['Google Maps', 'Apple Карти'] and not J("!!document.querySelector('#n61sl .n61-sl .on')"); PK('Google Maps'); c = CL('route')[-1]; assert c['app'] == 'g' and c['show'] is True and c['lat'] > 40, c
    click('Покажи в карти'); PK('Apple Карти'); c = CL('route')[-1]; assert 'app' not in c and c['show'] is True, c; click('Път дотам'); PK('Google Maps'); c = CL('route')[-1]; assert c['app'] == 'g' and 'show' not in c, c; click('Път дотам'); PK('Apple Карти'); c = CL('route')[-1]; assert set(c) == {'action', 'lat', 'lng', 'name'}, c
    J("()=>{set110({ok:1,rad:10});NB110.at=0;NB110.tried=0;near110('c');load110()}"); w8(500); J("st110(NB110.list.find(r=>r.name==='Aral').id)"); w8(200); click('Покажи в карти'); PK('Google Maps'); c = CL('route')[-1]; assert c['pid'].startswith('ChIJ') and c['show'] is True and c['app'] == 'g', c
    for L_ in ('de', 'en'): J("l=>localStorage.setItem('finance_lang',l)", L_); p.reload(); w8(1200); READY(); assert SP('Calafat Rumänien') == ['Calafat', 'RO'] and SP('Calafat Romania') == ['Calafat', 'RO'] and SP('Калафат Румъния') == ['Калафат', 'RO']
"""
exec(ns['pre'] + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b116', 'MOCK': MOCK})
