from neural import *
import ctypes
def memory():
 class PMC(ctypes.Structure):
  _fields_=[("cb",ctypes.c_ulong),("PageFaultCount",ctypes.c_ulong),("PeakWorkingSetSize",ctypes.c_size_t),("WorkingSetSize",ctypes.c_size_t),("QuotaPeakPagedPoolUsage",ctypes.c_size_t),("QuotaPagedPoolUsage",ctypes.c_size_t),("QuotaPeakNonPagedPoolUsage",ctypes.c_size_t),("QuotaNonPagedPoolUsage",ctypes.c_size_t),("PagefileUsage",ctypes.c_size_t),("PeakPagefileUsage",ctypes.c_size_t)]
 pm=PMC();pm.cb=ctypes.sizeof(pm);h=ctypes.windll.kernel32.GetCurrentProcess;h.restype=ctypes.c_void_p
 assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(h()),ctypes.byref(pm),pm.cb)
 return dict(rss_mib=pm.WorkingSetSize/2**20,peak_rss_mib=pm.PeakWorkingSetSize/2**20)
def run(seed):
 samples,meta=load_data();y=meta["labels"];sched=schedule(seed,meta["task"]);costs={a:[macs(samples[a],ix,True,a.removeprefix("fused_")) for ix in sched[:FIXED_STEPS]] for a in ARMS}
 budget=read(P83/"results"/f"neural-{seed}.json")["results"]["p82"]["matched"]["budget"];results={};allpred={}
 # Rotate arm order between seeds; evaluation never changes schedule, optimizer or budget.
 order=ARMS[(seed-SEEDS[0])%2:]+ARMS[:(seed-SEEDS[0])%2]
 for arm in order:
  model=Model(seed,True,meta["morphemes"],prefix=True,fusion=arm.removeprefix("fused_"));elapsed=0.;prep=0.;used=0;history=[];fixed=None;started=time.perf_counter()
  for step,ix in enumerate(sched,1):
   cost=macs(samples[arm],ix,True,arm.removeprefix("fused_"))
   if used+cost>budget:break
   t=time.perf_counter();batch=make_batch(samples[arm],ix);prep+=time.perf_counter()-t
   t=time.perf_counter();loss,prob,g=model.forward(batch,y[ix],True);model.update(g);elapsed+=time.perf_counter()-t;used+=cost
   assert math.isfinite(loss)
   if step==1 or step%100==0:
    history.append(dict(step=step,loss=loss,macs=used,train_seconds=elapsed));print("TRAIN",seed,arm,step,round(loss,5),round(elapsed,2),flush=True)
   if step==FIXED_STEPS:
    p,sec=predict(model,samples[arm],list(range(1600,2000)))
    fixed=dict(steps=step,macs=used,train_seconds=elapsed,batch_prepare_seconds=prep,metrics=metrics(y[1600:],p),forward_evaluation_seconds=sec)
    allpred[arm+"_fixed"]=p.tolist()
  assert fixed is not None and model.step>=FIXED_STEPS,(arm,model.step)
  p,sec=predict(model,samples[arm],list(range(1600,2000)));allpred[arm+"_matched"]=p.tolist()
  trainp,_=predict(model,samples[arm],list(range(1600)));stats=metrics(y[:1600],trainp)
  # Warm inference: three runs, same 14 evaluation documents, full sequence/no truncation.
  latency=[]
  for _ in range(3):
   t=time.perf_counter();small=make_batch(samples[arm],list(range(1600,1614)));prepare_s=time.perf_counter()-t
   t=time.perf_counter();model.forward(small);latency.append(dict(prepare_seconds=prepare_s,forward_seconds=time.perf_counter()-t))
  np.savez_compressed(BASE/"models"/f"{arm}-{seed}.npz",**model.p)
  with np.load(BASE/"models"/f"{arm}-{seed}.npz") as saved:
   assert all(np.array_equal(model.p[k],saved[k]) for k in model.p)
  results[arm]=dict(fixed=fixed,matched=dict(steps=model.step,macs=used,budget=budget,budget_fraction=used/budget,train_seconds=elapsed,batch_prepare_seconds=prep,metrics=metrics(y[1600:],p),forward_evaluation_seconds=sec,train_metrics=stats),
                   parameters=model.parameters(),weight_bytes=sum(v.nbytes for v in model.p.values()),latency_14=latency,history=history,memory=memory(),model_sha256=sha(BASE/"models"/f"{arm}-{seed}.npz"))
  print("RESULT",seed,arm,json.dumps(results[arm]["matched"]),flush=True)
 write(BASE/"results"/f"neural-{seed}.json",dict(seed=seed,results=results,collision_summary=meta["collision_summary"],order=order,labels=y[1600:].tolist(),ids=[r["id"] for r in meta["task"][1600:]],probabilities=allpred))
if __name__=="__main__":run(int(sys.argv[1]))
