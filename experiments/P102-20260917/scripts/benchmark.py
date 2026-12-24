from model_reuse import *
from memory import memory

def worker(arm,seed):
 rows=read(P80/'data/task-eval.json')[:14];which='bpe' if arm in ['bpe','bpe_rust'] else 'fused_sum';parent=P83 if which=='bpe' else P85
 expected=read(parent/'results'/f'neural-{seed}.json')['probabilities'][which+'_matched'][:14];sem=np.frombuffer((P83/'data/semantic-u16.bin').read_bytes(),dtype='<u2');start=time.perf_counter();model=load_model(which,seed);model_load=time.perf_counter()-start;start=time.perf_counter()
 if arm=='bpe':
  from tokenizers import Tokenizer
  tokenizer=Tokenizer.from_file(str(ROOT/'results_architecture_p56/bpe32k.json'))
 else:
  tokenizer=Native(str(P100/'bin/fast.exe') if arm=='baseline' else arm+'.exe');assert tokenizer.call('bpe',text='')==[]
 load=time.perf_counter()-start;timings=[]
 for repeat in range(21):
  if arm not in ['bpe','bpe_rust']:tokenizer.call('reset_profile')
  samples=[];start=time.perf_counter();encoding=prep=analysis=representation=0.;bytecount=0
  for row in rows:
   t=time.perf_counter()
   if which=='bpe':
    ids=tokenizer.encode(row['text'],add_special_tokens=False).ids if arm=='bpe' else tokenizer.call('bpe',text=row['text']);encoding+=time.perf_counter()-t;t=time.perf_counter();samples.append(dict(ids=np.array([bucket('bpe',i) for i in ids],np.int32),suffix=[]));bytecount+=4*len(ids)
   else:
    r=tokenizer.call('encode',text=row['text']);encoding+=time.perf_counter()-t;analysis+=r['analysis_seconds'];representation+=r['representation_seconds'];bytecount+=r['bytes'];t=time.perf_counter();samples.append(feature(unwire(bytes.fromhex(r['wire'])),sem)[0])
   prep+=time.perf_counter()-t
  t=time.perf_counter();batch=make_batch(samples,list(range(14)));prep+=time.perf_counter()-t;t=time.perf_counter();prob=model.forward(batch);model_seconds=time.perf_counter()-t;total=time.perf_counter()-start
  error=float(np.max(np.abs(prob-np.array(expected))));assert error<1e-5,(arm,error)
  host=memory();child=None if arm=='bpe' else memory(tokenizer.p.pid)
  timings.append(dict(repeat=repeat,encoding_seconds=encoding,p82_analysis_seconds=analysis,representation_seconds=representation,feature_tensor_seconds=prep,model_seconds=model_seconds,total_seconds=total,positions=sum(len(s['ids']) for s in samples),serialized_bytes=bytecount,probability_max_error=error,host=host,native=child,rss_sum_mib=host['rss_mib']+(child['rss_mib'] if child else 0),stats=tokenizer.call('stats') if arm not in ['bpe','bpe_rust'] else None))
 if arm!='bpe':tokenizer.close()
 write(BASE/'results'/f'benchmark-{arm}-{seed}.json',dict(arm=arm,seed=seed,model_load_seconds=model_load,tokenizer_load_seconds=load,timings=timings,os_file_cache_flushed=False,scope='Same 14 development comments, fresh process for each arm/seed; first + 20 warm; report first 3 and last 6 separately. Shared Python/NumPy startup excluded. P82 lazy load occurs in first encode. RSS sums can double-count shared pages.'))
 print('BENCHMARK',arm,seed,round(timings[0]['total_seconds'],5),round(timings[-1]['total_seconds'],5),flush=True)

def run():
 arms=['baseline','fast','bpe']
 for j,seed in enumerate([8301,8302,8303]):
  for arm in arms[j:]+arms[:j]:subprocess.run([sys.executable,'-B','-X','utf8',__file__,arm,str(seed)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
if __name__=='__main__':
 if len(sys.argv)>1:worker(sys.argv[1],int(sys.argv[2]))
 else:run()