# 3.06: история на средната цена на актив — същата като в приложението след всяка сделка, продажби, малки цени, скрити суми, много сделки
import os
T = os.path.dirname(os.path.abspath(__file__))
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    import re
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    J("()=>{MODAL_LOCK=false;closeModal();window.confirm=()=>true;window.fetch=()=>Promise.reject(new Error('off'));const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply()}")
    TXT = lambda q: J("q=>(document.querySelector(q)?.innerText||'').replace(/\\s+/g,' ').trim()", q)
    J("""()=>{const s=loadState(),D=n=>addDays(todayStr(),-n),A=(id,name,type,symbol,p)=>({id,name,type,symbol,currentPrice:p});s.assets=[A('a','Bitcoin','crypto','BTC',60000),A('b','World ETF','etf','VWCE',128),A('c','Дребна','crypto','TINY',.0004),A('d','Наново','crypto','ETH',2100),A('e','Един път','etf','ONE',10),A('n','Празен','etf','NIL',10)];
      let n=0;const t=(a,type,d,qty,price,x={})=>s.assetTxs.push({id:'q'+n++,assetId:a,type,date:D(d),qty,price,walletId:s.wallets[0].id,place:'X',...x});s.assetTxs=[];
      t('a','buy',400,.01,80000);t('a','buy',300,.01,60000,{fee:10});t('a','buy',100,.01,50000);t('a','buy',20,.01,90000);
      t('b','buy',300,10,100);t('b','buy',200,10,120);t('b','sell',150,5,130);t('b','buy',60,10,110);t('b','move',50,4,0,{toPlace:'Y',feeQty:.1});t('b','receive',40,1,0);t('b','send',30,2,0);
      t('c','buy',90,100000,.0005);t('c','buy',30,100000,.0003);
      t('d','buy',300,1,3000);t('d','sell',200,1,3500);t('d','buy',90,1,2000);t('d','buy',10,1,1800);t('e','buy',10,3,9);saveState(s);goView('invest');render()}"""); w8(300)
    # 1. след всяка сделка числото е същото, каквото приложението би показало тогава
    BAD = J("""()=>{const s=loadState(),bad=[];for(const a of s.assets){const T=s.assetTxs.filter(t=>t.assetId===a.id).sort(txOrder);avg106(s,a.id).forEach((x,i)=>{for(const k in LOTC)delete LOTC[k];const r=calcPortfolio({...s,assetTxs:T.slice(0,i+1)}).details[a.id];if(Math.abs(r.avgPrice-x.a)>1e-6*Math.max(1,r.avgPrice)||Math.abs(r.qty-x.q)>1e-9)bad.push([a.id,i,x.t.type,r.avgPrice,x.a,r.qty,x.q])})}for(const k in LOTC)delete LOTC[k];return bad}"""); assert BAD == [], BAD
    S0 = J("JSON.stringify([loadState().assetTxs,loadState().assets,loadState().wallets])")
    # 2. редът в актива: накъде я е бутнала последната покупка; без стрелка при една покупка; без ред при празен
    J("openAssetDetails('a')"); w8(200); assert 'Средна цена ▲ расте' in TXT('.av106') and '70.250,00 €' in TXT('.av106'), TXT('.av106')
    J("openAssetDetails('c')"); w8(150); assert '▼ намалява' in TXT('.av106') and '0,0004' in TXT('.av106'), TXT('.av106'); J("openAssetDetails('e')"); w8(100); assert J("!!document.querySelector('.av106')") and not J("document.querySelector('.av106 small')"); J("openAssetDetails('n')"); w8(100); assert not J("document.querySelector('.av106')")
    # 3. историята: общо, свалили и вдигнали, покупка по покупка, „Назад“
    J("openAssetDetails('a')"); w8(100); p.locator('.av106').click(); w8(250); t = TXT('#av106'); assert TXT('#modalTitle').endswith('Средна цена') and '70.250,00 €' in TXT('#av106 .top103') and 'намалява · −9.750,00 €' in t and 'от началото' in t, t
    assert 'Свалиха я 2 покупки' in t and 'Вдигнаха я 1 покупка' in t and 'Под средната −14,6 %' in t, t
    R = J("[...document.querySelectorAll('#av106 .rw103')].map(e=>e.innerText.replace(/\\s+/g,' '))"); assert len(R) == 4 and '▲ +6.583,33 €' in R[0] and '▼ −6.833,33 €' in R[1] and '▼ −9.500,00 €' in R[2] and 'първа покупка' in R[3] and 'Купи за 800,00 € по 80.000,00 €' in R[3], R
    J("avP106('half')"); t = TXT('#av106'); assert 'за 6 месеца' in t and 'Свалиха я 1 покупка' in t and 'намалява · −250,00 €' in t and J("document.querySelector('#av106 .dts span').innerText") != J("fmtDate(addDays(todayStr(),-400))"), t
    # пръст: денят и средната след покупката; пускаш и се връща
    h0 = TXT('#av106 .top103'); J("()=>{const r=document.querySelector('#av106 svg.ch').getBoundingClientRect();scr106({type:'pointerdown',pointerType:'touch',clientX:r.right-2})}"); assert 'купи по 90.000,00 €' in TXT('#av106 .top103') and J("fmtDate(addDays(todayStr(),-20))") in TXT('#av106 .top103'), TXT('#av106 .top103'); J("scr106()"); assert TXT('#av106 .top103') == h0
    p.locator('#modalTitle button, .modal-header button', has_text='Назад').first.click(); w8(250); assert J("!!document.querySelector('.av106')") and 'Bitcoin' in TXT('#modalTitle')
    # 4. продажба, получени и всичко продадено: графиката тръгва от новата покупка, списъкът пази всичко
    J("avg106w('b')"); w8(150); t = TXT('#av106'); assert 'продажба' in TXT('.lg106') and 'Продаде за 650,00 €' in t and 'Получи 1 VWCE' in t and 'Изпрати 2 VWCE' in t and J("document.querySelectorAll('#av106 .rw103').length") == 6, t
    J("avg106w('d')"); w8(150); t = TXT('#av106'); assert 'продадено всичко' in t and '1.900,00 €' in TXT('#av106 .top103') and 'намалява · −100,00 €' in t and J("document.querySelector('#av106 .dts span').innerText") == J("fmtDate(addDays(todayStr(),-90))"), t
    J("avg106w('c')"); w8(100); t = TXT('#av106'); assert '0,0004' in TXT('#av106 .top103') and '0,00 €' not in TXT('#av106 .top103'), t; J("avg106w('e')"); w8(100); assert 'без промяна' in TXT('#av106 .top103') and 'NaN' not in J("modalBody.innerHTML")
    # 5. скрити суми
    J("()=>{PRIV_MASK=true;avg106w('a')}"); w8(100); t = TXT('#av106'); assert not re.search(r'\d,\d\d €', t) and not re.search(r'\d\.\d{3}', re.sub(r'\d\d\.\d\d\.\d{4}', '', t)), t; J("()=>{const r=document.querySelector('#av106 svg.ch').getBoundingClientRect();scr106({type:'pointerdown',pointerType:'touch',clientX:r.left+30})}"); assert not re.search(r'\d,\d\d €', TXT('#av106 .top103')); J("()=>{PRIV_MASK=false;closeModal()}")
    assert J("JSON.stringify([loadState().assetTxs,loadState().assets,loadState().wallets])") == S0
    # 6. 600 сделки, има и продажби: отваря се бързо, нищо не излиза встрани
    J("""()=>{const s=loadState(),D=n=>addDays(todayStr(),-n);for(let i=0;i<600;i++)s.assetTxs.push({id:'m'+i,assetId:'n',type:i%40===39?'sell':'buy',date:D(1200-i*2),qty:1,price:50+i/10+Math.sin(i/9)*12,walletId:s.wallets[0].id});saveState(s)}"""); ms = J("()=>{const t=performance.now();openAssetDetails('n');avg106w('n');return performance.now()-t}"); assert ms < 1500, ms
    J("avA106()"); w8(200); assert J("document.querySelectorAll('#av106 .rw103').length") == 600 and J("modalBody.scrollWidth<=modalBody.clientWidth+1") and J("[...document.querySelectorAll('#av106 .rw103 *')].every(e=>e.getBoundingClientRect().right<=375)"); J("closeModal()")
'''
exec(pre + probe + '\n    assert not errs, errs\n', {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b106'})
print('✓ 3.06')
