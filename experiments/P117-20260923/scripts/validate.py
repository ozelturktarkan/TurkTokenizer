from memory import *
import collections

def run():
 rows=read(P82/'fixtures/corpus.json');cache=prepared();evalrows=read(P80/'data/task-eval.json');audit_ids={r['id'] for r in rows[:84]+evalrows};n=Native('candidate.exe');baseline=Native(str(BASE/'bin/baseline.exe'));counts=collections.Counter();digest=hashlib.sha256();records=[];evaluation=[];start=time.perf_counter();peak=0
 for i,row in enumerate(rows):
  encoded=n.call('encode',text=row['text']);assert encoded['wire']==wire(fuse(cache[row['id']]['space'])).hex(),('encode-only wire',row['id']);assert n.call('raw_encode',text=row['text'])==row['expected'],('encode-only physical IDs',row['id']);counts['encode_only_wire_checks']+=1;counts['encode_only_id_checks']+=1
  if row['id'] in audit_ids:
   a=n.call('audit',text=row['text']);b=baseline.call('audit',text=row['text']);assert a==b,('full audit',row['id']);ids=a['analysis']['input_ids'];out=n.call('pack',ids=ids);counts['exact_full_audits']+=1
   digest.update(json.dumps(a,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
  else:
   out=n.call('analyze',text=row['text']);ids=out['p82']['input_ids']
  assert ids==row['expected'],('physical IDs',row['id']);expected=wire(fuse(cache[row['id']]['space'])).hex();assert out['wire']==expected,('P85 wire',row['id']);assert n.call('decode',wire=out['wire'])==row['text'],('UTF8',row['id']);assert n.call('unfuse',wire=out['wire'])==base_wire(cache[row['id']]['space']).hex()
  counts['exact_physical_id_documents']+=1;counts['exact_wire_documents']+=1;counts['utf8_roundtrips']+=1;counts['exact_unfuse_documents']+=1
  if row['id'] in {r['id'] for r in evalrows}:evaluation.append(dict(id=row['id'],wire=out['wire']))
  if (i+1)%50==0 or i+1==len(rows):
   m=memory(n.p.pid);peak=max(peak,m['rss_mib']);records.append(dict(documents=i+1,elapsed_seconds=time.perf_counter()-start,memory=m,cache=n.call('stats')['candidate_cache']));print('VALIDATE',i+1,len(rows),'audits',counts['exact_full_audits'],'seconds',round(time.perf_counter()-start,1),flush=True)
 full_stats=n.call('stats');n.close();baseline.close();extra=[]
 smoke=read(P82/'fixtures/smoke.json')
 for cache_limit in [0,4194304]:
  a=Native('candidate.exe',cache_limit);b=Native(str(BASE/'bin/baseline.exe'),cache_limit)
  for repeat in range(2):
   for r in smoke:
    x=a.call('audit',text=r['text']);y=b.call('audit',text=r['text']);assert x==y;assert x['analysis']==r['result'];counts['full_smoke_analysis_checks']+=1
   for r in evalrows[:14]:
    x=a.call('audit',text=r['text']);y=b.call('audit',text=r['text']);assert x==y;counts['extra_cache_audits']+=1
  extra.append(dict(cache_limit=cache_limit,fast=a.call('stats'),baseline=b.call('stats')));a.close();b.close()
 write(BASE/'results/evaluation-wires.json',evaluation)
 write(BASE/'results/behavior-validation.json',dict(status='PASS',counts=dict(counts),audit_stream_sha256=digest.hexdigest(),timing_scope='Validation with JSON traces and both processes, not performance benchmark',elapsed_seconds=time.perf_counter()-start,progress=records,final_stats=full_stats,cache_modes=extra,f32_and_semantic_outputs_unchanged=True))
 print('VALIDATION PASS',dict(counts),flush=True)
if __name__=='__main__':run()