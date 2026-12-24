from common import *
import argparse, subprocess, msvcrt, signal, shutil, ctypes, traceback

STOP=False
def stop(sig, frame):
    global STOP
    STOP=True
    (BASE/'STOP').touch()
    log('STOP requested; child will save its checkpoint.')

def preflight():
    assert os.name=='nt' and PYTHON.is_file()
    assert not read(BASE.parent/'completion-controller-v1/control.json')['enabled']
    assert shutil.disk_usage(BASE).free>=4*1024**3, 'Need 4 GiB free disk'
    class Mem(ctypes.Structure):
        _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(n,ctypes.c_ulonglong) for n in
            ('total_phys','avail_phys','total_page','avail_page','total_virtual','avail_virtual','avail_extended')]
    m=Mem(); m.length=ctypes.sizeof(m)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    assert m.avail_page>=3*1024**3, 'Need 3 GiB available Windows commit'
    gpu=subprocess.check_output(['nvidia-smi','--query-gpu=name,memory.free','--format=csv,noheader,nounits'],text=True).strip()
    assert int(gpu.splitlines()[0].rsplit(',',1)[1])>=5500, 'Need 5500 MiB free VRAM'
    verify_receipt(P129)
    for name,h in read(MODEL/'download-receipt.json')['files_sha256'].items():
        assert sha(MODEL/name)==h, name
    for name,h in read(ROOT/'releases/p21-stable/lock.json')['files_sha256'].items():
        assert sha(ROOT/name)==h, name
    install=read(BASE/'controls/install-receipt.json')
    for name,h in install['copied_reference_files'].items():
        assert sha(BASE/'scripts'/name)==h, name
    save(BASE/'tests/preflight.json',dict(status='PASS',at=now(),gpu=gpu,available_commit_bytes=m.avail_page,
        available_physical_bytes=m.avail_phys,free_disk_bytes=shutil.disk_usage(BASE).free,
        p129_full_receipt_verified=True,p21_locked_files_verified=True,model_snapshot_verified=True))
    log('PREFLIGHT PASS '+gpu)

def freeze():
    path=BASE/'controls/execution-freeze.json'
    files=[BASE/'protocol.json',BASE/'README.md',BASE/'BASLAT.cmd',BASE/'DURDUR.cmd',*sorted((BASE/'scripts').glob('*.py'))]
    sources={p.relative_to(BASE).as_posix():sha(p) for p in files}
    externals={str(p):sha(p) for p in [P129/'release-receipt.json',MODEL/'download-receipt.json',
        RUNTIME/'install.json',ROOT/'releases/p21-stable/lock.json']}
    if path.exists():
        old=read(path); assert old['sources']==sources and old['external_receipts']==externals, 'Source/protocol changed; resume refused'
    else:
        save(path,dict(at=now(),sources=sources,external_receipts=externals))

def execute(tag, script, args=()):
    if STOP or (BASE/'STOP').exists():
        raise KeyboardInterrupt()
    path=BASE/'logs'/(tag+'.log'); log('START '+tag+' | '+str(path)); state(tag,log=str(path),supervisor_pid=os.getpid())
    with path.open('a',encoding='utf8') as f:
        proc=subprocess.Popen([str(PYTHON),'-B','-X','utf8',str(BASE/'scripts'/script),*map(str,args)],
            cwd=BASE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8',errors='replace',bufsize=1)
        try:
            for line in proc.stdout:
                print(line,end='',flush=True); f.write(line); f.flush()
            code=proc.wait()
        except BaseException:
            if proc.poll() is None:
                proc.terminate(); proc.wait()
            raise
    if STOP or code in (130,-1073741510):
        raise KeyboardInterrupt()
    if code:
        raise RuntimeError(f'{tag} failed (exit={code}); see {path}. No automatic parameter changes.')
    log('END '+tag)

def complete():
    if not (BASE/'release-receipt.json').exists():
        return False
    verify_receipt(BASE)
    return True

def verified_checks_available():
    path=BASE/'controls/verified-engineering.json'
    if not path.exists():
        return False
    r=read(path)
    if r['protocol_sha256']!=sha(BASE/'protocol.json') or r['data_manifest_sha256']!=sha(BASE/'data/manifest.json'):
        return False
    for rel,h in r['files_sha256'].items():
        if sha(BASE/rel)!=h:
            return False
    for name in ('cpu','gpu','report'):
        if read(BASE/f'tests/{name}.json')['status']!='PASS':
            return False
    return True

def seal_checks():
    # Called only after successful checks; no training/evaluation outcome involved.
    for name in ('cpu','gpu','report'):
        assert read(BASE/f'tests/{name}.json')['status']=='PASS'
    files=[BASE/'tests'/f'{n}.json' for n in ('cpu','gpu','report')]
    files += [p for p in (BASE/'scripts').glob('*.py') if p.name!='run.py']
    save(BASE/'controls/verified-engineering.json',dict(at=now(),protocol_sha256=sha(BASE/'protocol.json'),
        data_manifest_sha256=sha(BASE/'data/manifest.json'),files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in files},
        source_fingerprint_recorded_after_successful_checks=True))

def main(check=False):
    lock=(BASE.parent/'completion-controller-v1/worker.lock').open('a+b')
    lock.seek(0)
    if lock.read(1)==b'':
        lock.write(b'0'); lock.flush()
    lock.seek(0)
    try:
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    except OSError:
        lock.close(); print('Another experiment owns worker.lock; no duplicate launched.',flush=True)
        return 2
    try:
        signal.signal(signal.SIGINT,stop)
        if not check and complete():
            state('COMPLETE',summary=str(BASE/'SONUC_OZETI.md')); log('Already complete; no retraining.'); return 0
        if (BASE/'STOP').exists():
            raise KeyboardInterrupt()
        preflight()
        if not check:
            freeze()
        execute('prepare-data','prepare.py')
        if not check and verified_checks_available():
            log('Verified unchanged engineering sources/data and PASS receipts; checks reused.')
        else:
            execute('engineering-cpu','selftest.py')
            execute('engineering-gpu','selftest.py',['--gpu'])
            execute('report-math','report_tests.py')
            seal_checks()
        if check:
            state('READY',main_training_started=False); log('READY: technical checks passed.'); return 0
        save(BASE/'controls/started.json',dict(at=now(),supervisor_pid=os.getpid(),mode='single_finite_experiment',
            automatic_followup=False,network_or_api_calls=False))
        c=config(); plan=[]
        for i,seed in enumerate(c['seeds']):
            order=c['train_arms'] if i%2==0 else list(reversed(c['train_arms']))
            plan.extend((arm,seed) for arm in order)
        for arm,seed in plan:
            execute(f'train-{arm}-{seed}','worker.py',['train',arm,seed])
        # Evaluate only after all six predeclared training runs, no early selection.
        for seed in c['seeds']:
            execute(f'eval-plain-{seed}','worker.py',['eval','plain',seed])
        for arm,seed in plan:
            execute(f'eval-{arm}-{seed}','worker.py',['eval',arm,seed])
        freeze(); verify_receipt(P129)
        execute('report','report.py')
        assert complete()
        state('COMPLETE',summary=str(BASE/'SONUC_OZETI.md'),supervisor_pid=os.getpid())
        log('DENEY TAMAMLANDI. '+str(BASE/'SONUC_OZETI.md'))
        return 0
    except KeyboardInterrupt:
        state('PAUSED',instruction='Remove STOP only when you want to resume, then run BASLAT.cmd.'); return 130
    except Exception as exc:
        save(BASE/'failure.json',dict(at=now(),error=repr(exc),traceback=traceback.format_exc()))
        state('ERROR',error=str(exc),details=str(BASE/'failure.json')); log('ERROR '+str(exc)); return 1
    finally:
        lock.seek(0); msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1); lock.close()

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--check',action='store_true'); p.add_argument('--status',action='store_true')
    a=p.parse_args()
    if a.status:
        print(json.dumps(read(BASE/'STATUS.json') if (BASE/'STATUS.json').exists() else dict(phase='PREPARED'),ensure_ascii=False,indent=2))
    else:
        raise SystemExit(main(a.check))
