# 3.12: маршрут в „Пътувания“: държави, зареждания, винетки и такси, Турция, станции, „Платих“, „Тръгвам“, очаквано срещу платено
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
{const G={'Мюнхен':[48.137,11.575],'Виена':[48.2,16.37],'Белград':[44.80,20.45],'София':[42.70,23.32],'Истанбул':[41.02,28.95],'Измир':[38.42,27.14],'Щутгарт':[48.78,9.18],'Загреб':[45.80,15.95],'Сплит':[43.52,16.45]};
const V={'Мюнхен>Виена':[[47.86,12.1],[47.8,13.0],[48.2,14.25],[48.2,15.6]],'Виена>Белград':[[47.95,17.1],[47.69,17.6],[47.45,19.05],[46.9,19.7],[46.25,20.05],[46.1,19.75],[45.806,19.689],[45.25,19.9],[45.03,20.13]],'Белград>София':[[44.421,21.064],[43.568,21.682],[43.32,21.95],[43.18,22.58],[42.9,23.0]],'София>Истанбул':[[42.15,24.7],[41.75,26.3],[41.39,27.37],[41.2,28.4]],'Истанбул>Измир':[[41.004,28.995],[40.85,29.3],[40.755,29.516],[40.2,29.0],[39.72,27.97]],'Щутгарт>Мюнхен':[[48.4,10.0]],'Мюнхен>Загреб':[[47.8,13.0],[47.17,13.45],[46.6,13.85],[46.466,14.009],[46.05,14.5]],'Загреб>Сплит':[[45.263,15.275],[44.097,15.481],[43.811,15.919]]};
const enc=P=>{let a=0,b=0,o='';const p=v=>{v=v<0?~(v<<1):v<<1;while(v>=32){o+=String.fromCharCode((32|(v&31))+63);v>>=5}o+=String.fromCharCode(v+63)};for(const q of P){const x=Math.round(q[0]*1e5),y=Math.round(q[1]*1e5);p(x-a);p(y-b);a=x;b=y}return o};
const km=(a,b)=>Math.hypot((b[1]-a[1])*Math.cos((a[0]+b[0])/2*Math.PI/180)*111.32,(b[0]-a[0])*111.2);
const old=window.webkit.messageHandlers.fuel.postMessage;Object.assign(window.FU,{price:0,go:null,here:[48.137,11.575],tolls:null,bad:''});
window.webkit.messageHandlers.fuel.postMessage=async m=>{const F=window.FU;
 if(['find','plan','names','along','where','tolls','roadStart','roadStop'].includes(m.action))F.calls.push(m);
 if(m.action==='plan'){if(F.bad)throw new Error(F.bad);const C=m.cities.map(c=>{const g=G[c.n];if(!g)throw new Error('city|'+c.n);return{n:c.n,lat:g[0],lng:g[1],sub:''}}),legs=[],lines=[];for(let i=1;i<C.length;i++){const a=C[i-1],b=C[i],P=[[a.lat,a.lng],...(V[a.n+'>'+b.n]||[]),[b.lat,b.lng]],Q=[];let L=0;for(let j=1;j<P.length;j++){const n=Math.ceil(km(P[j-1],P[j])/2);L+=km(P[j-1],P[j]);for(let k=0;k<n;k++)Q.push([P[j-1][0]+(P[j][0]-P[j-1][0])*k/n,P[j-1][1]+(P[j][1]-P[j-1][1])*k/n])}Q.push(P.at(-1));legs.push(L*1.12);lines.push(enc(Q))}return{cities:C,legs,lines}}
 if(m.action==='find'){if(F.bad)throw new Error(F.bad);const g=G[m.n];if(!g)throw new Error('city|'+m.n);return{n:m.n,lat:g[0],lng:g[1],sub:'',cc:({'Мюнхен':'DE','Щутгарт':'DE','Виена':'AT','Белград':'RS','София':'BG','Загреб':'HR','Сплит':'HR'})[m.n]||'TR'}}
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
    # --- география: точки в държавите, които ползваме
    for c, a, b in (('DE', 48.4, 10.0), ('AT', 48.2, 14.3), ('HU', 47.5, 19.0), ('RS', 44.8, 20.5), ('BG', 42.7, 23.3), ('RO', 44.4, 26.1), ('TR', 41.0, 28.9), ('TR', 38.4, 27.1), ('SI', 46.05, 14.5), ('HR', 45.8, 16.0), ('HR', 43.7, 16.4), ('BA', 43.85, 18.4), ('GR', 39.6, 22.4), ('CZ', 50.1, 14.4)): assert J("p=>cc112(p)", [a, b]) == c, (c, J("p=>cc112(p)", [a, b]))
    assert J("(()=>{const P=[[48.13712,11.57549],[42.6977,23.3219]];return dec112(enc112(P),1e4).flat()})()") == [48.1371, 11.5755, 42.6977, 23.3219]
    # --- ред в пътуването и в колата; всичко старо е там
    SET(); J("openTrip('t')"); w8(200); t = TX(); assert 'добави градове и виж колко ще струва пътят' in t and 'Колата в това пътуване' in t and 'По дни' in t and 'Добави записи' in t and 'Редакция' in t, t; SHOT('1')
    J("()=>{closeModal();open98('car')}"); w8(500); assert J("document.querySelector('.b112').previousElementSibling.id") == 'g110'; J("document.querySelector('.b112').click()"); w8(200); assert 'Към кое пътуване?' in TX('#modal') and 'България, лято' in TX(), TX('#modal'); SHOT('2')
    click('България, лято'); J("how113('city')"); t = TX(); assert 'тръгваш оттук' in t and J("[...modalBody.querySelectorAll('[data-n]')].map(e=>e.value)") == ['', '91.700', '8', '6,5', '5', ''] and 'Разход, от колата' in t, t
    # --- грешки: казва коя е, нищо не се записва
    FILL(['Мюнхен', 'Ааааа'], tank='48'); click('Сметни'); assert 'Не намирам „Ааааа“' in TX() and not RT(); J("FU.bad='net|'"); FILL(['Мюнхен', 'София']); click('Сметни'); assert 'Няма връзка' in TX(); J("FU.bad=''"); FILL(['Мюнхен', '']); click('Сметни'); assert not RT()
    # --- смятане по рисунката: Мюнхен, Виена, Белград, София
    FILL(['Мюнхен', 'Виена', 'Белград', 'София'], tank='50'); SHOT('3'); click('Сметни'); w8(300); r = RT(); C = J("road112(loadState().trips[0].route).C.map(x=>x.c)"); assert C == ['DE', 'AT', 'HU', 'RS', 'BG'], C
    assert abs(r['reach'] - 42 / 6.5 * 100) < .01 and abs(r['stops'][0]['km'] - r['reach'] * .87) < .01, r['stops']; km = r['km']; assert abs(sum(q['l'] for q in r['stops']) - (km * .065 + 8 - 50)) < .01, r['stops']   # купеното стига точно до края с резервата
    assert [q['cc'] for q in r['stops']][0] == 'HU' and all(q['l'] <= 50 for q in r['stops']); assert abs(r['stops'][0]['p'] - 1.791) < 1e-9
    E = {x['id']: x['e'] for x in r['tolls']}; assert E == {'v:AT': 13, 'v:HU': round(6990 / 380, 2), 'v:BG': 10, 'rs-subotica': round(880 / 117.2, 2), 'rs-nis': round(1220 / 117.2, 2), 'rs-dimitrovgrad': round(650 / 117.2, 2)}, E
    Z = J("sum112(loadState().trips[0].route)"); assert abs(Z['all'] - Z['f'] - Z['t']) < .01 and Z['miss'] == [] and abs(Z['t'] - sum(E.values())) < .01, Z
    w8(100); t = TX(); assert 'Стигаш до km 646' in t and 'с 50 л и 6,5 л/100, като остават 8 л' in t and 'Дьор, Унгария' in t and '4 държави' in t and 'средна' in t and 'Тръгвам' in t and 'Промени маршрута' in t, t; SHOT('4')
    bal = J("loadState().wallets[0].balance"); assert bal == 900 and J("loadState().transactions.length") == 2   # очакваното не пипа парите
    J("()=>{closeModal();openTrip('t')}"); w8(200); t = TX(); assert 'очаквано · ' in t and '2 зареждания' in t and 'Австрия, Унгария, Сърбия, България' in t and 'ОБЩО ПОХАРЧЕНО0,00 €' in t, t; SHOT('5')
    # --- станциите: най-близката отгоре, форинти в евро, часът; без ключ пита за ключ, но средната остава
    J("sts112('t',0)"); w8(300); assert 'Трябва ключ от Google' in TX() and 'средната цена за Унгария' in TX(), TX(); J("()=>{FU.keys={g:1};NB110.keys=null}"); J("sts112('t',0,1)"); w8(300); t = TX()
    assert J("[...document.querySelectorAll('#sl112 .gs110 .n57-t b')].map(e=>e.textContent)") == ['MOL', 'OMV', 'Shell'] and '1,629 €днес 14:20' in t.replace('\u00a0', ' ') and 'от 02.01.' in t and 'най-близка' in t and 'в евро по курса за деня' in t and 'отбивка до 5' in t, t; SHOT('6')
    a = CL('along')[-1]; assert a['src'] == 'g' and len(a['pts']) <= 5 and a['fuel'] == 'diesel', a; n = len(CL('along')); J("sts112('t',0)"); w8(150); assert len(CL('along')) == n   # пак същото: без ново търсене
    J("one112('g1')"); w8(200); assert RT()['stops'][0]['st']['name'] == 'OMV' and abs(RT()['stops'][0]['p'] - 624 / 380) < 1e-4; assert 'Път дотам' in TX() and 'Заредих тук' in TX(); assert 'upd' not in json.dumps(RT())
    r = RT(); assert abs(sum(q['l'] for q in r['stops']) - (r['km'] * .065 + 8 - 50)) < .02, r['stops']
    # „Заредих тук“ влиза в пътуването
    J("tank112('g1')"); w8(200); J("()=>{F98.d.sum=59;F98.d.km=92300;F98.d.full=true;F98.d.wal='w';addS98()}"); w8(300); x = J("loadState().transactions.at(-1)"); assert x['trip'] == 't' and x['car']['kind'] == 'fuel' and x['walletId'] == 'w', x
    # --- винетки: „Платих“ пита за сметка, прави истински запис, „Върни“ го маха
    J("tol112('t')"); w8(200); t = TX(); assert 'Австриявинетка, 10 дни · 13,00 € · от 01.01.2027' in t and 'България' in t and 'Суботица – Белград' in t and 'от 01.01.2027' in t and t.count('Платих') >= 4, t; SHOT('7')
    J("pay112('t','v:AT')"); w8(200); assert 'България, лято' in TX() and 'Избери сметка' in TX(); SHOT('8'); n = J("loadState().transactions.length"); J("payS112()"); assert J("loadState().transactions.length") == n
    J("()=>{F98.d.wal='w';payS112()}"); w8(250); x = J("loadState().transactions.at(-1)"); assert x['amount'] == 13 and x['trip'] == 't' and x['name'] == 'Австрия, винетка' and x['car'] == {'id': 'c', 'kind': 'vignette'} and J("loadState().wallets[0].balance") == 828, x; assert 'платено' in TX() and J("sumAmt(tripTx(loadState(),'t'))") == 72
    J("()=>{const s=loadState();s.transactions.pop();s.wallets[0].balance+=13;saveState(s);tol112('t')}"); w8(100); assert 'платено' not in TX()   # изтрит запис: пак чака
    # --- „Обнови“: новият файл сменя цените, счупен или без интернет не пипа нищо
    J("upd112('t')"); w8(200); assert RT()['tolls'][0]['p'] == 13; J("FU.tolls='{\"v\":1}'"); J("upd112('t')"); w8(200); assert J("td112().at") == '2027-01-01'
    J("()=>{const d=JSON.parse(JSON.stringify(TL112));d.at='2027-07-01';d.vig.AT.o[1][1]=14;FU.tolls=JSON.stringify(d);return upd112('t')}"); w8(300); assert next(x for x in RT()['tolls'] if x['id'] == 'v:AT')['p'] == 14 and 'цени от 01.07.2027' in TX(), TX(); J("()=>{localStorage.removeItem('finance_tolls');TD112=null}")
    # --- и обратно, 20 дни: таксите два пъти, България за целия престой, минаването през Австрия два пъти по 10 дни
    J("form112('t')"); w8(150); assert J("[...modalBody.querySelectorAll('[data-c]')].map(e=>e.value)") == ['Мюнхен', 'Виена', 'Белград', 'София']; J("bk112()"); click('Сметни'); w8(300); r = RT(); E = {x['id']: (x['p'], x['days'] if 'days' in x else 0, x.get('x', 0)) for x in r['tolls']}; assert E['v:AT'] == (13, 10, 1) and E['v:AT:2'] == (13, 10, 1) and E['v:BG'] == (19.9, 30, 1) and E['rs-nis'][0] == 2440 and E['v:HU'] == (11320, 30, 1), E
    assert abs(sum(q['l'] for q in r['stops']) - (2 * r['km'] * .065 + 8 - 50)) < .05 and max(q['l'] for q in r['stops']) <= 50 and J("road112(loadState().trips[0].route).C.map(x=>x.c)") == ['DE', 'AT', 'HU', 'RS', 'BG', 'RS', 'HU', 'AT', 'DE']
    # --- местене на град с чертичките, махане с празно име
    J("form112('t')"); w8(200); q = J("[...document.querySelectorAll('.dr112')].slice(0,2).map(e=>{const r=e.getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]})"); p.mouse.move(*q[1]); p.mouse.down(); p.mouse.move(q[1][0], q[1][1] + 62, steps=5); p.mouse.up(); w8(150); assert J("F112.cities.map(c=>c.n)") == ['Мюнхен', 'Белград', 'Виена', 'София'], J("F112.cities.map(c=>c.n)")
    # --- Турция: избор, рублите са лири, изключеното не се брои
    FILL(['София', 'Истанбул', 'Измир']); J("()=>{F112.back=false;draw112()}"); FILL(['София', 'Истанбул', 'Измир']); click('Сметни'); w8(300); O = {x['id']: x['on'] for x in RT()['tolls'] if x.get('opt')}; assert O['tr-edirne'] and O['tr-avrasya'] and O['tr-osmangazi'] and O['tr-izmir'] and not O['tr-yss'] and not O['tr-eskihisar'], O
    z0 = J("sum112(loadState().trips[0].route).t"); assert abs(sum(x['e'] for x in RT()['tolls'] if x['on']) - z0) < .01; assert 'Не е цялата сума' not in TX() or 'гориво' in TX(); J("tr112('t')"); w8(150); t = TX(); assert 'Мост „Османгази“' in t and '1.290 ₺' in t.replace('\u00a0', ' ') and '25,80 €' in t, t; SHOT('9')
    J("off112('t','tr-osmangazi',1)"); w8(100); J("off112('t','tr-eskihisar',0)"); w8(100); assert abs(J("sum112(loadState().trips[0].route).t") - (z0 - 25.8 + 17)) < .02
    # --- Хърватия: само най-дългата отсечка, тунелите в Австрия, Словения
    J("form112('t')"); w8(100); FILL(['Мюнхен', 'Загреб', 'Сплит']); click('Сметни'); w8(300); assert {x['id'] for x in RT()['tolls']} == {'v:AT', 'v:SI', 'at-tauern', 'at-karawanken', 'hr-split'}, [x['id'] for x in RT()['tolls']]; J("tol112('t')"); w8(100); assert 'в Хърватска няма каси' in TX()
    # --- кратък път: без зареждане; само Германия: без такси
    J("form112('t')"); w8(100); FILL(['Щутгарт', 'Мюнхен']); click('Сметни'); w8(200); assert RT()['stops'] == [] and RT()['tolls'] == [] and 'Стигаш без зареждане' in TX(), RT()
    # --- на път: километри, известие, смяна на цената, „Пристигнах“
    SET(fr='2027-01-04', to='2027-01-10'); J("form112('t')"); w8(100); FILL(['Мюнхен', 'Виена', 'Белград', 'София'], tank='50'); click('Сметни'); w8(300); J("sts112('t',0)"); w8(200); J("one112('g0')"); w8(150); J("res112('t')"); J("FU.here=[48.2,14.25]"); click('Тръгвам'); w8(300); J("go114()"); w8(600); t = TX('#modal')
    assert J("CF.at(-1).includes('местоположението')") and 'На път' in t and 'до първото зареждане' in t and 'Пристигнах' in t and RT()['pos'] > 200, t; g = J("FU.go"); assert g['stops'][0]['name'] == 'MOL' and g['stops'][0]['price'] == 619 or abs(g['stops'][0]['price'] - 619) < .05, g; assert g['texts']['go'] == 'road:t' and g['end'] == [42.7, 23.32], g
    J("()=>{FU.price=15;closeModal();appNotifGo('road:t')}"); w8(600); t = TX().replace('\u00a0', ' '); assert 'MOL в Дьор вече е 1,668 €' in t and 'беше 1,629 €' in t and 'OMV наблизо е 1,642 €' in t, t; SHOT('10')
    J("openTrip('t')"); w8(100); assert RT()['go']; J("open112('t')"); w8(400); J("()=>{window.RS=JSON.parse(JSON.stringify(loadState().trips[0].route));delete RS.go}"); click('Пристигнах'); w8(200); J("()=>{A114.i=A114.L.length-1;arr114w();how114(1);arr114s()}"); w8(200); assert 'go' not in RT() and RT()['fin'] and J("FU.go") is None; J("()=>{closeModal();put112('t',x=>{x.route=RS})}")
    # --- след пътуването: очаквано срещу платено
    J("()=>{const s=loadState();s.transactions.push({id:'q',type:'expense',category:'car',walletId:'w',tags:[],date:'2027-01-05',amount:94.1,trip:'t',car:{id:'c',kind:'fuel',liters:50,full:true}});saveState(s)}"); J("()=>{pay112('t','v:BG');F98.d.wal='w';payS112()}"); w8(200)
    p.clock.set_system_time(datetime.datetime(2027, 1, 15, 12, 0)); J("()=>{closeModal();openTrip('t')}"); w8(200); t = TX(); assert 'Платено104,10 €' in t and 'Очаквано' in t and 'По отделно' in t, t; SHOT('11')
    p.clock.set_system_time(datetime.datetime(2027, 1, 5, 14, 20))
    # старо пътуване без маршрут и без кола: нищо не се чупи; ново пътуване от колата отваря маршрута
    SET(car=''); J("openTrip('t')"); w8(100); assert 'Маршрут' in TX(); J("()=>{const s=loadState();s.trips=[];saveState(s);pick112('c')}"); w8(200); J("()=>{tfName.value='Море';n66TripSave()}"); w8(300); assert J("!!document.querySelector('.rf112')") and J("loadState().trips[0].car") == 'c'
    J("()=>{closeModal();const s=loadState();delete s.trips[0].route;saveState(s)}")
    # --- всичко се побира на трите езика
    for L in ('bg', 'de', 'en'):
        J("l=>localStorage.setItem('finance_lang',l)", L); p.reload(); w8(1300); READY(); J("()=>{FU.keys={g:1};FU.here=[48.2,14.25]}"); SET(); J("form112('t')"); w8(100); FILL(['Мюнхен', 'Виена', 'Белград', 'София', 'Истанбул', 'Измир'], tank='50'); J("calc112()"); w8(400); assert RT(), L; J("()=>{const s=loadState();s.trips[0].route.go=Date.now();saveState(s)}")
        if L != 'bg': J("()=>{res112('t')}"); w8(100); x = J("res112('t'),modalBody.textContent"); x = re.sub('Мюнхен|Виена|Белград|София|Истанбул|Измир|Дьор|Пловдив|Moderna|България, лято', '', x); assert not re.search('[а-яА-Я]{3}', x), (L, x)
        for W, Z in ((375, 110), (430, 100), (375, 140), (320, 100)):
            p.set_viewport_size({'width': W, 'height': 812}); J("z=>{const a=a11yGet();a.zoom=z;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()}", Z)
            for v in ("openTrip('t')", "form112('t')", "res112('t')", "tol112('t')", "tr112('t')", "sts112('t',0)", "go112('t')", "pay112('t','v:AT')", "pick112('c')"):
                J("()=>{" + v + "}"); w8(250); b = J("(()=>{const m=document.querySelector('#modal .modal-content')||modalBody,R=m.getBoundingClientRect().right;return [...modalBody.querySelectorAll('.x98 *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('svg,.way112')&&(r.right>R+1||(/^(BUTTON|B|STRONG)$/.test(e.tagName)&&e.scrollWidth>e.clientWidth+2&&e.clientWidth)||(e.matches('.q,.n57-t')&&e.offsetWidth<70))}).map(e=>e.tagName+':'+e.textContent.slice(0,40))})()"); assert not b, (L, W, Z, v, b[:5])
        J("closeModal()")
"""
exec(ns['pre'] + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b112', 'MOCK': MOCK})
