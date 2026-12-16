import json
from playwright.sync_api import sync_playwright
import os
B='http://localhost:%s/'%os.environ.get('TEST_PORT','18096')
STUB="window.Chart=function(){return{destroy(){},update(){}}};Chart.register=function(){};"
res={}
with sync_playwright() as pw:
    br=pw.chromium.launch()
    for lang in ['bg','de','en']:
        ctx=br.new_context(viewport={'width':390,'height':844},is_mobile=True)
        p=ctx.new_page(); errs=[]; p.on('pageerror',lambda e: errs.append(str(e)))
        p.route('**/*',lambda r: r.continue_() if r.request.url.startswith(B) else r.fulfill(body=STUB,content_type='application/javascript'))
        p.goto(B); p.evaluate("l=>localStorage.setItem('finance_lang',l)",lang); p.reload(); p.wait_for_timeout(1200)
        p.evaluate("typeof closeModal==='function'&&closeModal()")
        txt=p.evaluate("document.body.innerText")
        cyr=sum(1 for c in txt if 'Ѐ'<=c<='ӿ')
        res[lang]={'cyr':cyr,'len':len(txt),'errs':errs,'lang':p.evaluate("LANG"),'order':p.evaluate("I18N_ORDER"),'tr':p.evaluate("[tr('Изтрий'),tr('Няма приходи.'),tr('\u0001'.length?'Сметка':'')]")}
        ctx.close()
print(json.dumps(res,ensure_ascii=False,indent=1))
for l,v in res.items():
    assert not v['errs'],(l,v['errs'])
    if l!='bg': assert v['cyr']==0,(l,v['cyr'])
