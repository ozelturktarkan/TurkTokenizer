"""Local isolated setup + bounded frozen-model inference; --check has no network."""
import argparse
import ast
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
sys.path.insert(0,str(ROOT))
sys.dont_write_bytecode=True


def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'))


def digest(path):
    with Path(path).open('rb') as stream: return hashlib.file_digest(stream,'sha256').hexdigest()


def save(path,value):
    tmp=path.with_name(path.name+'.tmp')
    tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8');tmp.replace(path)


def progress(out,phase,state='RUNNING',**details):
    row={'state':state,'phase':phase,'run':str(out),'updated_utc':datetime.now(timezone.utc).isoformat(),**details}
    save(out/'status.json',row);save(BASE/'status.json',row)
    with (BASE/'GUNLUK.log').open('a',encoding='utf8') as stream:stream.write(json.dumps(row,ensure_ascii=False)+'\n')
    print(json.dumps(row,ensure_ascii=False),flush=True)


def verify_preparation():
    receipt=read(BASE/'preparation-receipt.json')
    for name,expected in receipt['sources_sha256'].items():
        path=(ROOT/name).resolve()
        if not path.is_relative_to(ROOT) or digest(path)!=expected:raise ValueError('P159_PREPARATION_CHANGED:'+name)
    return receipt


def check():
    for path in BASE.glob('*.py'): ast.parse(path.read_text('utf8'),filename=str(path))
    c=read(BASE/'config.json')
    from experiments.p159_kev_engine.contract import pure_checks,make_record
    pure_checks(c)
    rows=read(ROOT/c['probe_source'])
    assert len(rows)==c['expected_examples']
    for row in rows: make_record(row['words'],row['index'],row['keys'],c)
    assert len({(r['id'],r['unit']) for r in rows})==len(rows)
    return c


def command(argv,log,timeout,env,cwd=ROOT,capture=False):
    if timeout<=0:raise TimeoutError('P159_STAGE_TIME_LIMIT')
    # No shell strings, no globally installed packages, no background service.
    with log.open('a',encoding='utf8') as stream:
        stream.write('\nCOMMAND '+json.dumps([str(x) for x in argv])+'\n');stream.flush()
        child=subprocess.Popen([str(x) for x in argv],cwd=cwd,env=env,
            stdout=subprocess.PIPE if capture else stream,stderr=stream,text=True,encoding='utf8',errors='replace')
        try:
            output,_=child.communicate(timeout=timeout)
            if child.returncode:raise RuntimeError('P159_COMMAND_FAILED:'+str(argv[0])+':'+str(child.returncode))
            return output or ''
        except BaseException:
            if child.poll() is None:
                subprocess.run(['taskkill','/PID',str(child.pid),'/T','/F'],stdout=stream,stderr=stream,check=False)
                child.wait(timeout=10)
            raise


def setup(out,config,env):
    uv=shutil.which('uv');git=shutil.which('git')
    if not uv or not git:raise RuntimeError('P159_UV_OR_GIT_NOT_FOUND')
    source=BASE/'upstream-kev';python=BASE/'.venv/Scripts/python.exe'
    deadline=time.monotonic()+config['setup_seconds'];log=out/'setup.log'
    run=lambda argv,**kw:command(argv,log,deadline-time.monotonic(),env,**kw)
    if (BASE/'environment-receipt.json').exists():
        receipt=read(BASE/'environment-receipt.json')
        if receipt['source_commit']!=config['source_commit'] or not python.is_file():raise ValueError('P159_ENVIRONMENT_CHANGED')
        for name,expected in receipt['source_sha256'].items():
            if digest(source/name)!=expected:raise ValueError('P159_UPSTREAM_SOURCE_CHANGED:'+name)
        actual=run([uv,'pip','freeze','--python',python],capture=True)
        if actual!=receipt['freeze']:raise ValueError('P159_PACKAGES_CHANGED')
        return python
    progress(out,'setup_isolated_kev_environment')
    if not source.exists():
        run([git,'init',source])
        run([git,'-C',source,'remote','add','origin',config['source_repository']])
    origin=run([git,'-C',source,'remote','get-url','origin'],capture=True).strip()
    if origin!=config['source_repository']:raise ValueError('P159_UNEXPECTED_SOURCE_REMOTE')
    run([git,'-C',source,'fetch','--depth','1','origin',config['source_commit']])
    run([git,'-C',source,'checkout','--detach',config['source_commit']])
    commit=run([git,'-C',source,'rev-parse','HEAD'],capture=True).strip()
    if commit!=config['source_commit']:raise ValueError('P159_SOURCE_COMMIT_CHANGED')
    run([git,'-C',source,'diff','--exit-code','HEAD'])
    # Start with the upstream lock, then replace torch and any requirements it
    # pins (e.g. sympy) with the CUDA 12.4 build; record the final full freeze.
    run([uv,'sync','--project',source,'--frozen','--no-dev','--python',config['python']])
    run([uv,'pip','install','--python',python,'--reinstall','torch=='+config['torch_cuda'],
         '--index-url',config['torch_index']])
    run([uv,'pip','check','--python',python])
    freeze=run([uv,'pip','freeze','--python',python],capture=True)
    (out/'environment.txt').write_text(freeze,encoding='utf8')
    files=[source/'pyproject.toml',source/'uv.lock',*sorted((source/'kev').glob('*.py'))]
    save(BASE/'environment-receipt.json',{'source_commit':commit,'freeze':freeze,
        'source_sha256':{str(p.relative_to(source)).replace('\\','/'):digest(p) for p in files},
        'python':str(python),'torch_override':'2.6.0 CUDA 12.4; checked against installed requirements'})
    return python


def launch(force=False):
    c=check();verify_preparation()
    from stable_p21 import verify_lock
    lock=verify_lock()
    latest=BASE/'LATEST_COMPLETE.txt'
    if latest.exists() and not force:
        previous=Path(latest.read_text('utf8').strip())
        if read(previous/'receipt.json')['preparation_sha256']==digest(BASE/'preparation-receipt.json'):
            print('P159 zaten tamamlandi; yeniden indirme/cikarim yapilmadi: '+str(previous/'SONUC.md'))
            return 0
    lockfile=BASE/'RUNNING.lock'
    try:fd=os.open(lockfile,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError:
        print('P159 zaten calisiyor veya onceki pencere acik. RUNNING.lock ve status.json kontrol edilmeli.');return 2
    out=BASE/'runs'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    started=time.monotonic()
    try:
        with os.fdopen(fd,'w') as stream:stream.write(str(os.getpid()))
        out.mkdir(parents=True);(BASE/'LATEST_RUN.txt').write_text(str(out)+'\n',encoding='utf8')
        save(out/'preregister.json',{'config':c,'a1_contract_id':lock['a1_contract_id'],
            'preparation_sha256':digest(BASE/'preparation-receipt.json'),'source_labels_changed':False})
        initial={'state':'RUNNING','run':str(out),'metrics':None,'training_run':False,'a2_fitted':False}
        save(out/'result.json',initial);save(BASE/'result.json',initial)
        env={**os.environ,'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1','GIT_TERMINAL_PROMPT':'0',
            'UV_PROJECT_ENVIRONMENT':str(BASE/'.venv'),'UV_CACHE_DIR':str(BASE/'.uv-cache'),
            'UV_PYTHON_INSTALL_DIR':str(BASE/'.python'),'HF_HOME':str(BASE/'.hf-cache'),
            'HF_HUB_DISABLE_TELEMETRY':'1','DO_NOT_TRACK':'1','TOKENIZERS_PARALLELISM':'false',
            'OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2'}
        for key in ('HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE'):env.pop(key,None)
        python=setup(out,c,env)
        if not (BASE/'model-receipt.json').exists():
            progress(out,'download_fixed_pretrained_weights')
            command([python,'-B','-u',BASE/'worker.py','download',out],out/'download.log',c['download_seconds'],env)
        progress(out,'offline_decision_comparison')
        offline={**env,'HF_HUB_OFFLINE':'1','TRANSFORMERS_OFFLINE':'1'}
        command([python,'-B','-u',BASE/'worker.py','evaluate',out],out/'run.log',c['inference_seconds'],offline)
        if read(out/'result.json')['state']!='COMPLETE':raise ValueError('P159_MISSING_COMPLETE_RESULT')
        verify_lock();verify_preparation()
        for name in ('environment-receipt.json','model-receipt.json'):
            save(out/name,read(BASE/name))
        save(out/'receipt.json',{'state':'COMPLETE','preparation_sha256':digest(BASE/'preparation-receipt.json'),
            'elapsed_total_seconds':time.monotonic()-started,'p21_locked_files_verified':len(lock['files_sha256']),
            'outputs_sha256':{n:digest(out/n) for n in ['result.json','predictions.jsonl','SONUC.md','preregister.json','environment-receipt.json','model-receipt.json']},
            'production_changed':False,'training_run':False,'a2_fitted':False})
        latest.write_text(str(out)+'\n',encoding='utf8');progress(out,'complete',state='COMPLETE')
        print('BITTI. Codex\'e P159 bitti de. Sonuc: '+str(out/'SONUC.md'));return 0
    except BaseException as exc:
        if out.exists():
            state='TIME_LIMIT' if isinstance(exc,subprocess.TimeoutExpired) or isinstance(exc,TimeoutError) else 'FAILED'
            last=read(out/'status.json') if (out/'status.json').exists() else {}
            result={'state':state,'error':str(exc) or repr(exc),'run':str(out),'last_worker_status':last,
                    'training_run':False,'a2_fitted':False,'production_changed':False}
            save(out/'result.json',result);save(BASE/'result.json',result)
            progress(out,'stopped',state=state,error=result['error'])
            report='# P159 — '+state+'\n\n'+result['error']+'\n\nKurulum: setup.log; indirme: download.log; çıkarım: run.log. Otomatik yeniden deneme yok.\n'
            for p in (out/'SONUC.md',BASE/'SONUC.md'):p.write_text(report,encoding='utf8')
        print(str(exc),file=sys.stderr);return 1
    finally:lockfile.unlink(missing_ok=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');parser.add_argument('--force',action='store_true')
    args=parser.parse_args()
    if args.check:
        check();print('GECTI: AST, 20 aday girisi ve saf karar sozlesmesi. Kurulum/indirme/egitim/cikarim yapilmadi.')
    else:raise SystemExit(launch(args.force))
