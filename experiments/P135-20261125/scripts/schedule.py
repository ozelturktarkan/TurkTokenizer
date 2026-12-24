"""Finite public call order; each A/B shared input runs once."""
from common import *
FIELDS=('prediction','probabilities','logits','top_logit_ties','shape')
def schedule(dev,main,sentinel_ids):
 assert len(dev)==len(sentinel_ids)==16 and len(main)==256
 dd={r['id']:r for r in dev};mm={r['id']:r for r in main};assert set(dd)==set(sentinel_ids)
 call_order=rows(BASE/'data/call-order.jsonl');assert len(call_order)==784 and len({(r['id'],r['arm']) for r in call_order})==784
 out=[]
 def add(phase,r,a):
  ids=r['ids'][a];assert 0<len(ids)<=512;out.append(dict(phase=phase,id=r['id'],arm=a,token_ids=ids))
 for rid in sentinel_ids:add('sentinel_start',dd[rid],'SF')
 for c in call_order:add('main',mm[c['id']],c['arm'])
 for rid in sentinel_ids:add('sentinel_end',dd[rid],'SF')
 assert len(out)==816;return out

def execute(plan,backend,emit,should_stop):
 for index,item in enumerate(plan):
  if should_stop():raise InterruptedError('STOP requested; partial outputs retained; no automatic restart')
  pred=backend(item['token_ids']);assert pred['prediction'] in range(4) and len(pred['probabilities'])==4
  assert all(0<=v<=1 for v in pred['probabilities']) and abs(sum(pred['probabilities'])-1)<1e-5
  emit(dict(index=index,phase=item['phase'],id=item['id'],arm=item['arm'],**pred))

def sentinel_check(predictions):
 a={(r['id'],r['arm']):r for r in predictions if r['phase']=='sentinel_start'};b={(r['id'],r['arm']):r for r in predictions if r['phase']=='sentinel_end'}
 assert len(a)==len(b)==16 and a.keys()==b.keys()
 diff=[list(k) for k in a if any(a[k][f]!=b[k][f] for f in FIELDS)]
 return dict(status='FAIL' if diff else 'PASS',pairs=16,differences=diff)
def archive_key(r):return ('main' if r['phase']=='main' else 'sentinel_start',r['id'])
def archive_check(predictions,archive):
 old={archive_key(r):r for r in archive};assert len(old)==144
 actual=[r for r in predictions if r['arm']=='SF' and archive_key(r) in old];assert len(actual)==160
 diff=[dict(phase=r['phase'],id=r['id'],fields=[f for f in FIELDS if r[f]!=old[archive_key(r)][f]]) for r in actual]
 diff=[d for d in diff if d['fields']]
 return dict(status='FAIL' if diff else 'PASS',comparisons=160,unique_archived_inputs=144,differences=diff)
