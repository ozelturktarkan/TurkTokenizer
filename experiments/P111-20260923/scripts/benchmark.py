from panel_common import *
import itertools
def worker(arm,i):
 n,ready,init=start_native(arm)
 try:
  runs=[pass84(n,arm,label) for label in ['first84','repeat1','repeat2','repeat3']]
  mem=memory(n.p.pid)
  write(BASE/'results'/f'timing-{arm}-{i}.json',dict(arm=arm,run=i,pid=n.p.pid,spawn_ready_seconds=ready,init_seconds=init,first_with_ready_init_seconds=ready+init+runs[0]['rpc_seconds'],runs=runs,final_memory=mem,scope='84 development texts, serial RPC calls; hash verification outside timing; no observer scans; no OS cache flush; fresh process. BPE emits flat IDs; TT emits fused word/template wire, not interchangeable flat LLM vocabulary. BPE uses common native host with morphology uninitialized, includes host startup/kinds/surface-header scaffolding.'))
 finally:n.close()
if __name__=='__main__':
 if len(sys.argv)>1:worker(sys.argv[1],int(sys.argv[2]))
 else:
  order=list(itertools.permutations(['baseline','fast','bpe']))
  write(BASE/'results/timing-order.json',order)
  for i,arms in enumerate(order):
   for arm in arms:subprocess.run([sys.executable,'-B','-X','utf8',__file__,arm,str(i)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
