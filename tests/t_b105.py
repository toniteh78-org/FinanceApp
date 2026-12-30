# 3.05: „Купих го“, „Всеки ден“, „Купени“, модели, отчет PDF; без звук и „Изглед“; „Списък“ в „Анализ“; чертичките; старите цени на биткойна
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    import base64, re
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    J("()=>{MODAL_LOCK=false;closeModal();window.confirm=()=>true;window.fetch=()=>Promise.reject(new Error('off'));const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()}")
    TXT = lambda q: J("q=>(document.querySelector(q)?.innerText||'').replace(/\\s+/g,' ').trim()", q); TOAST = lambda: J("document.getElementById('toast').innerText")
    BAL = lambda i: J("i=>loadState().wallets.find(w=>w.id===i).balance", i); W = lambda i: J("i=>loadState().wishlist.find(w=>w.id===i)", i); N = lambda: J("loadState().transactions.length")
    SUM = lambda v: J("v=>{const i=document.querySelector('.am98 input');i.focus();i.value=v;i.dispatchEvent(new Event('input',{bubbles:true}));i.blur()}", v)
    # биткойнът: 50.000 → 60.000, право нагоре; желанието е от 400 дни, записани са само два дни
    J("""()=>{const s=loadState(),D=n=>addDays(todayStr(),-n),q={};for(let i=420;i>=0;i--)q[D(i)]=60000-i*25;BM103={at:Date.now(),y:1,p:q};localStorage.setItem(BH103,JSON.stringify(BM103));s.btcPrice=60000;
      s.wishlist=[{id:'a',name:'iPhone 16',priceEur:2000,prices:[{d:D(400),e:2000}],history:[{date:D(400),sats:4000000},{date:D(10),sats:3333000}]},{id:'b',name:'Велосипед',priceEur:600,prices:[{d:D(100),e:600}],history:[{date:D(100),sats:1043478}]}];
      s.wallets.push({id:'sp',name:'Sparkasse',icon:'🏦',balance:5000},{id:'ist',name:'Istanbul',icon:'💵',balance:100000,currency:'TRY'});const k=s.wallets.find(w=>w.id==='w1');k.balance=1000;k.fx={TRY:{q:9000,c:250}};
      localStorage.setItem(FX_KEY,JSON.stringify({at:Date.now(),rates:{USD:1.25,GBP:.85,CHF:.95,TRY:40}}));saveState(s);goView('bitcoin');render()}"""); w8(400)
    # 1. пропуснатите дни се попълват, записаните не се пипат
    H = W('a')['history']; assert len(H) == 401 and H[0]['sats'] == 4000000 and H[390]['sats'] == 3333000 and [h['date'] for h in H] == sorted({h['date'] for h in H}), (len(H), H[390])
    # 2. нов модел: едно желание, името се сменя, първият модел се помни; без име не се записва
    def price(v, days, model=None):
        J("price103('a')"); w8(80); J("([v,d,m])=>{np103.value=v;npD.value=addDays(todayStr(),-d);if(m!=null){npN.click();npM.value=m}}", [v, days, model]); J("prSave103('a',null)"); w8(120)
    price('1900', 300); price('2100', 200, ''); assert 'модел' in TOAST() and len(W('a')['prices']) == 2; J("closeModal()"); price('2100', 200, 'iPhone 17'); price('2200', 50, 'iPhone 20')
    P = W('a')['prices']; assert [(x['e'], x.get('m')) for x in P] == [(2000, 'iPhone 16'), (1900, None), (2100, 'iPhone 17'), (2200, 'iPhone 20')] and W('a')['name'] == 'iPhone 20' and W('a')['priceEur'] == 2200, P
    J("W103.per='all';sel103('a')"); w8(200); t = TXT('.top103'); assert 'в магазина' not in t and all(m in t for m in ('iPhone 16', 'iPhone 17', 'iPhone 20')), t
    assert J("[...document.querySelectorAll('.md105')].map(e=>e.innerText)") == ['iPhone 20 · нов модел', 'iPhone 17 · нов модел', 'iPhone 16']
    # 3. „Всеки ден“: свито, разгъва се, по месеци, пак се свива; при друго желание започва свито
    assert '401 дни' in TXT('.dy105') and J("document.querySelectorAll('.dy105 .rw103').length") == 0 and J("document.querySelector('.dy105').nextElementSibling.className") == 'ac103'
    J("dyT105()"); assert TXT('.dy105 .rw103 b') == 'Днес' and J("document.querySelectorAll('.dy105 .rw103').length") == min(7, J("+todayStr().slice(8)")); m1 = TXT('.dy105 .mn span')
    J("document.querySelector('.dy105 .mn button').click()"); assert TXT('.dy105 .mn span') != m1 and J("document.querySelectorAll('.dy105 .rw103').length") == 7 and 'Още' in TXT('.dy105 .mo'); J("dyA105()"); assert J("document.querySelectorAll('.dy105 .rw103').length") >= 28
    J("dyT105()"); assert J("document.querySelectorAll('.dy105 .rw103').length") == 0; J("dyT105();sel103('b')"); assert not J("document.querySelector('.dy105').classList.contains('on')"); J("sel103('a')")
    # 4. „Купих го“: без сметка няма запис; 0 € разлика, спестени сатоши, само за модела −200 €
    n0 = N(); J("document.querySelector('.by105 .go98').click()"); w8(200); assert 'Избери сметка' in TXT('#modalBody .askb102') and TXT('#modalTitle') == 'Купих го'
    J("buyS105()"); w8(80); assert N() == n0 and not W('a').get('bought')
    SUM('2000'); w8(60); assert 'без разлика в евро' in TXT('[data-o=pv]') and 'спестяваш 666.667 sats' in TXT('[data-o=pv]'), TXT('[data-o=pv]')
    J("set98f('name','MediaMarkt');set98f('wal','sp');buyS105()"); w8(250); o = W('a')['bought']; assert (o['e'], o['sats'], o['b'], o['wal'], o['shop']) == (2000, 3333333, 60000, 'sp', 'MediaMarkt') and BAL('sp') == 3000 and N() == n0 + 1, o
    t = TXT('#modalBody'); assert '0,00 €' in t and 'спестени в биткойн 666.667 sats' in t and 'това са 400,00 €' in t and 'Само за iPhone 20' in t and '−200,00 €' in t and 'Отчет PDF' in t, t
    x = J("loadState().transactions.at(-1)"); assert (x['name'], x['amount'], x['category'], x['walletId']) == ('iPhone 20', 2000, 'other', 'sp'); J("closeModal()")
    # купеното е в „Купени“, не е сред желанията и спира да се следи
    assert J("[...document.querySelectorAll('.gd103 .tl103')].map(e=>e.dataset.id)") == ['b'] and '+666.667 sats' in TXT('.gt105') and 'спестени 666.667 sats' in TXT('.lh105'), TXT('.lh105')
    h0 = len(W('a')['history']); J("()=>{const s=loadState();s.btcPrice=90000;saveState(s);render()}"); assert len(W('a')['history']) == h0 and '+666.667 sats' in TXT('.gt105') and '400,00 €' in TXT('.gt105'); J("()=>{const s=loadState();s.btcPrice=60000;saveState(s);render()}")
    J("open105('a')"); w8(150); t = TXT('#wishlistContainer'); assert 'купен' in t and 'Купено за 2.000,00 €' in t and 'Нова цена' not in t and 'Купих го' not in t and 'Върни' in t and not J("document.querySelector('.gd103')"), t
    # 5. сменена сума в Дневник важи и тук; редакция не вади парите два пъти; „Върни“ връща точно
    J("()=>{const s=loadState(),t=s.transactions.at(-1);t.amount=1800;s.wallets.find(w=>w.id==='sp').balance+=200;saveState(s);render()}"); assert '+200,00 €' in TXT('.top103')
    J("buy105('a')"); w8(150); SUM('1900'); J("buyS105()"); w8(200); assert BAL('sp') == 3100 and N() == n0 + 1 and W('a')['bought']['e'] == 1900 and W('a')['bought']['sats'] == 3166667, (BAL('sp'), W('a')['bought']); J("closeModal()")
    J("buy105('a')"); w8(150); J("set98f('wal','w1');buyS105()"); w8(200); assert BAL('sp') == 5000 and BAL('w1') == -900; J("closeModal();back105('a')"); w8(150); assert BAL('w1') == 1000 and BAL('sp') == 5000 and N() == n0 and not W('a').get('bought') and J("W103.sel") == 'a' and 'Купих го' in TXT('.by105')
    # 6. лири: от „Кеш“ с налични лири — по курса от обмяната; от сметка в лири — точно платеното; от сметка в евро — по курса за деня
    J("buy105('b')"); w8(150); J("set98f('cur','TRY')"); assert J("document.querySelector('.am98 input').value") == ''; SUM('9000'); J("set98f('wal','w1')"); w8(80); assert '= 250,00 € по курса, на който си ги обменил' in TXT('[data-o=fx]'), TXT('[data-o=fx]')
    J("set98f('wal','sp')"); assert '= 225,00 € по курса за деня' in TXT('[data-o=fx]') and J("document.querySelector('.am98 input').value") == '9.000,00 ₺'
    J("set98f('wal','w1');buyS105()"); w8(200); x = J("loadState().transactions.at(-1)"); assert BAL('w1') == 750 and not J("loadState().wallets.find(w=>w.id==='w1').fx") and (x['cur'], x['curAmt'], x['amount']) == ('TRY', 9000, 250) and W('b')['bought']['amt'] == 9000, x
    J("closeModal();back105('b')"); w8(120); assert BAL('w1') == 1000 and J("loadState().wallets.find(w=>w.id==='w1').fx.TRY") == {'q': 9000, 'c': 250}
    J("buy105('b')"); w8(120); J("set98f('cur','TRY')"); SUM('26000,55'); J("set98f('wal','ist');buyS105()"); w8(200); assert abs(BAL('ist') - 73999.45) < .001 and W('b')['bought']['e'] == 650.01 and 'загубени в евро 50,01 €' in TXT('#modalBody'), (BAL('ist'), TXT('#modalBody')); J("closeModal();back105('b')"); w8(100); assert BAL('ist') == 100000
    # минал ден: курсът и цената на биткойна са от този ден; напред и преди добавянето не става
    J("()=>{window.__u='';window.fetch=u=>{window.__u=String(u);return Promise.resolve({ok:true,json:async()=>({rates:{USD:2}})})}}"); J("buy105('b')"); w8(100); J("set98f('cur','USD')"); SUM('1000'); J("set98f('wal','sp');set98f('date',addDays(todayStr(),-40))"); w8(200)
    assert '= 500,00 € по курса за деня' in TXT('[data-o=fx]') and J("__u.includes(addDays(todayStr(),-40))&&__u.includes('symbols=USD')"), TXT('[data-o=fx]'); J("()=>{window.fetch=()=>Promise.reject(new Error('off'))}")
    J("set98f('date',addDays(todayStr(),1));buyS105()"); w8(60); assert not W('b').get('bought') and 'напред' in TOAST(); J("set98f('date',addDays(todayStr(),-150));buyS105()"); w8(60); assert not W('b').get('bought')
    J("set98f('date',addDays(todayStr(),-40));buyS105()"); w8(200); o = W('b')['bought']; assert o['b'] == 59000 and o['sats'] == round(500 / 59000 * 1e8) and (o['cur'], o['amt']) == ('USD', 1000), o; J("closeModal()")
    # 7. отчет: истински PDF, две страници, отива към телефона като файл
    J("()=>{const s=loadState(),w=s.wishlist[0];w.bought={d:todayStr(),e:2000,sats:3333333,b:60000,wal:'sp',wn:'Sparkasse',cat:'other'};saveState(s);window.__m=[];if(!window.webkit)window.webkit={messageHandlers:{}};const f=window.webkit.messageHandlers.finance;window.__pm=f?.postMessage;try{f.postMessage=m=>__m.push(m)}catch{};if(!f)window.webkit.messageHandlers.finance={postMessage:m=>__m.push(m)}}")
    J("rep105('a')"); w8(1500); M = [m for m in J("__m") if m.get('type') == 'exportB64']
    if J("IN_APP"):
        assert len(M) == 1 and M[0]['name'].startswith('iPhone-20-') and M[0]['name'].endswith('.pdf'), J("__m.map(m=>m.type)"); D = base64.b64decode(M[0]['b64']); assert D.startswith(b'%PDF-1.4') and D.rstrip().endswith(b'%%EOF') and D.count(b'/Type/Page/') == 2
        off = int(re.search(rb'startxref\n(\d+)', D).group(1)); assert D[off:off + 4] == b'xref' and all(D[int(l[:10]):].startswith(str(k + 1).encode() + b' 0 obj') for k, l in enumerate(re.findall(rb'(\d{10}) 00000 n ', D)))
    J("delWish('a')"); w8(80); assert len(J("loadState().wishlist")) == 1
    # 8. скрити суми: никъде не излиза сума в евро
    J("()=>{PRIV_MASK=true;renderWishlist(loadState());open105('b')}"); assert not re.search(r'\d,\d\d €', TXT('#wishlistContainer .sec103')) and not re.search(r'\d,\d\d €', TXT('.top103')), TXT('#wishlistContainer'); J("()=>{PRIV_MASK=false;render()}")
    # 9. без звук и вибрация; известията са си там; без „Изглед“
    J("()=>{window.__a=0;window.AudioContext=window.webkitAudioContext=function(){__a++};__m.length=0;sfx('save');sfx('del')}"); assert J("__a") == 0 and not [m for m in J("__m") if m.get('type') == 'haptic']
    J("openSettings()"); w8(300); L = J("[...document.querySelectorAll('.cc-t b')].map(e=>e.innerText)"); assert L == ['Скрий сумите', 'Известия', 'Размер'] and not J("[...document.querySelectorAll('.set-item b')].some(e=>e.innerText==='Изглед')"), L
    assert J("()=>{const r=[...document.querySelectorAll('.cc-t')].map(e=>e.getBoundingClientRect());return Math.abs(r[2].width-(r[1].right-r[0].left))<2&&[...document.querySelectorAll('.cc-i')].every(e=>e.innerHTML.length>30)}"); J("closeModal();openNotifySettings()"); w8(200)
    assert 'вибрация' not in TXT('#modalBody').lower() and J("document.querySelectorAll('#modalBody input[type=checkbox]').length") >= 2; J("closeModal()"); assert not J("n94Places().some(x=>/n75Views/.test(x.js))")
    # 10. „Анализ“, „Списък“: малкият текст не влиза в сумата, думите не се слепват
    J("()=>{const s=loadState(),w=s.wallets[0].id;s.pets?.[0]&&s.transactions.push({id:'pp1',type:'expense',amount:1234.5,category:'pets',pet:{id:s.pets[0].id,kind:'vet'},date:todayStr(),walletId:w,tags:[]});saveState(s);asOf('car').metrics=['mon','perKm'];asOf('pet').metrics=['total','mon','perDay'];asSave();n75Set('an','b');appShowTab('stats');render()}"); w8(400)
    B = J("""()=>[...document.querySelectorAll('#anTiles .sum-card[data-id]')].flatMap(c=>{const v=c.querySelector('.v').getBoundingClientRect(),r=c.getBoundingClientRect();return [...c.querySelectorAll('.s span')].filter(e=>e.offsetWidth).map(e=>{const q=e.getBoundingClientRect();return q.right<=r.right-4&&(q.top>=v.bottom-3||q.right<=v.left)?'':c.innerText+' | '+e.innerText}).filter(Boolean)})"""); assert B == [], B
    assert J("getComputedStyle(document.querySelector('#anTiles [data-id=sec-cars] .w105')).display") == 'none' and J("document.querySelector('#anTiles [data-id=sec-cars] .o105').offsetWidth") > 20; J("n75Set('an','a')"); w8(150); assert J("document.querySelector('#anTiles [data-id=sec-cars] .o105').offsetWidth") == 0 and J("document.querySelector('#anTiles [data-id=sec-cars] .w105').offsetWidth") > 20
    # 11. трите чертички в „Категории“ се виждат
    J("openCatManager('expense')"); w8(300); assert J("[...document.querySelectorAll('#cl103 .gr103 i')].length") >= 6 and J("[...document.querySelectorAll('#cl103 .gr103 i')].every(e=>e.getBoundingClientRect().width>=14)"); J("closeModal()")
    # 12. старите цени на биткойна идват веднъж; новите им са отгоре; при грешка се опитва пак
    J("""()=>{window.__y=[];const D=n=>addDays(todayStr(),-n);BM103={at:Date.now(),p:{[D(1)]:59975,[D(0)]:60000}};OLD105=0;yahooDirect=async(s,q)=>{__y.push([s,q]);if(__y.length<2)throw new Error('x');const ts=[],c=[];for(let i=3000;i>=0;i--){ts.push(+new Date(D(i)+'T12:00')/1e3);c.push(i%50===3?null:1000+3000-i)}return {json:async()=>({chart:{result:[{timestamp:ts,indicators:{quote:[{close:c}]}}]}})}}}""")
    if J("IN_APP"):
        J("()=>{old105()}"); w8(80); assert J("[!!BM103.y,__y.length]") == [False, 1]; J("()=>{old105()}"); w8(50); assert J("__y.length") == 1; J("()=>{OLD105=0;old105()}"); w8(200); assert J("__y.length") == 2 and J("BM103.y") == 1 and J("__y[1]")[0] == 'BTC-EUR' and 'interval=1d' in J("__y[1]")[1]
        assert J("Object.keys(BM103.p).length") > 2900 and J("BM103.p[todayStr()]") == 60000 and J("BM103.p[addDays(todayStr(),-1)]") == 59975; J("()=>{OLD105=0;old105()}"); w8(60); assert J("__y.length") == 2 and J("JSON.parse(localStorage.getItem(BH103)).y") == 1
        J("()=>{W103.sel='';W103.per='all';goView('bitcoin');render()}"); w8(200); a = TXT('.top103 .dts'); J("set103('year')"); assert TXT('.top103 .dts') != a
'''
exec(pre + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b105'})
print('✓ 3.05')
