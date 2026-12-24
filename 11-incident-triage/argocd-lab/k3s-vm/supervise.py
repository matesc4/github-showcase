"""One air-gapped KVM guest. The staging root is a private disposable directory."""
from pathlib import Path
import tempfile, subprocess as sp, socket, hashlib, sys, shutil, os, json, time, uuid, re

if not __debug__:
    raise SystemExit('Optimized mode is not permitted')
root = Path.cwd()
q = root/'tools/root/usr'
base = root/'assets/guest.img'
smoke = sys.argv[1:] == ['smoke']
assert smoke or sys.argv[1:] == ['live']
assert os.geteuid() and root.stat().st_mode & 0o077 == 0 and root.stat().st_uid == os.geteuid()
assert (root/'assets').is_dir() and (root/'support').is_dir()
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
locked = {
 'assets/guest.img':'3deac6366b7ab3a2f0c60e96292362ec707ea245c8a5d3cbdff02f5afaa6f1c0',
 'assets/k3s':'ad6b0a993104a25431e33689048daa021c446e0dbe084da22ab3efe4cea65107',
 'assets/k3s-airgap-images-amd64.tar.zst':'9bd1081c012605c23abab108706f6b6e6a21901018c7525ae189893dbfe7dc08',
 'images/argo.tar':'0a07d382d3ef5cdcb0a0b7f89d9ad2cc08f46a9bf24583cc636453b13c3c07b3',
 'images/redis.tar':'3b0fea514ee6140ecfd8b6ede33d3370e473e5ced85d7aa74e0781d90cb5b5c4',
 'support/core-install.yaml':'4ef58c3726ada9932de025ac6891cf473e2aefacfbf4d70b63a44f287947094f'}
assert all(sha(root/k)==v for k,v in locked.items())
uid=uuid.uuid4()
run_id=uid.hex[:12]
assert not (root/'stop').exists()
started=time.monotonic()
receipt={'run_id':run_id,'vcpus':4,'memory_mib':5632,'disk_gib':12,'network_devices':0,
         'mounts_from_host':0,'limit_s':1800,'runtime':'KVM / QEMU 10.2.1','mode':'smoke' if smoke else 'live',
         'artifacts':{Path(k).name:v for k,v in locked.items()}}
receipt['supervisor_sha256']=sha(Path(__file__).resolve())
receipt['image_metadata_sha256']=sha(root/'images'/'meta.json')
serial=b''
with tempfile.TemporaryDirectory(dir=root,prefix='isolated-') as name:
    home=Path(name)
    env=dict(PATH='/usr/bin:/bin',HOME=name,LC_ALL='C',TMPDIR=name,LD_LIBRARY_PATH=str(q/'lib/x86_64-linux-gnu'))
    def check(cmd):
        sp.run(cmd,env=env,cwd=home,capture_output=True,timeout=45,check=True)
    disk=home/'delta.qcow2'
    check([q/'bin/qemu-img','create','-f','qcow2','-F','qcow2','-b',base,disk,'12G'])
    seed=home/'seed'
    seed.mkdir()
    if not smoke:
        for p in [root/k for k in locked if k!='assets/guest.img']+[root/'images/meta.json']+list((root/'support').glob('*.py')):
            assert p.is_file() and not p.is_symlink() and (seed/p.name).exists() is False
            os.link(p,seed/p.name)
        assert all((seed/k).is_file() for k in ('guest.py','source_image.py','lab.py','runner.py'))
        receipt['sources']={p.name:sha(p) for p in seed.glob('*.py')}
        (seed/'hashes.json').write_text(json.dumps({p.name:sha(p) for p in seed.iterdir()}))
    (seed/'meta-data').write_text(f'instance-id: lab-{run_id}\nlocal-hostname: local-lab\n')
    (seed/'network-config').write_text('version: 2\nethernets: {}\n')
    commands=[
      'test "$(cat /sys/class/dmi/id/product_name)" = Portfolio-K3s-Lab || exit 1',
      'echo LAB_READY >/dev/ttyS1',
      'mkdir -p /run/labkit',
      'mount -t iso9660 -o ro,nosuid,nodev /dev/vdb /run/labkit || echo MOUNT_ERROR >/dev/ttyS1',
      'test -r /run/labkit/meta-data && echo ISO_OK >/dev/ttyS1',
      'test -x /usr/bin/git && echo GIT_OK >/dev/ttyS1',
      'test -x /usr/bin/python3 && echo PY_OK >/dev/ttyS1',
      'test "$(ls /sys/class/net)" = lo && echo NIC_FREE >/dev/ttyS1',
      'test "$(df --output=size -k / | tail -1)" -gt 8000000 && echo DISK_OK >/dev/ttyS1',
      'modprobe dummy numdummies=0 && echo DUMMY_OK >/dev/ttyS1',
      'modprobe br_netfilter && echo BRIDGE_OK >/dev/ttyS1',
      'modprobe overlay && echo OVERLAY_OK >/dev/ttyS1',
    ]
    if not smoke: commands.append(f'/usr/bin/python3 -E -s -B /run/labkit/guest.py {run_id} || echo EXPERIMENT_FAILED >/dev/ttyS1')
    commands.extend(['echo HALT >/dev/ttyS1','systemctl poweroff'])
    # cloud-init runs these commands in the guest only. No shell is invoked by QEMU on the host.
    (seed/'user-data').write_text('#cloud-config\n'+json.dumps({
      'users':[], 'ssh_genkeytypes':[], 'ssh_pwauth':False, 'disable_root':True,
      'package_update':False,'package_upgrade':False,'runcmd':commands})+'\n')
    iso=home/'lab.iso'
    check([q/'bin/genisoimage','-quiet','-output',iso,'-volid','cidata','-joliet','-rock',seed])
    proof=home/'port'
    command=[q/'bin/qemu-system-x86_64','-L',q/'share/qemu','-bios',q/'share/seabios/bios-256k.bin',
             '-machine','q35,accel=kvm','-cpu','host','-m','5632','-smp','4','-nodefaults','-no-user-config',
             '-uuid',str(uid),'-smbios','type=1,product=Portfolio-K3s-Lab','-nic','none','-display','none',
             '-monitor','none','-no-reboot','-serial','null','-serial','file:'+str(proof),
             '-drive','file='+str(disk)+',format=qcow2,if=virtio,index=0',
             '-drive','file='+str(iso)+',format=raw,if=virtio,index=1,readonly=on',
             '-device','virtio-rng-pci','-sandbox','on,obsolete=deny,elevateprivileges=deny,spawn=deny,resourcecontrol=deny']
    print("boot",run_id,flush=True)
    proc=sp.Popen(command,env=env,cwd=home,stdin=sp.DEVNULL,stdout=sp.DEVNULL,stderr=sp.PIPE)
    deadline=started+(150 if smoke else 1790)
    try:
        while proc.poll() is None:
            data=proof.read_bytes() if proof.exists() else b''
            if len(data)>65536: raise ValueError('oversized guest report')
            if data!=serial:
                for line in data[len(serial):].decode('ascii','ignore').splitlines():
                    if re.fullmatch('[A-Z0-9_ ]{1,60}',line):print(line,flush=True)
                serial=data
            if (root/'stop').exists() or time.monotonic()>deadline or (not data and time.monotonic()-started>200):
                receipt['timed_out']=True
                break
            time.sleep(.8)
    finally:
        if proc.poll() is None:
            proc.terminate()
            try: proc.wait(timeout=6)
            except sp.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=3)
        receipt['exit_code']=proc.returncode
        receipt['process_exited']=proc.poll() is not None
        if proc.returncode:
            print('qemu status', proc.returncode,proc.stderr.read(700).decode('utf-8','replace').replace(str(root),'STAGE'))
    lines=proof.read_text('ascii',errors='ignore').splitlines() if proof.exists() else []
    receipt['guest_halted']='HALT' in lines and proc.returncode==0
    receipt['markers']=[s for s in lines if re.fullmatch('[A-Z0-9_ ]{1,60}',s)]
    reports=[json.loads(s[7:]) for s in lines if s.startswith('RESULT ')]
    if len(reports)==1 and reports[0].get('run_id')==run_id: receipt['observation']=reports[0]
receipt['ephemeral_disk_and_seed_removed']=not home.exists()
receipt['elapsed_seconds']=round(time.monotonic()-started,2)
required=('LAB_READY','ISO_OK','GIT_OK','PY_OK','NIC_FREE','DISK_OK','DUMMY_OK','BRIDGE_OK','OVERLAY_OK','HALT')
receipt['passed']=bool(receipt['guest_halted'] and receipt['ephemeral_disk_and_seed_removed']
                        and all(receipt['markers'].count(k)==1 for k in required)
                        and 'EXPERIMENT_FAILED' not in receipt['markers'] and not receipt.get('timed_out')
                        and receipt['process_exited']
                        and (smoke or receipt.get('observation',{}).get('passed') is True))
(root/('receipt-'+run_id+'.json')).write_text(json.dumps(receipt,indent=2)+'\n')
print('Result',receipt['passed'],receipt['elapsed_seconds'],receipt['markers'][-8:],flush=True)
sys.exit(0 if receipt['passed'] else 1)
