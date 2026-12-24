from neural import *
from benchmark import memory
def from_wire(encoded,kinds,sem,arm):
 data=bytes.fromhex(encoded);assert data[:8]==b"P83TPL1\0";at=8
 def number():
  nonlocal at
  v=shift=0
  while True:
   x=data[at];at+=1;v|=(x&127)<<shift
   if x<128:return v
   shift+=7
 count=number();units=[];suffix=[]
 for _ in range(count):
  tag=data[at];at+=1
  if tag==0:units.append(bucket("physical",number()))
  else:
   assert tag==1;n=number();b=unpacket(data[at:at+n]);at+=n
   units.append(bucket("physical",b[0]))
   suffix.append((len(units)-1,np.array([bucket("physical",i) for i in b],np.int32),np.array([sem[i] for i in b],np.int32)))
 assert at==len(data)
 return dict(ids=np.array(units,np.int32),suffix=suffix)
def worker(arm,seed):
 rows=read(P80/"data/task-eval.json")[:14];r=read(BASE/"results"/f"neural-{seed}.json")
 sem=np.frombuffer((BASE/"data/semantic-u16.bin").read_bytes(),dtype="<u2");kinds=(BASE/"data/kinds.bin").read_bytes()
 model=Model(seed,arm=="structured",read(BASE/"data/semantic-registry.json")["semantic_count"]+1)
 start=time.perf_counter()
 with np.load(BASE/"models"/f"{arm}-{seed}.npz") as weights:
  for k in model.p:model.p[k][...]=weights[k]
 if arm=="bpe":
  from tokenizers import Tokenizer
  tokenizer=Tokenizer.from_file(str(ROOT/"results_architecture_p56/bpe32k.json"))
 else:
  tokenizer=Native();tokenizer.call("decode",wire=wire([],kinds).hex())
 load=time.perf_counter()-start
 timings=[]
 for repeat in range(3):
  samples=[];start=time.perf_counter();encoding=prepare=0
  for d in rows:
   t=time.perf_counter()
   if arm=="bpe":
    ids=tokenizer.encode(d["text"],add_special_tokens=False).ids;encoding+=time.perf_counter()-t;t=time.perf_counter()
    samples.append(dict(ids=np.array([bucket("bpe",i) for i in ids],np.int32),suffix=[]))
   else:
    response=tokenizer.call("encode",text=d["text"]);encoding+=time.perf_counter()-t;t=time.perf_counter()
    samples.append(from_wire(response["wire"],kinds,sem,arm))
   prepare+=time.perf_counter()-t
  t=time.perf_counter();batch=make_batch(samples,list(range(14)));prepare+=time.perf_counter()-t;t=time.perf_counter()
  probabilities=model.forward(batch);forward=time.perf_counter()-t;total=time.perf_counter()-start
  error=float(np.max(np.abs(probabilities-np.array(r["probabilities"][arm+"_matched"][:14]))));assert error<1e-5,error
  host=memory();child=memory(tokenizer.p.pid) if arm=="structured" else None
  timings.append(dict(repeat=repeat,encoding_seconds=encoding,feature_and_tensor_seconds=prepare,model_seconds=forward,total_seconds=total,positions=sum(len(s["ids"]) for s in samples),probability_max_difference=error,host_memory=host,native_memory=child,rss_sum_mib=host["rss_mib"]+(child["rss_mib"] if child else 0)))
 if arm=="structured":tokenizer.close()
 write(BASE/"results"/f"e2e-{arm}-{seed}.json",dict(arm=arm,seed=seed,load_after_python_imports_seconds=load,timings=timings,scope="Research classification pipeline: Python/NumPy model for both arms; structured additionally uses standalone Rust P83. Sums of RSS may double-count shared pages; not GPU or production LLM deployment."))
 print("E2E",arm,seed,timings[0]["total_seconds"],timings[0]["rss_sum_mib"],flush=True)
if __name__=="__main__":
 if len(sys.argv)>1:worker(sys.argv[1],int(sys.argv[2]))
 else:
  for j,seed in enumerate(SEEDS):
   order=["bpe","structured"] if j%2==0 else ["structured","bpe"]
   for arm in order:subprocess.run([sys.executable,"-B",__file__,arm,str(seed)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
