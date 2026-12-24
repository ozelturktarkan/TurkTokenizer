from common import *
import collections

def canonical(v):
 if isinstance(v,float):return {'$float':v.hex()}
 if isinstance(v,list):return [canonical(x) for x in v]
 if isinstance(v,dict):return {k:canonical(x) for k,x in v.items()}
 return v

def digest(v):return hashlib.sha256(json.dumps(canonical(v),sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def run():
 counts=collections.Counter();t=time.perf_counter();rows=read(P82/'fixtures/corpus.json');cache=prepared();n=Native('context-oracle.exe');synthetic=n.call('context_self_check');assert all(x>0 for x in synthetic),synthetic
 for i,row in enumerate(rows):
  out=n.call('encode',text=row['text']);assert out['wire']==wire(fuse(cache[row['id']]['space'])).hex(),row['id'];counts['wire_documents']+=1
  if (i+1)%200==0:print('CONTEXT ORACLE CORPUS',i+1,round(time.perf_counter()-t,1),flush=True)
 corpus=n.call('stats')['context_checks'];assert corpus[0]>0 and corpus[1]==corpus[2]==corpus[4]==26*corpus[0] and corpus[3]==corpus[5]==0,corpus;n.close()
 fixture=read(P82/'fixtures/edges.json');edges=[];raw_digests={}
 for arm,exe in [('baseline',str(PREV/'bin/fast.exe')),('oracle','context-oracle.exe'),('fast','fast.exe')]:
  n=Native(exe,0);work_hash=hashlib.sha256()
  for group in ['raws','budgets','candidates']:
   for row in fixture[group]:
    args=dict(text=row['text'])
    if 'limits' in row:args['limits']=row['limits']
    out=n.call('candidates' if group=='candidates' else 'raw_analysis',**args)
    gold=out if group=='candidates' else out['analysis']
    assert digest(gold)==row['sha256'],(arm,group,row['text'],row.get('limits'))
    # Also compare work counters, including visited/expanded/final checks/history lifetime.
    work_hash.update(bytes.fromhex(digest(out)));counts[arm+'_'+group]+=1
  for row in fixture['texts']:
   out=n.call('audit',text=row['text']);assert out['analysis']==row['result'];work_hash.update(bytes.fromhex(digest(out)));counts[arm+'_full_edge_audits']+=1
  stats=n.call('stats');info=stats.get('context_checks')
  if arm=='oracle':assert info[0]>0 and info[1]==info[2]==info[4]==26*info[0] and info[3]==info[5]==0,info
  raw_digests[arm]=work_hash.hexdigest();edges.append(dict(arm=arm,context_checks=info,work_sha256=work_hash.hexdigest()));n.close()
 assert len(set(raw_digests.values()))==1,raw_digests
 write(BASE/'results/context-oracle.json',dict(status='PASS',counts=dict(counts),synthetic_checks=dict(zip(['value_and_json','wire_roundtrip','hash','order','dynamic_lifetime'],synthetic)),corpus_checks=dict(zip(['contexts','fields','new_borrowed_keys','new_owned_keys','old_owned_keys','new_key_capacity_sum','old_key_capacity_sum','new_outer_capacity_bytes_sum','old_outer_capacity_bytes_sum'],corpus)),edges=edges,elapsed_seconds=time.perf_counter()-t,fixture_sha256=sha(P82/'fixtures/edges.json'),scope='Every full context compared with byte-identical P103 rule_context module; dynamic/borrowed key ownership, content/Hash/Ord and wire/JSON/duplicate update/lifetime checks. Exact old P21 gold, candidate/work counters and IDs. Summed per-context key/vector capacities are diagnostic totals, not RSS or allocation counts. No oracle timing used in benchmarks.'))
 print('CONTEXT ORACLE PASS',corpus,dict(counts),flush=True)
if __name__=='__main__':run()
