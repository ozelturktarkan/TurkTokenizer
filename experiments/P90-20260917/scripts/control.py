from memory import *
import statistics as st

def worker(arm,run):
 exes={'p88_original':P88/'bin/fast.exe','p88_rebuilt':BASE/'bin/p88-rebuilt.exe','p89':P89/'bin/fast.exe'}
 rows=read(P80/'data/task-eval.json')[:14];cache=prepared();n=Native(str(exes[arm]));n.call('init');runs=[]
 for repeat in range(4):
  n.call('reset_profile');start=time.perf_counter()
  for row in rows:
   out=n.call('encode',text=row['text']);assert out['wire']==wire(fuse(cache[row['id']]['space'])).hex()
  runs.append(dict(repeat=repeat,rpc_seconds=time.perf_counter()-start,stats=n.call('stats'),memory=memory(n.p.pid)))
 n.close();write(BASE/'results'/f'control-{arm}-{run}.json',dict(arm=arm,run=run,binary_sha256=sha(exes[arm]),runs=runs,scope='14 frozen comments, tokenizer RPC only, initial load outside timer. No model inference. Same 4 MiB cache.'))

def run():
 arms=['p88_original','p88_rebuilt','p89']
 for i in range(3):
  for arm in arms[i:]+arms[:i]:subprocess.run([sys.executable,'-B','-X','utf8',__file__,arm,str(i)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
 result={}
 for arm in arms:
  rr=[read(BASE/'results'/f'control-{arm}-{i}.json') for i in range(3)];xs=[x for r in rr for x in r['runs'][1:]]
  result[arm]=dict(warm_rpc=st.median(x['rpc_seconds'] for x in xs),warm_phases=[st.median(x['stats']['phase_seconds'][i] for x in xs) for i in range(5)],cold_rpc=st.median(r['runs'][0]['rpc_seconds'] for r in rr),processes=3,warm_samples=9)
 write(BASE/'results/control-summary.json',dict(status='PASS',results=result,interpretation='Rebuilt P88 uses P90 documented rustc flags; this control measures a discrepancy, does not identify its cause by itself.'))
 print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':
 if len(sys.argv)>1:worker(sys.argv[1],int(sys.argv[2]))
 else:run()
