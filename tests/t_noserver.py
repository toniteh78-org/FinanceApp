# 2.33: без Umbrel — нищо не пита сървър, няма вход/акаунти, всички бутони в ⚙️ и ☰ работят без грешка
import json, os
from playwright.sync_api import sync_playwright
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
INIT="""window.FINANCE_APP=1; window.FINANCE_LOCAL=1; window.FINANCE_ICLOUD=1; window.__msgs=[];
window.webkit={messageHandlers:{finance:{postMessage:m=>window.__msgs.push(m)}, net:{postMessage:async()=>{throw new Error('x')}}, brokers:{postMessage:async()=>({brokers:{}})}, receipts:{postMessage:async()=>({ok:true})}, fsync:{postMessage:async()=>({})}}};"""
st={"version":16,"consent":{"v":"L4","at":"x"},"newsSeen":"2099","tourSeen":1,"privacyOnOpen":False,"budgets":{},
    "wallets":[{"id":"w1","name":"Банка","icon":"🏦","balance":8000,"group":"bank"}],"pockets":[],"assets":[],"assetTxs":[],"history":[],
    "recurring":[],"wishlist":[],"contracts":[],"transactions":[{"id":"t1","type":"expense","amount":12,"date":"2026-12-01","walletId":"w1","category":"food","tags":[]}]}
bad=[]
with sync_playwright() as pw:
    br=pw.chromium.launch()
    for mode in ('app','browser'):
        ctx=br.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
        p=ctx.new_page(); errs=[]; reqs=[]
        p.on('pageerror',lambda e: errs.append(str(e))); p.on('dialog',lambda d: d.dismiss())
        p.on('request',lambda r: reqs.append(r.url))
        if mode=='app': p.add_init_script(INIT)
        import _route; p.route('**/*',_route.handler(B,STUB))
        p.goto(B); p.wait_for_timeout(300)
        p.evaluate("st=>{localStorage.setItem('finance_lang','bg'); localStorage.setItem('finance_dashboard_v16', JSON.stringify(st))}", st)
        p.reload(); p.wait_for_timeout(1200); p.evaluate("closeModal()")
        # всеки бутон в ⚙️ Настройки и в ☰ (без опасните)
        for opener, sel in (("openSettings()", '#modal .set-item'), ("openDrawer()", '#drawer .dr-item')):
            n=p.evaluate(f"(async()=>{{await {opener}; return document.querySelectorAll('{sel}').length}})()")
            texts=p.evaluate(f"[...document.querySelectorAll('{sel}')].map(b=>b.innerText.replace(/\\s+/g,' '))")
            for t in texts:
                if 'Umbrel' in t or 'Tailscale' in t or 'Вход' in t or 'Сървър' in t: bad.append(f'{mode}: остана бутон „{t}“')
            for i in range(n):
                p.evaluate("closeModal(); try{closeDrawer()}catch(e){}")
                p.evaluate(f"(async()=>{{await {opener}}})()"); p.wait_for_timeout(120)
                label=p.evaluate(f"(document.querySelectorAll('{sel}')[{i}]||{{}}).innerText||''")
                if any(x in label for x in ('Нулирай','Импорт','Тест на приложението')): continue
                p.evaluate(f"document.querySelectorAll('{sel}')[{i}]?.click()"); p.wait_for_timeout(250)
        p.evaluate("closeModal(); try{closeDrawer()}catch(e){}")
        # помощ, съгласие, сметка, запис, бележка, брокери, дългове
        for js in ("openHelp()", "showConsent(true)", "openWalletModal && openWalletModal('w1')", "openTxModal('t1')", "openDebts()", "openBrokers()", "showReceipt('t1')"):
            p.evaluate(f"(async()=>{{try{{await ({js})}}catch(e){{}}}})()"); p.wait_for_timeout(250)
            txt=p.evaluate("document.getElementById('modal')?.innerText||''")
            if 'Umbrel' in txt or 'Tailscale' in txt: bad.append(f'{mode}: {js} още споменава Umbrel/Tailscale')
            p.evaluate("closeModal()")
        # записване → нищо не тръгва към сървър
        p.evaluate("(()=>{const s=loadState(); s.wallets[0].balance=8100; saveState(s); render();})()"); p.wait_for_timeout(2600)
        ok_ext=('https://cdn.jsdelivr.net/npm/chart.js@4.6.3/','https://api.coingecko.com/','https://api.frankfurter.dev/','https://query1.finance.yahoo.com/','https://cdn.jsdelivr.net/gh/spothq/')
        ext=[u for u in reqs if not u.startswith(B) and not u.startswith(('data:','blob:')+ok_ext)]
        srv=[u for u in reqs if 'api.coingecko.com' not in u and any(x in u for x in ('/api/','/backup','/latest','/yahoo/'))]
        if srv: bad.append(f'{mode}: заявки към сървър: {srv[:3]}')
        if ext: bad.append(f'{mode}: външни заявки: {ext[:3]}')
        if errs: bad.append(f'{mode}: грешки в страницата: {errs[:3]}')
        if mode=='app':
            types={m.get('type') for m in p.evaluate("window.__msgs")}
            for t in ('servers','webSecurity','checkUpdate','open'):
                if t in types: bad.append(f'app: страницата още праща „{t}“ към приложението')
        ctx.close()
    br.close()
print('\n'.join(bad) if bad else 'OK')
raise SystemExit(1 if bad else 0)
