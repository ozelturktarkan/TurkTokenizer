from memory import *
rows=read(P80/'data/task-eval.json')[:14];cache=prepared();n=Native('profile.exe');start=time.perf_counter();load=n.call('init');runs=[]
for repeat in range(4):
 n.call('reset_profile');n.call('reset_filter');t=time.perf_counter();positions=0
 for row in rows:
  out=n.call('encode',text=row['text']);assert out['wire']==wire(fuse(cache[row['id']]['space'])).hex(),row['id'];positions+=out['positions']
 runs.append(dict(repeat=repeat,rpc_seconds=time.perf_counter()-t,positions=positions,stats=n.call('stats'),filter_info=n.call('filter_info'),memory=memory(n.p.pid)))
n.close();write(BASE/'results/warm-profile.json',dict(status='PASS',load_seconds=load,runs=runs,nested_timer_warning='Inclusive overlapping timers add overhead; do not sum and do not claim speedup from diagnostic binary',validated_wire_documents=4*len(rows)))
print(json.dumps(runs[-1]['stats']['deep_profile'],indent=2),flush=True)
