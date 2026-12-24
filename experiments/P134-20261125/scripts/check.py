"""CPU-only checks including launcher replica; no real --infer invocation."""
from common import *
import ast,inspect,collections,subprocess,time,shutil,copy

def data_checks():
 from prepare import materialize
 from shape import ARMS,make_batch,shape_identity
 from role_views import render_role_views
 from views import render_views
 from matcher import parse_question,route
 from overlap import overlap
 artifact,meta=materialize();manifest=verify_data()
 for name,value in artifact.items():assert (rows(BASE/'data'/name) if name.endswith('.jsonl') else read(BASE/'data'/name))==value,name
 for k,v in meta.items():assert manifest[k]==v,k
 assert overlap(artifact)==read(BASE/'data/overlap.json')
 assert meta['rows']==dict(main=416,regression=288,diagnostic=128,sentinel=16) and meta['prompt_views']==1296
 assert artifact['public/regression.jsonl']==rows(R1/'data/public/main.jsonl')
 assert artifact['reference/regression.jsonl']==rows(R1/'data/reference/main.jsonl')
 contexts={c['id']:c for c in artifact['public/context-evidence.jsonl']}
 archive={(r['phase'],r['id']):r for r in artifact['reference/archived-SF.jsonl']}
 refs={r['id']:r for r in artifact['reference/main.jsonl']};checked=0;physical=0;fallback=0;diagnostic_fields=0
 for split in ('main','sentinel'):
  public={p['id']:p for p in artifact[f'public/{split}.jsonl']}
  for x in artifact[f'inputs/{split}.jsonl']:
   p=public[x['id']];cv=contexts[p['context_id']]['view']
   assert not {'target','answer','family_id','reference_role','target_event_reference_only','actor','semantic_cell'} & x.keys()
   legacy=render_views(p['context'],p['question'],p['choices'],x['query'],x['routing'],cv)
   assert x['prompts']['SF']==legacy['prompts']['SF']
   assert len({v.split('\n',1)[1] for v in x['prompts'].values()})==1
   y=render_role_views(p['context'],p['question'],list(reversed(p['choices'])),x['query'],x['routing'],cv)
   assert y['computed_field']==x['computed_field'] and y['field_line']==x['field_line']
   assert len(x['ids']['K'])==len(x['ids']['U'])==len(x['ids']['SF'])+11
   if not x['cropping_applied']:fallback+=1;assert x['prompts']['SF']==legacy['prompts']['F'] and 'durum=BELİRSİZ' in x['field_line']
   if x['id'].startswith('diag:'):
    ref=refs[x['id']];expected='SUBJECT' if ref['role']=='subject' else 'OVERT_OWNER'
    assert x['query']['requested_role']==expected and x['routing']['routing_state']=='UNIQUE' and x['routing']['selected_event_id']=='C3'
    assert x['D']['state']=='ANSWER' and x['D']['prediction']==ref['target']
    f=x['computed_field']
    if ref['category']=='owner_absent':assert f['state']=='EXPLICIT_ABSENCE' and 'durum=YOK' in x['field_line']
    else:
     assert f['state']=='SOURCE_FIELD' and 'durum=VAR' in x['field_line']
     assert f['value'].lower()==(ref['actor'] if ref['role']=='subject' else 'memurun')
    if not ref['owner_present']:assert all('açık sahip belirtilmemiş' in s for s in x['prompts'].values())
    diagnostic_fields+=1
   for a in ARMS:
    geometry=shape_identity(make_batch(x['ids'][a]));assert geometry['shape']==[1,512] and geometry['active']==len(x['ids'][a]);checked+=1
    key=('main' if split=='main' else 'sentinel_start',x['id'])
    if a=='SF' and key in archive:assert geometry==archive[key]['shape'];physical+=1
 assert checked==1296 and physical==304 and diagnostic_fields==128 and fallback==5
 # Unknown question must preserve full-context fallback and may not be relabeled absent.
 p=artifact['public/diagnostic.jsonl'][0];cv=contexts[p['context_id']]['view'];q=parse_question('Neden sildi?',{});rt=route(q,cv)
 x=render_role_views(p['context'],'Neden sildi?',p['choices'],q,rt,cv)
 assert not x['cropping_applied'] and x['display_field']['state']=='ANALYSIS_UNKNOWN'
 assert 'durum=BELİRSİZ' in x['field_line'] and '[C1]' in x['prompts']['K']
 assert list(inspect.signature(render_role_views).parameters)==['context_text','question','choices','query','routing','context_view']
 return dict(status='PASS',rows=meta['rows'],token_lengths=meta['token_lengths'],prompt_views=checked,archived_SF_physical_identities=physical,diagnostic_query_route_field_checks=128,fallback_questions=5,body_equal=True,explicit_absence_preserved=True,unknown_not_absence=True,source_choice_reference_isolation=True,all_data_reproduced=True,overlap_reproduced=True)

def scheduler_checks():
 from schedule import schedule,execute,sentinel_check,archive_check
 from shape import make_batch,shape_identity,ARMS
 main=rows(BASE/'data/inputs/main.jsonl');dev=rows(BASE/'data/inputs/sentinel.jsonl');plan=schedule(dev,main,read(BASE/'data/sentinels.json'));out=[];calls=0
 def mock(ids):
  nonlocal calls
  calls+=1;w=sum(ids)%4
  return dict(prediction=w,probabilities=[.7 if i==w else .1 for i in range(4)],logits=[1. if i==w else 0. for i in range(4)],top_logit_ties=[w],shape=shape_identity(make_batch(ids)),seconds=0.)
 execute(plan,mock,out.append,lambda:False);assert calls==1344 and sentinel_check(out)['status']=='PASS'
 for a in ARMS:assert [r['id'] for r in plan if r['phase']=='main' and r['arm']==a]==[r['id'] for r in main]
 assert [r['id'] for r in main[:288]]==read(BASE/'data/selection.json')['regression_ids']
 fake_archive=[r for r in out if r['arm']=='SF' and r['phase'] in ('main','sentinel_start') and not r['id'].startswith('diag:')]
 assert archive_check(out,fake_archive)['status']=='PASS'
 altered=copy.deepcopy(fake_archive);altered[0]['logits']=[5.]*4;assert archive_check(out,altered)['status']=='FAIL'
 altered=copy.deepcopy(out);altered[-1]['probabilities']=[.25]*4;assert sentinel_check(altered)['status']=='FAIL'
 stopped=[];calls=0
 try:execute(plan,mock,stopped.append,lambda:len(stopped)>=10)
 except InterruptedError:pass
 else:raise AssertionError('STOP ignored')
 assert calls==len(stopped)==10
 return dict(status='PASS',mock_calls=1344,stop_fixture_calls=10,real_model_calls=0,sentinel_pairs=48,archive_checks=320,deviations_detected=True,order_exact=True),out

def report_checks(mock):
 from report import build_records,summarize,factor_edges
 refs={r['id']:r for r in rows(BASE/'data/reference/main.jsonl')};archive={r['id']:r for r in rows(BASE/'data/reference/archived-SF.jsonl') if r['phase']=='main'};four=read(BASE/'data/selection.json')['watchlists']['four_SF_errors'];fake=copy.deepcopy(mock)
 for p in fake:
  if p['phase']!='main':continue
  r=refs[p['id']];g=r['target'];a=p['arm']
  if r['cohort']!='diagnostic':w=archive[r['id']]['prediction'];w=g if a=='K' and r['id']==four[0] else w
  else:w=(g+1)%4 if (r['actor'],r['object'],r['owner_present'],r['role'])==('ressam','resim',False,'subject') and a!='K' else g
  p.update(prediction=w,logits=[2. if i==w else 0. for i in range(4)],probabilities=[.7 if i==w else .1 for i in range(4)],top_logit_ties=[w])
 rr=build_records(fake);s=summarize(rr,True);assert s['decision']['candidate_for_further_regression']=='K' and s['decision']['scope_control_support']
 assert s['decision']['old_four_fixed']==[four[0]]
 assert s['interactions']['lexical_instruction_interaction']['K-SF']['False']==-1
 edges=factor_edges([r for r in rr if r['cohort']=='diagnostic']);assert len(edges)==576
 victim=next(r for r in rr if r['cohort']!='diagnostic' and r['category']=='owner_present' and r['predictions']['SF']==r['target']);original=victim['predictions']['K'];victim['predictions']['K']=(victim['target']+1)%4
 assert summarize(rr,True,False)['decision']['candidate_for_further_regression'] is None;victim['predictions']['K']=original
 victim=next(r for r in rr if r['cohort']=='diagnostic' and r['category']=='owner_absent');original=victim['predictions']['K'];victim['predictions']['K']=(victim['target']+1)%4
 assert summarize(rr,True,False)['decision']['candidate_for_further_regression'] is None;victim['predictions']['K']=original
 assert summarize(rr,False,False)['decision']['candidate_for_further_regression'] is None
 # Owner presence contrast compares correctness, even when the gold answer changes.
 assert any(e['factor']=='owner_present' and e['before_gold']=='Belirtilmedi' and e['after_gold']=='memur' and e['delta']==0 for e in edges)
 return dict(status='PASS',synthetic_only=True,source_rows=416,factor_edges=576,bootstrap_replicates=10000,scope_interaction_known_fixture=True,owner_present_regression_rejects=True,owner_absence_loss_rejects=True,technical_failure_blocks_candidate=True)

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
 (sandbox/'scripts/run.py').write_text("import sys,os,json\nprint('LAUNCHER_FIXTURE '+json.dumps(sys.argv[1:]),flush=True)\nraise SystemExit(int(os.environ.get('P134_FIXTURE_EXIT','0')))\n",encoding='utf-8')
 fixture=[]
 for args,code in [([],0),(['--status'],0),([],7)]:
  env=os.environ.copy();env['P134_FIXTURE_EXIT']=str(code)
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
 m=verify_data();lines=['P134 — HAZIRLIK TAMAMLANDI','BASLAT.cmd cift tiklama ile kullanici baslatacak. Model henuz yuklenmedi.','128 tani + 288 aynen regresyon + 16 DEV sentinel. SF/K/U: 1296 farkli girdi; 1344 gelecek cagri.','Token uzunluklari: '+json.dumps(m['token_lengths'],ensure_ascii=False),'Morfoloji hazirligi: '+json.dumps(m['native']), 'Tum 128 tanida soru/olay/alan ve D referans uyumu dogrulandi; referans bilgisi girdi hattina verilmedi.','Acik sahip yoklugu ve belirsizlik ayri; 288 eski SF ve 16 sentinel fiziksel girdisi arsivle ayni.','53 miras sozlesme + veri/govde/rol/ortusme/sekil/sira/rapor/baslatma kontrolleri PASS.','Sahte CPU calistiricida 1344 cagri, arsiv/sentinel sapmasi, STOP ve tekrar engeli sinandi; gercek SLM cevabi degildir.','BASLAT.cmd birebir kopyasi yalniz test stubu ile default --infer ve pencere acikligi icin sinandi.','Gercek GPU sayisal esdegerlik ancak kullanicinin baslattigi kosuda olculecek.','P21 166 dosya ve dis kaynaklar korundu; yeni model cagrisi=0; egitim=0; checkpoint=0.']
 (BASE/'HAZIRLIK-RAPORU.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 save(BASE/'preparation-receipt.json',dict(at=now(),status='READY_NO_MODEL_INFERENCE',files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in (BASE/'controls/ready.json',BASE/'data/manifest.json',BASE/'HAZIRLIK-RAPORU.txt')},model_predictions=0,native_preparation=m['native'],optimizer_steps=0,new_checkpoints=0))
 return result