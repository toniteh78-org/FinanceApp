# 3.15: линк от карти в „Друго място“, линк от търсенето на Google, пряк път от „Споделяне“
import os, sys
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
src = open(os.path.join(T, 't_b110.py'), encoding='utf-8').read()
ns = {'__file__': os.path.join(T, 't_b110.py'), '__name__': 'x'}
exec(src[:src.index('probe = r"""')], ns)
sw = lambda f: open(os.path.join(T, '..', 'FinanceApp', f), encoding='utf-8').read()
assert all(f'case "{a}":' in sw('Fuel.swift') for a in ('hop', 'spot', 'spots')) and 'url.host == "ceni"' in sw('AppModel.swift') and 'appLink115(' in sw('AppModel.swift')
MOCK = ns['MOCK'] + r"""
{const old=window.webkit.messageHandlers.fuel.postMessage;window.LK={hop:{},spot:null,geo:[],poi:[],fail:'',slow:0};
window.webkit.messageHandlers.fuel.postMessage=async m=>{const L=window.LK;if(!['hop','spot','spots'].includes(m.action))return old(m);window.FU.calls.push(m);if(L.slow)await new Promise(r=>setTimeout(r,L.slow));if(L.fail)throw new Error(L.fail);
 if(m.action==='hop'){if(!L.hop[m.u])throw new Error('link|');return{urls:L.hop[m.u]}}
 if(m.action==='spot')return L.spot?L.spot(m):{n:'',st:'Donaustraße 12',ct:'Ulm',zip:'89073',cc:'DE',lat:m.lat,lng:m.lng};
 return{geo:L.geo,poi:L.poi}}}
"""
probe = r"""
    import datetime
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 430, 'height': 932}); SH = os.environ.get('SHOTS')
    p.clock.set_system_time(datetime.datetime(2027, 1, 5, 14, 20))
    def READY(z=110): J("z=>{MODAL_LOCK=false;closeModal();const a=a11yGet();a.zoom=z;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();FU.keys={tk:1,g:1};NB110.keys={tk:true,g:true}}", z)
    READY(); J("()=>{const s=loadState();s.wallets=[{id:'w',name:'Сметка',icon:'🏦',balance:900}];s.cars=[{id:'c',make:'VW',model:'Golf',fuel:'diesel'}];s.defCar='c';saveState(s);render()}")
    TX = lambda q='#modalBody': J("q=>(document.querySelector(q)?.textContent||'').replace(/\\s+/g,' ')", q).replace('\xa0', ' ')
    Z = lambda: J("document.getElementById('z110')?.value"); N = lambda: J("document.querySelectorAll('#w110 .n57-row').length"); CL = lambda a: J("a=>FU.calls.filter(x=>x.action===a)", a)
    def SHOT(n):
        if SH: w8(300); p.screenshot(path=f'{SH}/{n}.png')
    P = lambda u: J("u=>par115(u)", u)
    # --- разчитането: всеки вид линк
    G = 'https://www.google.com/maps'
    for u, pt in [
        (G + '/place/Aral/@48.3900,9.9800,17z/data=!3m1!4b1!4m6!3m5!1s0x479:0x1!8m2!3d48.4011!4d9.9876!16s%2Fg%2F1', [48.4011, 9.9876]),
        (G + '/place/Aral/@48.39,9.98,17z/data=!4m5!3m4!1s0x479!8m2!3d48.4011!4d9.9876', [48.4011, 9.9876]),
        (G + '/search/48.401100,+9.987600?entry=tts', [48.4011, 9.9876]),
        (G + '?q=48.4011,9.9876&z=17', [48.4011, 9.9876]), ('https://maps.google.com/?q=loc:48.4011,9.9876', [48.4011, 9.9876]),
        (G + '/@48.4011,9.9876,15z', [48.4011, 9.9876]), (G + '/place/48%C2%B024%2704.0%22N+9%C2%B059%2715.4%22E', [48.40111, 9.98761]),
        (G + '/dir/Schwendi/Ulm/@48.2,9.9,11z/data=!4m14!4m13!1m5!1m1!1s0x47!2m2!1d9.97!2d48.17!1m5!1m1!1s0x48!2m2!1d9.9876!2d48.4011!3e0', [48.4011, 9.9876]),
        (G + '/dir//48.4011,9.9876', [48.4011, 9.9876]), (G + '/dir/?api=1&origin=Schwendi&destination=48.4011,9.9876', [48.4011, 9.9876]),
        ('https://www.google.de/maps/place/X/data=!8m2!3d-33.5!4d-70.6', [-33.5, -70.6]), ('https://www.google.com.tr/maps?q=41.0,28.9', [41, 28.9]),
        ('https://maps.apple.com/?ll=48.4011,9.9876&q=Aral', [48.4011, 9.9876]), ('https://maps.apple.com/place?address=Donaustra%C3%9Fe%2012&coordinate=48.4011,9.9876&name=Aral', [48.4011, 9.9876]),
        ('https://maps.apple.com/?saddr=48.1,9.9&daddr=48.4011,9.9876', [48.4011, 9.9876]), ('https://maps.apple.com/directions?source=48.1,9.9&destination=48.4011,9.9876', [48.4011, 9.9876]),
        ('https://consent.google.com/m?continue=https%3A%2F%2Fwww.google.com%2Fmaps%3Fq%3D48.4011%2C9.9876&gl=DE', [48.4011, 9.9876]),
        ('Aral Ulm\nhttps://maps.apple.com/?ll=48.4011,9.9876&q=Aral', [48.4011, 9.9876])]:
        r = P(u); assert r and all(abs(a - b) < 1e-4 for a, b in zip(r['pt'], pt)), (u, r)
    assert P('https://maps.google.com?q=Aral,+Berliner+Allee+5,+88471+Laupheim&ftid=0x479:0x1&entry=gps&g_st=ic') == {'t': 'Aral, Berliner Allee 5, 88471 Laupheim'} and P(G + '/dir/?api=1&destination=Ulm')['t'] == 'Ulm' and P('https://www.google.com/search?q=Aral+Laupheim&kgmid=/g/1') == {'s': 'Aral Laupheim'}
    assert P('https://maps.app.goo.gl/qTWMwMHWtLZRGTbU7?g_st=ic') == {'hop': 'https://maps.app.goo.gl/qTWMwMHWtLZRGTbU7?g_st=ic'} and P('maps.app.goo.gl/abc')['hop'] and P('https://share.google/zYoh5L7Vmg7N5tEuP')['hop'] and P('https://www.google.com/share.google?q=abc')['hop'] and P('https://maps.apple/p/abc')['hop']
    for bad in ('https://example.com/maps?q=48.4,9.9', 'https://www.google.com.evil.com/maps?q=48.4,9.9', 'https://maps.app.goo.gl.evil.com/x', 'https://evil.com/?u=https://www.google.com/maps', 'Ulm', '', 'https://www.google.com/', 'https://www.google.com/maps/@999,9.9,15z', 'https://youtube.com/watch?v=1', G + '/place//data=!1s0x47:0x1', 'javascript:alert(1)'):
        assert P(bad) is None, (bad, P(bad))
    # --- поставяне: сам чете, сам сменя държавата и полето, цените идват около точката
    S1 = 'https://maps.app.goo.gl/qTWMwMHWtLZRGTbU7?g_st=ic'
    J("([u,t])=>{LK.hop[u]=[t];LK.slow=300;set110({ok:1,w:'zip',cc:'AT',zip:'Wien',rad:5});near110('c')}", [S1, G + '/place/Aral/@48.39,9.98,17z/data=!8m2!3d48.4011!4d9.9876']); w8(900)
    def PASTE(v): J("v=>{const e=document.getElementById('z110');e.focus();e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}", v)
    PASTE(S1); w8(100); t = TX(); assert 'Чета линка…' in t and 'Ключове за цените' in t and N() == 0 and Z() == S1 and 'линк от карти' in t, t; SHOT('x1')
    w8(1500); t = TX(); q = CL('near')[-1]; assert Z() == 'Donaustraße 12, Ulm' and 'от линка: Donaustraße 12, Ulm · до 5 km' in t and 'Германия' in t and N() == 5 and (q['lat'], q['lng'], q['cc']) == (48.4011, 9.9876, 'DE'), (t, q); assert len(CL('hop')) == 1; SHOT('x2')
    # пак същото: нищо не се пита втори път; след отваряне наново точката стои; сменен текст: точката вече не важи
    n = len(CL('near')); J("list110()"); w8(300); assert len(CL('near')) == n and N() == 5; J("load110(1)"); w8(500); assert CL('near')[-1]['lat'] == 48.4011
    p.locator('#z110').click(); p.keyboard.press('Control+A'); p.keyboard.type('Ulm'); p.keyboard.press('Enter'); w8(900); q = CL('near')[-1]; assert q['zip'] == 'Ulm' and 'lat' not in q and 'намерено' in TX() and 'от линка' not in TX(), q
    # не се разчита: казва го, не пита за цени; „Опитай пак“ чете пак; написан град оправя
    n = len(CL('near')); PASTE('https://maps.app.goo.gl/nqma'); w8(900); t = TX(); assert 'Не намирам място в този линк' in t and 'Или напиши града.' in t and 'Опитай пак' in t and N() == 0 and len(CL('near')) == n and 'намерено' not in t, t; SHOT('x3')
    k = len(CL('hop')); J("[...document.querySelectorAll('#w110 button')].find(b=>b.textContent.includes('Опитай пак')).click()"); w8(600); assert len(CL('hop')) == k + 1; J("LK.fail='net|'"); J("load110(1)"); w8(600); assert 'Няма връзка' in TX(); J("LK.fail=''")
    p.locator('#z110').click(); p.keyboard.press('Control+A'); p.keyboard.type('Laupheim'); p.keyboard.press('Enter'); w8(900); assert N() == 5 and 'Не намирам' not in TX() and Z() == 'Laupheim'
    # докато чете, сменяш на „Около мен“: старият отговор не връща назад
    J("LK.slow=700"); PASTE(S1); w8(100); J("wh110('here')"); w8(1800); assert J("set110().w") == 'here' and not J("LK115.v") and N() == 5; J("LK.slow=0")
    # --- адрес в линка (така праща iPhone): адресът и пощенският код трябва да са същите
    A = 'https://maps.google.com?q=Aral,+Berliner+Allee+5,+88471+Laupheim&ftid=0x479:0x1&entry=gps&g_st=ic'; J("([u,t])=>{LK.hop[u]=[t]}", ['https://maps.app.goo.gl/adr', A])
    J("LK.geo=[{lat:50.1,lng:8.6,n:'',st:'Berliner Allee 5',ct:'Frankfurt',zip:'60311',cc:'DE'},{lat:48.22,lng:9.88,n:'',st:'Berliner Allee 5',ct:'Laupheim',zip:'88471',cc:'DE'}]"); J("wh110('zip')"); PASTE('https://maps.app.goo.gl/adr'); w8(900); assert Z() == 'Berliner Allee 5, Laupheim' and CL('near')[-1]['lat'] == 48.22; q = CL('spots')[-1]; assert q['alts'][0] == 'Berliner Allee 5, 88471 Laupheim', q
    J("LK.geo=[LK.geo[0]]"); J("LK.poi=[{lat:50,lng:8,n:'Aral',st:'Mainzer Str. 1',ct:'Frankfurt',zip:'60311',cc:'DE'}]"); PASTE('https://maps.app.goo.gl/adr'); w8(900); assert 'Не намирам място' in TX()
    # --- от търсенето на Google: само по име, с адрес за проверка; друго място не се приема
    S2 = 'https://share.google/zYoh5L7Vmg7N5tEuP'; J("u=>{LK.hop[u]=['https://www.google.com/share.google?q=zYoh','https://www.google.com/search?q=JET+Tankstelle+Laupheim&kgmid=/g/1'];LK.geo=[];LK.poi=[{lat:48.5,lng:9.1,n:'JET',st:'Wilhelmstr. 3',ct:'Reutlingen',zip:'72764',cc:'DE'},{lat:48.23,lng:9.87,n:'JET',st:'Hauptstr. 12',ct:'Лаупхайм',zip:'88471',cc:'DE'}];LK.spot=m=>m.lat===48.23?{st:'Hauptstr. 12',ct:'Laupheim',zip:'88471',cc:'DE'}:{st:'Wilhelmstr. 3',ct:'Reutlingen',zip:'72764',cc:'DE'}}", S2)
    PASTE(S2); w8(1100); t = TX(); assert 'по името от линка: JET, Hauptstr. 12, Laupheim · ' in t and CL('near')[-1]['lat'] == 48.23, t; SHOT('x4')
    J("u=>{LK.hop[u]=['https://www.google.com/search?q=рецепта+за+баница']}", S2); PASTE(S2); w8(900); assert 'Не намирам място' in TX()
    # чужда държава: адресът на езика на приложението, без град: точката пак работи
    J("u=>{LK.hop={[u]:['https://www.google.com/maps?q=42.6977,23.3219']};LK.spot=m=>m.lang==='bg'?{st:'бул. Витоша 1',ct:'София',cc:'BG'}:{st:'Boulevard Witoscha 1',ct:'Sofia',cc:'BG'}}", S1); PASTE(S1); w8(1000); assert Z() == 'бул. Витоша 1, София' and J("set110().cc") == 'BG', Z()
    J("LK.spot=()=>({})"); PASTE(S1); w8(900); assert Z() == '42.6977, 23.3219' and J("set110().cc") == 'BG' and CL('near')[-1]['lat'] == 42.6977
    # --- пряк път от „Споделяне“: отваря прозореца направо; без кола казва; първи път минава през обяснението
    J("LK.spot=null"); J("closeModal()"); J("u=>appLink115('Място\\n'+u)", S1.replace('?g_st=ic', '?g_st=ic')); w8(1500); assert TX('#modalTitle') == 'Цени наблизо' and 'от линка' in TX() and N() == 5, TX()
    J("()=>{closeModal();appLink115('')}"); w8(900); assert 'Не намирам място' in TX()
    J("()=>{closeModal();set110({ok:0});near110('c')}"); w8(200); assert 'Твоят ключ' in TX(); J("u=>{closeModal();appLink115(u)}", S1); w8(700); assert 'Твоят ключ' in TX(); J("go110()"); w8(1400); assert 'от линка' in TX() and N() == 5, TX()
    J("()=>{closeModal();near110('c')}"); w8(300); assert not J("LK115.v"); J("()=>{closeModal();const s=loadState();s.cars=[];saveState(s);appLink115('x')}"); w8(600); assert not J("modal.classList.contains('show')"); J("()=>{const s=loadState();s.cars=[{id:'c',make:'VW',model:'Golf',fuel:'diesel'}];s.defCar='c';saveState(s)}")
    # текстът не реже и не излиза: три езика, тесен екран, голям шрифт
    for L_ in ('bg', 'de', 'en'):
        J("l=>localStorage.setItem('finance_lang',l)", L_); p.reload(); w8(1300); READY(); J("u=>{LK.hop[u]=['https://www.google.com/maps?q=48.4011,9.9876']}", S1)
        for W_, Zm in ((430, 110), (430, 140), (375, 110), (320, 100)):
            p.set_viewport_size({'width': W_, 'height': 932}); READY(Zm)
            for v in (S1, 'https://maps.app.goo.gl/nqma'):
                J("v=>{set110({ok:1,w:'zip'});near110('c',1);lnk115(v)}", v); w8(900); b = J("(()=>{const R=document.querySelector('#modal .modal-content').getBoundingClientRect().right;return [...modalBody.querySelectorAll('.x98 *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('svg')&&(r.right>R+1||(/^(BUTTON|B|STRONG|SMALL)$/.test(e.tagName)&&e.scrollWidth>e.clientWidth+2&&e.clientWidth))}).map(e=>e.tagName+':'+e.textContent.slice(0,60))})()"); assert not b, (L_, W_, Zm, v, b)
"""
exec(ns['pre'] + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b118', 'MOCK': MOCK})
