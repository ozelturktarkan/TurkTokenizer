from common import *
from memory import memory
records=[]
for i in range(6):
 for arm in (['baseline','candidate'] if i%2==0 else ['candidate','baseline']):
  n=Native(arm+'.exe')
  try:
   n.call('init');before=n.call('filter_plan_info');assert before[1]==0
   mem_before=memory(n.p.pid);t=time.perf_counter();out=n.call('encode',text='evlerimizden');elapsed=time.perf_counter()-t
   mem_after=memory(n.p.pid);after=n.call('filter_plan_info')
   assert after[1]==(arm=='candidate')
   records.append(dict(pair=i,arm=arm,rpc_seconds=elapsed,before_memory=mem_before,after_memory=mem_after,before_plan=before,after_plan=after,wire=out['wire']))
  finally:n.close()
for i in range(6):assert records[2*i]['wire']==records[2*i+1]['wire']
write(BASE/'results/first-query.json',dict(status='PASS',records=records,scope='Fresh native process for each one-word query after init. Lazy plan included; descriptive secondary measure, not a warmed repeated-word speedup claim.'))
