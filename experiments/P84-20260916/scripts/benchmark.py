from neural import *
import ctypes
class PMC(ctypes.Structure):
 _fields_=[('cb',ctypes.c_ulong),('PageFaultCount',ctypes.c_ulong),('PeakWorkingSetSize',ctypes.c_size_t),('WorkingSetSize',ctypes.c_size_t),('QuotaPeakPagedPoolUsage',ctypes.c_size_t),('QuotaPagedPoolUsage',ctypes.c_size_t),('QuotaPeakNonPagedPoolUsage',ctypes.c_size_t),('QuotaNonPagedPoolUsage',ctypes.c_size_t),('PagefileUsage',ctypes.c_size_t),('PeakPagefileUsage',ctypes.c_size_t)]
def memory(pid=None):
 kernel=ctypes.windll.kernel32;kernel.GetCurrentProcess.restype=ctypes.c_void_p;kernel.OpenProcess.restype=ctypes.c_void_p
 h=kernel.GetCurrentProcess() if pid is None else kernel.OpenProcess(0x1010,False,pid)
 if not h:raise ctypes.WinError()
 pm=PMC();pm.cb=ctypes.sizeof(pm)
 try:
  assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(h),ctypes.byref(pm),pm.cb)
  return dict(rss_mib=pm.WorkingSetSize/2**20,peak_rss_mib=pm.PeakWorkingSetSize/2**20)
 finally:
  if pid is not None:kernel.CloseHandle(ctypes.c_void_p(h))
class Legacy(Native):
 def __init__(self):
  self.p=subprocess.Popen([str(P83/'bin/template.exe'),str(DATA),str(P83/'data/kinds.bin')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
def legacy_feature(hexdata,sem):
 b=bytes.fromhex(hexdata);assert b[:8]==b'P83TPL1\0';at=8;units=[];suffix=[]
 def number():
  nonlocal at
  n=s=0
  while True:
   x=b[at];at+=1;n|=(x&127)<<s
   if x<128:return n
   s+=7
 for _ in range(number()):
  tag=b[at];at+=1
  if tag==0:units.append(bucket('physical',number()))
  else:
   assert tag==1;size=number();xs=expand(b[at:at+size]);at+=size;units.append(bucket('physical',xs[0]))
   suffix.append((len(units)-1,np.array([bucket('physical',i) for i in xs],np.int32),np.array([sem[i] for i in xs],np.int32)))
 assert at==len(b)
 return dict(ids=np.array(units,np.int32),suffix=suffix)
def worker(arm,seed):
 rows=read(P80/'data/task-eval.json')[:14];which='bpe' if arm=='bpe_rust' else arm;resultbase=BASE if which in ARMS else P83
 expected=read(resultbase/'results'/f'neural-{seed}.json')['probabilities'][which+'_matched'][:14]
 sem=np.frombuffer((P83/'data/semantic-u16.bin').read_bytes(),dtype='<u2');semantic_count=read(P83/'data/semantic-registry.json')['semantic_count']+1
 t=time.perf_counter();model=Model(seed,which!='bpe',semantic_count,prefix=which=='space')
 with np.load(resultbase/'models'/f'{which}-{seed}.npz') as z:
  for k in model.p:model.p[k][...]=z[k]
 # Inference does not need optimizer state; remove it for every arm.
 model.first={};model.second={};model_load=time.perf_counter()-t;t=time.perf_counter()
 if arm=='bpe':
  from tokenizers import Tokenizer
  tokenizer=Tokenizer.from_file(str(ROOT/'results_architecture_p56/bpe32k.json'))
 elif arm=='structured':
  tokenizer=Legacy();assert tokenizer.call('decode',wire=b'P83TPL1\0\0'.hex())==''
 else:
  tokenizer=Native();assert tokenizer.call('bpe',text='')==[]
 load=time.perf_counter()-t;timings=[]
 for repeat in range(4):
  samples=[];t0=time.perf_counter();encoding=prep=analysis=packing=0.;bytecount=0
  for row in rows:
   text=row['text'];t=time.perf_counter()
   if which=='bpe':
    ids=tokenizer.encode(text,add_special_tokens=False).ids if arm=='bpe' else tokenizer.call('bpe',text=text)
    encoding+=time.perf_counter()-t;t=time.perf_counter();samples.append(dict(ids=np.array([bucket('bpe',i) for i in ids],np.int32),suffix=[]));bytecount+=4*len(ids)
   else:
    response=tokenizer.call('encode',text=text,fold=arm=='space');encoding+=time.perf_counter()-t
    analysis+=response.get('analysis_seconds',response.get('p82_seconds',0));packing+=response.get('representation_seconds',response.get('pack_seconds',0))
    t=time.perf_counter();bytecount+=response['bytes'] if arm in ARMS else len(response['wire'])//2
    samples.append(legacy_feature(response['wire'],sem) if arm=='structured' else feature(unwire(bytes.fromhex(response['wire'])),sem)[0])
   prep+=time.perf_counter()-t
  t=time.perf_counter();batch=make_batch(samples,list(range(14)));prep+=time.perf_counter()-t;t=time.perf_counter();prob=model.forward(batch);forward=time.perf_counter()-t;elapsed=time.perf_counter()-t0
  error=float(np.max(np.abs(prob-np.array(expected))));assert error<1e-5,(arm,error)
  host=memory();child=None if arm=='bpe' else memory(tokenizer.p.pid)
  timings.append(dict(repeat=repeat,encoding_seconds=encoding,p82_analysis_seconds=analysis,representation_seconds=packing,feature_tensor_seconds=prep,model_seconds=forward,total_seconds=elapsed,positions=sum(len(s['ids']) for s in samples),serialized_bytes=bytecount,probability_max_error=error,host=host,native=child,rss_sum_mib=host['rss_mib']+(child['rss_mib'] if child else 0)))
 if arm!='bpe':tokenizer.close()
 write(BASE/'results'/f'benchmark-{arm}-{seed}.json',dict(arm=arm,seed=seed,model_load_seconds=model_load,tokenizer_load_seconds=load,first_includes_lazy_p82_model_load=True,os_file_cache_flushed=False,timings=timings,scope='Fresh process per arm and seed; same 14 comments; NumPy classifier in Python for all. Frozen P83 structured measured again. BPE is HF Rust library in Python; bpe_rust is new oracle-verified pure Rust implementation with same JSONL transport as P84. RSS sums can double-count shared pages. No optimizer states retained. Python startup/imports excluded.'))
 print('BENCHMARK',arm,seed,round(timings[0]['total_seconds'],5),round(timings[-1]['total_seconds'],5),flush=True)
def run():
 arms=['bpe','bpe_rust','structured','strong','space']
 for j,seed in enumerate(SEEDS):
  for arm in arms[j:]+arms[:j]:subprocess.run([sys.executable,'-B','-X','utf8',__file__,arm,str(seed)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
if __name__=='__main__':
 if len(sys.argv)>1:worker(sys.argv[1],int(sys.argv[2]))
 else:run()