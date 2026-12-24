from common import *
import datetime
p=BASE.parent/'autonomous-state.json';state=read(p);state.update(current_experiment=str(BASE),current_phase='P88 candidate cost profile',active_process=dict(driver_pid=os.getpid(),started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()),next_action='Select measured candidate-generation optimization; no BPE victory claim');q=p.with_suffix('.new');q.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(q,p)
rows=read(P80/'data/task-eval.json')[:14];expected=prepared();n=Native('profile.exe');n.call('init');runs=[]
for repeat in range(2):
 n.call('reset_profile');start=time.perf_counter()
 for r in rows:
  out=n.call('encode',text=r['text']);assert out['wire']==wire(fuse(expected[r['id']]['space'])).hex()
 stats=n.call('stats');runs.append(dict(repeat=repeat,total_seconds=time.perf_counter()-start,stats=stats));print(json.dumps(runs[-1]),flush=True)
n.close();write(BASE/'results/candidate-profile.json',dict(status='PASS',runs=runs,warning='Nested inclusive timers; overhead from many Instant calls. Diagnostic only, not speed benchmark.'))
state=read(p);state.update(active_process=None,current_phase='P88 profile complete; implement measured candidate CPU changes');q.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(q,p)