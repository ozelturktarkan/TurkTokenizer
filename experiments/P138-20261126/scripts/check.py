"""Archive reconstruction, CPU geometry, guarded scheduling, report and CMD tests."""
import ast
import copy
import inspect
import shutil
import subprocess
import sys
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from common import (BASE,OLD,PLAN,PYTHON,now,rows,read,save,sha,sources,state,
                    deny_model_loading,verify_ready,verify_data,verify_external)
from prepare import CELLS,CONTROLS,LAYOUTS,VIEWS,CHOICES,factor_lines,make_dataset
from shape import check_shape
from readout import check_readout

def check_data():
    data=rows(BASE/'data/inputs.jsonl')
    archive=read(BASE/'data/archive.json')
    rebuilt,archived=make_dataset()
    assert data==rebuilt and archive==archived
    index={(r['cell'],r['layout'],r['arm']):r for r in data}
    assert len(index)==len(data)==len({tuple(r['token_ids']) for r in data})==32
    assert [r['phase'] for r in data]==['archive']*8+['hybrid']*24 and len(archive)==8
    plan=read(PLAN/'PLAN-KONTROL.json')
    word={'R':'resmi','T':'tahtayı'}
    for r in data:
        o,k,s=r['cell'];sf=r['arm']=='SF';pr=r['prompt'];lines=pr.splitlines()
        eidx,kidx,qidx=factor_lines(lines)
        assert lines[eidx]=='[C3] Ressam sildi '+word[o]+'.'
        end={'R':18,'T':20}[k]
        obj='nesne='+word[k]+(f' (C3:13-{end})' if sf else '')
        assert lines[kidx].split(' | ')[3:]==[obj,'açık sahip=açık sahip belirtilmemiş']
        assert lines[qidx]=='Soru: '+word[s].capitalize()+' kim sildi?'
        assert 'istenen_rol=özne; eşleşen_olay=C3; eşleşme=tekil' in pr and 'Alan kanıtı: özne=Ressam' in pr and 'durum=VAR' in pr
        assert lines[qidx+1:qidx+5]==[c+') '+v for c,v in zip('ABCD',CHOICES[r['layout']])] and lines[-1]=='Cevap:'
        assert r['shape']['shape']==[1,512] and r['shape']['active']==len(r['token_ids'])==r['token_layout']['active']
    contrasts=0;swaps=0
    for e in plan['contrasts_by_view']:
        i=plan['cell_order'].index(e['factor'])
        for layout,arm in product(LAYOUTS,VIEWS):
            a,b=[index[c,layout,arm]['prompt'].splitlines() for c in (e['from_cell'],e['to_cell'])]
            assert len(a)==len(b) and [j for j,(x,y) in enumerate(zip(a,b)) if x!=y]==[factor_lines(a)[i]]
            contrasts+=1
    for cell,arm in product(CELLS,VIEWS):
        a,b=[index[cell,l,arm] for l in LAYOUTS]
        assert a['token_layout']==b['token_layout']
        assert [x[:3] for x,y in zip(a['prompt'].splitlines(),b['prompt'].splitlines()) if x!=y]==['A) ','D) ']
        swaps+=1
    assert contrasts==48 and swaps==16
    lengths={a:[min(v),max(v)] for a in VIEWS if (v:=[len(r['token_ids']) for r in data if r['arm']==a])}
    return dict(status='PASS',rows=32,new_hybrid_inputs=24,archive_inputs_exact=8,controls_first=True,
                token_ranges=lengths,shape=[1,512],single_factor_prompt_pairs=contrasts,layout_matched_swaps=swaps,
                explicit_absence_preserved=True,regenerated_identically=True)

def check_schedule_report():
    from schedule import execute,ArchiveDeviation,FIELDS
    from report import analyze
    data=rows(BASE/'data/inputs.jsonl')
    synthetic={}
    for r in data:
        o,k,s=[int(c=='T') for c in r['cell']]
        # A polynomial with known conditional, pair and triple effects.
        d=1+2*o+3*k+5*s+7*o*k+11*o*k*s
        m=-1+(2 if r['arm']=='P0G0' else 1)*d*(r['layout']=='R2')
        logits=[-10,0,m,-10]
        ties=[i for i,v in enumerate(logits) if v==max(logits)]
        synthetic[tuple(r['token_ids'])]=dict(logits=logits,probabilities=[.25]*4,prediction=ties[0],
                                               top_logit_ties=ties,shape=r['shape'])
    mock=lambda ids:synthetic[tuple(ids)]
    archive={r['id']:mock(r['token_ids']) for r in data[:8]}
    out=[]
    def unexpected(*args):raise AssertionError('Unexpected deviation')
    assert execute(data,archive,mock,out.append,lambda:False,unexpected)==8 and len(out)==32
    s=analyze(out)
    assert s['three_factor']=={'SF':11,'P0G0':22}
    assert s['endpoint_gap']=={'SF':28,'P0G0':56} and len(s['two_factor'])==6
    assert len(s['conditional_effects'])==12 and len(s['cells'])==16
    first=next(x for x in s['conditional_effects'] if (x['from_cell'],x['to_cell'])==('RRR','TRR'))
    assert first['views']['SF']==dict(p10=0,r2=2,effect=2) and first['P0G0_minus_SF']==2
    natural=next(x for x in s['cells'] if x['cell']=='RRR' and x['view']=='SF')
    assert natural['after']['ties']==['B','C'] and natural['after']['winner']=='Belirtilmedi'
    for field in FIELDS:
        altered=copy.deepcopy(archive);altered[data[7]['id']][field]=None
        attempted=[];deviations=[]
        try:execute(data,altered,mock,attempted.append,lambda:False,lambda *args:deviations.append(args[:2]))
        except ArchiveDeviation:pass
        else:raise AssertionError('Archive gate failed')
        assert len(attempted)==8 and all(r['phase']=='archive' for r in attempted) and deviations==[(data[7]['id'],[field])]
    attempted=[]
    try:execute(data,archive,mock,attempted.append,lambda:len(attempted)==3,unexpected)
    except InterruptedError:pass
    else:raise AssertionError('STOP ignored')
    assert len(attempted)==3
    # Exercise the actual text/JSON report writer only inside an isolated directory.
    # Natural rows use archival output; hybrid rows remain synthetic fixtures.
    archive_real=read(BASE/'data/archive.json')
    for r in out[:8]:
        r.update({k:archive_real[r['id']][k] for k in FIELDS})
    import report
    from common import jsonl
    with TemporaryDirectory(dir=BASE/'tmp') as tmp:
        folder=Path(tmp);res=folder/'results';res.mkdir()
        jsonl(res/'predictions.jsonl',out)
        save(res/'technical.json',dict(status='PASS',calls=32,archive_passed=8))
        with patch.object(report,'BASE',folder),patch.object(report,'verify_ready',return_value=None):
            report.write_report()
        assert read(res/'summary.json')['endpoint_gap']=={'SF':2.1875,'P0G0':15.375}
        assert 'Üçlü etkileşim' in (res/'SONUC.txt').read_text(encoding='utf8')
    return dict(status='PASS',synthetic_schedule=32,archive_fields_checked=list(FIELDS),mixed_calls_after_drift=0,
                stop_test=True,report_cells=16,conditional_effects=24,three_way_fixture=s['three_factor'],model_calls=0)

def check_code_launcher():
    for path in (BASE/'scripts').glob('*.py'):
        tree=ast.parse(path.read_text(encoding='utf-8-sig'))
        compile(tree,str(path),'exec')
        for n in ast.walk(tree):
            if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute):
                assert n.func.attr not in ('backward','step','train'),(path,n.lineno)
    for name in ('shape.py','readout.py','model_adapter.py'):
        assert sha(BASE/'scripts'/name)==sha(OLD/'scripts'/name)
    opts=dict(capture_output=True,text=True,encoding='utf8',errors='replace',timeout=30,creationflags=subprocess.CREATE_NO_WINDOW)
    for script,args,expected in [('run.py',['--status'],0),('run.py',['--train'],2),('worker.py',[],1),('model_adapter.py',[],1)]:
        p=subprocess.run([str(PYTHON),'-B','-X','utf8',str(BASE/'scripts'/script),*args],**opts)
        assert p.returncode==expected,(script,p.stdout,p.stderr)
        if expected==1:assert 'No inference authorization' in p.stderr
    with TemporaryDirectory(dir=BASE/'tmp') as tmp:
        fixture=Path(tmp)
        shutil.copyfile(BASE/'BASLAT.cmd',fixture/'BASLAT.cmd')
        (fixture/'scripts').mkdir()
        for code in (0,7):
            (fixture/'scripts/run.py').write_text(f"import sys\nassert sys.argv[1:]==['--infer']\nprint('ONLY_FIXTURE')\nraise SystemExit({code})\n",encoding='utf8')
            p=subprocess.run(['cmd.exe','/d','/c','BASLAT.cmd'],cwd=fixture,input='\n',**opts)
            assert p.returncode==code and 'ONLY_FIXTURE' in p.stdout and 'Pencere acik tutuluyor' in p.stdout
    import run
    with TemporaryDirectory(dir=BASE/'tmp') as tmp:
        fixture=Path(tmp)
        for sub in ('controls','results'):(fixture/sub).mkdir()
        with patch.object(run,'BASE',fixture),patch.object(run,'runtime_preflight',side_effect=RuntimeError('unexpected preflight')):
            for rel in ('STOP','controls/run-started.json','results/partial.json'):
                flag=fixture/rel;flag.touch()
                try:run.explicit_infer()
                except AssertionError:pass
                else:raise AssertionError('Repeat/STOP ignored')
                flag.unlink()
    return dict(status='PASS',syntax_checked=True,frozen_runtime_modules=3,training_calls=0,
                unauthorized_model_entry_rejected=True,isolated_cmd_exit_codes=[0,7],repeat_and_partial_blocked=True)

def checks():
    deny_model_loading()
    external=verify_external()
    verify_data()
    reports=dict(external=external,data=check_data(),shape=check_shape(),readout=check_readout(),
                 schedule_and_report=check_schedule_report(),code_and_launcher=check_code_launcher())
    assert not {'peft','transformers','model_adapter'} & set(sys.modules)
    assert not any((BASE/'results').iterdir())
    assert not any((BASE/'controls'/name).exists() for name in ('inference-authorization.json','run-started.json'))
    return dict(status='PASS',checks=reports,model_calls=0,native_calls=0,optimizer_steps=0)

def seal():
    assert not (BASE/'controls/ready.json').exists()
    report=checks()
    save(BASE/'tests/check-summary.json',report)
    save(BASE/'controls/ready.json',dict(status='READY_NO_MODEL_INFERENCE',at=now(),
         sources=sources(),data_manifest_sha256=sha(BASE/'data/manifest.json'),
         checks_sha256={'tests/check-summary.json':sha(BASE/'tests/check-summary.json')}))
    verify_ready()
    state('READY_NO_MODEL_INFERENCE',model_loaded=False)
    return report
