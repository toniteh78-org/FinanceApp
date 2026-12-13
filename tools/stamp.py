"""Слага нов маркер на версията в index.html (<meta name="finance-build">).
Приложението сваля таблото от Umbrel само ако маркерът там е по-нов от вградения."""
import datetime, re, sys
p = sys.argv[1] if len(sys.argv) > 1 else 'FinanceApp/Web/index.html'
h = open(p, encoding='utf-8').read()
stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d%H%M')
h, n = re.subn(r'(<meta name="finance-build" content=")\d+(">)', r'\g<1>' + stamp + r'\g<2>', h)
assert n == 1
open(p, 'w', encoding='utf-8').write(h)
print(stamp)
