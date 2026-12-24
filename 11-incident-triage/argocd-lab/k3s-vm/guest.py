"""Guest-only execution. Run the existing lab.experiment function on a single-use K3s node."""
from pathlib import Path
import hashlib, json, os, re, socket, subprocess as sp, sys, tempfile, time
from contextlib import suppress

kit=Path("/run/labkit")
product="Portfolio-K3s-Lab"
def check(ok):
    if not ok: raise ValueError("Guest invariant")
check(sys.platform=="linux" and os.getuid()==0 and Path(__file__).parent==kit)
check(Path('/sys/class/dmi/id/product_name').read_text().strip()==product)
run_id=sys.argv[1]
check(re.fullmatch('[a-f0-9]{12}',run_id) and
      Path('/sys/class/dmi/id/product_uuid').read_text().lower().replace('-','').startswith(run_id))
check({n for _,n in socket.if_nameindex()}=={'lo'} and os.cpu_count()==4)
check(4*2**20<=int(Path('/proc/meminfo').read_text().split()[1])<=6*2**20)
check(float(Path('/proc/uptime').read_text().split()[0])<210)
check(not Path('/run/k3s').exists() and not Path('/var/lib/rancher').exists())
Path('/run/guest-claimed').mkdir(mode=0o700)
port=open('/dev/ttyS1','wb',buffering=0)
start=time.monotonic()
deadline=start+1420
report=dict(run_id=run_id,passed=False,phase='preflight',events=[],runtime='k3s',markers=[],
            guest_external_interfaces=0,cluster_cleanup='not_started',scratch_cleanup='unconfirmed')
def marker(text):
    check(re.fullmatch('[A-Z0-9_ ]{1,60}',text))
    port.write((text+'\n').encode())
    report['markers'].append([text,round(time.monotonic()-start,2)])
env={'PATH':'/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin','HOME':'/run/guest-claimed','LC_ALL':'C.UTF-8'}
def command(*args,body=None,timeout=60,soft=False):
    remaining=deadline-time.monotonic()
    if remaining<.1: raise TimeoutError
    res=sp.run(args,env=env,cwd='/run/guest-claimed',input=body or b'',timeout=min(remaining,timeout),capture_output=True)
    if res.returncode and not soft:
        errors=[b'not found',b'no such file',b'permission denied',b'already exists',b'unknown flag',
                b'timeout',b'connection refused',b'forbidden',b'invalid',b'not ready',b'deadline',b'not supported',
                b'no space', b'failed',b'unrecognized',b'unresolved',b'not permitted',b'not available']
        report['error_tags']=[k.decode() for k in errors if k in res.stderr.lower()]
        tb=re.findall(rb'line (\d+), in ',res.stderr)
        if tb: report['child_line']=int(tb[-1])
        raise sp.CalledProcessError(res.returncode,Path(args[0]).name)
    return res.stdout if res.returncode==0 else b''
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
binpath='/usr/local/bin/k3s'
auth='/run/guest-claimed/kube.yaml'
cli=[binpath,'kubectl','--kubeconfig',auth,'--context','default','--server=https://127.0.0.1:6443']
def kube(args,body=None,soft=False,limit=20):
    return command(*cli,'--request-timeout='+str(limit)+'s',*args,body=body,timeout=limit+4,soft=soft)
def version():
    return kube(['get','--raw=/readyz'],soft=True,limit=3).strip()==b'ok'


def rejection_counts():
    # Read only the guest's filter counters. Never export rules or IP addresses.
    pod=json.loads(kube(['get','pod','git','-n','lab-source','-o','json']))
    ip=pod['status']['podIP']
    counts={}
    for binary in ('iptables-save','iptables-nft-save','iptables-legacy-save'):
        if not shutil.which(binary): continue
        rules=command(binary,'-c','-t','filter',soft=True).decode().splitlines()
        names={r.split('-j ')[1].split()[0] for r in rules if '-j KUBE-POD-FW-' in r
               and ('-d '+ip+'/32 ') in r}
        for rule in rules:
            match=re.match(r'^\[(\d+):[0-9]+\] -A (KUBE-POD-FW-[A-Z0-9]+) ',rule)
            if match and '-j REJECT' in rule and (match[2] in names or 'lab-source' in rule and 'git' in rule):
                counts[binary+match[2]]=int(match[1])
    return counts


CHECK_REJECT="""
import ipaddress,socket,sys,time
ip=ipaddress.IPv4Address(sys.argv[1])
if not ip.is_private or ip.is_loopback: raise SystemExit(2)
time.sleep(3)
for _ in range(2):
    with socket.socket() as connection:
        connection.settimeout(2)
        try: connection.connect((str(ip),8080))
        except ConnectionRefusedError:
            time.sleep(3)
            continue
        raise SystemExit(1)
time.sleep(2)
"""

class Session:
    git='/usr/bin/git'
    def __init__(self,img):
        self.image=img
        self.last=''
        self.last_state=''
        self.control=None
        self.ordinal=0
    def positive(self, name):
        # A concurrent same-target control checks that the server is alive
        # while each denied client is still running.
        self.ordinal+=1
        control='paired-'+str(self.ordinal)
        obj=json.loads(self.positive_template)
        obj['metadata']['name']=control
        check(obj['metadata']['namespace']=='argocd' and obj['spec']['containers'][0]['command'][-1]=='allow')
        kube(['create','-f','-'],json.dumps(obj).encode())
        stop=time.monotonic()+14
        while time.monotonic()<stop:
            pod=json.loads(kube(['get','pod',control,'-n','argocd','-o','json']))
            if pod['status']['phase']=='Failed':raise ValueError('paired control failed')
            if pod['status']['phase']=='Succeeded':
                report.setdefault('concurrent_allow',{})[name]=True
                return
            time.sleep(.5)
        raise TimeoutError('paired control')
    def ready_service(self):
        pod=json.loads(kube(['get','pod','git','-n','lab-source','-o','json']))
        check(any(c['type']=='Ready' and c['status']=='True' for c in pod['status']['conditions']))
        slices=json.loads(kube(['get','endpointslice','-n','lab-source','-l','kubernetes.io/service-name=git','-o','json']))
        uid=pod['metadata']['uid']
        check(any(e.get('targetRef',{}).get('uid')==uid and e['conditions']['ready'] is True
                  for o in slices['items'] for e in o['endpoints']))
        return uid
    def kubectl(self,args,stdin=None):
        check(args[0] in ('get','patch','create') and not any(a.startswith(('--context','--server','--kubeconfig','--raw')) for a in args))
        phase=report['phase']
        if self.last!=phase:
            marker('STEP_'+phase.upper().replace('-','_'))
            self.last=phase
        # K3s kube-router actively REJECTs denied packets. Require both the
        # client errors and simultaneous, authorized G1 reads against the same
        # ready endpoint. Per-chain counters are supplemental and may reset.
        if args[0]=='create':
            obj=json.loads(stdin)
            name=obj['metadata']['name']
            if name=='lab-check-before':
                self.positive_template=stdin
                self.service_uid=self.ready_service()
            if name in ('lab-check-wrong-label','lab-check-wrong-namespace'):
                cmd=obj['spec']['containers'][0]['command']
                check(cmd[-1]=='deny' and cmd[:4]==['/usr/bin/python3','-I','-B','-c'])
                check(cmd[-3]==json.loads(self.positive_template)['spec']['containers'][0]['command'][-3])
                check(self.service_uid==self.ready_service())
                obj['spec']['containers'][0]['command']=cmd[:4]+[CHECK_REJECT,cmd[-3]]
                stdin=json.dumps(obj).encode()
                self.control=(name,rejection_counts(),0)
        data=kube(args,stdin)
        if self.control and args[:3]==['get','pod',self.control[0]]:
            name,baseline,peak=self.control
            if json.loads(data or b'{}').get('status',{}).get('phase')=='Running' and not report.get('concurrent_allow',{}).get(name):
                self.positive(name)
                fresh=json.loads(kube(args))
                check(fresh['status']['phase']=='Running')
            current=rejection_counts()
            peak=max([peak]+[n-baseline.get(key,0) for key,n in current.items() if key in baseline])
            self.control=(name,baseline,peak)
            report.setdefault('reject_packets',{})[name]=peak
            if json.loads(data or b'{}').get('status',{}).get('phase')=='Succeeded':
                check(self.service_uid==self.ready_service() and report.get('concurrent_allow',{}).get(name))
                report.setdefault('refusals',{})[name]=2
                self.control=None
        if args[:2]==['get','applications.argoproj.io'] and data:
            st=json.loads(data).get('status',{})
            op=st.get('operationState',{})
            tags=[st.get('sync',{}).get('status',''),st.get('health',{}).get('status',''),op.get('phase','')]
            permitted={'Synced','OutOfSync','Unknown','Healthy','Degraded','Missing','Progressing','Running','Succeeded','Failed','Error'}
            text='_'.join(t.upper() for t in tags if t in permitted)
            if text and text!=self.last_state:
                marker('APP_'+text)
                self.last_state=text
            if st.get('conditions'):
                patterns=['permission denied','connection refused','timeout','failed to list refs','authentication','not permitted',
                          'repository not found','manifest generation','blocked','denied','unknown','rpc error','invalid','resolve','no such host']
                message=' '.join(c.get('message','') for c in st['conditions']).lower()
                report['condition_tags']=[p for p in patterns if p in message]
        return data

def diagnostics():
    # Fixed type and reason fields only. Never return pod logs, config or kubectl stderr.
    out=kube(['get','pod','-A','-o','json'],soft=True,limit=4)
    if out:
        report['pod_statuses']=[]
        for pod in json.loads(out)['items']:
            ns=pod['metadata']['namespace']
            if ns not in {'kube-system','lab-target','lab-source','argocd'}: continue
            name=pod['metadata']['name']
            if not re.fullmatch('[a-z0-9-]{1,70}',name): continue
            status=pod.get('status',{})
            reasons=[]
            for c in status.get('containerStatuses',[])+status.get('initContainerStatuses',[]):
                for v in c.get('state',{}).values():
                    reason=v.get('reason','')
                    if re.fullmatch('[a-zA-Z0-9]+',reason):reasons.append(reason)
            report['pod_statuses'].append([ns,name,status.get('phase'),reasons])
    out=kube(['get','events','-A','-o','json'],soft=True,limit=4)
    if out:
        tags=['image','not found','denied','failed to create','insufficient','refused','unschedulable','taint','network',
              'no such file','mount','cgroup','permission','registry','no match','not present','not ready','exec format']
        report['warning_tags']=sorted({t for e in json.loads(out)['items'] if e.get('type')=='Warning' for t in tags if t in e.get('message','').lower()})
def prepare():
    marker('GUEST_OK')
    for name,value in json.loads((kit/'hashes.json').read_text()).items():
        check(Path(name).name==name and sha(kit/name)==value)
    import lab, runner
    fs=os.statvfs('/')
    check(8*2**30 < fs.f_blocks*fs.f_frsize <= 12*2**30)
    marker('HASHES_OK')
    report['phase']='source_image'
    source=Path('/var/tmp/source.tar')
    image=command('/usr/bin/python3','-I','-B',str(kit/'source_image.py'),str(source)).decode().strip()
    check(re.fullmatch('lab[.]invalid/source@sha256:[0-9a-f]{64}',image))
    images={k:v['image'] for k,v in json.loads((kit/'meta.json').read_bytes()).items()}
    images['source']=image
    check(set(images)==set(runner.IMAGES))
    for k,v in images.items():check(re.fullmatch(re.escape(runner.IMAGES[k])+'@sha256:[0-9a-f]{64}',v))
    report['images']=images
    marker('SOURCE_OK')
    report['phase']='internal_interface'
    command('ip','link','add','labint0','type','dummy')
    command('ip','addr','add','10.77.0.2/24','dev','labint0')
    command('ip','link','set','labint0','up')
    command('ip','route','replace','default','dev','labint0')
    check({n for _,n in socket.if_nameindex()}=={'lo','labint0'})
    Path('/run/guest-claimed/dns').write_text('nameserver 10.77.0.2\n')
    command('modprobe','br_netfilter')
    command('modprobe','overlay')
    command('install','-m','0755',str(kit/'k3s'),binpath)
    store=Path('/var/lib/rancher/k3s/agent/images')
    store.mkdir(parents=True)
    conf=store.parent/'etc'/'kubelet.conf.d'
    conf.mkdir(parents=True)
    (conf/'10-lab.conf').write_text('apiVersion: kubelet.config.k8s.io/v1beta1\nkind: KubeletConfiguration\nsyncFrequency: 10s\n')
    name='k3s-airgap-images-amd64.tar.zst'
    shutil.copyfile(kit/name,store/name)
    marker('K3S_START')
    report['phase']='start_k3s'
    report['cluster_cleanup']='unconfirmed'
    command('systemd-run','--unit=portfolio-k3s','-p','KillMode=control-group','-p','Delegate=yes','-p','TimeoutStopSec=15s',
            binpath,'server','--node-name=lab-node','--node-ip=10.77.0.2','--advertise-address=10.77.0.2',
            '--flannel-iface=labint0','--flannel-backend=host-gw','--disable=traefik,servicelb,metrics-server,local-storage',
            '--resolv-conf=/run/guest-claimed/dns','--write-kubeconfig='+auth,'--write-kubeconfig-mode=600')
    end=time.monotonic()+145
    while time.monotonic()<end:
        if Path(auth).is_file() and version(): break
        if command('systemctl','is-failed','portfolio-k3s',soft=True).strip()==b'failed':raise RuntimeError('k3s')
        time.sleep(2)
    else: raise TimeoutError('api')
    v=json.loads(kube(['get','--raw=/version']))['gitVersion']
    check(v=='v1.37.4+k3s1')
    report['kubernetes']=v
    marker('API_READY')
    report['phase']='import'
    ctr=[binpath,'ctr','-n','k8s.io','images']
    local=['--local'] if b'--local' in command(*ctr,'import','--help') else []
    for k in ['argo','redis','source']:
        command(*ctr,'import',*local,'--digests',str(source if k=='source' else kit/(k+'.tar')),timeout=90)
        entries=[l.split() for l in command(*ctr,'ls').decode().splitlines() if l.strip()]
        matching=[f[0] for f in entries if len(f)>2 and f[2]==images[k].split('@')[1]]
        report.setdefault('manifest_matches',{})[k]=len(matching)
        check(matching)
        if images[k] not in matching:
            command(*ctr,'tag',matching[0],images[k])
        marker('IMPORT_'+k.upper())
    for _ in range(12):
        inv=json.loads(command(binpath,'crictl','images','-o','json'))
        present={d for it in inv['images'] for d in (it.get('repoDigests') or [])}
        report['digest_checks']={key:(val in present) for key,val in images.items()}
        if all(report['digest_checks'].values()):break
        time.sleep(1)
    report['cri_count']=len(inv['images'])
    check(all(report['digest_checks'].values()))
    report['phase']='node_ready'
    kube(['wait','--for=condition=Ready','node/lab-node','--timeout=85s'],limit=90)
    kube(['rollout','status','deployment/coredns','-n','kube-system','--timeout=85s'],limit=90)
    marker('CNI_AND_DNS_READY')
    report['phase']='argo_install'
    core=runner.manifest((kit/'core-install.yaml').read_bytes(),images)
    kube(['create','namespace','argocd'])
    kube(['apply','-n','argocd','--server-side','-f','-'],core,limit=80)
    # Quicker polling inside this standalone, disposable fixture. Never force a sync.
    kube(['patch','cm','argocd-cm','-n','argocd','--type=merge','-p',
          '{"data":{"timeout.reconciliation":"15s","timeout.reconciliation.jitter":"0s"}}'])
    kube(['rollout','restart','statefulset/argocd-application-controller','-n','argocd'])
    marker('CORE_APPLIED')
    for workload in ('deployment/argocd-redis','deployment/argocd-repo-server','deployment/argocd-applicationset-controller',
                     'statefulset/argocd-application-controller'):
        report['phase']='ready_'+workload.split('/')[1]
        kube(['rollout','status',workload,'-n','argocd','--timeout=75s'],limit=80)
        marker('READY_'+workload.split('/')[1].upper().replace('-','_'))
    report['phase']='experiment'
    with tempfile.TemporaryDirectory(dir='/var/tmp') as folder:
        lab.experiment(Session(image),folder,report)
    check(not Path(folder).exists())
    report['scratch_cleanup']='confirmed'
    check(report['policy_checks']==['before','wrong-label','wrong-namespace','after'])
    check([i['stage'] for i in report['events']]==['G1','G2','drift','selfHeal','G3'])
    marker('EXPERIMENT_OK')

def cleanup():
    global deadline
    deadline=time.monotonic()+165
    if report['cluster_cleanup']=='not_started':return
    marker('CLEANUP')
    try:
        if Path(auth).exists() and version():
            kube(['delete','applications.argoproj.io','colour-lab','-n','argocd','--ignore-not-found','--timeout=15s'],soft=True)
            names=['lab-source','lab-target','argocd']
            kube(['delete','namespace',*names,'--ignore-not-found','--wait=true','--timeout=70s'],limit=80)
            remaining=kube(['get','namespace',*names,'--ignore-not-found','-o','name'])
            check(not remaining.strip())
            report['lab_namespaces_removed']=True
            marker('NAMESPACES_REMOVED')
    finally:
        command('systemctl','stop','portfolio-k3s',timeout=35)
        state=command('systemctl','show','portfolio-k3s','-p','ActiveState','--value').strip()
        check(state in (b'inactive',b'failed'))
        report['unit_state']=state.decode()
        check(not command('systemctl','list-units','portfolio-k3s.service','--state=active,activating,deactivating','--no-legend','--no-pager').strip())
        procs=Path('/sys/fs/cgroup/system.slice/portfolio-k3s.service/cgroup.procs')
        check(not procs.exists() or not procs.read_text().strip())
        report['service_processes_gone']=True
        with socket.socket() as sock:
            sock.settimeout(1)
            check(sock.connect_ex(('127.0.0.1',6443))!=0)
        report['api_stopped']=True
        marker('API_STOPPED')
    if report.get('lab_namespaces_removed'):report['cluster_cleanup']='confirmed'

import shutil
def error(exc):
    import traceback
    return {'type':type(exc).__name__,'lines':[f.lineno for f in traceback.extract_tb(exc.__traceback__) if f.filename.startswith('/run/labkit/')]}
try:
    prepare()
except BaseException as exc:
    report['error']=error(exc)
    marker('ERROR_'+type(exc).__name__.upper())
    if report['cluster_cleanup']!='not_started':
        with suppress(Exception): diagnostics()
finally:
    try:cleanup()
    except BaseException as exc:report['cleanup_error']=error(exc)
    report['passed']=bool('error' not in report and 'cleanup_error' not in report and report['cluster_cleanup']=='confirmed'
                          and report['scratch_cleanup']=='confirmed' and report.get('api_stopped'))
    port.write(b'RESULT '+json.dumps(report,separators=(',',':')).encode()+b'\n')
    port.close()
sys.exit(0 if report['passed'] else 1)
