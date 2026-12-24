from pathlib import Path
import json,hashlib,collections,statistics,math
import numpy as np
B=Path('V:/TurkTokenizer/Deneyler/P131-20261125')
ROOT=Path('C:/TurkTokenizer')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
verified={}
def verify(p,h):
 assert sha(p)==h,str(p)
 verified[str(p)]=h
receipt=read(B/'release-receipt.json');summary=read(B/'summary.json')
assert receipt['status']=='COMPLETE' and receipt['engineering']=='PASS'
for rel,h in receipt['files_sha256'].items():verify(B/rel,h)
identity=receipt['identity']
assert identity==summary['identity']
for rel,h in identity['sources'].items():verify(B/rel,h)
verify(B/'data/manifest.json',identity['data_manifest'])
verify(B/'external-sources.json',identity['external'])
manifest=read(B/'data/manifest.json')
for rel,h in manifest['files_sha256'].items():verify(B/'data'/rel,h)
prep=read(B/'preparation-receipt.json')
assert prep['identity']==identity
for rel,h in prep['files_sha256'].items():verify(B/rel,h)
ready=read(B/'controls/ready.json')
assert ready['identity']==identity
for rel,h in ready['checks_sha256'].items():verify(B/rel,h)
for p,h in read(B/'external-sources.json')['files_sha256'].items():verify(Path(p),h)
lock=read(ROOT/'releases/p21-stable/lock.json')
for rel,h in lock['files_sha256'].items():verify(ROOT/rel,h)
model=B.parent/'hf-runtime-v1/Qwen3-0.6B-Base'
for rel,h in read(model/'download-receipt.json')['files_sha256'].items():verify(model/rel,h)
wanted={r['id']:r for r in map(json.loads,(B/'data/assessment.jsonl').read_text(encoding='utf8').splitlines())}
runs={};trains={};metrics={};history_summary={}
for arm in 'PENX':
 t=read(B/f'results/train-{arm}.json');e=read(B/f'results/eval-{arm}.json')
 assert t['status']==e['status']=='COMPLETE' and t['identity']==e['identity']==identity
 assert t['steps']==96 and t['examples']==1536 and len(t['history'])==96
 assert [h['step'] for h in t['history']]==list(range(1,97))
 assert all(h['rows']==16 and math.isfinite(h['loss']) and math.isfinite(h['gradient_norm']) for h in t['history'])
 assert t['frozen_unchanged'] and not t['evaluation_seen']
 assert t['final_sha256']!=t['initial_sha256']
 verify(B/f'models/{arm}.pt',t['checkpoint_sha256'])
 assert e['checkpoint_sha256']==t['checkpoint_sha256']
 pp={p['id']:p for p in e['predictions']}
 assert len(pp)==len(e['predictions'])==512 and set(pp)==set(wanted)
 for ident,p in pp.items():
  r=wanted[ident]
  assert all(p[k]==r[k] for k in ('family_id','role','category','order','owner_present','target'))
  assert len(p['probabilities'])==4 and all(math.isfinite(x) and 0<=x<=1 for x in p['probabilities'])
  assert abs(sum(p['probabilities'])-1)<1e-5 and math.isfinite(p['nll']) and p['nll']>=0
  assert p['prediction']==max(range(4),key=p['probabilities'].__getitem__)
  assert p['correct']==(p['prediction']==p['target'])
 trains[arm]=t;runs[arm]=pp
 categories={}
 for cat in ('owner_present','owner_absent','subject'):
  rr=[p for p in pp.values() if p['category']==cat]
  categories[cat]={'n':len(rr),'errors':sum(not p['correct'] for p in rr),'accuracy':statistics.mean(p['correct'] for p in rr)}
  assert categories[cat]['accuracy']==summary['metrics'][arm][cat]
 metrics[arm]={'categories':categories,'overall':statistics.mean(p['correct'] for p in pp.values()),
  'macro':statistics.mean(x['accuracy'] for x in categories.values()),'nll':statistics.mean(p['nll'] for p in pp.values())}
 for k in ('overall','macro','nll'):assert math.isclose(metrics[arm][k],summary['metrics'][arm][k],abs_tol=1e-14)
 history_summary[arm]={'epoch_accuracy':[sum(h['correct'] for h in t['history'][i:i+32])/512 for i in (0,32,64)],
  'first_8_loss':statistics.mean(h['loss'] for h in t['history'][:8]),
  'last_8_loss':statistics.mean(h['loss'] for h in t['history'][-8:])}
for k in ('initial_sha256','frozen_sha256','order_sha256','parameters','steps','examples'):
 assert len({json.dumps(t[k],sort_keys=True) for t in trains.values()})==1,k
groups=collections.defaultdict(list)
for ident,r in wanted.items():groups[r['family_id']].append(ident)
assert len(groups)==64 and {len(v) for v in groups.values()}=={8}
comparisons={}
for control,category,label in [('E','owner_absent','N-E_absent'),('X',None,'N-X_macro')]:
 diff=[]
 for g in sorted(groups):
  vals=[]
  for cat in ((category,) if category else ('owner_present','owner_absent','subject')):
   ids=[i for i in groups[g] if wanted[i]['category']==cat]
   vals.append(statistics.mean(int(runs['N'][i]['correct'])-int(runs[control][i]['correct']) for i in ids))
  diff.append(statistics.mean(vals))
 diff=np.array(diff);rng=np.random.default_rng(13120261126)
 sampled=np.concatenate([diff[rng.integers(0,64,(100,64))].mean(axis=1) for _ in range(100)])
 ci=np.quantile(sampled,[.0125,.9875]).tolist()
 assert np.allclose(ci,summary['comparisons'][label]['ci'],atol=1e-14)
 comparisons[label]={'delta_pp':100*float(diff.mean()),'ci_pp':[100*x for x in ci]}
paired={}
for ctrl in ('P','E','X'):
 paired[ctrl]={}
 for cat in ('owner_present','owner_absent','subject','all'):
  ids=[i for i,r in wanted.items() if cat=='all' or r['category']==cat]
  paired[ctrl][cat]={'fixed':sum(not runs[ctrl][i]['correct'] and runs['N'][i]['correct'] for i in ids),
    'broken':sum(runs[ctrl][i]['correct'] and not runs['N'][i]['correct'] for i in ids)}
pair_recalculated={}
for arm,pp in runs.items():
 cf=[];oo={'owner':[],'subject':[]};agreement={'owner':[],'subject':[]};samewrong={'owner':[],'subject':[]}
 for ids in groups.values():
  rr=[pp[i] for i in ids]
  for order in ('A','B'):
   pair=[p for p in rr if p['role']=='owner' and p['order']==order]
   assert len(pair)==2;cf.append(all(p['correct'] for p in pair))
  for role in oo:
   for present in (True,False):
    pair=[p for p in rr if p['role']==role and p['owner_present']==present];assert len(pair)==2
    oo[role].append(all(p['correct'] for p in pair))
    same=pair[0]['prediction']==pair[1]['prediction']
    agreement[role].append(same);samewrong[role].append(same and not any(p['correct'] for p in pair))
 assert statistics.mean(cf)==summary['pairs'][arm]['owner_counterfactual']['joint_correct']
 for role in oo:
  assert statistics.mean(oo[role])==summary['pairs'][arm]['order'][role]['joint_correct']
  assert statistics.mean(agreement[role])==summary['pairs'][arm]['order'][role]['same_answer']
  assert statistics.mean(samewrong[role])==summary['pairs'][arm]['order'][role]['same_wrong_answer']
 pair_recalculated[arm]={'counterfactual_correct':sum(cf),'order_owner_correct':sum(oo['owner']),'order_subject_correct':sum(oo['subject']),'denominator_each':128}
flips=[]
for ident,r in wanted.items():
 if runs['P'][ident]['correct']!=runs['N'][ident]['correct']:
  flips.append(dict(id=ident,family_id=r['family_id'],category=r['category'],kind='fixed' if runs['N'][ident]['correct'] else 'broken',
   context=r['context'],question=r['question'],target=r['answer'],
   plain=r['choices'][runs['P'][ident]['prediction']],explicit=r['choices'][runs['N'][ident]['prediction']]))
result=dict(status='PASS',date='2026-11-25',verified_files=len(verified),release_files=len(receipt['files_sha256']),
 p21_locked_files=len(lock['files_sha256']),raw_predictions_checked=2048,training_runs=4,steps=384,
 metrics=metrics,comparisons=comparisons,pair_changes_N_vs=paired,pair_metrics=pair_recalculated,
 history=history_summary,training_minutes=sum(t['training_seconds'] for t in trains.values())/60,
 evaluation_minutes=sum(summary['costs'][a]['eval_seconds'] for a in 'PENX')/60,
 changed_P_N_questions=len(flips),changed_P_N_families=len({f['family_id'] for f in flips}),flips=flips,
 advance_signal=summary['decision']['advance_signal'],source_hashes=verified,
 scope='Read-only audit of completed P131; no training, model inference or result rewriting.')
print(json.dumps({k:v for k,v in result.items() if k not in ('flips','source_hashes')},ensure_ascii=False,indent=2))
