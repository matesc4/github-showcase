"""Independent offline checks on the supervisor receipt. Does not start any process."""
from pathlib import Path
import json, hashlib, re
from datetime import datetime

def need(ok):
    if not ok:
        raise ValueError("Incomplete or inconsistent cluster evidence")

def verify(receipt, sources=None):
    r=receipt
    expected=('LAB_READY','ISO_OK','GIT_OK','PY_OK','NIC_FREE','DISK_OK','DUMMY_OK','BRIDGE_OK',
              'OVERLAY_OK','GUEST_OK','HASHES_OK','SOURCE_OK','API_READY','CNI_AND_DNS_READY',
              'CORE_APPLIED','EXPERIMENT_OK','NAMESPACES_REMOVED','API_STOPPED','HALT')
    need(all(r['markers'].count(k)==1 for k in expected))
    need([v for v in r['markers'] if v in expected]==list(expected))
    need(not r.get('timed_out') and 'EXPERIMENT_FAILED' not in r['markers'])
    need(r['mode']=='live' and r['passed'] is True and r['exit_code']==0)
    need(r['process_exited'] and r['guest_halted'] and r['ephemeral_disk_and_seed_removed'])
    need(r['network_devices']==r['mounts_from_host']==0 and 'NIC_FREE' in r['markers'])
    need(0<r['elapsed_seconds']<=r['limit_s']<=1800 and r['vcpus']<=4
         and r['memory_mib']<=8192 and r['disk_gib']<=32)
    need(r['artifacts']['core-install.yaml']=='4ef58c3726ada9932de025ac6891cf473e2aefacfbf4d70b63a44f287947094f')
    need(r['artifacts']['k3s']=='ad6b0a993104a25431e33689048daa021c446e0dbe084da22ab3efe4cea65107')
    need(r['artifacts']['guest.img']=='3deac6366b7ab3a2f0c60e96292362ec707ea245c8a5d3cbdff02f5afaa6f1c0')
    need(r['artifacts']['k3s-airgap-images-amd64.tar.zst']=='9bd1081c012605c23abab108706f6b6e6a21901018c7525ae189893dbfe7dc08')
    need(r['artifacts']['argo.tar']=='0a07d382d3ef5cdcb0a0b7f89d9ad2cc08f46a9bf24583cc636453b13c3c07b3')
    need(r['artifacts']['redis.tar']=='3b0fea514ee6140ecfd8b6ede33d3370e473e5ced85d7aa74e0781d90cb5b5c4')
    if sources is not None:
        need(hashlib.sha256((sources/'supervise.py').read_bytes()).hexdigest()==r['supervisor_sha256'])
        need(hashlib.sha256((sources/'meta.json').read_bytes()).hexdigest()==r['image_metadata_sha256'])
        meta=json.loads((sources/'meta.json').read_bytes())
        for key in ('argo','redis'):
            need(meta[key]['sha256']==r['artifacts'][key+'.tar'])
            need(meta[key]['image']==r['observation']['images'][key])
        need(set(r['sources'])>={'guest.py','source_image.py','lab.py','history.py','runner.py','resources.py','policy_check.py','source.py'})
        for name,value in r['sources'].items():
            need(Path(name).name==name and name.endswith('.py'))
            path=sources/name if name in ('guest.py','source_image.py') else sources.parent/name
            need(hashlib.sha256(path.read_bytes()).hexdigest()==value)
    p=r['observation']
    need(p['guest_external_interfaces']==0 and p['unit_state']=='inactive')
    need(all(p['manifest_matches'][key]>0 for key in ('argo','redis','source')))
    need(all(a[1]<=b[1] for a,b in zip(p['markers'],p['markers'][1:])))
    need(re.fullmatch('[a-f0-9]{12}',r['run_id']) and p['run_id']==r['run_id'])
    need(p['passed'] is True and p['kubernetes']=='v1.37.4+k3s1' and p['runtime']=='k3s')
    need(p['digest_checks']=={'argo':True, 'redis':True, 'source':True})
    need(p['images']['redis']=='public.ecr.aws/docker/library/redis@sha256:de4d18872bf67ad0bd62224a712263975ca1d53b9b1d0d5d076082e7fa887890')
    need(p['images']['argo']=='quay.io/argoproj/argocd@sha256:8072bb32c65a4a95321c0fbb987924acdfe5ac7b5c4f00895e7ab7bd200e00f2')
    need(re.fullmatch(r'lab\.invalid/source@sha256:[0-9a-f]{64}',p['images']['source']))
    need(p['policy_checks']==['before','wrong-label','wrong-namespace','after'])
    need(all(p['refusals'][key]==2 and p['concurrent_allow'][key] is True
             for key in ('lab-check-wrong-label','lab-check-wrong-namespace')))
    need(p['service_processes_gone'] is True)
    need(p['cluster_cleanup']==p['scratch_cleanup']=='confirmed' and p['lab_namespaces_removed'] and p['api_stopped'])
    need('error' not in p and 'cleanup_error' not in p)
    events=p['events']
    need([v['stage'] for v in events]==['G1','G2','drift','selfHeal','G3'])
    need([v['value'] for v in events]==['blue','green','violet','green','blue'])
    need(len({v['uid'] for v in events})==1 and all(int(a['rv'])<int(b['rv']) for a,b in zip(events,events[1:])))
    g1,g2,drift,heal,g3=events
    need([g1['revision'],g2['revision'],g3['revision']]==[
        'dab7ac81b0d75ba68b7da1724d8f10ac49b01915','1e99aca917bde2fca60aa3db71c453539bc1db6d',
        '081719ac0226cc168517e0bf298686a6707605ac'])
    need(g2['revision']==drift['revision']==heal['revision'])
    need(g1['tree']==g3['tree'] and g2['tree']==heal['tree']!=g3['tree'])
    last=None
    for v in (g1,g2,heal,g3):
        need(v['automated'] is True and v['sync']=='Synced' and v['health']=='Healthy')
        begin,end=map(datetime.fromisoformat,(v['started'],v['finished']))
        need(begin<=end and (last is None or last<begin))
        last=end
    return True

if __name__=='__main__':
    here=Path(__file__).resolve().parent
    verify(json.loads((here/'receipt.json').read_text(encoding='utf-8')),here)
    print("OK: K3s, four ingress probes, G1/G2/drift/self-heal/G3 and guest disposal.")
