# 3.17: линк от Google се търси в Google (gfind), Apple Карти са резерва; какво е прочетено от линка, когато не се намери
import os, sys
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
src = open(os.path.join(T, 't_b118.py'), encoding='utf-8').read()
ns = {'__file__': os.path.join(T, 't_b118.py'), '__name__': 'x'}
exec(src[:src.index('\nprobe = r"""')], ns)
fu = open(os.path.join(T, '..', 'FinanceApp', 'Fuel.swift'), encoding='utf-8').read()
g = fu[fu.index('static func gfind('):fu.index('private static func when(')]
assert 'case "gfind":' in fu and 'places:searchText' in g and 'countFind()' in g and 'countGoogle()' not in g   # 30-те за цените не се харчат
assert 'fuelOptions' not in g and 'OpeningHours' not in g   # иначе Google го брои към скъпите търсения
MOCK = ns['MOCK'] + r"""
{const old=window.webkit.messageHandlers.fuel.postMessage;window.GF={list:null,fail:''};
window.webkit.messageHandlers.fuel.postMessage=async m=>{if(m.action!=='gfind')return old(m);window.FU.calls.push(m);if(GF.fail)throw new Error(GF.fail);return GF.list?{list:GF.list}:{}}}
"""
probe = r"""
    import datetime
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 430, 'height': 932}); SH = os.environ.get('SHOTS')
    p.clock.set_system_time(datetime.datetime(2027, 1, 5, 14, 20))
    def READY(z=110): J("z=>{MODAL_LOCK=false;closeModal();const a=a11yGet();a.zoom=z;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();FU.keys={tk:1,g:1};NB110.keys={tk:true,g:true}}", z)
    READY(); J("()=>{const s=loadState();s.wallets=[{id:'w',name:'Сметка',icon:'🏦',balance:900}];s.cars=[{id:'c',make:'VW',model:'Golf',fuel:'diesel'}];s.defCar='c';saveState(s);render()}")
    TX = lambda: J("(document.querySelector('#modalBody')?.textContent||'').replace(/\\s+/g,' ')").replace('\xa0', ' ')
    Z = lambda: J("document.getElementById('z110')?.value"); CL = lambda a: J("a=>FU.calls.filter(x=>x.action===a)", a)
    def SHOT(n):
        if SH: w8(300); p.screenshot(path=f'{SH}/{n}.png')
    def PASTE(v): J("v=>{const e=document.getElementById('z110');e.focus();e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}", v); w8(1300)
    # истинският линк на Антон и накъде води (видяно на 01.01.2027)
    A = 'https://maps.app.goo.gl/aNVxDwb7vr1imC9z8?g_st=ic'; Q = 'Mosonmagyaróvár, OMV, Kossuth Lajos u. 69, 9200 Унгария'
    U = 'https://maps.google.com?q=Mosonmagyar%C3%B3v%C3%A1r,+OMV,+Kossuth+Lajos+u.+69,+9200+%D0%A3%D0%BD%D0%B3%D0%B0%D1%80%D0%B8%D1%8F&ftid=0x476c77d8c87cb83d:0x1f3732d8c73c5726&entry=gps&shh=CAE&lucs=,94231188,100821559&skid=6897b899&g_st=ic'
    G1 = {'lat': 47.8686, 'lng': 17.2675, 'n': 'OMV', 'st': 'Kossuth Lajos u. 69', 'ct': 'Mosonmagyaróvár', 'zip': '9200', 'cc': 'HU'}
    J("([a,u])=>{LK.hop[a]=[u];LK.geo=[];LK.poi=[];LK.spot=()=>({st:'Друга улица 1',ct:'Мошонмадяровар',cc:'HU'});set110({ok:1,w:'zip',cc:'DE',zip:'Ulm',rad:5});near110('c')}", [A, U]); w8(900)
    # 1. едно място: направо, Унгария, адресът е на Google; Apple не се пита за нищо
    J("g=>{GF.list=[g]}", G1); PASTE(A); t = TX(); q = CL('near')[-1]
    assert CL('gfind')[-1]['q'] == Q and CL('gfind')[-1]['lang'] == 'bg' and not CL('spots') and not CL('spot'), CL('gfind')
    assert Z() == 'Kossuth Lajos u. 69, Mosonmagyaróvár' and J("set110().cc") == 'HU' and (q['lat'], q['lng'], q['cc']) == (47.8686, 17.2675, 'HU') and 'от линка: Kossuth Lajos u. 69, Mosonmagyaróvár' in t, (Z(), t, q); SHOT('g1')
    # адресът е съвсем точен и при още резултати: пак направо
    J("g=>{GF.list=[g,{...g,lat:47.9,st:'Mosonvár u. 28'}]}", G1); J("set110({cc:'DE'})"); PASTE(A + '&x=1'); J("([a,u])=>{LK.hop[a]=[u]}", [A + '&x=2', U]); PASTE(A + '&x=2')
    assert J("set110().cc") == 'HU' or 'Кое от тези е?' in TX(), TX()
    # 2. няколко еднакви: списъкът, държавата на реда; изборът минава без Apple
    B = 'https://maps.app.goo.gl/samoime'; J("([a,u,g])=>{LK.hop[a]=[u];GF.list=[g,{...g,lat:47.9,lng:17.2,st:'Mosonvár u. 28'},{...g,lat:48,lng:16.9,ct:'Parndorf',zip:'7111',cc:'AT'}]}", [B, 'https://maps.google.com?q=OMV,+Mosonmagyar%C3%B3v%C3%A1r,+%D0%A3%D0%BD%D0%B3%D0%B0%D1%80%D0%B8%D1%8F&ftid=0x1:0x2', G1])
    PASTE(B); t = TX(); assert 'Кое от тези е?' in t and 'намерени 2 места' in t and 'Parndorf' not in t and not CL('spots'), t; SHOT('g2')
    J("document.querySelectorAll('#w110 .gs110 .n57-row')[1].click()"); w8(1400); assert Z() == 'Mosonvár u. 28, Mosonmagyaróvár' and CL('near')[-1]['lat'] == 47.9 and not CL('spot'), Z()
    U = U.replace('&ftid=0x476c77d8c87cb83d:0x1f3732d8c73c5726', '')   # от 3.18 номерът сам дава мястото (t_b121); тук се гледа търсенето без него
    # 3. няма ключ, грешка или нищо подходящо: Apple Карти, както преди
    J("LK.geo=[{lat:47.87,lng:17.26,n:'',st:'Kossuth Lajos utca 69',ct:'Mosonmagyaróvár',zip:'9200',cc:'HU'}];LK.spot=()=>({st:'Kossuth Lajos utca 69',ct:'Mosonmagyaróvár',cc:'HU'})")
    for k, js in enumerate(("GF.list=null", "GF.fail='gset|api'", "GF.fail='net|'", "GF.fail='';GF.list=[]", "GF.list=[{lat:48,lng:16.9,n:'OMV',st:'Kossuth Lajos u. 69',ct:'Wien',zip:'9200',cc:'AT'}]")):
        J(js); n = len(CL('spots')); a = f'{A}&k={k}'; J("([a,u])=>{LK.hop[a]=[u]}", [a, U]); PASTE(a); assert len(CL('spots')) == n + 1 and CL('near')[-1]['lat'] == 47.87 and J("set110().cc") == 'HU', (js, TX())
    # 4. никой не намира: пише какво е прочетено и какво каза Google
    J("LK.geo=[];LK.poi=[]")
    for k, (js, say) in enumerate((("GF.fail='';GF.list=[]", 'Google не намери нищо.'), ("GF.fail='gset|api'", 'Google отказва този ключ.'), ("GF.fail='auth|'", 'Google не приема ключа.'), ("GF.fail='limit|'", 'Търсенията на адреси в Google за днес свършиха.'), ("GF.fail='http|500'", 'Google не отговори.'), ("GF.fail='';GF.list=null", None))):
        J(js); a = f'{A}&m={k}'; J("([a,u])=>{LK.hop[a]=[u]}", [a, U]); PASTE(a); t = TX(); assert 'Не намирам място в този линк' in t and 'В линка пише: ' + Q in t and (say in t if say else 'Google не' not in t), (js, t)
        if k == 0: SHOT('g4')
    PASTE('https://maps.app.goo.gl/nqma'); t = TX(); assert 'Не намирам място' in t and 'В линка пише' not in t, t   # нищо не е прочетено
    # 5. линк от Apple Карти не отива към Google; с точка в линка също
    n = len(CL('gfind')); J("LK.spot=null"); PASTE('https://maps.apple.com/?address=Donaustra%C3%9Fe%2012,%20Ulm'); PASTE('https://www.google.com/maps/place/X/data=!8m2!3d48.4011!4d9.9876'); assert len(CL('gfind')) == n and CL('near')[-1]['lat'] == 48.4011
    # 6. търсене в Google без място: не се приема случаен резултат
    S = 'https://share.google/abc'; J("([a])=>{LK.hop[a]=['https://www.google.com/search?q=рецепта+за+баница'];GF.list=[{lat:42.7,lng:23.3,n:'Сладкарница Роза',st:'ул. Шипка 1',ct:'София',zip:'1000',cc:'BG'}]}", [S]); PASTE(S); assert 'Не намирам място' in TX(), TX()
    # текстът не реже: три езика, тесен екран, голям шрифт
    for L_ in ('bg', 'de', 'en'):
        J("l=>localStorage.setItem('finance_lang',l)", L_); p.reload(); w8(1300); READY(); J("([a,u])=>{LK.hop[a]=[u];GF.list=[]}", [A, U])
        for W_, Zm in ((430, 110), (430, 140), (375, 110), (320, 100)):
            p.set_viewport_size({'width': W_, 'height': 932}); READY(Zm); J("v=>{set110({ok:1,w:'zip'});near110('c',1);lnk115(v)}", A); w8(900); assert 'Kossuth' in TX()
            b = J("(()=>{const R=document.querySelector('#modal .modal-content').getBoundingClientRect().right;return [...modalBody.querySelectorAll('.x98 *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('svg')&&(r.right>R+1||(/^(BUTTON|B|DIV)$/.test(e.tagName)&&e.scrollWidth>e.clientWidth+2&&e.clientWidth))}).map(e=>e.tagName+':'+e.textContent.slice(0,60))})()"); assert not b, (L_, W_, Zm, b)
"""
exec(ns['ns']['pre'] + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b120', 'MOCK': MOCK})
