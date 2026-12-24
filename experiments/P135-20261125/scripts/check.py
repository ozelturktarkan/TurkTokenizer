"""CPU-only contract, data, scheduling, report and launcher checks."""
from common import *
import ast,inspect,collections,subprocess,time,shutil,copy

def data_checks():
 from prepare import materialize
 from shape import make_batch,shape_identity
 from display_views import render_display_views,transform
 from matcher import parse_question,route
 from overlap import overlap
 artifact,meta=materialize();manifest=verify_data()
 for name,value in artifact.items():assert (rows(BASE/'data'/name) if name.endswith('.jsonl') else read(BASE/'data'/name))==value,name
 for k,v in meta.items():assert manifest[k]==v,k
 assert overlap(artifact)==read(BASE/'data/overlap.json')
 assert meta['rows']==dict(main=256,sentinel=16) and meta['prompt_views']==800
 assert not read(BASE/'data/overlap.json')['exact_main_duplicate_groups']
 ctx={c['id']:c for c in artifact['public/context-evidence.jsonl']};archive={(r['phase'],r['id']):r for r in artifact['reference/archived-SF.jsonl']};refs={r['id']:r for r in artifact['reference/main.jsonl']}
 checked=physical=0
 for split in ('main','sentinel'):
  pub={r['id']:r for r in artifact[f'public/{split}.jsonl']}
  for x in artifact[f'inputs/{split}.jsonl']:
   p=pub[x['id']];cv=ctx[p['context_id']]['view']
   assert not {'target','answer','actor','family_id','reference_role','target_event_reference_only','blocks'} & x.keys()
   y=render_display_views(p['context'],p['question'],list(reversed(p['choices'])),x['query'],x['routing'],cv)
   assert y['computed_field']==x['computed_field'] and y['field_lines']=={a:transform(x['field_line'],a) for a in ('SF','P0','G0','P0G0')}
   for a,pr in x['prompts'].items():
    assert pr==transform(x['prompts']['SF'],a)
    assert pr.split('\n',1)[0]==config()['instruction']
    assert pr.split('\nSoru: ',1)[1]==x['prompts']['SF'].split('\nSoru: ',1)[1]
    assert pr.splitlines()[1]==x['prompts']['SF'].splitlines()[1]
    geometry=shape_identity(make_batch(x['ids'][a]));assert geometry['active']==len(x['ids'][a]);checked+=1
    k=('main' if split=='main' else 'sentinel_start',x['id'])
    if a=='SF' and k in archive:assert geometry==archive[k]['shape'];physical+=1
   if split=='main':
    ref=refs[x['id']]
    assert x['query']['requested_role']==('SUBJECT' if ref['role']=='subject' else 'OVERT_OWNER')
    assert x['routing']['routing_state']=='UNIQUE' and x['routing']['selected_event_id']=='C3',x['id']
    assert x['D']['state']=='ANSWER' and x['D']['prediction']==ref['target'],x['id']
    if ref['category']=='owner_absent':assert x['computed_field']['state']=='EXPLICIT_ABSENCE' and all('durum=YOK' in s for s in x['field_lines'].values())
    else:assert x['computed_field']['state']=='SOURCE_FIELD' and all('durum=VAR' in s for s in x['field_lines'].values())
    if not ref['owner_present']:assert all('açık sahip belirtilmemiş' in s for s in x['prompts'].values())
 assert checked==800 and physical==144
 p=artifact['public/main.jsonl'][0];cv=ctx[p['context_id']]['view'];q=parse_question('Neden sildi?',{});rt=route(q,cv);x=render_display_views(p['context'],'Neden sildi?',p['choices'],q,rt,cv)
 assert not x['cropping_applied'] and x['display_field']['state']=='ANALYSIS_UNKNOWN'
 assert all('durum=BELİRSİZ' in s and '[C1]' in s for s in x['prompts'].values())
 assert list(inspect.signature(render_display_views).parameters)==['context_text','question','choices','query','routing','context_view']
 # Display transformations commute; neither is allowed to consume the absence state.
 for x in artifact['inputs/main.jsonl']:
  sf=x['prompts']['SF'];assert transform(transform(sf,'P0'),'G0')==transform(sf,'P0G0')==transform(transform(sf,'G0'),'P0')
 return dict(status='PASS',reproduced_all_data=True,main_fields=256,prompt_views=800,archive_physical_inputs=144,explicit_absence_preserved=True,unknown_not_absence=True,source_reference_separation=True,display_commutes=True,token_lengths=meta['token_lengths'],clean_order_pairs=meta['clean_order_pairs'])

def scheduler_checks():
 from schedule import schedule,execute,sentinel_check,archive_check
 from shape import make_batch,shape_identity
 main=rows(BASE/'data/inputs/main.jsonl');dev=rows(BASE/'data/inputs/sentinel.jsonl');plan=schedule(dev,main,read(BASE/'data/sentinels.json'));out=[];calls=0
 def mock(ids):
  nonlocal calls
  calls+=1;w=sum(ids)%4
  return dict(prediction=w,probabilities=[.7 if i==w else .1 for i in range(4)],logits=[1. if i==w else 0. for i in range(4)],top_logit_ties=[w],shape=shape_identity(make_batch(ids)),seconds=0.)
 execute(plan,mock,out.append,lambda:False);assert calls==816 and sentinel_check(out)['status']=='PASS'
 mainkeys=[(r['id'],r['arm']) for r in plan if r['phase']=='main'];assert len(mainkeys)==len(set(mainkeys))==784
 assert mainkeys==[(r['id'],r['arm']) for r in rows(BASE/'data/call-order.jsonl')]
 ids=set(read(BASE/'data/selection.json')['old_diagnostic_ids'])
 fake_archive=[r for r in out if r['arm']=='SF' and (r['phase']=='main' and r['id'] in ids or r['phase']=='sentinel_start')]
 assert archive_check(out,fake_archive)['status']=='PASS'
 altered=copy.deepcopy(fake_archive);altered[0]['logits']=[5.]*4;assert archive_check(out,altered)['status']=='FAIL'
 altered=copy.deepcopy(out);altered[-1]['probabilities']=[.25]*4;assert sentinel_check(altered)['status']=='FAIL'
 stopped=[];calls=0
 try:execute(plan,mock,stopped.append,lambda:len(stopped)>=10)
 except InterruptedError:pass
 else:raise AssertionError('STOP ignored')
 assert calls==len(stopped)==10
 return dict(status='PASS',mock_calls=816,stop_fixture_calls=10,real_model_calls=0,sentinel_pairs=16,archive_checks=160,shared_AB_calls_not_duplicated=True,deviations_detected=True),out

def report_checks(mock):
 from report import build_records,summarize,factor_records,interactions,option_report
 refs={r['id']:r for r in rows(BASE/'data/reference/main.jsonl')};focus=read(BASE/'data/selection.json')['old_SF_error_ids'];fake=copy.deepcopy(mock)
 for p in fake:
  if p['phase']!='main':continue
  r=refs[p['id']];g=r['target'];w=(g+1)%4 if p['arm']=='SF' and p['id'] in focus else g
  p.update(prediction=w,logits=[2. if i==w else 0. for i in range(4)],probabilities=[.7 if i==w else .1 for i in range(4)],top_logit_ties=[w])
 rr=build_records(fake);s=summarize(rr,True)
 assert s['paired_view_rows']==176 and s['all_SF_descriptive_only']['n']==256
 assert all(v['signal_for_separately_requested_regression'] for v in s['candidate_signals'].values())
 assert len(factor_records(rr))==1088 and len(interactions(rr))==320
 assert len(s['options'])==4 and all(len(v['position_matrix'])==12 for v in s['options'])
 for category in ('subject_owner_present','owner_present','owner_absent'):
  victim=next(r for r in rr if r['category']==category);old=victim['predictions']['P0'];victim['predictions']['P0']=(victim['target']+1)%4
  assert not summarize(rr,True)['candidate_signals']['P0']['signal_for_separately_requested_regression'];victim['predictions']['P0']=old
 assert not any(v['signal_for_separately_requested_regression'] for v in summarize(rr,False)['candidate_signals'].values())
 controlled=copy.deepcopy(rr)
 for r in controlled:
  if 'B' not in r['blocks']:continue
  for a in r['predictions']:
   w=(r['target']+1)%4 if r['order']=='VSO' and not r['actor_upper'] else r['target'];r['predictions'][a]=w;r['predicted_text'][a]=r['choices'][w]
 oo=[e for e in interactions(controlled) if e['factors']==['order','actor_upper']]
 assert len(oo)==64 and all(e['correctness_difference_of_differences']==-1 for e in oo)
 return dict(status='PASS',synthetic_only=True,public_records=256,paired_records=176,factor_edges=1088,interaction_squares=320,option_position_cells=48,owner_guard_losses_reject=True,technical_failure_rejects=True,known_case_order_interaction=True)

def launcher_checks():
 opts=dict(cwd=BASE,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
 commands=[]
 for args,code in [([],0),(['--status'],0),(['--train'],2)]:
  r=subprocess.run([str(PYTHON),'-B','-X','utf8',str(BASE/'scripts/run.py'),*args],**opts)
  assert r.returncode==code,(args,r.stdout,r.stderr);commands.append(dict(args=args,exit_code=code))
 for name in ('worker.py','model_adapter.py'):
  r=subprocess.run([str(PYTHON),'-B','-X','utf8',str(BASE/'scripts'/name)],**opts)
  assert r.returncode!=0 and 'No inference authorization' in r.stderr,name
 # Exact batch copy, but isolated scripts/run.py is a tiny stdlib stub. No model path exists there.
 sandbox=BASE/'tmp/launcher-fixture';(sandbox/'scripts').mkdir(parents=True,exist_ok=True)
 shutil.copyfile(BASE/'BASLAT.cmd',sandbox/'BASLAT.cmd')
 (sandbox/'scripts/run.py').write_text("import sys,os,json\nprint('LAUNCHER_FIXTURE '+json.dumps(sys.argv[1:]),flush=True)\nraise SystemExit(int(os.environ.get('P135_FIXTURE_EXIT','0')))\n",encoding='utf-8')
 fixture=[]
 for args,code in [([],0),(['--status'],0),([],7)]:
  env=os.environ.copy();env['P135_FIXTURE_EXIT']=str(code)
  r=subprocess.run(['cmd.exe','/d','/c',str(sandbox/'BASLAT.cmd'),*args],input='\n',env=env,**opts)
  expected='--infer' if not args else '--status'
  assert r.returncode==code and 'LAUNCHER_FIXTURE' in r.stdout and expected in r.stdout and 'Pencere acik tutuluyor' in r.stdout,(r.returncode,r.stdout,r.stderr)
  fixture.append(dict(args=args,exit_code=code,default_dispatch=expected,pause_message=True))
 assert not (BASE/'controls/inference-authorization.json').exists() and not (BASE/'controls/run-started.json').exists()
 from unittest.mock import patch
 import run
 lifecycle=BASE/'tmp/lifecycle-fixture';(lifecycle/'results').mkdir(parents=True,exist_ok=True)
 # No preflight or model load can be reached in these refusal paths.
 with patch.object(run,'BASE',lifecycle),patch.object(run,'runtime_preflight',side_effect=AssertionError('UNEXPECTED_PREFLIGHT')):
  for path in (lifecycle/'STOP',lifecycle/'controls/run-started.json',lifecycle/'results/partial.json'):
   path.parent.mkdir(parents=True,exist_ok=True);path.write_text('{}',encoding='utf-8')
   try:run.explicit_infer()
   except AssertionError as e:assert str(e)!='UNEXPECTED_PREFLIGHT'
   else:raise AssertionError('Existing run/STOP ignored')
   path.unlink()
 return dict(status='PASS',real_status_commands=commands,exact_batch_replica=fixture,default_cmd_infers_only_on_user_start=True,success_and_failure_keep_window=True,unauthorized_worker_adapter_rejected=True,partial_stop_repeat_blocked_before_model=True,real_infer_flag_never_invoked=True)

def code_checks():
 for p in (BASE/'scripts').glob('*.py'):
  tree=ast.parse(p.read_text(encoding='utf-8'));compile(tree,str(p),'exec')
  for n in ast.walk(tree):
   if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute):assert n.func.attr not in ('backward','train','step'),(p.name,n.lineno)
 for name in ('matcher.py','evidence_legacy.py','contracts.py','views.py','view_contracts.py','readout.py','model_adapter.py'):assert sha(BASE/'scripts'/name)==sha(R1/'scripts'/name),name
 assert b'--infer' in (BASE/'BASLAT.cmd').read_bytes() and b'pause' in (BASE/'BASLAT.cmd').read_bytes()
 return dict(status='PASS',frozen_modules_exact=7,AST_compile=True,no_training_calls=True)


def checks(write=False):
 deny_model_loading();start=time.perf_counter();external=verify_external();verify_data()
 from contracts import run_contracts
 from view_contracts import run_view_contracts
 from shape import check_shape
 from readout import check_readout
 contracts=run_contracts();views=run_view_contracts();readout=check_readout()
 assert contracts==read(R1/'tests/contracts.json') and views==read(R1/'tests/view_contracts.json') and readout==read(R1/'tests/readout.json')
 schedule,mock=scheduler_checks()
 reports=dict(external=external,contracts=contracts,view_contracts=views,readout=readout,shape=check_shape(),code=code_checks(),data=data_checks(),scheduler=schedule,report=report_checks(mock),launcher=launcher_checks())
 assert not {'transformers','peft','model_adapter'} & set(sys.modules)
 assert not any((BASE/'results').iterdir())
 result=dict(status='PASS',at=now(),elapsed_seconds=time.perf_counter()-start,checks=list(reports),inherited_contract_cases=53,real_model_calls=0,new_native_calls_during_checks=0,optimizer_steps=0,actual_GPU_forward=False)
 if write:
  for name,value in reports.items():save(BASE/f'tests/{name}.json',value)
  save(BASE/'tests/check-summary.json',result)
 return result

def seal():
 assert not (BASE/'controls/ready.json').exists();result=checks(write=True);verify_external()
 save(BASE/'controls/ready.json',dict(status='READY_NO_MODEL_INFERENCE',at=now(),sources=sources(),data_manifest_sha256=sha(BASE/'data/manifest.json'),checks_sha256={p.relative_to(BASE).as_posix():sha(p) for p in sorted((BASE/'tests').glob('*.json'))},current_authorization='USER_START_VIA_BASLAT_CMD',actual_GPU_forward_executed=False,model_predictions=0,optimizer_steps=0))
 verify_ready();state('READY_NO_MODEL_INFERENCE',model_loaded=False,user_start='Double-click BASLAT.cmd')
 m=verify_data();lines=['P135 — HAZIRLIK TAMAMLANDI','BASLAT.cmd ile kullanici baslatacak. Model henuz yuklenmedi.','256 kayit, 784 ana +32 kontrol = 816 gelecek cagri.','Token uzunluklari: '+json.dumps(m['token_lengths'],ensure_ascii=False),'Morfoloji hazirligi: '+json.dumps(m['native']),'Temiz dizilis karsitlari: '+json.dumps(m['clean_order_pairs']),'Tum 256 kayitta soru/olay/alan ve D referans uyumu kontrol edildi; referans bilgisi girdi hattina verilmedi.','Acik sahip yoklugu/belirsizlik ayri; 128 SF ve 16 sentinel fiziksel girdisi arsivle ayni.','53 miras sozlesme + veri/gosterim/ortusme/sekil/sira/rapor/baslatma kontrolleri PASS.','Sahte CPU arka ucuyla 816 cagri, sapma, STOP ve tekrar engeli sinandi; SLM cevabi degildir.','BASLAT.cmd birebir kopyasi izole stub ile sinandi; basari/hata sonunda pencere acik kalir.','GPU sayisal arsiv esdegerligi kullanicinin kosusunda olculecek.','P21 ve eski kaynaklar korundu; model cagrisi/egitim/checkpoint=0.']
 (BASE/'HAZIRLIK-RAPORU.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 save(BASE/'preparation-receipt.json',dict(at=now(),status='READY_NO_MODEL_INFERENCE',files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in (BASE/'controls/ready.json',BASE/'data/manifest.json',BASE/'HAZIRLIK-RAPORU.txt')},model_predictions=0,native_preparation=m['native'],optimizer_steps=0,new_checkpoints=0))
 return result
