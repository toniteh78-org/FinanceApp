import json
from playwright.sync_api import sync_playwright
import sys
import os
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
FRESS=[["Fressnapf Filiale 123","Trockenfutter Adult 12kg  54,99","Leckerli  3,49","Summe EUR 58,48","15.12.2026"]]
INIT="""window.FINANCE_APP=1; window.FINANCE_GUARD=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1; window.__msgs=[]; window.__parts=%s; window.__n=0;
window.webkit={messageHandlers:{finance:{postMessage:m=>window.__msgs.push(m)}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})},
 receipts:{postMessage:async m=>{ if(m.action==='save') return {ok:true}; if(m.action==='scan') return {lines:window.__parts[0]}; }}}};"""
T=lambda i,d,a,cat,pet=None,car=None: {"id":i,"type":"expense","date":d,"walletId":"w1","category":cat,"tags":[],"name":"","amount":a,**({"pet":pet} if pet else {}),**({"car":car} if car else {})}
TX=[T('p1','2026-11-02',50,'pets',{"id":"a1","kind":"food"}),T('p2','2026-11-20',120,'pets',{"id":"a1","kind":"vet"}),T('p3','2026-12-05',45,'pets',{"id":"a1","kind":"food"}),
    T('c1','2026-12-01',60,'car',car={"id":"k1","kind":"fuel","km":50000,"liters":35,"full":True}),T('c0','2026-06-01',60,'car',car={"id":"k1","kind":"fuel","km":44000,"liters":35,"full":True}),
    T('ins','2026-12-03',380,'insurance')]
with sync_playwright() as pw:
    br=pw.chromium.launch(); ctx=br.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    p=ctx.new_page(); errs=[]; p.on('pageerror',lambda e: errs.append(str(e)+' '+(e.stack or '')[:300])); p.on('dialog',lambda d: d.accept())
    p.add_init_script(INIT % json.dumps(FRESS))
    p.route('**/*',lambda r: r.continue_() if r.request.url.startswith(B) else (r.fulfill(body=STUB,content_type='application/javascript') if 'chart' in r.request.url.lower() else r.abort()))
    p.goto(B); p.wait_for_timeout(300)
    st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"budgets":{},
        "wallets":[{"id":"w1","name":"Банка","icon":"🏦","balance":8000,"group":"bank"}],"pockets":[],"assets":[],"assetTxs":[],"history":[],"recurring":[],"wishlist":[],
        "contracts":[{"id":"ct1","name":"KFZ Versicherung","amount":380,"day":3,"period":"yearly","category":"insurance","walletId":"w1","start":"2026-12-03","active":True,"key":"insurance|380"}],
        "cars":[{"id":"k1","make":"Opel","model":"Astra","color":"#3b82f6","fuel":"e10"}],"carDefault":"k1",
        "pets":[{"id":"a1","name":"Айра","species":"dog","since":"2026-01-01","color":"#f59e0b"}],"petDefault":"a1",
        "reminders":[{"id":"r1","area":"car","ent":"k1","title":"🛢️ Смяна на масло","kind":"oil","group":"repair","months":12,"km":15000,"last":"2026-01-10","lastKm":36000,"on":True},
                     {"id":"r2","area":"pet","ent":"a1","title":"💉 Ваксинация","kind":"vaccine","group":"vet","months":12,"last":"2026-01-05","on":True}],
        "transactions":TX}
    p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
    p.reload(); p.wait_for_timeout(1200); p.evaluate("closeModal()")
    AUD="""(() => {
 const vis = e => { const r=e.getBoundingClientRect(), cs=getComputedStyle(e); return r.width>0&&r.height>0&&cs.visibility!=='hidden'&&cs.display!=='none'; };
 const res={noname:[],small:[],roleNoTab:[],noLabel:[],divClick:[]};
 document.querySelectorAll('button,[role=button],a[href],input,select,textarea,summary').forEach(e=>{ if(!vis(e)) return;
   const tag=e.tagName.toLowerCase(), r=e.getBoundingClientRect();
   const n=(e.getAttribute('aria-label')||e.textContent||e.title||e.value||'').trim();
   if(['input','select','textarea'].includes(tag)){ const lab=(e.id&&document.querySelector('label[for="'+e.id+'"]'))||e.closest('label'); if(!e.getAttribute('aria-label')&&!lab&&!e.placeholder&&e.type!=='hidden') res.noLabel.push(e.outerHTML.slice(0,90)); }
   else if(!n.replace(/\\s/g,'')) res.noname.push(e.outerHTML.slice(0,90));
   if(Math.min(r.width,r.height)<36 && tag!=='input') res.small.push(tag+'.'+String(e.className).split(' ').slice(0,2).join('.'));
   if(e.getAttribute('role')==='button' && e.tabIndex<0) res.roleNoTab.push(e.outerHTML.slice(0,80));
 });
 document.querySelectorAll('[onclick]').forEach(e=>{ if(!vis(e)) return; const t=e.tagName.toLowerCase(); if(!['button','a','input','summary','label','select'].includes(t) && !e.getAttribute('role') && e.tabIndex<0) res.divClick.push(t+'.'+e.className+' '+(e.textContent||'').trim().slice(0,20)); });
 return res; })()"""
    CALLS=["showView('home')","showView('money')","showView('stats')","showView('invest')","showView('journal')","openDrawer()","openSettings()","openCards()","openArea('car')","openTxModal&&openTxModal()"]
    agg={}
    for c in CALLS:
        p.evaluate("closeModal&&closeModal();closeDrawer&&closeDrawer();"); p.evaluate(c); p.wait_for_timeout(250)
        p.wait_for_timeout(300); r=p.evaluate(AUD)
        for k,v in r.items(): agg.setdefault(k,[]).extend(v)
    bad={k:v for k,v in agg.items() if k in('noname','noLabel','roleNoTab') and v}
    assert not bad, bad
    assert p.evaluate("(()=>{openSettings();const m=document.getElementById('modal');return m.getAttribute('role')==='dialog'&&m.getAttribute('aria-modal')==='true'})()")
    # контраст във всички теми
    LUM="c=>{const m=c.match(/[\\d.]+/g).map(Number);const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};return 0.2126*f(m[0])+0.7152*f(m[1])+0.0722*f(m[2])}"
    low=p.evaluate("(()=>{const lum=%s;const ratio=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05)};const col=(v,pr)=>{const d=document.createElement('div');d.style[pr]='var(--'+v+')';document.body.appendChild(d);const c=getComputedStyle(d)[pr==='color'?'color':'backgroundColor'];d.remove();return c};const out=[];for(const mode of ['dark','light','oled'])for(const acc of ['violet','ocean','forest','bitcoin','rose']){applyTheme({mode,accent:acc,glass:false});const bg=col('bg','background'),sf=col('surface','background');const r=[ratio(col('muted','color'),sf),ratio(col('muted2','color'),bg),ratio(col('text','color'),bg),ratio(col('on-accent','color'),col('accent-btn','background'))];if(Math.min(...r)<4.5)out.push([mode,acc,r])}return out})()"%LUM)
    assert not low, low
    assert not errs, errs
    print('a11y OK')
