# 3.09: колата — цената на км от пълен до пълен резервоар, липсващи данни, делено, сгрешен километраж; „Портфолио“ не е залепено за картата
import os, sys
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r"""
    import datetime
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    p.clock.set_system_time(datetime.datetime(2026, 12, 31, 12, 0))
    J("()=>{MODAL_LOCK=false;closeModal();window.C9=[];window.C9ok=true;window.confirm=m=>{C9.push(m);return C9ok};const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()}")
    def SET(tx,odo='[]',own='null',cars=1,extra=''):
        J('''([tx,odo,own,cars])=>{const s=loadState();s.pockets=[];s.contracts=[];s.reminders=[];s.carParts=[];s.wallets=[{id:'w',name:'A',icon:'🏦',balance:0}];s.cars=[{id:'c',make:'VW',model:'Golf',fuel:'e10',odo:JSON.parse(odo),...(own?{own:JSON.parse(own)}:{})}];if(cars>1)s.cars.push({id:'d',make:'BMW',model:'1',fuel:'diesel'});s.defCar='c';
         s.transactions=tx.map((t,i)=>({id:'t'+i,type:'expense',category:'car',walletId:'w',tags:[],date:t[0],amount:t[1],car:{id:t[6]||'c',kind:t[2],...(t[3]?{km:t[3]}:{}),...(t[4]?{liters:t[4]}:{}),...(t[2]==='fuel'?{full:t[5]!==0}:{})},...(t[7]?{split:t[7]}:{})}));saveState(s)}''',[tx,odo,own,cars])
    R=lambda a='2026-12-01',b='2026-12-31',id='c',v='mine':J("([a,b,i,v])=>{const r=areaCalc(v?shareView(loadState(),v):loadState(),AREAS.car,a,b,i);const q=x=>x==null?null:Math.round(x*1e4)/1e4;return{km:r.km,total:q(r.total),fuel:q(r.fuelCost),cons:q(r.cons),ppl:q(r.ppl),perKm:q(r.perKm),fuelPerKm:q(r.fuelPerKm),check:q(r.cons*r.ppl/100)}}",[a,b,id,v])
    A='0000-01-01'

    eq = lambda a, b: a is not None and abs(a - b) < .0002
    A = '0000-01-01'; K = 70 / 600; f = [['2026-12-01', 70, 'fuel', 100000, 40], ['2026-12-10', 70, 'fuel', 100600, 40], ['2026-12-20', 70, 'fuel', 101200, 40]]
    def OK(name, tx, cons=6.6667, per=K, fuel=K, **k):
        SET(tx, **{x: k.pop(x) for x in ('odo', 'own', 'cars') if x in k}); x = R(k.pop('a', A), id=k.pop('id', 'c')); assert eq(x['cons'], cons) and eq(x['fuelPerKm'], fuel) and eq(x['perKm'], per), (name, x)
        for q, v in k.items(): assert eq(x[q], v), (name, q, x)
    M = lambda i, j, v: [[*r[:j], v, *r[j + 1:]] if n == i else r for n, r in enumerate(f)]
    OK('три пълни', f, km=1200, total=210, ppl=1.75); OK('две', f[:2]); OK('с предишно', [['2026-11-20', 70, 'fuel', 99400, 40]] + f, a='2026-12-01', km=1800)
    OK('без км по средата', M(1, 3, None)); OK('без литри', M(1, 4, None)); OK('последното без км', M(2, 3, None)); OK('купена', f, own='{"date":"2026-11-25","km":99500}'); OK('недопълнен накрая', f + [['2026-12-25', 35, 'fuel', 101500, 20, 0]])
    OK('половин по средата', [f[0], ['2026-12-05', 35, 'fuel', 100300, 20, 0], ['2026-12-10', 35, 'fuel', 100600, 20], f[2]]); OK('снимка на таблото', f, odo='[{"date":"2026-12-28","km":101700}]', km=1700)
    OK('ремонт', f + [['2026-12-05', 300, 'repair', None]], per=K + 300 / 1200); OK('застраховка преди километрите', [['2026-02-01', 500, 'insurance', None]] + f)
    OK('дълга пауза', [['2026-08-01', 70, 'fuel', 95000, 40]] + f, a='2026-12-01'); OK('дълга пауза с ремонт', [['2026-08-01', 70, 'fuel', 95000, 40], ['2026-10-01', 620, 'repair', None]] + f, a='2026-12-01', per=K + 620 / 6200)
    OK('делено', [x + [1, 'c', {'p1': 35}] for x in f], per=K / 2, fuel=K / 2, ppl=1.75, total=105); OK('изцяло за друг', [f[0], [*f[1], 1, 'c', {'p1': 70}], f[2]], per=70 / 1200, fuel=70 / 1200)
    SET(f + [['2026-12-05', 80, 'fuel', 5000, 50, 1, 'd'], ['2026-12-15', 80, 'fuel', 5500, 50, 1, 'd']], cars=2); x = R(A, id='all'); assert x['km'] == 1700 and eq(x['fuelPerKm'], (140 + 80) / 1700), x
    SET([f[0]]); x = R(A); assert x['perKm'] is None and x['fuelPerKm'] is None and x['total'] == 70, x
    SET([f[0], ['2026-12-10', 70, 'fuel', 1006000, 40], f[2]]); x = R(A); assert x['km'] == 1200 and eq(x['fuelPerKm'], 140 / 1200) and eq(x['cons'], 80 / 12), x   # сгрешеното се прескача, литрите му остават
    # екранът
    HT = lambda per='all': J("p=>{asOf('car').period=p;asOf('car').ent='all';asOf('car').table=true;const d=document.createElement('div');d.innerHTML=n75AreaHtml(loadState(),AREAS.car);return d.textContent.replace(/\\s+/g,' ')}", per)
    SET(M(1, 3, None)); t = HT(); assert '0,12 € на км' in t and 'без покупката' in t and '1 зареждане е без километри или литри' in t and 'липсва зареждане' not in t, t
    SET([['2026-02-01', 500, 'insurance', None], ['2026-08-01', 70, 'fuel', 95000, 40]] + f); t = HT(); assert 'без платеното преди 01.08.2026' in t and 'Не се брои, липсва зареждане: 01.08.2026 – 01.12.2026' in t, t; t = HT('month'); assert 'км от 01.08.2026' in t, t
    SET([f[0]] + [['2026-12-28', 50, 'repair', 100900]]); t = HT(); assert 'трябват 2 пълни зареждания с километри' in t, t; SET([['2026-12-01', 20, 'care', None]]); assert 'няма километри' in HT()
    SET([x + [1, 'c', {'p1': 30}] for x in f]); t = HT(); assert '1,750 €' in t and '1,000 €' not in t, t; assert eq(J("base98(loadState()).ppl"), 1.75)
    SET(f); assert '0,12 € на км' in J("(()=>{const d=document.createElement('div');d.innerHTML=mine98(loadState(),loadState().cars[0]);return d.textContent.replace(/\\s+/g,' ')})()")
    SET([['2026-08-01', 70, 'fuel', 95000, 40]] + f); assert '0,12 € на км' in J("(()=>{const d=document.createElement('div');d.innerHTML=mine98(loadState(),loadState().cars[0]);return d.textContent.replace(/\\s+/g,' ')})()"); SET(f)
    J("()=>{const s=loadState();s.contracts=[{id:'k',name:'Leasing',amount:200,day:1,active:true,area:{type:'car',id:'c',kind:'rate'}}];s.cars[0].own={kind:'lease'};s.cars[0].fin={contractId:'k',rate:200,n:24,from:'2026-01-01'};s.transactions.push({id:'r1',type:'expense',category:'car',walletId:'w',tags:[],date:'2026-12-15',amount:200,contractId:'k'});saveState(s)}"); t = HT(); assert 'с вноските' in t and 'без покупката' not in t and eq(R(A)['perKm'], K + 200 / 1200), (t[:200], R(A))
    # сгрешен километраж: пита; „Не“ не записва
    SET(f); Q = lambda km, d, ex=None: J("([k,d,x])=>{C9.length=0;C9ok=false;const r=ok109(loadState(),'c',k,d,x);return [r,C9[0]||'']}", [km, d, ex])
    assert Q(101800, '2026-12-28') == [True, ''] and Q(100300, '2026-12-05') == [True, ''] and Q(100600, '2026-12-10', 't1') == [True, '']; x = Q(1018000, '2026-12-28'); assert x[0] is False and '1.018.000' in x[1] and '101.200' in x[1], x; assert Q(100900, '2026-12-28')[0] is False and Q(100900, '2026-12-05')[0] is False
    J("()=>{add98('c','fuel');Object.assign(F98.d,{sum:60,km:1018000,l:35,wal:'w',full:true});addS98()}"); assert J("loadState().transactions.length") == 3; J("()=>{C9ok=true;addS98()}"); w8(200); assert J("loadState().transactions.length") == 4
    SET(f); J("()=>{C9ok=false;C9.length=0;closeModal();openTxModal('t2')}"); w8(300); J("()=>{const e=document.getElementById('carKm');e.value=1012000;n80Save()}"); w8(200); assert J("[C9.length,loadState().transactions[2].car.km]") == [1, 101200], J("[C9,loadState().transactions[2].car.km]"); J("()=>{document.getElementById('carKm').value=101200;n80Save()}"); w8(200); assert J("C9.length") == 1 and J("loadState().transactions[2].car") == {'id': 'c', 'kind': 'fuel', 'km': 101200, 'liters': 40, 'fuel': 'e10', 'full': True}, J("loadState().transactions[2].car")
    # „Портфолио“: разстояние до картата, и в четирите ширини
    J("()=>{closeModal();const s=loadState();s.assets=[{id:'b',name:'Bitcoin',symbol:'BTC',type:'crypto',currentPrice:60000}];s.assetTxs=[{id:'1',assetId:'b',date:'2026-02-01',type:'buy',qty:.1,price:30000,fee:0}];saveState(s);goView('invest');render()}")
    for W in (320, 375, 393, 430):
        p.set_viewport_size({'width': W, 'height': 932}); J("document.getElementById('pricesAge').textContent='току-що'"); w8(150); g = J("(()=>{const q=s=>document.querySelector(s).getBoundingClientRect();return q('#allocBox').top-Math.max(q('#pricesAge').bottom,q('.pf-btns').bottom)})()"); assert 8 <= g <= 24, (W, g)
"""
exec(pre + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b109'})
