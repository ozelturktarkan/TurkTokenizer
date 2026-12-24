from neural import *
import ctypes
class PMC(ctypes.Structure):
 _fields_=[('cb',ctypes.c_ulong),('PageFaultCount',ctypes.c_ulong),('PeakWorkingSetSize',ctypes.c_size_t),('WorkingSetSize',ctypes.c_size_t),('QuotaPeakPagedPoolUsage',ctypes.c_size_t),('QuotaPagedPoolUsage',ctypes.c_size_t),('QuotaPeakNonPagedPoolUsage',ctypes.c_size_t),('QuotaNonPagedPoolUsage',ctypes.c_size_t),('PagefileUsage',ctypes.c_size_t),('PeakPagefileUsage',ctypes.c_size_t)]
def memory(pid=None):
 k=ctypes.windll.kernel32;k.GetCurrentProcess.restype=ctypes.c_void_p;k.OpenProcess.restype=ctypes.c_void_p;h=k.GetCurrentProcess() if pid is None else k.OpenProcess(0x1010,False,pid)
 if not h:raise ctypes.WinError()
 pm=PMC();pm.cb=ctypes.sizeof(pm)
 try:
  assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(h),ctypes.byref(pm),pm.cb)
  return dict(rss_mib=pm.WorkingSetSize/2**20,peak_rss_mib=pm.PeakWorkingSetSize/2**20)
 finally:
  if pid is not None:k.CloseHandle(ctypes.c_void_p(h))
class Native84(Native):
 def __init__(self):
  self.p=subprocess.Popen([str(P84/'bin/hybrid.exe'),str(DATA),str(P83/'data/kinds.bin'),str(P84/'data/bpe.bin')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
def worker(arm,seed):
 rows=read(P80/'data/task-eval.json')[:14];which='bpe' if arm=='bpe_rust' else arm;parent=BASE if which in ARMS else P84 if which=='space' else P83
 expected=read(parent/'results'/f'neural-{seed}.json')['probabilities'][which+'_matched'][:14];sem=np.frombuffer((P83/'data/semantic-u16.bin').read_bytes(),dtype='<u2');semantic_count=read(P83/'data/semantic-registry.json')['semantic_count']+1
 start=time.perf_counter();model=Model(seed,which!='bpe',semantic_count,prefix=which!='bpe',fusion=which.removeprefix('fused_') if which in ARMS else None)
 with np.load(parent/'models'/f'{which}-{seed}.npz') as z:
  for k in model.p:model.p[k][...]=z[k]
 model.first={};model.second={};model_load=time.perf_counter()-start;start=time.perf_counter()
 if arm=='bpe':
  from tokenizers import Tokenizer
  tokenizer=Tokenizer.from_file(str(ROOT/'results_architecture_p56/bpe32k.json'))
 else:
  tokenizer=Native84() if arm=='space' else Native();assert tokenizer.call('bpe',text='')==[]
 load=time.perf_counter()-start;timings=[]
 for repeat in range(4):
  samples=[];start=time.perf_counter();encoding=prep=analysis=representation=0.;bytecount=0
  for row in rows:
   t=time.perf_counter()
   if which=='bpe':
    ids=tokenizer.encode(row['text'],add_special_tokens=False).ids if arm=='bpe' else tokenizer.call('bpe',text=row['text']);encoding+=time.perf_counter()-t;t=time.perf_counter()
    samples.append(dict(ids=np.array([bucket('bpe',i) for i in ids],np.int32),suffix=[]));bytecount+=4*len(ids)
   else:
    r=tokenizer.call('encode',text=row['text'],fold=True);encoding+=time.perf_counter()-t;analysis+=r['analysis_seconds'];representation+=r['representation_seconds'];bytecount+=r['bytes'];t=time.perf_counter()
    bb=base_unwire(bytes.fromhex(r['wire'])) if which=='space' else unwire(bytes.fromhex(r['wire']));samples.append(feature(bb,sem)[0])
   prep+=time.perf_counter()-t
  t=time.perf_counter();batch=make_batch(samples,list(range(14)));prep+=time.perf_counter()-t;t=time.perf_counter();prob=model.forward(batch);model_seconds=time.perf_counter()-t;total=time.perf_counter()-start
  error=float(np.max(np.abs(prob-np.array(expected))));assert error<1e-5,(arm,error)
  host=memory();child=None if arm=='bpe' else memory(tokenizer.p.pid)
  timings.append(dict(repeat=repeat,encoding_seconds=encoding,p82_analysis_seconds=analysis,representation_seconds=representation,feature_tensor_seconds=prep,model_seconds=model_seconds,total_seconds=total,positions=sum(len(s['ids']) for s in samples),serialized_bytes=bytecount,probability_max_error=error,host=host,native=child,rss_sum_mib=host['rss_mib']+(child['rss_mib'] if child else 0)))
 if arm!='bpe':tokenizer.close()
 write(BASE/'results'/f'benchmark-{arm}-{seed}.json',dict(arm=arm,seed=seed,model_load_seconds=model_load,tokenizer_load_seconds=load,timings=timings,os_file_cache_flushed=False,scope='Same 14 development comments, fresh process for each arm/seed. Python/NumPy classifier for all, no optimizer state during inference. P84 and P85 lazily open P82 on first encode. Report loading+first total separately. RSS sums may double-count shared pages. Python start and shared NumPy imports excluded.'))
 print('BENCHMARK',arm,seed,round(timings[0]['total_seconds'],5),round(timings[-1]['total_seconds'],5),flush=True)
def run():
 arms=['bpe','bpe_rust','space','fused_sum','fused_proj']
 for j,seed in enumerate(SEEDS):
  for arm in arms[j:]+arms[:j]:subprocess.run([sys.executable,'-B','-X','utf8',__file__,arm,str(seed)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
if __name__=='__main__':
 if len(sys.argv)>1:worker(sys.argv[1],int(sys.argv[2]))
 else:run()