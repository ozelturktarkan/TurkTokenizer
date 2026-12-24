from panel_common import *
def worker(arm,i):
 n,ready,init=start_native(arm)
 try:
  runs=[pass84(n,arm,label) for label in ['first84','repeat1','repeat2','repeat3']]
  mem=memory(n.p.pid)
  write(BASE/'results'/f'timing-{arm}-{i}.json',dict(arm=arm,run=i,pid=n.p.pid,spawn_ready_seconds=ready,init_seconds=init,first_with_ready_init_seconds=ready+init+runs[0]['rpc_seconds'],runs=runs,final_memory=mem,scope='84 reused development texts; serial identical RPC boundary, hash and profiler snapshot/reset outside timer; native Rust PID memory only. No OS cache flush. TT fused wire versus BPE flat IDs, not equivalent LLM work.'))
 finally:n.close()
if __name__=='__main__':
 if len(sys.argv)>1:worker(sys.argv[1],int(sys.argv[2]))
 else:
  order=[['baseline','profile'] if i%2==0 else ['profile','baseline'] for i in range(6)]
  for i in [0,2,4]:order[i].insert((i//2)%3,'bpe')
  write(BASE/'results/timing-order.json',order)
  for i,arms in enumerate(order):
   for arm in arms:
    subprocess.run([sys.executable,'-B','-X','utf8',__file__,arm,str(i)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    print('TIMING',i,arm,'PASS',flush=True)
