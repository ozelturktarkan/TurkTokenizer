from common import *
import collections

def canonical(v):
 if isinstance(v,float):return {'$float':v.hex()}
 if isinstance(v,list):return [canonical(x) for x in v]
 if isinstance(v,dict):return {k:canonical(x) for k,x in v.items()}
 return v

def digest(v):return hashlib.sha256(json.dumps(canonical(v),sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def run():
 rows=read(P82/'fixtures/corpus.json');cache=prepared();n=Native('oracle.exe');counts=collections.Counter();t=time.perf_counter()
 for i,row in enumerate(rows):
  out=n.call('encode',text=row['text']);assert out['wire']==wire(fuse(cache[row['id']]['space'])).hex(),row['id'];counts['wire_documents']+=1
  if (i+1)%100==0:print('ORACLE CORPUS',i+1,round(time.perf_counter()-t,1),flush=True)
 corpus=n.call('filter_info');assert corpus[0]==corpus[1] and corpus[0]>1000000
 n.close();fixture=read(P82/'fixtures/edges.json');outputs=[]
 for arm in ['oracle','fast']:
  n=Native(arm+'.exe',0)
  for group in ['raws','budgets','candidates']:
   for row in fixture[group]:
    args=dict(text=row['text'])
    if 'limits' in row:args['limits']=row['limits']
    out=n.call('candidates' if group=='candidates' else 'raw_analysis',**args)
    if group!='candidates':out=out['analysis']
    assert digest(out)==row['sha256'],(arm,group,row['text'],row.get('limits'))
    counts[arm+'_'+group]+=1
  for row in fixture['texts']:
   out=n.call('audit',text=row['text']);assert out['analysis']==row['result'];counts[arm+'_full_gold_analyses']+=1
  info=n.call('filter_info');assert info[0]>0
  if arm=='oracle':assert info[0]==info[1]
  else:assert info[1]==0
  outputs.append(dict(arm=arm,pruned_transitions=info[0],oracle_checked_transitions=info[1]));n.close()
 write(BASE/'results/oracle-validation.json',dict(status='PASS',counts=dict(counts),corpus_pruned_transitions=corpus[0],corpus_oracle_checked_transitions=corpus[1],edges=outputs,elapsed_seconds=time.perf_counter()-t,diagnostic_stats_excluded='Only work audit counts; full raw analysis including visited_nodes and search_complete is digest-exact',fixture_sha256=sha(P82/'fixtures/edges.json')))
 print('ORACLE PASS',dict(counts),'checked',corpus[1],flush=True)
if __name__=='__main__':run()
