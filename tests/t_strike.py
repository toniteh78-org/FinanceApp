# 2.76: Strike само с CSV — дати месец/ден, таксата вътре или отгоре, поръчки с цел, поправка на стари сделки, без изравнявания от API
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    import json
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.set_viewport_size({'width': 375, 'height': 762}); p.evaluate("MODAL_LOCK=false;closeModal();window.confirm=()=>true"); p.wait_for_timeout(300)
    N = lambda x: x.replace('\xa0', ' ').replace('\u202f', ' ')
    tx = lambda sel='#modalBody': N(p.locator(sel).first.inner_text())
    H = "Reference,Date & Time (UTC),Transaction Type,Amount EUR,Fee EUR,Amount BTC,Fee BTC,BTC Price,Destination,Description,Transaction Hash,Note\r\n"
    F = lambda *r: H + "\r\n".join(r) + "\r\n"
    rows = lambda t: p.evaluate("t=>{const d=parseCsv(t);return CSV_FORMATS.strike.rows(d).map(r=>r.skip?['-',r.skip]:[r.ext,r.date,r.type,+r.qty.toFixed(8),+r.price.toFixed(2),+(r.fee||0).toFixed(2),+(r.feeQty||0).toFixed(8)])}", t)
    # --- четене
    r = {x[0]: x[1:] for x in rows(F("in,12/8/2026 9:39,Purchase,-101,1,0.002,,50000,,,,", "top,12/22/2026 9:39,Purchase,-100,1,0.002,,50000,,,,", "hid,3/4/2026 9:39,Purchase,-101,,0.002,,50000,,,,", "no,3/5/2026 9:39,Purchase,-100,,0.002,,50000,,,,",
        "net,8/22/2026 9:39,Sale,99,1,-0.002,,50000,,,,", "gr,8/22/2026 9:40,Sale,100,1,-0.002,,50000,,,,", "snd,4/10/2026 11:59,Send,,,-0.00025418,0.00000418,,,,ab,", "rec,4/6/2026 11:09,Receive,,,0.01,,,,,cd,", "np,5/6/2026 11:09,Purchase,-101,1,0.002,,,,,,",
        "done,8/21/2026 21:45,Sale,198,,,,99000,,Executed target order,,", "done,8/20/2026 21:42,Sale,,,-0.00202,0.00002,100000,,Initiated target order,,"))}
    assert r == {'in': ['2026-12-08', 'buy', .002, 50000, 1, 0], 'top': ['2026-12-22', 'buy', .002, 50000, 1, 0], 'hid': ['2026-03-04', 'buy', .002, 50000, 1, 0], 'no': ['2026-03-05', 'buy', .002, 50000, 0, 0],
        'net': ['2026-08-22', 'sell', .002, 50000, 1, 0], 'gr': ['2026-08-22', 'sell', .002, 50000, 1, 0], 'snd': ['2026-04-10', 'send', .00025, 0, 0, .00000418], 'rec': ['2026-04-06', 'receive', .01, 0, 0, 0], 'np': ['2026-05-06', 'buy', .002, 50000, 1, 0],
        'done': ['2026-08-21', 'sell', .00202, 99000, 1.98, 0]}, r
    r = rows(F("o,8/23/2026 10:00,Sale,,,-0.00404,0.00004,100000,,Initiated target order,,", "c,8/21/2026 21:30,Sale,,,0.00303,,100000,,Cancelled/expired target order,,", "c,8/21/2026 20:47,Sale,,,-0.00303,0.00003,100000,,Initiated target order,,", "w,8/21/2026 21:57,Withdrawal,-500,,,,,,,,"))
    assert all(x[0] == '-' for x in r) and len(r) == 3, r
    # отчет (Mar 08 2026), точка и запетая, ден/месец
    r = rows("Reference,Date & Time (UTC),Transaction Type,Amount EUR,Fee EUR,Amount BTC,Fee BTC,BTC Price,Cost Basis (EUR),Destination,Description,Transaction Hash,Note\nb,Mar 08 2026 09:15:00,Buy,-100,1,0.001,0,,100,balance,purchase,,note\n"); assert r == [['b', '2026-03-08', 'buy', .001, 99000, 1, 0]], r
    r = rows(F("a,8/12/2026 9:39,Receive,,,0.01,,,,,,", "b,22/12/2026 9:39,Receive,,,0.01,,,,,,").replace(',', ';')); assert [x[1] for x in r] == ['2026-12-08', '2026-12-22'], r
    # --- стар внос: разменени дати, двойна такса, изравняване от API → всичко се оправя, нищо не се дублира
    p.evaluate("""()=>{const s=loadState();s.wallets=[{id:'w1',name:'Таргобанк',icon:'🏦',balance:1000,type:'bank'}];s.contracts=[];s.pockets=[];s.transactions=[];
      s.assets=[{id:'a1',name:'Bitcoin',symbol:'BTC',type:'crypto',currentPrice:50000}];const t=(id,o)=>({id,assetId:'a1',walletId:'',place:'Strike',src:'csv',...o});
      s.assetTxs=[t('t1',{type:'buy',date:'2026-08-12',qty:.002,price:50500,fee:1,ext:'Strike:r2'}),t('t2',{type:'move',date:'2026-10-12',qty:.00125836,feeQty:.00000418,toPlace:'Ledger',ext:'Strike:r3'}),t('t3',{type:'buy',date:'2026-12-22',qty:.002,price:50000,src:'broker'}),t('t4',{type:'buy',date:'2026-12-01',qty:.01,price:50000,src:undefined,place:'Bitget'})];saveState(s)}""")
    new = F("r1,12/22/2026 9:39,Purchase,-100,1,0.002,,50000,,,,", "r2,12/8/2026 9:39,Purchase,-101,1,0.002,,50000,,,,", "r3,12/10/2026 10:00,Send,,,-0.00125418,0.00000418,,,,ab,")
    pick = lambda t: (p.evaluate("(()=>{const c=HTMLInputElement.prototype.click;HTMLInputElement.prototype.click=function(){if(this.id!=='csvPickFile')c.call(this)};pickCsvFile();HTMLInputElement.prototype.click=c})()"), p.set_input_files('#csvPickFile', files=[{'name': 'strike.csv', 'mimeType': 'text/csv', 'buffer': t.encode()}]), p.wait_for_timeout(500))
    pick(F("r9,12/22/2026 9:39,Receive,,,0.1,,,,,,", "zz,,Receive,,,0.1,,,,,,")); assert '1 реда не са прочетени' in tx(), tx()
    pick(new); q = tx()
    assert '101,00 €' in q and '1,00 €' in q and '22.12.2026' in q and '2 стари сделки се оправят' in q and 'грешна дата: 2' in q and '0,00274582 BTC' in q and p.locator('#csvAdj').is_checked(), q
    p.evaluate("(()=>{const x=document.getElementById('csvPay');x.value='w1';x.dispatchEvent(new Event('change',{bubbles:true}))})()")
    p.locator('#csvAdj').evaluate("e=>e.click()"); assert '0,00474582 BTC' in tx(); p.locator('#csvAdj').evaluate("e=>e.click()"); p.locator('#csvGo').click(); p.wait_for_timeout(400)
    s = p.evaluate("(()=>{const s=loadState();return {t:s.assetTxs.map(t=>[t.ext||t.id,t.type,t.date,+t.qty.toFixed(8),t.price,t.fee||0]),w:s.wallets[0].balance,p:Object.fromEntries(placesOf(s,'a1').map(x=>[x[0],+x[1].toFixed(8)]))}})()")
    assert {x[0]: x[1:4] for x in s['t']} == {'Strike:r2': ['buy', '2026-12-08', .002], 'Strike:r3': ['move', '2026-12-10', .00125418], 't4': ['buy', '2026-12-01', .01], 'Strike:r1': ['buy', '2026-12-22', .002]} and len(s['t']) == 4, s
    assert {x[0]: x[4:] for x in s['t']}['Strike:r2'] == [50000, 1], s
    assert s['w'] == 899 and s['p'] == {'Bitget': .01, 'Strike': .00274582, 'Ledger': .00125}, s
    # втори път: нищо ново, казва докъде стига файлът и как се сваля нов
    pick(new); q = tx(); assert 'вече е тук' in q and '3 сделки, последната от 22.12.2026' in q and 'Activity' in q and 'Избери друг файл' in q, q
    assert p.evaluate("loadState().assetTxs.length") == 4
    # --- брокери: Strike без ключ, с линк и стъпки само за CSV
    assert p.evaluate("Object.keys(BROKER_INFO).join()") == 't212,bitget'
    p.evaluate("openStrike()"); p.wait_for_timeout(300); q = tx(); assert 'Activity' in q and 'API' not in q and p.locator('#modalBody a[href="https://dashboard.strike.me"]').count() == 1 and p.locator('#modalBody input').count() == 0, q
    assert p.evaluate("(()=>{const m=document.querySelector('.modal-content');return m.scrollWidth<=m.clientWidth})()")
    assert not errs, errs
    print('OK t_strike')
'''
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 'x'})
