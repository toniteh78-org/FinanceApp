# Втора, отделна сметка за данъка от фиша 2026 (точни десетични числа), писана по текста на § 32a, § 39b EStG и PAP 2026.
# Ползва се само в тестовете: приложението трябва да дава същото до цент.
from decimal import Decimal as D, ROUND_DOWN, ROUND_UP

def dn(x, q='1'): return x.quantize(D(q), ROUND_DOWN)
def up(x): return x.quantize(D('1'), ROUND_UP)

def tarif(x):
    x = dn(D(x))
    if x <= 12348: return D(0)
    if x <= 17799:
        y = dn((x - 12348) / 10000, '0.000001'); return dn((y * D('914.51') + 1400) * y)
    if x <= 69878:
        z = dn((x - 17799) / 10000, '0.000001'); return dn((z * D('173.10') + 2397) * z + D('1034.87'))
    if x <= 277825: return dn(x * D('0.42') - D('11135.63'))
    return dn(x * D('0.45') - D('19470.38'))

def klasse56(x):
    w1, w2, w3 = D(14071), D(34939), D(222260)
    def u(z): return max(dn(z * D('0.14')), (tarif(dn(z * D('1.25'))) - tarif(dn(z * D('0.75')))) * 2)
    if x > w2:
        t = u(w2)
        if x > w3: return dn(dn(t + (w3 - w2) * D('0.42')) + (x - w3) * D('0.45'))
        return dn(t + (x - w2) * D('0.42'))
    t = u(x)
    return min(t, dn(u(w1) + (x - w1) * D('0.42'))) if x > w1 else t

def lohnsteuer(brutto, kl, zusatz='2.9', kinderlos=False):
    """(данък, Soli) за месец в центове; brutto е низ/Decimal в евро"""
    j = dn(D(brutto) * 12, '0.01')
    rv = dn(min(j, D(101400)) * D('0.093'), '0.01')
    satz = D(zusatz) / 200 + D('0.07') + D('0.018') + (D('0.006') if kinderlos else 0)
    kv = dn(min(j, D(69750)) * satz, '0.01')
    vsp = up(kv + rv)
    if kl != 6:
        av = dn(min(j, D(101400)) * D('0.013'), '0.01')
        vsp = max(vsp, up(rv + min(D(1900), av + kv)))
    ab = D(0) if kl == 6 else (up(j) if j < 1230 else D(1230)) + 36
    if kl == 2: ab += 4260
    z = j - ab - vsp; f = 2 if kl == 3 else 1
    x = D(0) if z < 1 else dn(z / f)
    st = tarif(x) * f if kl < 5 else klasse56(x)
    frei = D(20350) * f; so = D(0)
    if st > frei: so = min(dn(st * D('0.055'), '0.01'), dn((st - frei) * D('0.119'), '0.01'))
    return int(dn(st * 100 / 12)), int(dn(so * 100 / 12))
