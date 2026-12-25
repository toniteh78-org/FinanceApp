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
import os
def bid(x): return subprocess.check_output(['/usr/libexec/PlistBuddy','-c','Print CFBundleIdentifier',x+'/Info.plist'],text=True).strip()
apps=[]
for D in ('/tmp/pp','/tmp/dd'):
    for pa in sorted(glob.glob(D+'/Build/Products/*iphonesimulator/*.app')):
        w=glob.glob(pa+'/Watch/*.app')
        if w: apps.append((pa,w[0],bid(pa),bid(w[0])))
for pa,w,b,wb in apps: print('PLIST',wb,subprocess.run(['plutil','-convert','json','-o','-',w+'/Info.plist'],capture_output=True,text=True).stdout)
def logs(m,last):
    print('=====',m,flush=True)
    for n,u in (('PHONE',P),('WATCH',W)):
        o=subprocess.run(S+['spawn',u,'log','show','--last',last,'--style','compact','--predicate','eventMessage BEGINSWITH "LINK "'],capture_output=True,text=True).stdout
        L=[x for x in o.split('\n') if 'LINK ' in x]; print(n,len(L))
        for l in L[-16:]: print(n,l[11:19],l[l.index('LINK '):][:200],flush=True)
def shot(n):
    for k,u in (('p',P),('w',W)):
        subprocess.run(S+['io',u,'screenshot','/tmp/x.png'],capture_output=True); subprocess.run(['sips','-Z','420','/tmp/x.png','--out','/tmp/y.png'],capture_output=True)
        print('IMG %s-%s.png %s'%(n,k,base64.b64encode(open('/tmp/y.png','rb').read()).decode()),flush=True)
pa,w,b,wb=[x for x in apps if x[2].endswith('.finance')][0]
sh(*S,'install',P,pa); sh(*S,'install',W,w); time.sleep(15)
sh(*S,'launch',P,b); time.sleep(45); sh(*S,'launch',W,wb); time.sleep(20); shot('1'); time.sleep(200); logs('ФИНАНСИ','8m'); shot('2')
sh(*S,'terminate',P,b); sh(*S,'terminate',W,wb); time.sleep(5); sh(*S,'uninstall',W,wb); sh(*S,'install',W,w); time.sleep(10)
sh(*S,'launch',W,wb); time.sleep(200); logs('ПРЕИНСТАЛИРАН ЧАСОВНИК, ТЕЛЕФОНЪТ ЗАТВОРЕН','5m'); shot('3')
sh(*S,'terminate',W,wb); time.sleep(5); print('T0',time.strftime('%H:%M:%S')); sh(*S,'launch',P,b); time.sleep(150); logs('ЧАСОВНИКЪТ ЗАТВОРЕН, ТЕЛЕФОНЪТ ПРАЩА','3m')
sh(*S,'launch',W,wb); time.sleep(60); logs('ПАК ОТВОРЕН','1m'); shot('4')
