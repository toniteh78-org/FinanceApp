# 3.16: линк от Google Maps: държавата от адреса в линка, списък с намерените места за избор, „Google не дава адрес“, действие в „Бързи команди“
import os, sys
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
src = open(os.path.join(T, 't_b118.py'), encoding='utf-8').read()
ns = {'__file__': os.path.join(T, 't_b118.py'), '__name__': 'x'}
exec(src[:src.index('\nprobe = r"""')], ns)
sw = lambda f: open(os.path.join(T, '..', 'FinanceApp', f), encoding='utf-8').read()
assert 'struct PricesAroundLinkIntent: AppIntent' in sw('Intents.swift') and 'static let openAppWhenRun: Bool = true' in sw('Intents.swift') and 'AppModel.shared.openShared(link)' in sw('Intents.swift') and 'func openShared(_ text: String)' in sw('AppModel.swift')
assert 'url.host == "ceni"' in sw('AppModel.swift')   # старият адрес остава
import re
assert not [x for x in re.findall(r'"([^"]*)"', sw('Intents.swift')) if re.search('apple|siri', x, re.I)]   # Apple връща билда, ако в текста на действието пише „Apple“ или „Siri“ (ITMS-90626)
probe = r"""
    import datetime
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 430, 'height': 932}); SH = os.environ.get('SHOTS')
    p.clock.set_system_time(datetime.datetime(2027, 1, 5, 14, 20))
    def READY(z=110): J("z=>{MODAL_LOCK=false;closeModal();const a=a11yGet();a.zoom=z;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();FU.keys={tk:1,g:1};NB110.keys={tk:true,g:true}}", z)
    READY(); J("()=>{const s=loadState();s.wallets=[{id:'w',name:'Сметка',icon:'🏦',balance:900}];s.cars=[{id:'c',make:'VW',model:'Golf',fuel:'diesel'}];s.defCar='c';saveState(s);render()}")
    TX = lambda q='#modalBody': J("q=>(document.querySelector(q)?.textContent||'').replace(/\\s+/g,' ')", q).replace('\xa0', ' ')
    Z = lambda: J("document.getElementById('z110')?.value"); N = lambda: J("document.querySelectorAll('#w110 .n57-row').length"); CL = lambda a: J("a=>FU.calls.filter(x=>x.action===a)", a)
    LAND = lambda: J("document.querySelector('#w110 .sl98 span').textContent")
    def SHOT(n):
        if SH: w8(300); p.screenshot(path=f'{SH}/{n}.png')
    def PASTE(v): J("v=>{const e=document.getElementById('z110');e.focus();e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}", v)
    def LINK(u, t): J("([u,t])=>{LK.hop[u]=[t]}", [u, t])
    G = 'https://maps.google.com?q='
    # --- думата за държавата: дава държавата и не пречи на адреса
    assert J("land116('OMV, Mosonmagyaróvár, Kossuth Lajos u. 69, 9200 Унгария')") == {'cc': 'HU', 'q': 'OMV, Mosonmagyaróvár, Kossuth Lajos u. 69, 9200'}
    assert J("land116('Aral, Berliner Allee 5, 88471 Laupheim, Deutschland')") == {'cc': 'DE', 'q': 'Aral, Berliner Allee 5, 88471 Laupheim'} and J("land116('Shell Österreich, Wien')")['cc'] == 'AT' and J("land116('Ulm')") == {'cc': '', 'q': 'Ulm'} and J("land116('Türkiye')") == {'cc': 'TR', 'q': ''}
    M = lambda q, r: J("([q,r])=>miss115(q,r)", [q, r])
    assert M('Aral Laupheim Германия', {'n': 'Aral', 'ct': 'Laupheim'}) == 0 and M('Aral Лаупхайм', {'n': 'Aral', 'ct': 'Laupheim'}) == 0 and M('Aral София', {'n': 'Aral', 'ct': 'Sofia'}) == .5   # къса дума: не се гадае
    assert M('Aral Мюнхен 80331', {'n': 'Aral', 'ct': 'München', 'zip': '80331'}) == 0 and M('Aral Мюнхен', {'n': 'Aral', 'ct': 'Ulm'}) == .5 and M('Aral Ulm', {'n': 'Aral', 'ct': 'Laupheim'}) == .5
    assert J("[zip116('x 88471',{zip:'88471'}),zip116('x 88477',{zip:'88471'}),zip116('x 60311',{zip:'88471'}),zip116('x',{zip:'88471'}),zip116('x 9200',{zip:'88471'})]") == [2, 1, 0, 2, 2]
    # --- 1. линк с адрес и държава: намира направо, държавата става сама Унгария, каквото и да е било избрано
    A = 'https://maps.app.goo.gl/LrGKRtmVj2qzSQ8E9?g_st=ic'; LINK(A, G + 'OMV,+Mosonmagyar%C3%B3v%C3%A1r,+Kossuth+Lajos+u.+69,+9200+%D0%A3%D0%BD%D0%B3%D0%B0%D1%80%D0%B8%D1%8F&ftid=0x476:0x1&entry=gps&g_st=ic')
    HU1 = {'lat': 47.8712, 'lng': 17.2689, 'n': '', 'st': 'Kossuth Lajos utca 69', 'ct': 'Mosonmagyaróvár', 'zip': '9200', 'cc': 'HU'}
    J("([a])=>{LK.geo=[{lat:48.2,lng:16.3,n:'',st:'Kossuthgasse 69',ct:'Wien',zip:'9200',cc:'AT'},a];LK.poi=[];LK.spot=m=>({st:'Kossuth Lajos u. 69',ct:'Mosonmagyaróvár',zip:'9200',cc:'HU'});set110({ok:1,w:'zip',cc:'DE',zip:'Ulm',rad:5});near110('c')}", [HU1]); w8(900)
    PASTE(A); w8(1500); t = TX(); q = CL('near')[-1]; assert LAND() == 'Унгария' and J("set110().cc") == 'HU' and Z() == 'Kossuth Lajos u. 69, Mosonmagyaróvár' and 'от линка: Kossuth Lajos u. 69, Mosonmagyaróvár' in t and (q['lat'], q['cc']) == (47.8712, 'HU') and 'Кое от тези' not in t, (t, q); SHOT('y1')
    assert CL('spots')[-1]['q'].endswith('Унгария'), CL('spots')[-1]   # към картите отива целият текст
    # --- 2. линк само с име: пита кое е, показва какво пише в линка и местата само от тази държава; нищо не се търси, докато не избере
    B = 'https://maps.app.goo.gl/Qe7omvMoson4?g_st=ic'; LINK(B, G + 'OMV,+Mosonmagyar%C3%B3v%C3%A1r,+%D0%A3%D0%BD%D0%B3%D0%B0%D1%80%D0%B8%D1%8F&ftid=0x476:0x2')
    J('''()=>{LK.geo=[{lat:47.87,lng:17.27,n:'',st:'',ct:'Mosonmagyaróvár',zip:'',cc:'HU'}];LK.poi=[{lat:47.8712,lng:17.2689,n:'OMV',st:'Kossuth Lajos u. 69',ct:'Mosonmagyaróvár',zip:'9200',cc:'HU'},{lat:47.88,lng:17.25,n:'OMV',st:'Mosonvár u. 28',ct:'Mosonmagyaróvár',zip:'9200',cc:'HU'},{lat:47.8801,lng:17.2501,n:'OMV',st:'Mosonvár u. 28',ct:'Mosonmagyaróvár',zip:'9200',cc:'HU'},{lat:48.0,lng:16.9,n:'OMV',st:'Hauptstr. 1',ct:'Parndorf',zip:'7111',cc:'AT'},{lat:47.86,lng:17.29,n:'OMV',st:'Szent István király út 131',ct:'Mosonmagyaróvár',zip:'9200',cc:'HU'}];LK.spot=m=>({st:m.lat===47.88?'Mosonvár u. 28':'x',ct:'Mosonmagyaróvár',zip:'9200',cc:'HU'});
       closeModal();set110({ok:1,w:'zip',cc:'DE',zip:'Ulm',rad:5,lk:null});near110('c')}'''); w8(900)
    n = len(CL('near')); PASTE(B); w8(1300); t = TX()
    assert 'Кое от тези е?' in t and 'В линка пише: OMV, Mosonmagyaróvár, Унгария' in t and 'намерени 3 места · докосни твоето' in t and 'Няма ли го тук, напиши адреса горе.' in t and N() == 3 and 'Parndorf' not in t and t.count('Mosonvár u. 28') == 1, t
    assert LAND() == 'Унгария' and J("set110().cc") == 'DE' and len(CL('near')) == n and Z() == B and 'Не намирам' not in t   # държавата се вижда, но се записва чак при избор
    assert 'Опитай пак' in t and 'Ключове за цените' in t and 'Около мен' in t and J("document.querySelectorAll('#w110 .st113').length") == 0; SHOT('y2')
    assert J("[...document.querySelectorAll('#w110 .gs110 .n57-row .n57-t')].map(e=>e.innerText.replace(/\\n/g,'|'))") == ['OMV|Kossuth Lajos u. 69|9200 Mosonmagyaróvár', 'OMV|Mosonvár u. 28|9200 Mosonmagyaróvár', 'OMV|Szent István király út 131|9200 Mosonmagyaróvár']
    # „Опитай пак“ чете линка пак; отварянето наново не пита нищо
    k = len(CL('hop')); J("[...document.querySelectorAll('#w110 button')].find(b=>b.textContent.includes('Опитай пак')).click()"); w8(900); assert len(CL('hop')) == k + 1 and N() == 3; J("list110()"); w8(400); assert len(CL('hop')) == k + 1 and len(CL('near')) == n and N() == 3
    # --- 3. докосва второто: адресът влиза в полето, цените идват около него
    J("document.querySelectorAll('#w110 .gs110 .n57-row')[1].click()"); w8(1500); t = TX(); q = CL('near')[-1]
    assert Z() == 'Mosonvár u. 28, Mosonmagyaróvár' and (q['lat'], q['lng'], q['cc']) == (47.88, 17.25, 'HU') and J("set110().cc") == 'HU' and LAND() == 'Унгария' and 'от линка: Mosonvár u. 28, Mosonmagyaróvár' in t and 'Кое от тези' not in t and not J("LK115.pick"), (t, q); SHOT('y3')
    # писане на град маха списъка; смяна на „Около мен“ също
    PASTE(B); w8(1200); assert N() == 3; p.locator('#z110').click(); p.keyboard.press('Control+A'); p.keyboard.type('Ulm'); p.keyboard.press('Enter'); w8(900); assert 'Кое от тези' not in TX() and not J("LK115.pick") and CL('near')[-1]['zip'] == 'Ulm'
    J("wh110('zip')"); PASTE(B); w8(1200); assert N() == 3; J("wh110('here')"); w8(900); assert 'Кое от тези' not in TX() and J("set110().w") == 'here'; J("wh110('zip')"); w8(300)
    # различни държави и без държава в линка: държавата пише на реда и полето не се сменя
    C = 'https://maps.app.goo.gl/dveDarzhavi'; LINK(C, G + 'OMV+Hauptplatz'); J("LK.poi=[{lat:48.0,lng:16.9,n:'OMV',st:'Hauptplatz 1',ct:'Parndorf',zip:'7111',cc:'AT'},{lat:47.7,lng:12.1,n:'OMV',st:'Hauptplatz 9',ct:'Rosenheim',zip:'83022',cc:'DE'}];LK.geo=[]"); J("set110({cc:'DE'})"); PASTE(C); w8(1200); t = TX()
    assert 'намерени 2 места' in t and '7111 Parndorf, Австрия' in t and '83022 Rosenheim' in t and 'Rosenheim, Германия' not in t and LAND() == 'Германия', t
    J("LK.spot=m=>({st:'Hauptplatz 1',ct:'Parndorf',zip:'7111',cc:'AT'})"); J("document.querySelectorAll('#w110 .gs110 .n57-row')[0].click()"); w8(1400); assert J("set110().cc") == 'AT' and Z() == 'Hauptplatz 1, Parndorf', Z()
    J("LK.poi=[LK.poi[0]]"); LINK(C + '?x=2', G + 'OMV+Hauptplatz+Wien'); PASTE(C + '?x=2'); w8(1200); assert 'намерено 1 място · докосни твоето' in TX() and N() == 1, TX()   # едно, но не съвсем същото: пак пита
    LINK(C + '?x=3', G + 'OMV+Hauptplatz'); PASTE(C + '?x=3'); w8(1300); assert 'Кое от тези' not in TX() and Z() == 'Hauptplatz 1, Parndorf'   # едно и същото: направо
    # --- 4. линк само с номер на мястото: казва истинската причина; „Опитай пак“ остава
    D = 'https://maps.app.goo.gl/Hn4cidSamoNomer?g_st=ic'; LINK(D, 'https://maps.google.com/?cid=1234567890123456789&g_st=ic'); n = len(CL('near')); PASTE(D); w8(900); t = TX()
    assert 'Google не дава адрес в този линк' in t and 'Напиши града или адреса горе.' in t and 'Не намирам място' not in t and 'Опитай пак' in t and 'Ключове за цените' in t and N() == 0 and len(CL('near')) == n, t; SHOT('y4')
    for u in ('https://www.google.com/maps/place//data=!4m2!3m1!1s0x476c8d:0x1a2b?entry=tts', 'https://maps.google.com/?ftid=0x476:0x1'):
        PASTE(u); w8(700); assert 'Google не дава адрес' in TX(), u
    PASTE('https://maps.app.goo.gl/nqma'); w8(800); assert 'Не намирам място в този линк' in TX() and 'Google не дава' not in TX()   # друго: старото съобщение
    PASTE('https://example.com/?cid=5'); w8(500); assert 'Google не дава' not in TX()
    # --- 5. трите слаби места от 3.15
    E_ = 'https://maps.app.goo.gl/kirilica'; LINK(E_, G + 'Aral,+Berliner+Allee+5,+88471+%D0%9B%D0%B0%D1%83%D0%BF%D1%85%D0%B0%D0%B9%D0%BC,+%D0%93%D0%B5%D1%80%D0%BC%D0%B0%D0%BD%D0%B8%D1%8F')
    J("LK.geo=[];LK.poi=[{lat:48.22,lng:9.88,n:'Aral',st:'Berliner Allee 5',ct:'Laupheim',zip:'88471',cc:'DE'}];LK.spot=m=>({st:'Berliner Allee 5',ct:'Laupheim',zip:'88471',cc:'DE'});set110({cc:'AT'})"); PASTE(E_); w8(1300); assert Z() == 'Berliner Allee 5, Laupheim' and J("set110().cc") == 'DE' and CL('near')[-1]['lat'] == 48.22 and 'Кое от тези' not in TX(), TX()
    F_ = 'https://maps.app.goo.gl/blizakkod'; LINK(F_, G + 'Aral,+Berliner+Allee+5,+88477+Laupheim'); J("LK.poi=[];LK.geo=[{lat:48.22,lng:9.88,n:'',st:'Berliner Allee 5',ct:'Laupheim',zip:'88471',cc:'DE'}]"); PASTE(F_); w8(1300); assert Z() == 'Berliner Allee 5, Laupheim' and 'Кое от тези' not in TX(), TX()
    # друг пощенски код и друг град: пак не се приема
    H_ = 'https://maps.app.goo.gl/drugo'; LINK(H_, G + 'Aral,+Berliner+Allee+5,+88471+Laupheim'); J("LK.geo=[{lat:50.1,lng:8.6,n:'',st:'Berliner Allee 5',ct:'Frankfurt',zip:'60311',cc:'DE'}];LK.poi=[{lat:50,lng:8,n:'Aral',st:'Mainzer Str. 1',ct:'Frankfurt',zip:'60311',cc:'DE'}]"); PASTE(H_); w8(1200); assert 'Не намирам място в този линк' in TX() and N() == 0
    # --- 6. от действието в „Бързи команди“ идва същото като от finansi://ceni
    J("LK.geo=[];LK.poi=[{lat:48.22,lng:9.88,n:'Aral',st:'Berliner Allee 5',ct:'Laupheim',zip:'88471',cc:'DE'}]"); J("closeModal()"); J("u=>appLink115('Aral\\n'+u)", E_); w8(1600); assert TX('#modalTitle') == 'Цени наблизо' and 'от линка' in TX() and N() == 5, TX()
    # --- текстът не реже и не излиза: три езика, тесен екран, голям шрифт
    for L_ in ('bg', 'de', 'en'):
        J("l=>localStorage.setItem('finance_lang',l)", L_); p.reload(); w8(1300); READY(); LINK(B, G + 'OMV,+Mosonmagyar%C3%B3v%C3%A1r,+%D0%A3%D0%BD%D0%B3%D0%B0%D1%80%D0%B8%D1%8F'); LINK(D, 'https://maps.google.com/?cid=1234567890123456789')
        J("LK.geo=[];LK.poi=[{lat:47.8712,lng:17.2689,n:'OMV',st:'Kossuth Lajos u. 69',ct:'Mosonmagyaróvár',zip:'9200',cc:'HU'},{lat:47.86,lng:17.29,n:'OMV Mosonmagyaróvár Autópálya pihenő',st:'Szent István király út 131',ct:'Mosonmagyaróvár',zip:'9200',cc:'HU'},{lat:48.0,lng:16.9,n:'OMV',st:'Hauptstr. 1',ct:'Parndorf',zip:'7111',cc:'HU'}]")
        for W_, Zm in ((430, 110), (430, 140), (375, 110), (320, 100)):
            p.set_viewport_size({'width': W_, 'height': 932}); READY(Zm)
            for v in (B, D):
                J("v=>{set110({ok:1,w:'zip'});near110('c',1);lnk115(v)}", v); w8(900); assert ('OMV' in TX()) == (v == B), (L_, TX())
                b = J("(()=>{const R=document.querySelector('#modal .modal-content').getBoundingClientRect().right;return [...modalBody.querySelectorAll('.x98 *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('svg')&&(r.right>R+1||(/^(BUTTON|B|STRONG|SMALL)$/.test(e.tagName)&&e.scrollWidth>e.clientWidth+2&&e.clientWidth))}).map(e=>e.tagName+':'+e.textContent.slice(0,60))})()"); assert not b, (L_, W_, Zm, v, b)
                if SH and W_ == 430 and Zm == 110: SHOT(f'z_{L_}_{"pick" if v == B else "noadr"}')
"""
exec(ns['ns']['pre'] + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b119', 'MOCK': ns['MOCK']})
