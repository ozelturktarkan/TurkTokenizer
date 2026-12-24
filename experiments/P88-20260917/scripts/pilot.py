from memory import *
rows=read(P80/'data/task-eval.json')[:14];cache=prepared();results={}
for exe in [str(P87/'bin/fast.exe'),'state.exe','rows.exe','fast.exe']:
 n=Native(exe);start=time.perf_counter();load=n.call('init');load_rpc=time.perf_counter()-start;runs=[]
 for repeat in range(4):
  n.call('reset_profile');start=time.perf_counter();analysis=representation=0.
  for row in rows:
   out=n.call('encode',text=row['text']);analysis+=out['analysis_seconds'];representation+=out['representation_seconds'];assert out['wire']==wire(fuse(cache[row['id']]['space'])).hex()
  runs.append(dict(repeat=repeat,rpc_seconds=time.perf_counter()-start,analysis_seconds=analysis,representation_seconds=representation,stats=n.call('stats'),memory=memory(n.p.pid)))
 n.close();results[exe]=dict(load=load,load_rpc_seconds=load_rpc,runs=runs);print(exe,json.dumps(results[exe]),flush=True)
write(BASE/'results/pilot.json',results)