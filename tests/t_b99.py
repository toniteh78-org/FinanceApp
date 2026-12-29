# 2.99: фактури от сервиз, стара фактура без пипане на сметката, напомняния с „Друго…“, разход преди покупката, „Само аз“ по подразбиране
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    J("()=>{MODAL_LOCK=false;closeModal();window.confirm=()=>true}")
    I = lambda L: J("x=>inv99(x)", L)
    a = I(["Autohaus Müller GmbH", "Werkstraße 5", "Rechnung Nr. 2026-4711", "Rechnungsdatum: 09.06.2026", "Kennzeichen: MA-XX 123 Erstzulassung: 03.06.2019", "KM-Stand: 61.100", "Pos Bezeichnung Menge Einzelpreis Gesamt", "1 Bremsscheiben vorne 2 89,00 178,00", "3 Arbeitslohn 2,0 78,07 156,15", "Zwischensumme netto 408,65 EUR", "MwSt. 19 % 77,65 EUR", "Rechnungsbetrag 486,30 EUR"])
    assert a == {'sum': 486.3, 'date': '2026-06-09', 'km': 61100, 'shop': 'Autohaus Müller GmbH', 'name': 'Спирачки', 'kind': 'repair'}, a
    C = ["Kfz-Werkstatt Schmidt", "Rechnung", "Datum", "Rechnungsnr.", "05.09.2025", "4412", "Kilometerstand", "53.200", "Zahnriemensatz", "Wasserpumpe", "Arbeitszeit 3,5 AW", "289,00", "119,00", "125,19", "Summe netto", "MwSt. 19 %", "Gesamtbetrag", "533,19 €", "101,31 €", "634,50 €"]
    a = I(C); assert a['sum'] == 634.5 and a['km'] == 53200 and a['date'] == '2025-09-05' and a['name'] == 'Ангренажен ремък, водна помпа', a
    assert I(["Автосервиз Иванов ЕООД", "Фактура № 12", "Дата: 12.03.2024 г.", "Пробег: 40 100 км", "Смяна на масло", "Данъчна основа 150,00", "ДДС 20% 30,00", "Сума за плащане 180,00"])['sum'] == 180
    a = I(["Rechnung", "Bremsen", "12,00", "88,00", "Zwischensumme 100,00", "Pfand 7,00"]); assert 'sum' not in a and 'date' not in a and 'km' not in a and 'shop' not in a, a   # несигурното остава празно
    P = lambda L: J("x=>parseReceipt(x)", L); a = P(C); assert a['amount'] == 634.5 and a.get('store') != 'Netto' and a['category'] == 'car', a
    assert P(["NETTO Marken-Discount", "Milch 1,09", "Summe 1,09"])['store'] == 'Netto' and P(["ARAL", "Diesel 42,10 l", "Gesamt 67,32 EUR", "Netto 56,57"])['store'] == 'ARAL'
    J("""()=>{const s=loadState(),w=s.wallets[0].id;window.W=w;s.transactions=[{id:'pre',type:'expense',date:'2023-11-28',amount:159.8,category:'car',name:'Части',walletId:w,tags:[],car:{id:'k1',kind:'parts'}},{id:'r1',type:'expense',date:todayStr(),amount:300,category:'car',name:'Ремонт',walletId:w,tags:[],car:{id:'k1',kind:'repair',km:66500}}];s.contracts=[];s.budgets={};s.reminders=[];s.planned=[];
      s.cars=[{id:'k1',make:'VW',model:'Golf',fuel:'diesel',color:'#3b82f6',own:{kind:'cash',date:'2023-12-05',km:38900,price:9400,had:1,before:1000}}];s.carDefault='k1';s.contacts=[{id:'x:a',name:'Ани'}];const o=partiesOf(s)[0].id;s.splitRules=[{id:'q1',kind:'cat',key:'food',split:{[o]:50}},{id:'q2',kind:'cat',key:'car',split:{[o]:50}}];s.wallets[0].balance=1000;delete s.wallets[0].currency;saveState(s);render()}""")
    B = lambda: J("loadState().wallets[0].balance"); Cc = lambda: J("cost98(loadState(),loadState().cars[0])")
    # частите отпреди покупката влизат, срокът тръгва от покупката
    c = Cc(); assert abs(c['exp'] - 459.8) < .01 and c['from'] == '2023-12-05', c['exp']; J("open98('car');tab98('own')"); w8(200); assert 'преди покупката' in J("document.querySelector('#anBody .x98').innerText")
    # стара фактура: чете, пази, не пипа сметка и месец, брои се вътре в „преди записите“
    t0, m0, n0 = c['total'], J("areaCalc(loadState(),AREAS.car,'2000-01-01',todayStr(),'all').total"), J("loadState().transactions.length")
    J("L=>{oldInv99('k1');F98.d.inv=[{id:'h1',k:'pdf'}];fill99(F98,[L]);draw98()}", C); assert 'Прочетох' in J("modalBody.innerText") and J("F98.d.sum") == 634.5; J("oldS99()"); w8(150)
    c = Cc(); assert B() == 1000 and J("loadState().transactions.length") == n0 and abs(c['total'] - t0) < .01 and c['hs'] == 634.5 and c['before'] == 365.5 and J("areaCalc(loadState(),AREAS.car,'2000-01-01',todayStr(),'all').total") == m0
    J("tab98('hist')"); w8(100); x = J("document.querySelector('#anBody .x98').innerText"); assert 'стара, не е от сметката' in x and 'Стара фактура' in x and J("used98(loadState()).has('h1')") and 'h1' in J("allRc98(loadState())")
    r = J("repHtml98(loadState(),loadState().cars[0],{who:'buyer',sums:true,inv:true,fuel:false,off:{}})"); assert '634,50 €' in r['html'] and r['files'][0]['id'] == 'h1'
    h = J("loadState().cars[0].hist[0].id"); J("h=>oldD99('k1',h)", h); assert not J("loadState().cars[0].hist"); J("n80Undo&&0"); assert B() == 1000
    # не презаписва каквото си написал
    J("L=>{add98('k1');F98.d.sum=10;F98.ch('sum');fill99(F98,[L])}", C); assert J("F98.d.sum") == 10 and J("F98.d.km") == 53200 and J("F98.d.kind") == 'repair'
    J("L=>{add98('k1');fill99(F98,[L,L.map(x=>x.replace('634,50','700,00'))])}", C); assert not J("F98.d.sum")   # две фактури: сумата я пише той
    # „Само аз“ и при колата, и при плюса; подсказката се слага с едно докосване
    J("()=>{closeModal();add98('k1','repair');F98.d.sum=100;F98.d.wal=loadState().wallets[0].id;draw98()}"); assert 'обикновено' in J("modalBody.innerText"); J("addS98()"); assert not J("loadState().transactions.at(-1).split") and B() == 900
    J("()=>{add98('k1','repair');F98.d.sum=100;F98.d.shr=1;F98.d.wal=loadState().wallets[0].id;addS98()}"); assert list(J("loadState().transactions.at(-1).split").values()) == [50]
    J("n75Close();openTxModal()"); w8(400); J("()=>{const S=(i,v,e)=>{const x=document.getElementById(i);x.value=v;x.dispatchEvent(new Event(e,{bubbles:true}))};S('txAmount','40','input');S('txCategory','food','change');n80Draw()}"); assert J("document.getElementById('txSplit').value") == '' and J("!!document.querySelector('.hi99')"); J("useHint99()"); assert J("document.getElementById('txSplit').value").startswith('half:') and not J("!!document.querySelector('.hi99')")
    # напомняния
    G = lambda n: J("n=>arRemGuess('car','repair',n).kind", n); assert [G(x) for x in ['Ангренажен ремък', 'Zahnriemen + Wasserpumpe', 'Масло на скоростната кутия', 'Смяна на масло', 'Bremsflüssigkeit', 'Съединител', '']] == ['belt', 'belt', 'gearoil', 'oil', 'brakefluid', 'custom', 'oil']
    J("()=>{const s=loadState();areaRemApply(s,AREAS.car,'k1',{kind:'service',months:12,km:30000},todayStr(),66500);areaRemApply(s,AREAS.car,'k1',{kind:'belt',months:0,km:210000},todayStr(),66500);areaRemApply(s,AREAS.car,'k1',{kind:'custom',title:'Съединител',months:60,km:0},todayStr(),66500);areaRemApply(s,AREAS.car,'k1',{kind:'custom',title:'Турбо',months:60,km:0},todayStr(),66500);areaRemApply(s,AREAS.car,'k1',{kind:'custom',title:'съединител',months:48,km:0},todayStr(),66500);saveState(s)}")
    assert J("loadState().reminders.map(r=>[n61Strip(r.title),r.months,r.km])")[1:] == [['Ангренажен ремък', 0, 210000], ['Съединител', 48, 0], ['Турбо', 60, 0]]
    J("()=>{const s=loadState();s.reminders=[{id:'m',area:'car',ent:'k1',title:'Ангренажен ремък',kind:'custom',months:120,km:0,last:'2025-01-01',on:true}];areaRemApply(s,AREAS.car,'k1',{kind:'belt',months:96,km:0},todayStr(),66500);saveState(s)}"); assert J("loadState().reminders.map(r=>r.months)") == [96]   # вписаното на ръка не се удвоява
    J("closeModal()"); assert J("(document.body.insertAdjacentHTML('beforeend',kmSelect('zzz',210000)),document.getElementById('zzz').value)") == '210000'
'''
exec(pre + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b99'})
print('✓ 2.99')
