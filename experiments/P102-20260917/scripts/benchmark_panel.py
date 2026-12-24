from memory import *

def worker(arm,run):
 rows=read(P82/'fixtures/corpus.json')[:84];n=Native(str(P100/'bin/fast.exe') if arm=='baseline' else arm+'.exe');t=time.perf_counter();n.call('init');load=time.perf_counter()-t;runs=[];expected=None
 for repeat in range(2):
  n.call('reset_profile');before=n.call('stats')['candidate_cache'];start=time.perf_counter();analysis=representation=0.;positions=bytecount=0;digest=hashlib.sha256()
  for row in rows:
   out=n.call('encode',text=row['text']);analysis+=out['analysis_seconds'];representation+=out['representation_seconds'];positions+=out['positions'];bytecount+=out['bytes'];digest.update(bytes.fromhex(out['wire']))
  elapsed=time.perf_counter()-start;stats=n.call('stats');current=digest.hexdigest()
  if expected is None:expected=current
  else:assert current==expected
  assert positions==15940 and bytecount==77913
  c=stats['candidate_cache'];runs.append(dict(repeat=repeat,rpc_seconds=elapsed,analysis_seconds=analysis,representation_seconds=representation,positions=positions,wire_bytes=bytecount,wire_sha256=current,stats=stats,cache_hits=c['hits']-before['hits'],cache_misses=c['misses']-before['misses'],memory=memory(n.p.pid)))
  print('PANEL',arm,run,repeat,round(elapsed,3),flush=True)
 n.close();write(BASE/'results'/f'panel-{arm}-{run}.json',dict(arm=arm,run=run,load_rpc_seconds=load,runs=runs,os_file_cache_flushed=False,scope='84 frozen panel texts; repeated pass is not all cache hits: 4 MiB/1024-entry eviction stays enabled.'))

def run():
 for i in range(3):
  for arm in (['baseline','fast'] if i%2==0 else ['fast','baseline']):subprocess.run([sys.executable,'-B','-X','utf8',__file__,arm,str(i)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
if __name__=='__main__':
 if len(sys.argv)>1:worker(sys.argv[1],int(sys.argv[2]))
 else:run()