# 3.10: „Цени наблизо“ (местоположение, пощенски код, радиус, ключове, без ключ, без интернет), „Заредих тук“, плочките „Гориво“
import os, sys
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
MOCK = r"""
window.FU={calls:[],keys:{},loc:'ok',fail:'',n:0,next:null};
{const R=[['11111111-0000-0000-0000-000000000001','JET','Hauptstr. 12','Laupheim',1.8,true,1.619,1.689,1.749],['11111111-0000-0000-0000-000000000002','HEM','Bahnhofstr. 40','Laupheim',3.1,true,1.629,1.679,1.739],['11111111-0000-0000-0000-000000000003','Aral','Berliner Allee 5','Laupheim',0.9,true,1.669,1.729,1.789],['11111111-0000-0000-0000-000000000004','Shell','Ringstr. 88','Laupheim',2.4,true,1.679,null,1.799],['11111111-0000-0000-0000-000000000005','ESSO','Am Markt 3','Laupheim',4.6,false,1.589,1.6,1.7],['11111111-0000-0000-0000-000000000006','AVIA','Dorfstr. 1','Achstetten',12.4,true,1.599,1.659,1.719]];
window.FU.rows=(src,rad)=>R.map(r=>{const x={id:src==='tk'?r[0]:(src==='g'?'gChIJ_':'a48.1,9.')+r[0].slice(-1),name:r[1],addr:r[2],city:src==='g'?'':r[3],lat:48.2,lng:9.8,dist:r[4]};if(src)Object.assign(x,{open:r[5],diesel:r[6],e10:r[7],e5:r[8]});if(src==='g')x.upd={diesel:Date.now()-(r[1]==='JET'?3*864e5:36e5),e10:Date.now(),e5:Date.now()};return x}).filter(x=>src==='tk'||x.dist<=rad);
const h={postMessage:async m=>{const F=window.FU;F.calls.push(m);if(m.action==='status')return{keys:{tk:!!F.keys.tk,g:!!F.keys.g},loc:F.loc};
 if(m.action==='near'){F.n++;if(m.where==='here'){if(F.loc==='ask')F.loc='ok';if(F.loc==='no')throw new Error('noloc|')}else if(m.zip==='00000')throw new Error('zip|');if(F.fail)throw new Error(F.fail);const src=F.keys.tk?'tk':F.keys.g?'g':'';return{place:m.where==='zip'?'Laupheim':'',src,at:Date.now(),list:window.FU.rows(src,m.rad)}}
 if(m.action==='save'){if(!/^[0-9a-f-]{36}$/.test(m.key)&&m.src==='tk')throw new Error('form|');if(m.key.startsWith('dead'))throw new Error('auth|');F.keys[m.src]=1;return{ok:true}}
 if(m.action==='remove'){delete F.keys[m.src];return{ok:true}}
 if(m.action==='detail')return{whole:m.id.endsWith('3'),hours:[{t:'Mo-Fr',a:'06:00',b:'22:00'},{t:'Samstag',a:'07:00',b:'21:00'},{t:'Sonn- und Feiertag',a:'08:00',b:'20:00'}]};
 return{ok:true}}};
const add=()=>{const w=window.webkit=window.webkit||{};w.messageHandlers=w.messageHandlers||{};w.messageHandlers.fuel=h};add();window.FINANCE_LOCAL=1}
"""
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0].replace('p.add_init_script(INIT);', 'p.add_init_script(INIT); p.add_init_script(MOCK);')
probe = r"""
    import datetime
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    p.clock.set_system_time(datetime.datetime(2026, 12, 31, 15, 12))
    J("()=>{MODAL_LOCK=false;closeModal();window.C9ok=true;window.confirm=()=>C9ok;const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()}")
    def SET(fuel='diesel', tx=(('2026-12-01', 78, 91000, 48), ('2026-12-20', 67, 91700, 42))):
        J('''([f,tx])=>{const s=loadState();s.pockets=[];s.contracts=[];s.reminders=[];s.carParts=[];s.wallets=[{id:'w',name:'Моята сметка',icon:'🏦',balance:900}];s.cars=[{id:'c',make:'VW',model:'Golf',fuel:f}];s.defCar='c';
         s.transactions=tx.map((t,i)=>({id:'t'+i,type:'expense',category:'car',walletId:'w',tags:[],date:t[0],amount:t[1],car:{id:'c',kind:'fuel',...(t[2]?{km:t[2]}:{}),...(t[3]?{liters:t[3]}:{}),full:true}}));saveState(s);asOf('car').period='year';asOf('car').ent='all';render()}''', [fuel, list(tx)])
    TX = lambda q='#modalBody': J("q=>(document.querySelector(q)?.textContent||'').replace(/\\s+/g,' ')", q)
    NM = lambda: J("[...document.querySelectorAll('#w110 .n57-row .n57-t b')].map(e=>e.textContent)")
    CAR = lambda: (J("()=>{closeModal();open98('car')}"), w8(500))
    CL = lambda a: J("a=>FU.calls.filter(x=>x.action===a)", a)
    def click(t, box='#modalBody'): J("([t,b])=>{const e=[...document.querySelectorAll(b+' button')].find(x=>x.textContent.replace(/\\s+/g,' ').trim().startsWith(t));if(!e)throw new Error('няма бутон '+t);e.click()}", [t, box]); w8(150)
    # първи път: редът е там, но нищо не се търси само
    SET(); CAR(); assert 'виж бензиностанциите около теб' in TX('#g110') and not CL('near'), TX('#g110')
    J("document.getElementById('g110').click()"); w8(150); t = TX(); assert 'От Tankerkönig или от Google' in t and 'Може и без него' in t, t
    # сгрешен ключ казва веднага, нищо не се отваря
    J("document.getElementById('k110a').value='abc'"); click('Продължи'); assert 'не прилича на ключ' in TX()
    J("document.getElementById('k110a').value='dead0000-0000-0000-0000-000000000000'"); click('Продължи'); assert 'Ключът не работи' in TX() and not CL('near')
    # без ключ: станциите без цени
    J("document.getElementById('k110a').value=''"); click('Продължи'); w8(200); t = TX(); assert NM() == ['Aral', 'JET', 'Shell', 'HEM', 'ESSO'] and '€' not in t and 'Цените идват, когато въведеш ключа' in t and 'Apple Карти' in t, (NM(), t)
    assert CL('near')[-1] == {'action': 'near', 'where': 'here', 'zip': '', 'rad': 5}, CL('near')
    click('Цените идват'); w8(100); t = TX(); assert 'Tankerkönig' in t and t.count('липсва') == 2 and 'Google' in t, t
    # ключът: стъпките и линкът, после цените веднага
    J("keyW110('tk')"); w8(100); assert J("document.querySelector('.lnk111').href") == 'https://onboarding.tankerkoenig.de/'; click('Нататък'); click('Нататък'); t = TX(); assert 'Smartphone-App' in t and 'Registrieren' in t; click('Нататък')   # 3.11: по една стъпка на екран
    J("document.getElementById('k110b').value='12345678-0000-0000-0000-000000000000'"); click('Провери и запази'); w8(300); t = TX(); assert NM() == ['JET', 'HEM', 'Aral', 'Shell', 'ESSO'], NM(); assert '1,619 €най-евтина' in t and 'CC BY 4.0' in t and 'обновено в 15:12 · до 5 km' in t and 'затворено' in t, t
    assert J("Object.keys(localStorage).filter(k=>localStorage.getItem(k).includes('12345678-0000')).length") == 0   # ключът не остава в страницата
    assert not J("JSON.stringify(loadState()).includes('12345678-0000')")
    click('По близост'); assert NM() == ['Aral', 'JET', 'Shell', 'HEM', 'ESSO'], NM(); click('По цена')
    click('E10'); assert NM() == ['HEM', 'JET', 'Aral', 'Shell', 'ESSO'], NM(); click('Дизел')
    # радиус: в 15 км влиза и AVIA, без ново питане; пощенски код: ново питане, чак при 5 цифри
    n = J("FU.n"); J("rad110()"); w8(100); J("[...document.querySelectorAll('#n61sl [data-i]')].find(b=>b.textContent==='15 km').click()"); w8(150); assert NM()[0] == 'AVIA' and J("FU.n") == n, NM()
    click('Друго място'); assert J("FU.n") == n and NM() == []; J("()=>{const e=document.getElementById('z110');e.value='884';zip110(e)}"); assert J("FU.n") == n
    J("()=>{const e=document.getElementById('z110');e.value='88 477';zip110(e)}"); w8(200); assert CL('near')[-1]['zip'] == '88477' and CL('near')[-1]['rad'] == 15 and 'Laupheim' in TX('#w110 .tp110') and NM(), TX()
    J("()=>{const e=document.getElementById('z110');e.value='00000';zip110(e)}"); w8(200); assert 'Няма такъв пощенски код' in TX() and NM() == []
    click('Около мен'); w8(200); J("()=>{set110({rad:5});load110()}"); w8(200)
    # най-много веднъж в минута: чака и само търси пак
    J("()=>{FU.fail='wait|2'}"); click('Обнови'); assert 'следващото търсене' in TX() and NM()[0] == 'JET', TX(); J("()=>{FU.fail=''}"); n = J("FU.n"); w8(2900); assert J("FU.n") == n + 1 and 'обновено' in TX('.tp110')
    # без интернет: старите цени с часа им; без достъп до местоположението
    J("()=>{FU.fail='net|'}"); click('Обнови'); t = TX(); assert 'Няма връзка' in t and 'от 15:12' in t and 'Опитай пак' in t and NM()[0] == 'JET', t
    J("()=>{FU.fail='';FU.loc='no'}"); click('Опитай пак'); assert 'Няма достъп до местоположението' in TX() and 'пощенски код' in TX(); J("()=>{FU.loc='ok'}"); click('Опитай пак'); assert 'Няма достъп' not in TX()
    # станцията
    J("st110('11111111-0000-0000-0000-000000000001')"); w8(250); t = TX(); assert 'отворено до 22:00' in t and '1,619 €' in t and '1,689 €' in t and '1,749 €' in t and 'За 45 литра: 72,86 €. При Aral, най-близката, са 75,11 €.' in t, t
    J("st110('11111111-0000-0000-0000-000000000003')"); w8(250); t = TX(); assert 'отворено денонощно' in t and 'При JET, най-евтината, са 72,86 €' in t, t; assert 'денонощно' in J("(()=>{list110();return document.getElementById('w110').textContent})()")
    assert J('''[['Mo-Fr','Do'],['täglich','x'],['Montag bis Mittwoch',''],['täglich außer Sonn- und Feiertagen',''],['Sa, So',''],['Donnerstag','x'],['Fr-Di',''],['So-Do','x']].map(x=>today110([{t:x[0],a:'06:00',b:'22:00'}]))''') == ['22:00', '22:00', '', '', '', '22:00', '', '22:00']   # 31.12.2026 е четвъртък
    J("st110('11111111-0000-0000-0000-000000000001')"); w8(200); click('Път дотам'); J("[...document.querySelectorAll('#n61sl [data-i]')].find(b=>b.textContent==='Apple Карти').click()"); w8(100); assert CL('route')[-1] == {'action': 'route', 'lat': 48.2, 'lng': 9.8, 'name': 'JET'}
    # „Заредих тук“: литрите от сумата, сметката я избира той
    click('Заредих тук'); w8(200); t = TX(); assert 'JET, Hauptstr. 12' in t and 'цената е от 15:12' in t and 'Избери сметка' in t, t; V = lambda k: J("k=>modalBody.querySelector('[data-k='+k+']').value", k); assert V('pl') == '1,619 €' and V('name') == 'JET', (V('pl'), V('name'))
    J("()=>{const e=modalBody.querySelector('[data-k=sum]');e.value='72,86';in98(e,1)}"); assert V('l') == '45 л' and 'Количество · сметнато' in TX(), V('l')
    n = J("loadState().transactions.length"); J("addS98()"); assert J("loadState().transactions.length") == n
    J("chg110()"); w8(100); J("[...document.querySelectorAll('#n61sl [data-i]')].find(b=>b.textContent.startsWith('Aral')).click()"); w8(150); assert V('pl') == '1,669 €' and V('name') == 'Aral', V('pl')
    J("()=>{set98f('pl',1.619);set98f('km',92400);set98f('wal','w');set98f('full',true);addS98()}"); w8(250); x = J("loadState().transactions.at(-1)"); assert x['car'] == {'id': 'c', 'kind': 'fuel', 'km': 92400, 'liters': 45, 'fuel': 'diesel', 'full': True} and x['name'] == 'Aral' and x['amount'] == 72.86 and x['walletId'] == 'w', x; assert J("loadState().wallets[0].balance") == 827.14
    # обикновеният разход е същият: без станция няма ново поле
    J("add98('c','fuel')"); w8(150); assert not J("!!modalBody.querySelector('[data-k=pl]')") and not J("!!modalBody.querySelector('.g110')"); J("()=>{Object.assign(F98.d,{sum:50,wal:'w',full:true});addS98()}"); w8(200); assert 'liters' not in J("loadState().transactions.at(-1).car")
    # редът в колата и само един път в минута
    CAR(); n = J("FU.n"); assert 'дизел · JET · 1,8 km' in TX('#g110') and '1,619 €' in TX('#g110'), TX('#g110'); J("n75Redraw()"); w8(200); assert J("FU.n") == n
    # Google: резерва; стара цена не е „най-евтина“; не се пази; към Apple Карти без име
    J("()=>{FU.keys={g:1};NB110.at=0;NB110.tried=0;near110('c');load110()}"); w8(300); t = TX(); assert NM()[0] == 'HEM' and 'Google Maps' in t and 'Tankerkönig.de' not in t and 'от 28.12.' in t, (NM(), t); assert J("localStorage.getItem('finance_fuel_last')") is None
    J("st110('gChIJ_2')"); w8(150); click('Път дотам'); J("[...document.querySelectorAll('#n61sl [data-i]')].find(b=>b.textContent==='Apple Карти').click()"); w8(100); assert CL('route')[-1]['name'] == ''
    J("keyW110('g')"); w8(100); t = TX(); assert 'Махни ключа' in t and '30 на ден' in t; click('Махни ключа'); w8(200); assert TX().count('липсва') == 2
    J("()=>{FU.keys={g:1};FU.fail='limit|';near110('c');NB110.keys={g:true};load110()}"); w8(200); assert 'Стига за днес' in TX(); J("()=>{FU.fail='';FU.keys={tk:1};load110()}"); w8(200)
    # електрическа, газ: няма такъв ред; без нито едно зареждане го има
    SET('ev'); CAR(); assert not J("!!document.getElementById('g110')"); SET('lpg'); CAR(); assert not J("!!document.getElementById('g110')"); SET('plus', ()); CAR(); assert J("document.querySelectorAll('#g110').length") == 1 and J("NB110.f") == 'e5'
    # плочките: текстът се побира, малкият текст не се смалява
    for L in ('bg', 'de', 'en'):
        J("l=>localStorage.setItem('finance_lang',l)", L); p.reload(); w8(1300); J("()=>{MODAL_LOCK=false;closeModal();FU.keys={tk:1}}")
        for W, Z in ((375, 110), (430, 110), (375, 140), (320, 100)):
            p.set_viewport_size({'width': W, 'height': 812}); J("z=>{const a=a11yGet();a.zoom=z;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()}", Z); SET('diesel', (('2026-11-20', 145, 0, 67), ('2026-12-31', 96.33, 92000, 45.5))); CAR(); w8(350)
            b = J("[...document.querySelectorAll('.f98g>div,.f98g small,.f98g b,#g110,#g110 b,#g110 small')].filter(e=>{const c=e.closest('.f98g>div,#g110').getBoundingClientRect(),r=e.getBoundingClientRect();return e.scrollWidth>e.clientWidth+1||r.right>c.right+1||r.bottom>c.bottom+1||r.right>innerWidth}).map(e=>e.textContent)"); assert not b, (L, W, Z, b)
            assert J("Math.min(...[...document.querySelectorAll('.f98g small')].map(e=>parseFloat(getComputedStyle(e).fontSize)))") >= 12, (L, W, Z)
            for v in ("near110('c')", "st110('11111111-0000-0000-0000-000000000001')", "(keys110(),0)", "keyW110('tk')", "keyW110('g')", "first110()", "(closeModal(),here110('11111111-0000-0000-0000-000000000003'),0)"):
                J("()=>{" + v + "}"); w8(120); b = J("(()=>{const m=document.querySelector('#modal .modal-content')||modalBody,R=m.getBoundingClientRect().right;return [...modalBody.querySelectorAll('.x98 *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('.kk98,svg')&&(r.right>R+1||(/^(BUTTON|B)$/.test(e.tagName)&&e.scrollWidth>e.clientWidth+2&&e.clientWidth))}).map(e=>e.tagName+':'+e.textContent.slice(0,40))})()"); assert not b, (L, W, Z, v, b[:5])
            J("()=>{closeModal();n75Close()}")
"""
exec(pre + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b110', 'MOCK': MOCK})
