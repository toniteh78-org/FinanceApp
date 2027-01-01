# 3.11: частично зареждане („Пълен“/„Частично“, „засега около“), от кога е цената, ключ стъпка по стъпка, едно поле, радиус, отчет на три езика
import os, sys
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
src = open(os.path.join(T, 't_b110.py'), encoding='utf-8').read()
ns = {'__file__': os.path.join(T, 't_b110.py'), '__name__': 'x'}
exec(src[:src.index('probe = r"""')], ns)
MOCK = ns['MOCK'].replace("const src=F.keys.tk?'tk':F.keys.g?'g':'';return{", "const src=F.keys.tk&&(m.rad<=25||!F.keys.g)?'tk':F.keys.g?'g':'';return{...(m.wide&&src==='g'?{wide:true,part:!!F.part}:{}),")
assert MOCK != ns['MOCK']
probe = r"""
    import datetime
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    p.clock.set_system_time(datetime.datetime(2026, 12, 31, 15, 12))
    READY = lambda: J("()=>{MODAL_LOCK=false;closeModal();window.confirm=()=>true;const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()}")
    READY()
    def SET(tx, names=()):
        J('''([tx,nm])=>{const s=loadState();s.pockets=[];s.contracts=[];s.reminders=[];s.carParts=[];s.wallets=[{id:'w',name:'Сметка',icon:'🏦',balance:900}];s.cars=[{id:'c',make:'VW',model:'Golf',fuel:'diesel'}];s.defCar='c';
         s.transactions=[...tx.map((t,i)=>({id:'t'+i,type:'expense',category:'car',walletId:'w',tags:[],date:t[0],amount:t[1],car:{id:'c',kind:'fuel',...(t[2]?{km:t[2]}:{}),...(t[3]?{liters:t[3]}:{}),full:t[4]!==0}})),...nm.map((n,i)=>({id:'r'+i,type:'expense',category:'car',walletId:'w',tags:[],date:'2026-11-0'+(i+1),name:n,amount:100+i,car:{id:'c',kind:'repair'}}))];saveState(s);asOf('car').period='all';asOf('car').ent='all';render()}''', [tx, list(names)])
    TX = lambda q='#modalBody': J("q=>(document.querySelector(q)?.textContent||'').replace(/\\s+/g,' ')", q)
    R = lambda a='0000-01-01': J("a=>{const r=areaCalc(loadState(),AREAS.car,a,'2026-12-31','c'),q=x=>x==null?null:Math.round(x*1e4)/1e4;return{cons:q(r.cons),fk:q(r.fuelPerKm),est:r.est&&[q(r.est.cons),q(r.est.per)]}}", a)
    CAR = lambda: (J("()=>{closeModal();open98('car')}"), w8(500))
    def click(t, box='#modalBody'): J("([t,b])=>{const e=[...document.querySelectorAll(b+' button')].find(x=>x.textContent.replace(/\\s+/g,' ').trim().startsWith(t));if(!e)throw new Error('няма бутон '+t);e.click()}", [t, box]); w8(150)
    CL = lambda a: J("a=>FU.calls.filter(x=>x.action===a)", a)

    # --- частично: неговият пример. Точното стои, „засега около“ брои и частичното
    f0, f1, half, full = ['2026-12-01', 70, 100000, 40], ['2026-12-20', 70, 100600, 40], ['2026-12-28', 20, 100800, 10, 0], ['2026-12-31', 45, 101200, 30]
    SET([f0, f1]); assert R() == {'cons': 6.6667, 'fk': .1167, 'est': None}, R()
    SET([f0, f1, half]); assert R() == {'cons': 6.6667, 'fk': .1167, 'est': [6.25, .1125]}, R(); CAR(); t = TX('#anBody'); assert '6,7 лна 100 кмзасега около 6,3 л' in t and '0,12 €засега около 0,11 €' in t, t
    SET([f0, f1, half, full]); assert R() == {'cons': 6.6667, 'fk': .1125, 'est': None}, R()
    SET([['2026-12-01', 20, 100000, 12, 0], ['2026-12-10', 20, 100200, 12, 0], ['2026-12-20', 20, 100400, 12, 0]]); assert R() == {'cons': None, 'fk': None, 'est': [6, .1]}, R(); CAR(); assert '—на 100 кмзасега около 6,0 л' in TX('#anBody'), TX('#anBody')
    SET([f0, f1, ['2026-12-28', 20, 100800, 0, 0]]); assert R()['est'] == [6.6667, .1167], R()   # без литри: не се брои нито то, нито пътят до него
    SET([f0, f1, ['2026-12-28', 20, 0, 10, 0]]); assert R()['est'] is None, R()
    SET([['2026-11-20', 70, 99400, 40], f0, half]); assert R('2026-12-15')['est'] == [1.25, .025], R('2026-12-15')
    # --- нищо не е избрано предварително и без избор не се записва (и в двата прозореца)
    SET([f0, f1]); n = J("loadState().transactions.length"); J("add98('c','fuel')"); w8(150); assert J("modalBody.querySelectorAll('.fu111 .on').length") == 0
    J("()=>{Object.assign(F98.d,{sum:20,l:10,km:100800,wal:'w'});addS98()}"); w8(100); assert J("loadState().transactions.length") == n and J("!!modalBody.querySelector('.fu111.no')")
    click('Частично'); J("addS98()"); w8(200); x = J("loadState().transactions.at(-1)"); assert x['car']['full'] is False and x['car']['liters'] == 10, x
    J("add98('c','fuel')"); w8(100); click('Пълен'); J("()=>{Object.assign(F98.d,{sum:45,l:30,km:101200,wal:'w'});addS98()}"); w8(200); assert J("loadState().transactions.at(-1).car.full") is True
    J("add98('c','repair')"); w8(100); assert not J("!!modalBody.querySelector('.fu111')"); J("()=>{Object.assign(F98.d,{sum:45,wal:'w',name:'Ремонт'});addS98()}"); w8(200); assert 'full' not in J("loadState().transactions.at(-1).car")
    n = J("loadState().transactions.length"); J("add98('c','fuel')"); w8(100); click('Частично'); J("()=>{Object.assign(F98.d,{sum:15,l:8,wal:'w'});addX98()}"); w8(500); assert J("carFull.value") == '0' and J("document.querySelector('#carFuelBox .fu111 .on').textContent") == 'Частично'
    J("()=>{carFull.value='';saveTx()}"); w8(200); assert J("loadState().transactions.length") == n; J("full111(false)"); J("saveTx()"); w8(400); assert J("loadState().transactions.length") == n + 1 and J("loadState().transactions.at(-1).car.full") is False
    i = J("loadState().transactions.at(-1).id"); J("i=>openTxModal(i)", i); w8(300); assert J("carFull.value") == '0'; J("i=>saveTx(i)", i); w8(300); assert J("i=>loadState().transactions.find(t=>t.id===i).car.full", i) is False
    J("()=>{const s=loadState();delete s.transactions[0].car.full;saveState(s);openTxModal('t0')}"); w8(300); assert J("carFull.value") == '1'; J("closeModal()")   # старите записи без поле са пълни, както досега

    # --- първият прозорец приема и ключ от Google
    GK = 'AIza' + 'x' * 35; SET([f0, f1]); CAR(); J("near110('c')"); w8(150); assert 'От Tankerkönig или от Google' in TX(); J("k=>{document.getElementById('k110a').value=k}", GK); click('Продължи'); w8(300)
    assert CL('save')[-1]['src'] == 'g' and not J("k=>Object.keys(localStorage).some(x=>localStorage.getItem(x).includes(k))", GK), CL('save')
    # --- от кога е всяка цена
    t = TX(); assert 'търсено в 15:12' in t and 'обновено' not in t and '1,629 €най-евтинаднес 14:12' in t and '1,619 €от 28.12.' in t, t
    assert J("[Date.now()-26*36e5,0,new Date('2025-05-03T10:00').getTime()].map(ts111)") == ['вчера 13:12', 'няма час', 'от 03.05.2025']
    J("()=>{NB110.list[0].upd={};st110(NB110.list[0].id)}"); w8(150); assert TX('.pp110').count('няма час') == 3, TX('.pp110')
    J("()=>{list110();st110('gChIJ_2')}"); w8(150); click('Заредих тук'); w8(150); assert 'цената е от 14:12' in TX(), TX()
    J("()=>{FU.keys={tk:1};NB110.at=0;NB110.tried=0;near110('c');load110()}"); w8(300); t = TX(); assert 'обновено в 15:12' in t and 'няма час' not in t and 'най-евтина' in t, t   # Tankerkönig е на живо
    # --- радиус: пише се свободно; голям радиус търси на няколко места само при смяна или „Обнови“
    J("()=>{FU.keys={g:1};NB110.at=0;NB110.tried=0;load110()}"); w8(300); assert 'wide' not in CL('near')[-1]
    J("()=>{const e=document.getElementById('r111');e.value='37';e.dispatchEvent(new Event('change'))}"); w8(300); assert CL('near')[-1] == {'action': 'near', 'where': 'here', 'zip': '', 'rad': 37, 'wide': True} and 'до 37 km' in TX() and '7 търсения от 30' in TX(), (CL('near')[-1], TX())
    J("load110()"); w8(200); assert 'wide' not in CL('near')[-1] and '„Обнови“ търси в целия радиус' in TX(); J("FU.part=1"); click('Обнови'); w8(100); assert CL('near')[-1]['wide'] and 'не целият радиус' in TX(); J("FU.part=0")
    for v, w in (('0', 37), ('', 37), ('999', 200), ('3', 3)): J("v=>rad111(v)", v); w8(150); assert J("set110().rad") == w, (v, J("set110().rad"))
    J("()=>{FU.keys={tk:1};load110()}"); w8(200); n = J("FU.n"); J("rad111('20')"); w8(150); assert J("FU.n") == n; J("rad111('60')"); w8(150); assert 'Tankerkönig търси най-много до 25 km' in TX(), TX(); n = J("FU.n"); J("()=>{FU.keys={tk:1,g:1};NB110.keys=FU.keys;rad111('80')}"); w8(300); assert J("NB110.src") == 'tk' and J("FU.n") == n; J("rad111('5')"); w8(300); assert J("NB110.src") == 'tk'
    # --- ключ: една стъпка на екран, помни се докъде си; едно поле познава двата
    J("()=>{FU.keys={};NB110.keys={};keys110()}"); w8(200); J("()=>{document.getElementById('k110b').value='kratko';ks110('')}"); w8(150); assert 'не прилича на ключ' in TX()
    J("k=>{document.getElementById('k110b').value=k;ks110('')}", GK); w8(300); assert J("FU.keys.g") == 1; J("()=>{FU.keys={};keys110()}"); w8(200); J("()=>{document.getElementById('k110b').value='12345678-0000-0000-0000-000000000000';ks110('')}"); w8(300); assert J("FU.keys.tk") == 1
    J("()=>{FU.keys={};NB110.keys={};keyW110('g')}"); w8(100); U = []
    for i in range(6):
        t = TX(); assert f'Стъпка {i + 1} от 6' in t and J("modalBody.querySelectorAll('.s111').length") == 1 and J("modalBody.querySelectorAll('details').length") == 1, t; U.append(J("modalBody.querySelector('.lnk111')?.href||''"))
        if i < 5: assert 'Накрая виждаш' in t; click('Нататък')
    assert [u.replace('https://console.cloud.google.com/', '') for u in U] == ['', 'projectcreate', 'billing', 'apis/library/places.googleapis.com', 'google/maps-apis/credentials', ''], U
    J("()=>{closeModal();keyW110('g')}"); w8(100); assert 'Стъпка 6 от 6' in TX(); click('Назад'); assert 'Maps Platform API Key' in TX() and 'Create credentials' in TX(); J("go111('g',0)"); w8(100); click('Вече имам ключ'); assert 'Стъпка 6 от 6' in TX()
    J("()=>{FU.keys={g:1};NB110.keys={g:true};keyW110('g')}"); w8(100); t = TX(); assert 'Ключът е въведен' in t and 'Махни ключа' in t; click('Покажи стъпките'); assert 'Стъпка 1 от 6' in TX()

    # --- отчетът: преводът, непознатото, данните не се пипат
    TR = lambda x, to: J("([x,to])=>{const r=trn111(x,to);return[r.t,r.bad]}", [x, to])
    for a, de, en in (('Смяна на масло', 'Ölwechsel', 'Oil change'), ('Предни накладки и дискове', 'Bremsscheiben und Beläge vorne', 'Front brake discs and pads'), ('Зимни гуми, 4 броя', 'Winterreifen, 4 Stück', 'Winter tyres, 4 pcs'), ('Акумулатор Bosch', 'Batterie Bosch', 'Battery Bosch'), ('Смяна на спирачни дискове отзад', 'Wechsel: Bremsscheiben hinten', 'Replacement: brake discs rear'), ('Масло 5W-30', 'Öl 5W-30', 'Oil 5W-30'), ('Ремонти и сервиз', 'Reparatur & Service', 'Repairs & service')):
        assert TR(a, 'de') == [de, False] and TR(a, 'en') == [en, False] and TR(a, 'bg') == [a, False], (a, TR(a, 'de'), TR(a, 'en'), TR(a, 'bg'))
    assert TR('Ölwechsel', 'bg') == ['Смяна на масло', False] and TR('Bremsbeläge vorne', 'en') == ['Brake pads front', False] and TR('Zahnriemen', 'de') == ['Zahnriemen', False], TR('Bremsbeläge vorne', 'en')
    assert TR('Оправих джаджата', 'de')[1] and not TR('Bosch Car Service', 'de')[1]
    SET([f0, f1], ['Смяна на масло', 'Оправих джаджата', 'Предни накладки']); s0 = J("JSON.stringify(loadState())"); J("report98('c')"); w8(200); assert 'Това не го знам' not in TX() and J("F98.d.lang") == 'bg'
    H = lambda l: J("l=>{const s=loadState();return in111(l,()=>repHtml98(s,s.cars[0],{...F98.d,lang:l})).html}", l)
    b = H('bg'); assert 'Направено по колата' in b and 'Смяна на масло' in b
    click('Deutsch'); t = TX(); assert 'Това не го знам' in t and 'Преведено' in t and J("modalBody.querySelectorAll('.w111 input').length") == 1, t
    J("()=>{const e=modalBody.querySelector('.w111 input');e.value='Gerät repariert';tw111(e,'de')}"); d = H('de'); assert 'Am Auto gemacht' in d and 'Ölwechsel' in d and 'Gerät repariert' in d and 'Bremsbeläge vorne' in d and not __import__('re').search('[а-яА-Я]', d), d
    click('English'); assert 'Това не го знам' in TX(); e = H('en'); assert 'Done on the car' in e and 'Oil change' in e and 'Front brake pads' in e and 'Оправих джаджата' in e, e
    click('Deutsch'); assert 'Това не го знам' in TX() and J("modalBody.querySelector('.w111 input').value") == 'Gerät repariert'; click('Виж'); assert J("[...modalBody.querySelectorAll('.w111 input')].map(e=>e.value).sort().join('|')") == 'Bremsbeläge vorne|Gerät repariert|Ölwechsel'
    assert J("JSON.stringify(loadState())") == s0 and J("C3('а','b','c')") == 'а'   # записите и езикът на приложението са същите

    # --- нищо не излиза извън екрана, на трите езика и с голям текст
    for L in ('bg', 'de', 'en'):
        J("l=>localStorage.setItem('finance_lang',l)", L); p.reload(); w8(1300); READY(); J("()=>{FU.keys={g:1}}")
        for W, Z in ((375, 110), (430, 100), (375, 140), (320, 100)):
            p.set_viewport_size({'width': W, 'height': 812}); J("z=>{const a=a11yGet();a.zoom=z;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()}", Z); SET([f0, f1, half], ['Смяна на масло', 'Оправих джаджата']); CAR(); w8(250)
            b = J("[...document.querySelectorAll('.n75-3.d2>div,.n75-3.d2 *,.f98g>div,.f98g *')].filter(e=>{const c=e.closest('.n75-3>div,.f98g>div').getBoundingClientRect(),r=e.getBoundingClientRect();return r.right>c.right+1||r.bottom>c.bottom+1||r.right>innerWidth}).map(e=>e.textContent)"); assert not b, (L, W, Z, b)
            J("()=>{near110('c');rad111('60')}"); w8(200); assert J("(()=>{const r=[...document.querySelectorAll('#w110 .n57-row')];return r.length>3&&r.every(e=>e.querySelector('.n57-t').offsetWidth>70&&e.offsetHeight<150)})()"), (L, W, Z)   # името на станцията има място
            for v in ["near110('c');rad111('60')", "st110('gChIJ_2')", "(NB110.keys={},keys110(),0)", *[f"step111('g',si111('g',{i}))" for i in range(6)], *[f"step111('tk',si111('tk',{i}))" for i in range(4)], "add98('c','fuel')", "(report98('c'),set98f('lang','de'),set98f('tv',true))"]:
                J("()=>{" + v + "}"); w8(120); b = J("(()=>{const m=document.querySelector('#modal .modal-content')||modalBody,R=m.getBoundingClientRect().right;return [...modalBody.querySelectorAll('.x98 *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('.kk98,svg')&&(r.right>R+1||(/^(BUTTON|B|A|SUMMARY)$/.test(e.tagName)&&e.scrollWidth>e.clientWidth+2&&e.clientWidth))}).map(e=>e.tagName+':'+e.textContent.slice(0,40))})()"); assert not b, (L, W, Z, v, b[:5])
            J("()=>{closeModal();n75Close()}")
"""
exec(ns['pre'] + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b111', 'MOCK': MOCK})
