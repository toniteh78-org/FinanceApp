# 2.93: по-големи икони; „Настройки“ в менюто е цяло и когато телефонът рисува буквите по-широки; иконката на приложението на циферблата
import os
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
sw = open(os.path.join(R, 'FinanceWidget/FinanceWidget.swift'), encoding='utf-8').read(); w = sw.split('#if os(watchOS)\n    private static let wPink')[1].split('#endif')[0]
assert 'systemName: "plus' not in w and 'chart.line' not in w and w.count('wIcon(') == 3, 'циферблат'
for n in ('wicon', 'wicon-mono'): assert f'Image("{n}")' in w and os.path.getsize(os.path.join(R, f'FinanceWidget/Assets.xcassets/{n}.imageset/{n}.png')) > 1000
assert sw.count('finance://add') >= 2 and sw.count('finance://portfolio') >= 2   # натискането е същото
pre = open(os.path.join(T, 't_b63.py'), encoding='utf-8').read().split("    # --- уреждане")[0]
probe = r'''
    J = p.evaluate; w8 = p.wait_for_timeout; p.set_viewport_size({'width': 375, 'height': 812})
    J("()=>{const a=a11yGet();a.zoom=110;localStorage.setItem(A11Y_KEY,JSON.stringify(a));a11yApply();closeModal()}"); w8(300)
    CUT = """()=>[...document.querySelectorAll('#drawer .dr-mini>span:last-child,#drawer .dr-tile>span:last-child')].filter(e=>{const g=document.createRange();g.selectNodeContents(e);const a=g.getBoundingClientRect(),b=e.parentElement.getBoundingClientRect();return a.left<b.left-.5||a.right>b.right+.5||e.scrollWidth>e.clientWidth+1}).map(e=>e.textContent)"""
    for k in (1, .82):   # .82: платното смята буквите с 18 % по-тесни, както на неговия телефон
        for lg in ('bg', 'de', 'en'):
            J("l=>localStorage.setItem('finance_lang',l)", lg); p.reload(); w8(1000)
            J("k=>{MODAL_LOCK=false;closeModal();const m=CanvasRenderingContext2D.prototype,o=m.measureText;m.measureText=function(t){return {width:o.call(this,t).width*k}};for(const x in N93K)delete N93K[x];openDrawer()}", k); w8(300); c = J(CUT); assert c == [], (k, lg, c)
    J("localStorage.setItem('finance_lang','bg')"); p.reload(); w8(1000); J("()=>{MODAL_LOCK=false;closeModal()}")
    J("openDrawer()"); w8(300); assert J("[document.querySelector('.dr-tile .n57-sq').offsetWidth,document.querySelector('.dr-mini .n57-sq').offsetWidth]") == [54, 41]
    assert abs(J("parseFloat(getComputedStyle(document.querySelector('.dr-tile .a91'),'::before').width)") - 49.1) < .2
    J("closeDrawer()"); J("appShowTab('stats')"); w8(300); assert J("[...document.querySelectorAll('#anTiles .l>.n62-gi:has(.a91)')].every(e=>e.offsetWidth===32)")
    assert J("[...document.querySelectorAll('#anTiles .nm')].every(e=>e.scrollWidth<=e.clientWidth+1)")
    assert not errs, errs
'''
exec(pre + probe, {'__file__': os.path.join(T, 't_b63.py'), '__name__': 't_b93'})
print('✓ 2.93')
