"""Finite label-free schedule; pure CPU mocks are not model inference."""
from common import *
from shape import ARMS
FIELDS=('prediction','probabilities','logits','top_logit_ties','shape')
def schedule(dev,main,sentinel_ids):
 assert len(dev)==16 and len(main)==416 and len(sentinel_ids)==16
 lookup={r['id']:r for r in dev};assert len(lookup)==16 and len({r['id'] for r in main})==416
 assert set(lookup)==set(sentinel_ids)
 out=[]
 for phase,rr in [('sentinel_start',[lookup[x] for x in sentinel_ids]),('main',main),('sentinel_end',[lookup[x] for x in sentinel_ids])]:
  for r in rr:
   assert set(r['ids'])==set(ARMS)
   for arm in ARMS:
    ids=r['ids'][arm];assert 0<len(ids)<=512;out.append(dict(phase=phase,id=r['id'],arm=arm,token_ids=ids))
 assert len(out)==1344;return out

def execute(plan,backend,emit,should_stop):
 for index,item in enumerate(plan):
  if should_stop():raise InterruptedError('STOP requested; partial outputs retained; no automatic restart')
  pred=backend(item['token_ids']);assert pred['prediction'] in range(4) and len(pred['probabilities'])==4
  assert all(0<=v<=1 for v in pred['probabilities']) and abs(sum(pred['probabilities'])-1)<1e-5
  emit(dict(index=index,phase=item['phase'],id=item['id'],arm=item['arm'],**pred))

def sentinel_check(predictions):
 a={(r['id'],r['arm']):r for r in predictions if r['phase']=='sentinel_start'};b={(r['id'],r['arm']):r for r in predictions if r['phase']=='sentinel_end'}
 assert len(a)==len(b)==48 and a.keys()==b.keys()
 diff=[list(k) for k in a if any(a[k][f]!=b[k][f] for f in FIELDS)]
 return dict(status='FAIL' if diff else 'PASS',pairs=48,differences=diff)

def archive_key(r):return ('main' if r['phase']=='main' else 'sentinel_start',r['id'])
def archive_check(predictions,archive):
 old={archive_key(r):r for r in archive};assert len(old)==304
 actual=[r for r in predictions if r['arm']=='SF' and archive_key(r) in old];assert len(actual)==320
 differences=[dict(phase=r['phase'],id=r['id'],fields=[f for f in FIELDS if r[f]!=old[archive_key(r)][f]]) for r in actual]
 differences=[d for d in differences if d['fields']]
 return dict(status='FAIL' if differences else 'PASS',comparisons=320,unique_archived_inputs=304,differences=differences)