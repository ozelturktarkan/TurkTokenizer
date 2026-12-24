from panel_common import *
from observer import snapshot
def worker(arm,i):
 # Separate readiness checkpoint before init; initialization time is diagnostic.
 t=time.perf_counter();n=Native('baseline.exe' if arm=='bpe' else arm+'.exe');assert n.call('bpe',text='')==[]
 ready=time.perf_counter()-t;snapshots=[];runs=[]
 try:
  def snap(label):
   s=snapshot(n.p.pid,label,BASE/'raw'/f'memory-{arm}-{i}-{label}.json.gz')
   def file_resident(path):
    return sum(f['counts'].get('resident_bytes',0) for f in s['files'] if f['path'].lower()==str(path).lower())
   s['original_lookup_resident_bytes']=file_resident(DATA/'codec/lookup.bin')
   s['new_index_resident_bytes']=file_resident(BASE/'data/lookup-index.bin')
   s['lookup_plus_index_resident_bytes']=s['original_lookup_resident_bytes']+s['new_index_resident_bytes']
   snapshots.append(s)
  snap('ready');t=time.perf_counter()
  if arm!='bpe':n.call('init')
  init=time.perf_counter()-t;snap('init')
  for label in ['first84','repeat84']:runs.append(pass84(n,arm,label));snap(label)
  write(BASE/'results'/f'memory-{arm}-{i}.json',dict(status='PASS',arm=arm,run=i,pid=n.p.pid,spawn_ready_seconds=ready,init_seconds=init,runs=runs,snapshots=snapshots,scope='Separate diagnostic sequence with observer pauses; only native PID counters; original lookup plus new index explicitly added. No decode during memory runs.'))
 finally:n.close()
if __name__=='__main__':
 if len(sys.argv)>1:worker(sys.argv[1],int(sys.argv[2]))
 else:
  for i,arms in enumerate([['baseline','fast','bpe'],['fast','bpe','baseline'],['bpe','baseline','fast']]):
   for arm in arms:subprocess.run([sys.executable,'-B','-X','utf8',__file__,arm,str(i)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
