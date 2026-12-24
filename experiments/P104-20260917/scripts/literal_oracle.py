from common import *
import collections

def canonical(v):
 if isinstance(v,float):return {'$float':v.hex()}
 if isinstance(v,list):return [canonical(x) for x in v]
 if isinstance(v,dict):return {k:canonical(x) for k,x in v.items()}
 return v

def digest(v):return hashlib.sha256(json.dumps(canonical(v),sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def run():
 counts=collections.Counter();t=time.perf_counter();rows=read(P82/'fixtures/corpus.json');cache=prepared();n=Native('literal-oracle.exe');synthetic=n.call('literal_self_check');assert all(x>0 for x in synthetic),synthetic
 for i,row in enumerate(rows):
  out=n.call('encode',text=row['text']);assert out['wire']==wire(fuse(cache[row['id']]['space'])).hex(),row['id'];counts['wire_documents']+=1
  if (i+1)%200==0:print('LITERAL ORACLE CORPUS',i+1,round(time.perf_counter()-t,1),flush=True)
 corpus=n.call('stats')['literal_checks'];assert corpus[0]>0 and sum(corpus[3:])==corpus[0],corpus;n.close()
 fixture=read(P82/'fixtures/edges.json');edges=[];raw_digests={}
 for arm,exe in [('baseline',str(PREV/'bin/fast.exe')),('oracle','literal-oracle.exe'),('fast','fast.exe')]:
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
  stats=n.call('stats');info=stats.get('literal_checks')
  if arm=='oracle':assert info[0]>0 and sum(info[3:])==info[0],info
  raw_digests[arm]=work_hash.hexdigest();edges.append(dict(arm=arm,literal_checks=info,work_sha256=work_hash.hexdigest()));n.close()
 assert len(set(raw_digests.values()))==1,raw_digests
 write(BASE/'results/literal-oracle.json',dict(status='PASS',counts=dict(counts),synthetic_checks=dict(zip(['total','errors','missing','list_contexts'],synthetic)),corpus_checks=dict(zip(['total','missing','errors','eq','ne','in','not_in','contains','unknown_op'],corpus)),edges=edges,elapsed_seconds=time.perf_counter()-t,fixture_sha256=sha(P82/'fixtures/edges.json'),scope='Separate cfg build compares every real borrowed Lit predicate with the unchanged allocating Val predicate, including result and error kind/text; synthetic cross-product covers all frozen literals, all six Val variants, nested lists, top-level bool/int coercion, duplicate/missing keys, unknown operations and errors. Production output and full raw/search work counters are baseline-exact. Old frozen P21 digests and full analyses remain exact. No oracle timing used in benchmark.'))
 print('LITERAL ORACLE PASS',corpus,dict(counts),flush=True)
if __name__=='__main__':run()
