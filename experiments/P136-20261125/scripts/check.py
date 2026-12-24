"""CPU-only data/contracts/scheduler/report checks. Never load the language model."""
from common import *
import ast,inspect,collections,subprocess,time,shutil,copy

def data_checks():
 from prepare import materialize
 from shape import make_batch,shape_identity,ARMS
 from display_views import render_display_views,transform
 from matcher import parse_question,route
 from overlap import overlap
 artifact,meta=materialize();manifest=verify_data()
 for name,value in artifact.items():assert (rows(BASE/'data'/name) if name.endswith('.jsonl') else read(BASE/'data'/name))==value,name
 for k,v in meta.items():assert manifest[k]==v,k
 assert overlap(artifact)==read(BASE/'data/overlap.json')
 assert meta['rows']==dict(main=1024,sentinel=16) and meta['prompt_views']==2080
 ctx={c['id']:c for c in artifact['public/context-evidence.jsonl']};archive={(r['phase'],r['id'],r['arm']):r for r in artifact['reference/archived-outputs.jsonl']};refs={r['id']:r for r in artifact['reference/main.jsonl']}
 checked=physical=absent=unknown=0
 for split in ('main','sentinel'):
  pub={r['id']:r for r in artifact[f'public/{split}.jsonl']}
  for x in artifact[f'inputs/{split}.jsonl']:
   p=pub[x['id']];cv=ctx[p['context_id']]['view']
   assert not {'target','answer','actor','family_id','reference_role','target_event_reference_only','blocks','category','section'} & x.keys()
   y=render_display_views(p['context'],p['question'],list(reversed(p['choices'])),x['query'],x['routing'],cv)
   assert y['computed_field']==x['computed_field'] and all(y['field_lines'][a]==x['field_lines'][a] for a in ARMS)
   for a,pr in x['prompts'].items():
    assert pr==transform(x['prompts']['SF'],a)
    assert pr.split('\n',1)[0]==config()['instruction']
    assert pr.split('\nSoru: ',1)[1]==x['prompts']['SF'].split('\nSoru: ',1)[1]
    assert pr.splitlines()[1]==x['prompts']['SF'].splitlines()[1]
    geometry=shape_identity(make_batch(x['ids'][a]));assert geometry['active']==len(x['ids'][a]);checked+=1
    k=('main' if split=='main' else 'sentinel_start',x['id'],a)
    if k in archive:assert geometry==archive[k]['shape'],k;physical+=1
   if split=='main':
    ref=refs[x['id']]
    assert x['query']['requested_role']==('SUBJECT' if ref['role']=='subject' else 'OVERT_OWNER')
    if x['routing']['routing_state']=='UNIQUE':
     assert x['routing']['selected_event_id']=='C'+str(ref['target_event_reference_only']+1),x['id']
     assert x['cropping_applied']
    else:
     assert x['routing']['routing_state']=='AMBIGUOUS' and not x['cropping_applied'];unknown+=1
     assert x['computed_field']['state']=='ABSTAIN_ROUTE' and all('durum=BELİRSİZ' in s for s in x['field_lines'].values())
    if x['D']['state']=='ANSWER':assert x['D']['prediction']==ref['target'],x['id']
    if ref['category']=='owner_absent' and x['routing']['routing_state']=='UNIQUE':
     assert x['computed_field']['state']=='EXPLICIT_ABSENCE' and all('durum=YOK' in s for s in x['field_lines'].values());absent+=1
    elif ref['category']!='owner_absent':assert x['computed_field']['state']=='SOURCE_FIELD' and all('durum=VAR' in s for s in x['field_lines'].values())
    if not ref['owner_present']:assert all('açık sahip belirtilmemiş' in s for s in x['prompts'].values())
 assert checked==2080 and physical==736 and absent==220 and unknown==4
 p=artifact['public/main.jsonl'][0];cv=ctx[p['context_id']]['view'];q=parse_question('Neden sildi?',{});rt=route(q,cv);x=render_display_views(p['context'],'Neden sildi?',p['choices'],q,rt,cv)
 assert not x['cropping_applied'] and x['display_field']['state']=='ANALYSIS_UNKNOWN'
 assert all('durum=BELİRSİZ' in s and '[C1]' in s for s in x['prompts'].values())
 assert list(inspect.signature(render_display_views).parameters)==['context_text','question','choices','query','routing','context_view']
 oldedges=[e for e in rows(PREV/'data/comparison-edges.jsonl') if e['factor'] in ('order','actor_upper','verb_upper') and e['before_arm'] in ARMS]
 assert artifact['comparison-edges.jsonl']==oldedges
 return dict(status='PASS',reproduced_all_data=True,main_fields=1024,prompt_views=2080,archive_physical_inputs=736,explicit_absence_preserved=True,unknown_not_absence=True,source_reference_separation=True,all_ambiguous_cases_kept=True,token_lengths=meta['token_lengths'],clean_order_pairs=meta['clean_order_pairs'])

def scheduler_checks():
 from schedule import schedule,execute,sentinel_check,archive_check,archive_key
 from shape import make_batch,shape_identity
 main=rows(BASE/'data/inputs/main.jsonl');dev=rows(BASE/'data/inputs/sentinel.jsonl');plan=schedule(dev,main,read(BASE/'data/sentinels.json'));out=[];calls=0
 def mock(ids):
  nonlocal calls
  calls+=1;w=sum(ids)%4
  return dict(prediction=w,probabilities=[.7 if i==w else .1 for i in range(4)],logits=[1. if i==w else 0. for i in range(4)],top_logit_ties=[w],shape=shape_identity(make_batch(ids)),seconds=0.)
 execute(plan,mock,out.append,lambda:False);assert calls==2112 and sentinel_check(out)['status']=='PASS'
 mainkeys=[(r['id'],r['arm']) for r in plan if r['phase']=='main'];assert len(mainkeys)==len(set(mainkeys))==2048
 assert mainkeys==[(r['id'],r['arm']) for r in rows(BASE/'data/call-order.jsonl')]
 keys={archive_key(r) for r in rows(BASE/'data/reference/archived-outputs.jsonl')}
 fake_archive=[r for r in out if r['phase']!='sentinel_end' and archive_key(r) in keys]
 assert len(fake_archive)==736 and archive_check(out,fake_archive)['status']=='PASS'
 for arm in ('SF','P0G0'):
  altered=copy.deepcopy(fake_archive);next(r for r in altered if r['arm']==arm)['logits']=[5.]*4;assert archive_check(out,altered)['status']=='FAIL'
  altered=copy.deepcopy(out);next(r for r in altered if r['phase']=='sentinel_end' and r['arm']==arm)['probabilities']=[.25]*4;assert sentinel_check(altered)['status']=='FAIL'
 stopped=[];calls=0
 try:execute(plan,mock,stopped.append,lambda:len(stopped)>=10)
 except InterruptedError:pass
 else:raise AssertionError('STOP ignored')
 assert calls==len(stopped)==10
 return dict(status='PASS',mock_calls=2112,stop_fixture_calls=10,real_model_calls=0,sentinel_pairs=32,archive_checks=752,archive_unique_inputs=736,P133_not_duplicated=True,drift_in_each_arm_detected=True),out

def report_checks(mock):
 from report import build_records,summarize,factor_records,option_report,paired
 refs={r['id']:r for r in rows(BASE/'data/reference/main.jsonl')};fake=copy.deepcopy(mock)
 for p in fake:
  if p['phase']!='main':continue
  g=refs[p['id']]['target'];p.update(prediction=g,logits=[2. if i==g else 0. for i in range(4)],probabilities=[.7 if i==g else .1 for i in range(4)],top_logit_ties=[g])
 rr=build_records(fake)
 def set_answer(r,a,w):r['predictions'][a]=w;r['predicted_text'][a]=r['choices'][w];r['predicted_letters'][a]=chr(65+w)
 focus=next(r for r in rr if r['section']=='regression_old');set_answer(focus,'SF',(focus['target']+1)%4)
 s=summarize(rr,True)
 assert s['primary_broad']['n']==768 and len(s['primary_broad']['changes']['fixed'])==1 and s['decision']['next_stage_signal']
 assert s['P133_seen_subset']['n']==288 and s['SF_previously_unarchived_complement']['n']==480
 assert s['local_common_176']['n']==176 and len(s['families'])==96 and len(factor_records(rr))==192
 assert all(len(v)==4 and all(len(b['position_matrix'])==12 and len(b['distractor_swaps'])==12 for b in v) for v in s['options'].values())
 for section in ('regression_old','regression_seen_new','local_bridge','full24'):
  for category in ('subject_owner_present','subject_owner_absent','owner_present','owner_absent'):
   eligible=[r for r in rr if r['section']==section and r['category']==category and r['id']!=focus['id']]
   if not eligible:continue
   victim=eligible[0];set_answer(victim,'P0G0',(victim['target']+1)%4)
   assert not summarize(rr,True)['decision']['next_stage_signal'],(section,category)
   set_answer(victim,'P0G0',victim['target'])
 assert not summarize(rr,False)['decision']['next_stage_signal']
 controlled=copy.deepcopy(rr)
 for r in controlled:
  if r['section']=='full24':set_answer(r,'P0G0',r['choices'].index('Belirtilmedi'))
 assert all(v['answer_text_consistent'] and not v['all24_correct'] for v in option_report(controlled,'P0G0'))
 for c in ('owner_present','subject_owner_present','subject_owner_absent'):
  r=next(r for r in controlled if r['category']==c);set_answer(r,'P0G0',r['choices'].index('Belirtilmedi'));assert r['id'] in paired([r])['false_absence']['P0G0']
 r=next(r for r in controlled if r['category']=='owner_absent');set_answer(r,'P0G0',(r['target']+1)%4);assert paired([r])['invented_person_on_owner_absence']['P0G0']==[r['id']]
 assert len(s['source_strata']['routing']['AMBIGUOUS']['changes']['unchanged_correct'])==4
 assert s['source_strata']['D']['OPTION_AMBIGUOUS']['n']==20
 assert all(not g['missing_ids'] for g in s['watchlists'].values())
 return dict(status='PASS',synthetic_only=True,public_records=1024,paired_records=1024,regression_families=96,local_factor_edges=192,option_position_cells_per_arm=48,loss_guards_all_sections_and_roles=True,technical_failure_rejects=True,consistent_wrong_not_robust=True,unknown_cases_in_denominator=True)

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
 (sandbox/'scripts/run.py').write_text("import sys,os,json\nprint('LAUNCHER_FIXTURE '+json.dumps(sys.argv[1:]),flush=True)\nraise SystemExit(int(os.environ.get('P136_FIXTURE_EXIT','0')))\n",encoding='utf-8')
 fixture=[]
 for args,code in [([],0),(['--status'],0),([],7)]:
  env=os.environ.copy();env['P136_FIXTURE_EXIT']=str(code)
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
 for name in ('matcher.py','evidence_legacy.py','contracts.py','views.py','view_contracts.py','readout.py','model_adapter.py','display_views.py'):assert sha(BASE/'scripts'/name)==sha(PREV/'scripts'/name),name
 assert b'--infer' in (BASE/'BASLAT.cmd').read_bytes() and b'pause' in (BASE/'BASLAT.cmd').read_bytes()
 return dict(status='PASS',frozen_modules_exact=8,AST_compile=True,no_training_calls=True)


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
 m=verify_data();lines=['P136 — HAZIRLIK TAMAMLANDI','BASLAT.cmd ile kullanıcı başlatacak. Model henüz yüklenmedi.','1024 kayıt: 512 eski +256 görülmüş regresyon +96 tam şık sırası +160 yerel koruma.','2048 ana +64 başlangıç/bitiş kontrolü = 2112 gelecek çağrı.','Token uzunlukları: '+json.dumps(m['token_lengths'],ensure_ascii=False),'Morfoloji önbelleği: '+json.dumps(m['native']),'Temiz diziliş karşıtları: '+json.dumps(m['clean_order_pairs']),'1024 soru/olay/alan denetlendi; 4 belirsiz olay ve 20 belirsiz şık korundu. Referans modele verilmez.','Açık sahip yokluğu/belirsizlik ayrı; 736 SF/P0G0 fiziksel girdi arşivle aynı.','53 miras sözleşme + veri/gösterim/örtüşme/şekil/sıra/rapor/başlatma kontrolleri PASS.','Sahte CPU arka ucuyla 2112 çağrı, iki kolda sapma, STOP ve tekrar engeli sınandı; SLM cevabı değildir.','BASLAT.cmd birebir kopyası izole stub ile sınandı; başarı/hata sonunda pencere açık kalır.','GPU sayısal arşiv eşdeğerliği (752 karşılaştırma) ve 32 kontrol çifti kullanıcının koşusunda ölçülecek.','P21 ve eski kaynaklar korundu; yeni native/model çağrısı/eğitim/checkpoint=0.']
 (BASE/'HAZIRLIK-RAPORU.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 save(BASE/'preparation-receipt.json',dict(at=now(),status='READY_NO_MODEL_INFERENCE',files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in (BASE/'controls/ready.json',BASE/'data/manifest.json',BASE/'HAZIRLIK-RAPORU.txt')},model_predictions=0,native_preparation=m['native'],optimizer_steps=0,new_checkpoints=0))
 return result
