# 3.07: доказателства към цените на желанието, изводът с числата, запазеният отчет; нищо не се губи и нищо излишно не остава
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    import re, io, base64
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    assert J("canReceipt()")
    J("""()=>{MODAL_LOCK=false;closeModal();window.confirm=()=>true;window.fetch=()=>Promise.reject(new Error('off'));const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();
      window.FS={};window.DL7=[];window.OUT=[];const pic=(w,h,t,c)=>{const k=document.createElement('canvas');k.width=w;k.height=h;const g=k.getContext('2d');g.fillStyle=c;g.fillRect(0,0,w,h);g.fillStyle='#111';g.font=w/8+'px sans-serif';g.fillText(t,10,w/6);return k.toDataURL('image/jpeg',.8).split(',')[1]};window.pic=pic;
      window.webkit.messageHandlers.receipts={postMessage:async m=>{if(m.action==='save'){if(window.HOLD)await window.HOLD;FS[m.tx]={k:m.kind,d:m.data};return{ok:true}}if(m.action==='delete'){DL7.push(m.tx);delete FS[m.tx];return{ok:true}}const f=FS[m.tx];if(m.action==='page'){if(!f)throw new Error('missing');if(f.k==='jpg')return{kind:'jpg',count:1,image:f.d};const n=+(atob(f.d).match(/\\/Count (\\d+)/)||[0,3])[1];return m.n<n?{kind:'pdf',count:n,image:pic(300,424,'p'+(m.n+1),'#fff')}:Promise.reject(new Error('missing'))}return{lines:[]}}};
      window.webkit.messageHandlers.finance={postMessage:m=>{OUT.push(m)}}}""")
    TXT = lambda q: J("q=>(document.querySelector(q)?.innerText||'').replace(/\\s+/g,' ').trim()", q)
    def WT(js, a=None):
        for _ in range(80):
            if J(js if js.startswith(('n=>', 'i=>', 'g=>')) else f'()=>!!({js})', a): return
            w8(100)
        raise AssertionError('чака: ' + js)
    W = lambda i: J("i=>loadState().wishlist.find(w=>w.id===i)||null", i)
    F0 = lambda: sorted(J("Object.keys(FS)"))
    IMG = base64.b64decode(J("pic(400,560,'shop','#cde')")); PDF = b'%PDF-1.4 /Count 3 x'
    def attach(*files):
        n = J("document.querySelectorAll('#pf107 .pp98 button').length")
        with p.expect_file_chooser() as fc: p.locator('#pf107 .ad').click()
        fc.value.set_files([{'name': a, 'mimeType': 'application/pdf' if a.endswith('pdf') else 'image/jpeg', 'buffer': PDF if a.endswith('pdf') else IMG} for a in files]); WT("n=>document.querySelectorAll('#pf107 .pp98 button').length===n", n + len(files))
    J("""()=>{const s=loadState(),q={},N=400;for(let i=N;i>=0;i--)q[addDays(todayStr(),-i)]=50000+(N-i)*25;BM103={at:Date.now(),y:1,p:q};localStorage.setItem(BH103,JSON.stringify(BM103));s.btcPrice=60000;const D=n=>addDays(todayStr(),-n);
      s.wishlist=[{id:'w1',name:'iPhone 16',priceEur:2000,prices:[{d:D(400),e:2000}],history:[{date:D(400),sats:4000000}]},{id:'old',name:'Стол',priceEur:100,history:[{date:D(50),sats:180000}]}];s.wallets[0].balance=9000;saveState(s);goView('bitcoin');render()}"""); w8(200)
    # 1. „Ново желание“ с доказателство; „Редакция“ няма място за него
    J("openWishModal('w1')"); w8(80); assert not J("document.getElementById('pf107')"); J("openWishModal()"); w8(80); assert 'Доказателство' in TXT('#pf107'), TXT('#pf107')
    J("()=>{wishName.value='Лаптоп';wishPrice.value='900'}"); attach('a.jpg'); p.locator('#modalBody .btn-primary').click(); w8(150)
    n = J("loadState().wishlist.at(-1)"); assert n['name'] == 'Лаптоп' and len(n['prices'][0]['rc']) == 1 and n['prices'][0]['rc'][0]['d'] == J("todayStr()") and F0() == [n['prices'][0]['rc'][0]['id']], n
    # 2. „Нова цена“: снимка и PDF; отказ не оставя файл и не пипа желанието
    a0 = W('w1'); J("price103('w1')"); w8(80); attach('b.jpg'); J("closeModal()"); assert W('w1') == a0 and len(F0()) == 2
    J("price103('w1')"); w8(80); assert len(F0()) == 1, F0(); J("()=>{np103.value='2200';npP.value='Магазин';npN.click();npM.value='iPhone 17'}"); attach('c.jpg', 'c.pdf'); J("prSave103('w1',null)"); w8(150)
    x = W('w1')['prices'][-1]; assert x['m'] == 'iPhone 17' and [r['k'] for r in x['rc']] == ['jpg', 'pdf'] and len(F0()) == 3, x
    # 3. историята: картинка с брой; отваря се, прелиства се; „Махни“ маха само него; докосване до реда пак е „Поправи цената“
    J("sel103('w1')"); w8(400); assert J("document.querySelectorAll('.th107').length") == 1 and TXT('.th107 em') == '2' and 'url(' in J("document.querySelector('.th107 .t107').style.backgroundImage")
    p.locator('.th107').click(); w8(200); assert J("document.querySelector('#rc98').classList.contains('on')") and not J("modal.classList.contains('show')") and '1 от 2' in TXT('#rc98'); p.locator('#rc98 [data-n]').click(); w8(300); assert '2 от 2' in TXT('#rc98') and J("document.querySelectorAll('#rc98 img').length") == 3
    pdfid = x['rc'][1]['id']; p.locator('#rc98 [data-d]').click(); w8(200); x = W('w1')['prices'][-1]; assert [r['k'] for r in x['rc']] == ['jpg'] and pdfid not in F0() and not J("document.querySelector('.th107 em')")
    # поправка на цената пази доказателството; махнато в прозореца се маха чак при „Запази“
    p.locator('.ev103', has_text='iPhone 17').locator('.x').click(); w8(150); assert J("document.querySelectorAll('#pf107 .t107').length") == 1; J("np103.value='2100'"); J("prSave103('w1',1)"); w8(100); x2 = W('w1')['prices'][-1]; assert x2['e'] == 2100 and x2['rc'] == x['rc'], x2
    J("price103('w1',1)"); w8(80); J("frm107(0)"); w8(100); p.locator('#rc98 [data-d]').click(); J("closeModal()"); assert W('w1')['prices'][-1]['rc'] == x['rc'] and x['rc'][0]['id'] in F0()
    # записано, преди файлът да се качи: пак отива на мястото си
    J("price103('w1')"); w8(80); J("()=>{window.HOLD=new Promise(r=>window.GO=r);np103.value='2150'}")
    with p.expect_file_chooser() as fc: p.locator('#pf107 .ad').click()
    fc.value.set_files([{'name': 'l.jpg', 'mimeType': 'image/jpeg', 'buffer': IMG}]); w8(250); J("prSave103('w1',null)"); assert 'rc' not in W('w1')['prices'][-1]; J("()=>{GO();window.HOLD=null}"); w8(300); assert len(W('w1')['prices'][-1]['rc']) == 1 and W('w1')['prices'][-1]['e'] == 2150
    # 4. „Купих го“: бележката, изводът и отчетът се запазват сами
    J("buy105('w1')"); w8(150); attach('r.jpg', 'sale.pdf'); J("()=>{const i=document.querySelector('.am98 input');i.focus();i.value='2000';i.dispatchEvent(new Event('input',{bubbles:true}));i.blur();set98f('name','Магазин А');set98f('wal',loadState().wallets[0].id)}"); assert J("document.querySelectorAll('#pf107 .t107').length") == 2
    assert 'спестяваш 666.667 sats · 16,7 %' in TXT('[data-o=pv]'), TXT('[data-o=pv]')
    J("buyS105()"); w8(120); t = TXT('.iz107'); assert t.startswith('Чаках iPhone 17 1 година и 1 месец. Първия ден струваше 4.000.000 сатоши, купих го за 3.333.333.') and 'Търпението ми се възнагради: 666.667 сатоши (16,7 %) по-малко, на стойност 400,00 € в деня на покупката.' in t, t
    WT("loadState().wishlist[0].bought.rep"); w8(100); b = W('w1')['bought']; assert len(b['rc']) == 2 and b['rep']['id'] in F0() and J("i=>FS[i].k", b['rep']['id']) == 'pdf' and TXT('#rp107') == 'Отчетът е запазен на телефона', TXT('#rp107')
    J("window.icloudReply('status',{on:true,icloud:true,last:Date.now(),files:[]})"); assert J("wh107()") == 'на телефона и в iCloud'; J("window.icloudReply('status',{on:false,icloud:true})"); assert J("wh107()") == 'на телефона'
    n1 = J("i=>+atob(FS[i].d).match(/\\/Count (\\d+)/)[1]", b['rep']['id']); assert n1 == 4, n1   # 2 страници и 6 картинки: 1+1+1+3
    # 5. „Купени“: извод, ред „Отчетът“, отваря се в приложението, без нов файл
    J("closeModal();open105('w1')"); w8(300); assert 'Търпението' in TXT('.iz107') and 'запазен на' in TXT('.rp107') and J("document.querySelectorAll('.th107').length") == 3; f1 = F0(); p.locator('.rp107').click(); w8(500); assert J("document.querySelectorAll('#rc98 img').length") == 4 and F0() == f1
    J("window.OUT=[]"); p.locator('#rc98 .go98', has_text='Отчет PDF').click(); w8(900); assert J("OUT.filter(m=>m.type==='exportB64'&&m.b64.length>20000&&/\\.pdf$/.test(m.name)).length") == 1; p.locator('#rc98 [data-x]').click()
    # файлът е изчезнал: прави се пак
    J("i=>{delete FS[i]}", b['rep']['id']); J("opn107('w1')"); WT("document.querySelectorAll('#rc98 img').length===4"); r2_ = W('w1')['bought']['rep']; assert r2_['id'] != b['rep']['id'] and r2_['id'] in F0(); J("document.querySelector('#rc98 [data-x]').click()")
    # 6. редакция: нов отчет, старият се маха; доказателствата стоят
    J("buy105('w1')"); w8(150); assert J("document.querySelectorAll('#pf107 .t107').length") == 2; J("()=>{const i=document.querySelector('.am98 input');i.focus();i.value='2500';i.dispatchEvent(new Event('input',{bubbles:true}));i.blur()}"); J("buyS105()"); WT("i=>loadState().wishlist[0].bought.rep.id!==i", r2_['id']); w8(80); t = TXT('.iz107')
    assert 'Първия ден струваше 2.000,00 €, купих го за 2.500,00 €.' in t and 'Изгубих и това ми е за урок: 500,00 € (25,0 %) и 166.667 сатоши (4,2 %) повече, като сатошите са на стойност 100,00 € в деня на покупката.' in t, t
    b = W('w1')['bought']; assert len(b['rc']) == 2 and r2_['id'] not in F0() and len([i for i in F0() if i.startswith('rep-')]) == 1; J("closeModal()")
    # сумата е сменена от Дневник: изводът и отчетът се сменят
    J("()=>{const s=loadState();s.transactions.find(t=>t.id===s.wishlist[0].bought.tx).amount=2050;saveState(s);render()}"); w8(100); t = TXT('.iz107') or (J("open105('w1')"), w8(150), TXT('.iz107'))[2]; assert 'В евро изгубих: платих 50,00 € (2,5 %) повече. В биткойн спечелих: 583.333 сатоши (14,6 %) по-малко, на стойност 350,00 € в деня на покупката.' in t and 'Първия ден' not in t, t; assert 'докосни' in TXT('.rp107')
    J("sav107('w1')"); WT("document.querySelector('.rp107').innerText.includes('запазен')")
    # 7. махане на доказателство от купеното → нов отчет; копието знае всички файлове
    g = W('w1')['bought']['rep']['g']; J("his107('w1',-1)"); w8(200); p.locator('#rc98 [data-d]').click(); WT("g=>loadState().wishlist[0].bought.rep.g!==g", g); w8(80); assert len(W('w1')['bought']['rc']) == 1 and J("allRc98(loadState())").__len__() == len(F0()) and set(J("allRc98(loadState())")) == set(F0()), (J("allRc98(loadState())"), F0())
    # 8. „Върни“: отчетът се маха, бележката чака следващото „Купих го“
    k = W('w1')['bought']['rc'][0]['id']; J("back105('w1')"); w8(150); w1 = W('w1'); assert 'bought' not in w1 and w1['brc'][0]['id'] == k and k in F0() and not [i for i in F0() if i.startswith('rep-')]; J("clean98()"); w8(50); assert k in F0()
    J("buy105('w1')"); w8(150); assert J("document.querySelectorAll('#pf107 .t107').length") == 1; J("set98f('wal',loadState().wallets[0].id)"); J("buyS105()"); WT("loadState().wishlist[0].bought?.rep"); assert 'brc' not in W('w1') and W('w1')['bought']['rc'][0]['id'] == k; J("closeModal()")
    # 9. старо желание без нищо ново: купува се, данните му стоят; отчет при първото отваряне
    J("()=>{const s=loadState(),w=s.wishlist.find(x=>x.id==='old');w.bought={d:todayStr(),e:100,sats:180000,b:55555,tx:'',wal:'',wn:'Стара',cat:'other'};saveState(s);open105('old')}"); w8(200); o0 = W('old'); assert 'докосни' in TXT('.rp107') and 'rep' not in o0['bought']; assert 'Без разлика' in TXT('.iz107') or 'Търпението' in TXT('.iz107') or 'Изгубих' in TXT('.iz107')
    J("opn107('old')"); WT("document.querySelectorAll('#rc98 img').length===2"); o1 = W('old'); assert o1['bought'].pop('rep') and o1 == o0; J("document.querySelector('#rc98 [data-x]').click()")
    # 10. всички изводи на три езика
    src = J("iz107.toString()")
    for n_, l in enumerate(('b', 'd', 'e')):
        V = J("()=>{const C3=(b,d,e)=>%s;%s;const s=loadState(),w={id:'z',name:'X',prices:[],history:[]},o={d:'2026-12-31',e:100,sats:10,b:60000};return [[5,7],[-5,-7],[-5,7],[5,-7],[0,0],[0,7],[0,-7],[5,0],[-5,0]].map(([de,ds])=>{const z=iz107(s,w,x=>x+' €',{de,ds,dv:3,d0:'2024-09-29',e0:105,s0:17},o);return [z.k,z.a+' '+z.b]})}" % (l, src))
        assert [z[0] for z in V] == [1, -1, 2, 2, 0, 1, -1, 1, -1] and len({z[1] for z in V}) == 9 and all(('%' in z[1]) == bool(z[0]) for z in V), V
        assert all(('4,8' in z[1]) == bool(de) and ('41,2' in z[1]) == bool(ds) for z, (de, ds) in zip(V, [(5, 7), (5, 7), (5, 7), (5, 7), (0, 0), (0, 7), (0, 7), (5, 0), (5, 0)])) and not any(re.search('undefined|NaN|null', z[1]) for z in V), V
    # 11. скрити суми; изтриването маха и файловете, чуждите остават
    J("()=>{PRIV_MASK=true;open105('w1')}"); w8(150); assert not re.search(r'\d,\d\d €', TXT('.iz107')), TXT('.iz107'); J("()=>{PRIV_MASK=false}")
    ids = set(J("ids107(loadState().wishlist[0])")); assert len(ids) >= 3; J("delWish('w1')"); w8(100); assert not ids & set(F0()) and n['prices'][0]['rc'][0]['id'] in F0() and set(J("allRc98(loadState())")) == set(F0())
    assert J("document.documentElement.scrollWidth<=375")
'''
exec(pre + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b107'})
print('✓ 3.07')
