# 3.18: координати от номера (ftid) в линка на Google Maps, скрито отваряне (open), търсене на Google по номера на мястото (gplace), без случайни места
import os, sys
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
src = open(os.path.join(T, 't_b118.py'), encoding='utf-8').read()
ns = {'__file__': os.path.join(T, 't_b118.py'), '__name__': 'x'}
exec(src[:src.index('\nprobe = r"""')], ns)
sw = lambda f: open(os.path.join(T, '..', 'FinanceApp', f), encoding='utf-8').read()
assert all(f'case "{a}":' in sw('Fuel.swift') for a in ('open', 'gplace')) and '.nonPersistent()' in sw('Links.swift')
MOCK = ns['MOCK'] + r"""
{const old=window.webkit.messageHandlers.fuel.postMessage;window.GF={list:null,open:{},place:{}};
window.webkit.messageHandlers.fuel.postMessage=async m=>{if(!['gfind','open','gplace'].includes(m.action))return old(m);window.FU.calls.push(m);if(m.action==='gfind')return GF.list?{list:GF.list}:{};if(m.action==='open')return{urls:GF.open[m.u]?[GF.open[m.u]]:[]};return GF.place[m.k]||{}}}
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
    def PASTE(v): J("v=>{const e=document.getElementById('z110');e.focus();e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}", v); w8(1400)
    # номерът → координати: истински места от Google, с мястото им по картата (разликата е видяна на 01.01.2027)
    for h, la, ln, km in (('476c77d8c87cb83d', 47.8660058, 17.2675921, .05), ('476b81ee3e8ef25d', 48.01137, 17.46104, .01), ('476c762a550850eb', 47.8505306, 17.256094, .01), ('476c7fb70a244b27', 48.0237656, 17.3221497, .01), ('476c74f963114b55', 47.7958345, 17.1490573, 1.5)):
        a = J("h=>s2at(h)", h); assert J("([a,b])=>km112(a,b)", [a, [la, ln]]) <= km, (h, a)
    assert J("['0','476','zz','ffffffffffffffff','0x476c77d8c87cb83d'].map(s2at)") == [None] * 5
    U = 'https://maps.google.com?q=Mosonmagyar%C3%B3v%C3%A1r,+OMV,+Kossuth+Lajos+u.+69,+9200+%D0%A3%D0%BD%D0%B3%D0%B0%D1%80%D0%B8%D1%8F&ftid=0x476c77d8c87cb83d:0x1f3732d8c73c5726&entry=gps&g_st=ic'
    A = 'https://maps.app.goo.gl/aNVxDwb7vr1imC9z8?g_st=ic'
    J("([a,u])=>{LK.hop[a]=[u];LK.geo=[];LK.poi=[];LK.spot=()=>({st:'Hanság utca 3',ct:'Mosonmagyaróvár',cc:'HU'});set110({ok:1,w:'zip',cc:'DE',zip:'Ulm',rad:5});near110('c')}", [A, U]); w8(900)
    near = lambda la, ln: (lambda q: abs(q['lat'] - la) < .001 and abs(q['lng'] - ln) < .001)(CL('near')[-1])
    # 1. без ключ и без никакво търсене: цените са около мястото, Унгария, адресът е от линка
    PASTE(A); assert near(47.86613, 17.26723) and J("set110().cc") == 'HU' and Z() == 'Mosonmagyaróvár, OMV, Kossuth Lajos u. 69, 9200' and 'от линка: Mosonmagyaróvár, OMV' in TX() and not CL('spots'), (Z(), TX()); SHOT('h1')
    # 2. с ключ: точното място от Google; далечно със същото име не се взима; списък не излиза
    G = {'lat': 47.8660058, 'lng': 17.2675921, 'n': 'OMV', 'st': 'Kossuth Lajos u. 69', 'ct': 'Mosonmagyaróvár', 'zip': '9200', 'cc': 'HU'}
    def AG(k, u=U): a = f'{A}&t={k}'; J("([a,u])=>{LK.hop[a]=[u]}", [a, u]); PASTE(a)
    J("g=>{GF.list=[{...g,lat:47.5,lng:19},g,{...g,lat:47.9}]}", G); AG(1); assert near(47.8660058, 17.2675921) and Z() == 'Kossuth Lajos u. 69, Mosonmagyaróvár' and 'Кое от тези' not in TX(), TX()
    J("g=>{GF.list=[{...g,lat:47.5,lng:19}]}", G); AG(2); assert near(47.86613, 17.26723), CL('near')[-1]
    assert abs(CL('gfind')[-1]['lat'] - 47.86613) < .001   # търси се около точката
    # 3. късият линк не дава адрес: отваря се скрито и минава
    J("GF.list=null"); B = 'https://maps.app.goo.gl/skrito'; J("([b,u])=>{LK.hop[b]=[];GF.open[b]=u}", [B, U]); J("set110({cc:'DE'})"); PASTE(B); assert len(CL('open')) == 1 and near(47.86613, 17.26723) and J("set110().cc") == 'HU', TX()
    # страницата за съгласие носи същия адрес
    from urllib.parse import quote
    C = 'https://maps.app.goo.gl/saglasie'; J("([b,u])=>{LK.hop[b]=[];GF.open[b]=u}", [C, 'https://consent.google.com/ml?continue=' + quote(U, safe='') + '&gl=DE']); J("set110({cc:'DE',zip:'Ulm'})"); PASTE(C); assert J("set110().cc") == 'HU' and near(47.86613, 17.26723), TX()
    # 4. само номер, без адрес: пак намира
    D = 'https://maps.app.goo.gl/nomer'; J("([b])=>{LK.hop[b]=['https://www.google.com/maps/place//data=!4m2!3m1!1s0x476c77d8c87cb83d:0x1f3732d8c73c5726']}", [D]); J("set110({cc:'DE',zip:'Ulm'})"); PASTE(D); assert near(47.86613, 17.26723) and J("set110().cc") == 'HU' and Z() == 'Hanság utca 3, Mosonmagyaróvár', (Z(), TX())
    # 5. нищо не се чете: пише какво е получил телефонът
    PASTE('https://maps.app.goo.gl/nishto'); t = TX(); assert 'Не намирам място' in t and 'Телефонът получи: нищо' in t, t
    E_ = 'https://maps.app.goo.gl/drugo'; J("([b])=>{LK.hop[b]=['https://www.google.com/sorry/index?x=1']}", [E_]); PASTE(E_); assert 'Телефонът получи: www.google.com/sorry/index?x=1' in TX(), TX(); SHOT('h5')
    # 6. търсенето на Google: по номера, точно това място; без номера няма случайни места
    S = 'https://share.google/zYoh5L7Vmg7N5tEuP'; J("([b])=>{LK.hop[b]=['https://www.google.com/search?q=OMV&kgmid=/g/1hhhsgbh8&shndl=30'];GF.place={'/g/1hhhsgbh8':{f:'0x476c77d8c87cb83d:0x1f3732d8c73c5726',t:'Mosonmagyaróvár, Kossuth Lajos u. 69, 9200 Ungarn'}};LK.spot=()=>({st:'Kossuth Lajos u. 69',ct:'Mosonmagyaróvár',cc:'HU'})}", [S]); J("set110({cc:'DE',zip:'Ulm'})"); PASTE(S)
    assert CL('gplace')[-1]['k'] == '/g/1hhhsgbh8' and near(47.86613, 17.26723) and J("set110().cc") == 'HU' and Z() == 'OMV, Mosonmagyaróvár, Kossuth Lajos u. 69, 9200', (Z(), TX())
    cz = "[{lat:50.4,lng:12.9,n:'OMV',st:'',ct:'Boží Dar',zip:'362 62',cc:'CZ'},{lat:50.2,lng:12.6,n:'OMV',st:'K. H. Borovského 2070',ct:'Sokolov 1',zip:'356 01',cc:'CZ'}]"
    for js in (f"GF.place={{}};GF.list={cz}", f"GF.list=null;LK.poi={cz}", f"GF.list=null;LK.poi=[{cz}[0]]"):
        J("()=>{" + js + "}"); n = len(CL('near')); PASTE(S + '?' + str(len(js))); J("([b])=>{LK.hop[b]=['https://www.google.com/search?q=OMV&kgmid=/g/1hhhsgbh8']}", [S + '?z' + str(len(js))]); PASTE(S + '?z' + str(len(js))); t = TX()
        assert 'В линка има само име' in t and 'сподели оттам' in t and 'Кое от тези' not in t and 'Чехия' not in t and len(CL('near')) == n, t
    SHOT('h6')
    # текстът не реже: три езика, тесен екран, голям шрифт
    for L_ in ('bg', 'de', 'en'):
        J("l=>localStorage.setItem('finance_lang',l)", L_); p.reload(); w8(1300); READY(); J("([a,b])=>{LK.hop[a]=['https://www.google.com/search?q=OMV&kgmid=/g/1hhhsgbh8'];LK.hop[b]=['https://www.google.com/sorry/index?continue_x=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa']}", [S, E_])
        for W_, Zm in ((430, 110), (430, 140), (375, 110), (320, 100)):
            p.set_viewport_size({'width': W_, 'height': 932}); READY(Zm)
            for v in (S, E_):
                J("v=>{set110({ok:1,w:'zip'});near110('c',1);lnk115(v)}", v); w8(900)
                b = J("(()=>{const R=document.querySelector('#modal .modal-content').getBoundingClientRect().right;return [...modalBody.querySelectorAll('.x98 *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('svg')&&(r.right>R+1||(/^(BUTTON|B|DIV)$/.test(e.tagName)&&e.scrollWidth>e.clientWidth+2&&e.clientWidth))}).map(e=>e.tagName+':'+e.textContent.slice(0,60))})()"); assert not b, (L_, W_, Zm, v, b)
"""
exec(ns['ns']['pre'] + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b121', 'MOCK': MOCK})
