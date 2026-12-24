import json,subprocess,time,glob,base64
S=['xcrun','simctl']
def sh(*a,ok=False,t=300):
    r=subprocess.run(a,capture_output=True,text=True,timeout=t); print('$',' '.join(a)[:150],'->',r.returncode,(r.stdout+r.stderr)[-400:].strip(),flush=True); return r.stdout.strip()
j=lambda k:json.loads(subprocess.check_output(S+['list',k,'-j']))
ver=lambda r:[int(x) for x in r['version'].split('.')]
R=[r for r in j('runtimes')['runtimes'] if r['isAvailable']]
io=sorted([r for r in R if r['platform']=='iOS'],key=ver)[-1]; wo=sorted([r for r in R if r['platform']=='watchOS'],key=ver)[-1]
it=[t for t in io['supportedDeviceTypes'] if 'iPhone' in t['name'] and 'Pro' in t['name']][-1]; wt=[t for t in wo['supportedDeviceTypes'] if 'Watch' in t['name']][-1]
print(it['name'],io['version'],wt['name'],wo['version'])
P=sh(*S,'create','ph',it['identifier'],io['identifier']); W=sh(*S,'create','wa',wt['identifier'],wo['identifier'])
sh(*S,'pair',W,P)
for u in (P,W): sh(*S,'boot',u)
for u in (P,W): sh(*S,'bootstatus',u,'-b',t=900)
time.sleep(30); sh(*S,'list','pairs')
D='/tmp/dd/Build/Products/'; pa=glob.glob(D+'*iphonesimulator/FinanceApp.app')[0]; print(glob.glob(pa+'/Watch/*'))
wa=(glob.glob(pa+'/Watch/*.app')+glob.glob(D+'*watchsimulator/FinanceWatch.app'))[0]
B='com.SIMTEST.finance'
sh(*S,'install',P,pa); sh(*S,'install',W,wa); time.sleep(20)
def logs(m):
    print('=====',m)
    for n,u in (('PHONE',P),('WATCH',W)):
        o=subprocess.run(S+['spawn',u,'log','show','--last','6m','--style','compact','--predicate','eventMessage CONTAINS "LINK "'],capture_output=True,text=True).stdout
        for l in [x for x in o.split('\n') if 'LINK ' in x][-14:]: print(n,l[:19],l[l.index('LINK '):][:300])
def shot(n):
    for k,u in (('p',P),('w',W)):
        subprocess.run(S+['io',u,'screenshot','/tmp/x.png'],capture_output=True); subprocess.run(['sips','-Z','420','/tmp/x.png','--out','/tmp/y.png'],capture_output=True)
        print('IMG %s-%s.png %s'%(n,k,base64.b64encode(open('/tmp/y.png','rb').read()).decode()),flush=True)
def run(n,m):
    sh(*S,'launch',P,B); time.sleep(45); sh(*S,'launch',W,B+'.watchkitapp'); time.sleep(60); logs(m); shot(n)
run('1','1 веднага след инсталиране')
for u in (P,W): sh(*S,'terminate',u,B if u==P else B+'.watchkitapp'); sh(*S,'shutdown',u,t=600)
time.sleep(5)
for u in (P,W): sh(*S,'boot',u)
for u in (P,W): sh(*S,'bootstatus',u,'-b',t=900)
time.sleep(40); sh(*S,'list','pairs')
run('2','2 след рестарт на двете')
