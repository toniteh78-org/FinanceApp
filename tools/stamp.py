"""Слага нов маркер на версията в index.html (<meta name="finance-build">) и номер на таблото
(<meta name="finance-version">, напр. 2.8.8 = версията на приложението + поредна промяна на таблото).
Приложението сваля таблото от Umbrel само ако маркерът там е по-нов от вградения."""
import datetime, re, subprocess, sys
p = sys.argv[1] if len(sys.argv) > 1 else 'FinanceApp/Web/index.html'
h = open(p, encoding='utf-8').read()
stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d%H%M')
h, n = re.subn(r'(<meta name="finance-build" content=")\d+(">)', r'\g<1>' + stamp + r'\g<2>', h)
assert n == 1
# номер: версията от project.yml + броят промени на таблото след последната ѝ смяна (+1 за тази)
git = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True).stdout.strip()
mv = re.search(r'MARKETING_VERSION:\s*"([\d.]+)"', open('project.yml', encoding='utf-8').read()).group(1)
base = git('log', '-1', '--format=%H', '--', 'project.yml')
cnt = int(git('rev-list', '--count', f'{base}..HEAD', '--', p) or 0) + 1
ver = f'{mv}.{cnt}'
if 'name="finance-version"' in h:
    h = re.sub(r'(<meta name="finance-version" content=")[^"]*(">)', r'\g<1>' + ver + r'\g<2>', h)
else:
    h = h.replace('<meta name="finance-build"', f'<meta name="finance-version" content="{ver}">\n<meta name="finance-build"', 1)
open(p, 'w', encoding='utf-8').write(h)
print(stamp, ver)
