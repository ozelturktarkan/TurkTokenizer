"""Read-only P135 run verification and stratified review. No model/native execution."""
from pathlib import Path
import os,sys,json,collections,itertools,hashlib,math,struct
B=Path(__file__).resolve().parent;RUN=B.parent/'P135-20261125'
sys.path.insert(0,str(RUN/'scripts'))
from common import read,rows,sha,digest,verify_ready,verify_external,deny_model_loading,now,ROOT
from schedule import schedule,sentinel_check,archive_check,FIELDS
from report import build_records,summarize,factor_records,interactions
for k in ('TEMP','TMP','TMPDIR'):os.environ[k]=str(B/'tmp')
def save(name,x):(B/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
deny_model_loading();verify_ready();external=verify_external()
pins=read(RUN/'external-sources.json')['files_sha256'].copy()
for source,mapping in [(RUN,read(RUN/'controls/ready.json')['sources']),(RUN,read(RUN/'controls/ready.json')['checks_sha256']),(RUN/'data',read(RUN/'data/manifest.json')['files_sha256']),(RUN,read(RUN/'run-receipt.json')['files_sha256'])]:
 for rel,h in mapping.items():
  p=source/rel;assert sha(p)==h,str(p);pins[str(p)]=h
for p in [RUN/'run-receipt.json',RUN/'controls/run-started.json',ROOT/'DEVAM-NOKTASI-P135-PAKET.md']:
 assert p.is_file();pins[str(p)]=sha(p)
p21={str(ROOT/p):h for p,h in read(ROOT/'releases/p21-stable/lock.json')['files_sha256'].items()}
save('kaynak-makbuzu.json',dict(at=now(),files_sha256=pins,P21_files_sha256=p21))
status=read(RUN/'STATUS.json');tech=read(RUN/'results/technical.json');identity=read(RUN/'results/runtime-identity.json')
assert status['phase']=='COMPLETE' and status['model_predictions']==tech['calls']==816 and tech['optimizer_steps']==0
assert not (RUN/'results/partial.json').exists() and not (RUN/'controls/inference-authorization.json').exists()
assert identity['base_and_adapter_before_sha256']==tech['model_after_sha256']=='9d1d0951e1bd5e8ab782fbba19a54f269c54ebca440b850e0461bd80552616d2'
assert identity['output_label_token_ids']==[362,425,356,422]
assert identity['checkpoint_sha256']==sha(Path(read(RUN/'protocol.json')['frozen']['checkpoint']))
preds=rows(RUN/'results/predictions.jsonl');inp=rows(RUN/'data/inputs/main.jsonl');sent=rows(RUN/'data/inputs/sentinel.jsonl')
plan=schedule(sent,inp,read(RUN/'data/sentinels.json'));assert digest(plan)==identity['schedule_sha256'] and len(preds)==len(plan)==816
seen={};ties=[];repeat_count=0
for i,(p,expected) in enumerate(zip(preds,plan)):
 assert p['index']==i and all(p[k]==expected[k] for k in ('phase','id','arm'))
 ids=expected['token_ids'];n=len(ids);assert 0<n<=512
 logits=p['logits'];assert len(logits)==4 and all(math.isfinite(v) for v in logits)
 tt=[j for j,v in enumerate(logits) if v==max(logits)];assert p['prediction']==tt[0] and p['top_logit_ties']==tt
 assert len(p['probabilities'])==4 and all(0<=x<=1 for x in p['probabilities']) and abs(sum(p['probabilities'])-1)<1e-5
 if len(tt)>1:ties.append(dict(id=p['id'],phase=p['phase'],arm=p['arm'],indices=tt))
 expected_shape=dict(shape=[1,512],active=n,pad=151643,padding_side='right',mask_dtype='torch.bool',last_active=n-1,ids_sha256=hashlib.sha256(struct.pack('<512q',*(ids+[151643]*(512-n)))).hexdigest(),mask_sha256=hashlib.sha256(bytes([1]*n+[0]*(512-n))).hexdigest(),position_sha256=hashlib.sha256(struct.pack('<512q',*(list(range(n))+[n-1]*(512-n)))).hexdigest())
 assert p['shape']==expected_shape,(i,p['id'])
 key=tuple(ids)
 if key in seen:
  assert all(p[f]==seen[key][f] for f in FIELDS);repeat_count+=1
 else:seen[key]=p
assert sentinel_check(preds)==tech['sentinels'] and archive_check(preds,rows(RUN/'data/reference/archived-SF.jsonl'))==tech['archive']
assert tech['status']=='PASS' and repeat_count==16 and len(seen)==800
rr=build_records(preds);assert rr==rows(RUN/'results/all-256-questions.jsonl')
summary=summarize(rr,True);saved=read(RUN/'results/summary.json');assert summary=={k:v for k,v in saved.items() if k!='technical'} and saved['technical']==tech
edges=factor_records(rr);ints=interactions(rr);assert edges==rows(RUN/'results/factor-edges.jsonl') and ints==rows(RUN/'results/interactions.jsonl')
V=('SF','P0','G0','P0G0');ii={x['id']:x for x in inp};ri={r['id']:r for r in rr}
def good(r,a):return r['predictions'][a]==r['target']
def total(rs,arms=V):return {a:dict(n=len(rs),correct=sum(good(r,a) for r in rs)) for a in arms}
def brief(r):return dict(id=r['id'],sentence=r['sentences'][2],question=r['question'],choices=r['choices'],gold=r['answer'],answers=r['predicted_text'],margins=r['margins'],field_lines=r['field_lines'],layout=r['layout'],query_role=r['query']['requested_role'],event=r['routing']['selected_event_id'],field_state=r['computed_field']['state'],D_correct=r['D']['prediction']==r['target'])
paired=[r for r in rr if len(r['predictions'])==4];assert len(paired)==176
independent_totals=total(paired);assert {a:v['correct'] for a,v in independent_totals.items()}=={'SF':150,'P0':158,'G0':150,'P0G0':166}
transitions={}
for a,b in itertools.combinations(V,2):
 transitions[b+'-'+a]=dict(fixed=[r['id'] for r in paired if not good(r,a) and good(r,b)],broken=[r['id'] for r in paired if good(r,a) and not good(r,b)])
clean=[e for e in edges if e['factor']=='order' and e['before_arm']=='P0G0'];assert len(clean)==32
for e in clean:
 x,y=ii[e['before_id']],ii[e['after_id']];a='P0G0'
 def omit(p):
  lines=p.split('\n');assert lines[1].startswith('[C3] ');return '\n'.join(lines[:1]+lines[2:])
 assert omit(x['prompts'][a])==omit(y['prompts'][a]) and x['layout'][a]==y['layout'][a]
 assert e['clean_order_eligible'] and e['token_layout_equal']
 assert all(ri[e['before_id']][k]==ri[e['after_id']][k] for k in ['object','actor_upper','verb_upper','rotation'])
factors=[]
for f,a in itertools.product(('order','actor_upper','verb_upper'),V):
 es=[e for e in edges if e['factor']==f and e['before_arm']==a];assert len(es)==32
 factors.append(dict(factor=f,arm=a,n=32,fixed=sum(e['delta']==1 for e in es),broken=sum(e['delta']==-1 for e in es),token_layout_equal=sum(e['token_layout_equal'] for e in es),mean_margin_delta=sum(e['margin_delta'] for e in es)/32,changed_pairs=[e for e in es if e['delta']]))
Bcells=[]
for obj,order,ac,vc in itertools.product(('resim','tahta'),('VSO','SVO'),(False,True),(False,True)):
 rs=[r for r in rr if 'B' in r['blocks'] and (r['object'],r['order'],r['actor_upper'],r['verb_upper'])==(obj,order,ac,vc)];assert len(rs)==4
 Bcells.append(dict(object=obj,order=order,actor_upper=ac,verb_upper=vc,totals=total(rs)))
left=[brief(r) for r in paired if not good(r,'P0G0')];assert len(left)==10
for c in left:
 r=ri[c['id']];x=ii[c['id']]
 assert r['object']=='resim' and r['actor']=='ressam' and not r['owner_present'] and r['role']=='subject'
 assert c['event']=='C3' and c['query_role']=='SUBJECT' and c['field_state']=='SOURCE_FIELD' and c['D_correct']
 assert r['computed_field']['value'].lower()=='ressam' and c['answers']['P0G0']=='Belirtilmedi'
 assert all('açık sahip belirtilmemiş' in p for p in x['prompts'].values())
 assert all('durum=VAR' in f for f in c['field_lines'].values())
 assert all(good(r,a) is False for a in V)
changes={a:[brief(r) for r in paired if good(r,a)!=good(r,'SF')] for a in V[1:]}
old_ids=set(read(RUN/'data/selection.json')['old_diagnostic_ids']);old=[r for r in paired if r['id'] in old_ids];new=[r for r in paired if r['id'] not in old_ids]
assert len(old)==128 and len(new)==48
options=[]
for o in summary['options']:
 d={k:v for k,v in o.items() if k!='ids'}
 d['distractor_flip_cards']=[dict(before=brief(ri[e['before_id']]),after=brief(ri[e['after_id']]),delta=e['delta']) for e in o['distractor_swaps'] if e['delta']]
 options.append(d)
# Every source remains pinned; no output or legacy artifact has been regenerated in place.
for path,h in pins.items():assert sha(Path(path))==h,path
for path,h in p21.items():assert sha(Path(path))==h,path
assert not {'torch','transformers','peft','model_adapter'} & set(sys.modules)
checks=dict(status='PASS',at=now(),source_pins=len(pins),P21_files=len(p21),run_calls=816,physical_input_checks=816,unique_inputs=800,sentinel_pairs=16,archive_comparisons=160,archive_unique_inputs=144,report_records_rebuilt=256,factor_edges_rebuilt=len(edges),interaction_squares_rebuilt=len(ints),clean_order_pairs_verified=32,remaining_cases_verified=10,weights_record_unchanged=True,checkpoint_sha256_verified=True,all_source_hashes_unchanged=True,new_model_calls=0,new_native_calls=0,optimizer_steps=0)
result=dict(technical=checks,paired_totals=independent_totals,paired_categories=summary['paired_categories'],old_128_totals=total(old),new_case_48_totals=total(new),transitions=transitions,B_cells=Bcells,factor_slices=factors,clean_order=summary['clean_order'],options=options,remaining_P0G0_errors=left,changes=changes,candidate_signals=summary['candidate_signals'],ties=ties,wrong_answer_text_counts={a:dict(collections.Counter(r['predicted_text'][a] for r in paired if not good(r,a))) for a in V},limitations=summary['limitations'],old_288_retested=False)
save('inceleme.json',result);save('SON-KONTROL.json',checks)
print(json.dumps(dict(checks=checks,paired_totals=independent_totals,old_128_totals=result['old_128_totals'],new_case_48_totals=result['new_case_48_totals'],transition_counts={k:{t:len(ids) for t,ids in v.items()} for k,v in transitions.items()},factor_slices=[{k:v for k,v in f.items() if k!='changed_pairs'} for f in factors]),ensure_ascii=False,indent=2))
