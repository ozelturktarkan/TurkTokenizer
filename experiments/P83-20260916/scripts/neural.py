"""Small NumPy attention classifier; ordered local suffix encoder.
This is a classification experiment, not a generative LLM or KV-cache benchmark.
"""
from common import *
import numpy as np,math,collections
D=24; BUCKETS=8192; BATCH=16; FIXED_STEPS=1000; LR=.003; SEEDS=[8301,8302,8303]
ARMS=["bpe","p82","opaque","structured"]
def bucket(namespace,value):
 return 1+int.from_bytes(hashlib.blake2b((namespace+":"+str(value)).encode(),digest_size=8).digest(),"little")%(BUCKETS-1)
def load_data():
 docs=read(P82/"fixtures/corpus.json");byid={d["id"]:d for d in docs}
 task=read(P80/"data/task-train.json")+read(P80/"data/task-eval.json")
 cache=read(P80/"data/verified-task-ids.json")["bpe32k"]
 kinds=(BASE/"data/kinds.bin").read_bytes();sem=np.frombuffer((BASE/"data/semantic-u16.bin").read_bytes(),dtype="<u2")
 samples={a:[] for a in ARMS};registry=read(BASE/"data/semantic-registry.json")
 unique={a:set() for a in ARMS}; hashed={a:set() for a in ARMS}
 for row in task:
  physical=byid[row["id"]]["expected"];bb=blocks(physical,kinds)
  for arm in ARMS:
   units=[];suffix=[]
   if arm=="bpe":units=[bucket("bpe",i) for i in cache[row["id"]]["ids"]];keys=[("bpe",i) for i in cache[row["id"]]["ids"]]
   elif arm=="p82":units=[bucket("physical",i) for i in physical];keys=[("physical",i) for i in physical]
   else:
    keys=[]
    for b in bb:
     is_affix=kinds[b[0]]==2
     if is_affix and arm=="opaque":
      value=packet(b).hex();units.append(bucket("template",value));keys.append(("template",value))
     else:
      units.append(bucket("physical",b[0]));keys.append(("physical",b[0]))
      if is_affix:
       suffix.append((len(units)-1,np.array([bucket("physical",i) for i in b],dtype=np.int32),np.array([sem[i] for i in b],dtype=np.int32)))
   assert units
   samples[arm].append(dict(ids=np.asarray(units,dtype=np.int32),suffix=suffix))
   unique[arm].update(keys);hashed[arm].update(units)
 meta=dict(labels=np.array([r["label"] for r in task],dtype=np.float32),task=task,morphemes=len(registry["pairs"])+1,
           collision_summary={a:dict(distinct_base_keys=len(unique[a]),occupied_base_buckets=len(hashed[a])) for a in ARMS})
 return samples,meta
def make_batch(samples,indices):
 rows=[samples[int(i)] for i in indices];lengths=np.asarray([len(r["ids"]) for r in rows],dtype=np.int32)
 n=len(rows);L=int(max(lengths));ids=np.zeros((n,L),np.int32);mask=np.arange(L)[None,:]<lengths[:,None]
 ss=[]
 for j,row in enumerate(rows):
  ids[j,:lengths[j]]=row["ids"]
  ss.extend((j,pos,a,m) for pos,a,m in row["suffix"])
 if ss:
  maxatoms=max(len(a) for _,_,a,_ in ss);atoms=np.zeros((len(ss),maxatoms),np.int32);morph=atoms.copy()
  sl=np.array([len(a) for _,_,a,_ in ss],np.int32);loc=np.asarray([(j,p) for j,p,_,_ in ss],np.int32)
  for j,(_,_,a,m) in enumerate(ss):atoms[j,:len(a)]=a;morph[j,:len(m)]=m
 else:atoms=np.zeros((0,0),np.int32);morph=atoms.copy();sl=np.zeros(0,np.int32);loc=np.zeros((0,2),np.int32)
 return dict(ids=ids,mask=mask,lengths=lengths,atoms=atoms,morph=morph,sl=sl,loc=loc)
class Model:
 def __init__(self,seed,structured,morphemes,dimension=D,buckets=BUCKETS,dtype=np.float32):
  self.structured=structured;self.d=dimension;self.dtype=dtype;r=np.random.default_rng(seed);d=dimension
  def normal(shape,scale):return r.normal(0,scale,shape).astype(dtype)
  self.p={"E":normal((buckets,d),.08),"Q":normal((d,d),1/math.sqrt(d)),"K":normal((d,d),1/math.sqrt(d)),
   "V":normal((d,d),1/math.sqrt(d)),"O":normal((d,d),1/math.sqrt(d)),"w":normal((d,),.1),"b":np.zeros((),dtype)}
  if structured:self.p.update(S=normal((morphemes,d),.05),C=normal((d,d),.1/math.sqrt(d)),c=np.zeros((d,),dtype))
  self.first={k:np.zeros_like(v) for k,v in self.p.items()};self.second={k:np.zeros_like(v) for k,v in self.p.items()};self.step=0
 def forward(self,batch,labels=None,grad=False):
  p=self.p;d=self.d;ids=batch["ids"];mask=batch["mask"];lengths=batch["lengths"];N,L=ids.shape
  x=p["E"][ids].copy();loc=batch["loc"];hist=[];atoms=batch["atoms"];morph=batch["morph"];sl=batch["sl"]
  if self.structured and len(loc):
   h=np.zeros((len(loc),d),self.dtype)
   for k in range(atoms.shape[1]):
    active=np.where(sl>k)[0];old=h[active].copy()
    h[active]=np.tanh(p["E"][atoms[active,k]]+p["S"][morph[active,k]]+old@p["C"]+p["c"])
    hist.append((active,old,h[active].copy()))
   x[loc[:,0],loc[:,1]]=h
  pos=np.arange(L)[:,None]/(10000**(2*(np.arange(d)//2)/d))[None,:]
  pos=np.where((np.arange(d)%2)[None,:]==0,np.sin(pos),np.cos(pos)).astype(self.dtype)*.05
  x=(x+pos[None,:,:])*mask[:,:,None]
  q=x@p["Q"];k=x@p["K"];v=x@p["V"];scores=q@k.transpose(0,2,1)/math.sqrt(d)
  scores=np.where(mask[:,None,:],scores,-1e9);scores-=scores.max(axis=-1,keepdims=True)
  a=np.exp(scores);a/=a.sum(axis=-1,keepdims=True)
  y=a@v;h=np.tanh(x+y@p["O"])*mask[:,:,None]
  pool=h.sum(axis=1)/lengths[:,None];logit=pool@p["w"]+p["b"];prob=1/(1+np.exp(-np.clip(logit,-40,40)))
  if labels is None:return prob
  loss=float(np.mean(np.logaddexp(0,logit)-labels*logit))
  if not grad:return loss,prob
  g={key:np.zeros_like(value) for key,value in p.items()};delta=(prob-labels)/N
  g["w"]=pool.T@delta;g["b"]=np.asarray(delta.sum(),dtype=self.dtype)
  dz=(delta[:,None,None]*p["w"][None,None,:]/lengths[:,None,None])*(1-h*h)*mask[:,:,None]
  g["O"]=y.reshape(-1,d).T@dz.reshape(-1,d)
  dy=dz@p["O"].T;da=dy@v.transpose(0,2,1);dv=a.transpose(0,2,1)@dy
  ds=a*(da-(da*a).sum(axis=-1,keepdims=True))/math.sqrt(d)
  dq=ds@k;dk=ds.transpose(0,2,1)@q
  flat=x.reshape(-1,d);g["Q"]=flat.T@dq.reshape(-1,d);g["K"]=flat.T@dk.reshape(-1,d);g["V"]=flat.T@dv.reshape(-1,d)
  dx=(dz+dq@p["Q"].T+dk@p["K"].T+dv@p["V"].T)*mask[:,:,None]
  base_mask=mask.copy()
  if self.structured and len(loc):
   dh=dx[loc[:,0],loc[:,1]].copy();base_mask[loc[:,0],loc[:,1]]=False
   for j in reversed(range(len(hist))):
    active,prev,current=hist[j];dt=dh[active]*(1-current*current)
    np.add.at(g["E"],atoms[active,j],dt);np.add.at(g["S"],morph[active,j],dt)
    g["C"]+=prev.T@dt;g["c"]+=dt.sum(axis=0);dh[active]=dt@p["C"].T
  np.add.at(g["E"],ids[base_mask],dx[base_mask])
  return loss,prob,g
 def update(self,g):
  self.step+=1;norm=math.sqrt(sum(float(np.sum(v.astype(np.float64)**2)) for v in g.values()));clip=min(1.,5/max(norm,1e-12))
  for k,p in self.p.items():
   v=g[k]*clip;self.first[k]*=.9;self.first[k]+=.1*v;self.second[k]*=.999;self.second[k]+=.001*v*v
   p-=LR*(self.first[k]/(1-.9**self.step))/(np.sqrt(self.second[k]/(1-.999**self.step))+1e-8)
 def parameters(self):return sum(v.size for v in self.p.values())
def metrics(y,p,weights=None):
 pred=p>=.5;weights=np.ones(len(y)) if weights is None else weights
 cm=np.array([[weights[(y==i)&(pred==j)].sum() for j in [0,1]] for i in [0,1]])
 f1=[2*cm[i,i]/max(1,cm[i].sum()+cm[:,i].sum()) for i in [0,1]]
 return dict(macro_f1=float(np.mean(f1)),accuracy=float(np.trace(cm)/cm.sum()),log_loss=float(np.average(-y*np.log(np.clip(p,1e-7,1))- (1-y)*np.log(np.clip(1-p,1e-7,1)),weights=weights)),confusion=cm.tolist())
def schedule(seed,task,steps=20000):
 rng=np.random.default_rng(seed);out=[]
 while len(out)<steps:
  perm=rng.permutation(1600);epoch=[]
  for at in range(0,1600,256):
   pool=sorted(perm[at:at+256],key=lambda i:len(task[int(i)]["text"]))
   epoch.extend(np.asarray(pool[j:j+BATCH],np.int32) for j in range(0,len(pool),BATCH))
  rng.shuffle(epoch);out.extend(epoch)
 return out[:steps]
def macs(samples,indices,structured):
 rows=[samples[int(i)] for i in indices];N=len(rows);L=max(len(r["ids"]) for r in rows);d=D
 # Forward + backward dense matrix multiplies, including padding. Excludes Adam,
 # embeddings/scatter, nonlinearities, softmax and tokenization; actual wall time reported separately.
 dense=N*(4*L*d*d+2*L*L*d+d)*3
 local=sum(len(a) for r in rows for _,a,_ in r["suffix"])*d*d*3 if structured else 0
 return dense+local
def predict(model,samples,indices):
 probs=[];seconds=0
 for at in range(0,len(indices),BATCH):
  ix=indices[at:at+BATCH];batch=make_batch(samples,ix);start=time.perf_counter();p=model.forward(batch);seconds+=time.perf_counter()-start
  probs.extend(p.tolist())
 return np.asarray(probs),seconds
def gradient_check():
 m=Model(1,True,8,dimension=4,buckets=16,dtype=np.float64)
 samples=[dict(ids=np.array([2,3,4]),suffix=[(1,np.array([3,5]),np.array([2,4]))]),dict(ids=np.array([6,7]),suffix=[(1,np.array([7]),np.array([3]))])]
 b=make_batch(samples,[0,1]);y=np.array([0.,1.]);loss,_,g=m.forward(b,y,True);worst=0.;tested=0
 for key,param in m.p.items():
  choices=list(np.ndindex(param.shape)) if param.shape else [()]
  rng=np.random.default_rng(83);rng.shuffle(choices)
  if key=="E":choices=[(i,j) for i in [2,3,4,5,6,7] for j in range(4)]
  for ix in choices[:24]:
   old=param[ix].copy();eps=1e-5;param[ix]=old+eps;plus=m.forward(b,y)[0];param[ix]=old-eps;minus=m.forward(b,y)[0];param[ix]=old
   numeric=(plus-minus)/(2*eps);error=abs(numeric-g[key][ix]);worst=max(worst,float(error));tested+=1
   assert error<2e-7,(key,ix,numeric,g[key][ix])
 # Padding and batch composition must not affect one document's probability.
 single=make_batch(samples,[1]);assert abs(m.forward(single)[0]-m.forward(b)[1])<1e-10
 for _ in range(80):_,_,g=m.forward(b,y,True);m.update(g)
 final=m.forward(b,y)[0];assert final<loss*.5,(loss,final)
 return dict(status="PASS",coordinates=tested,max_absolute_gradient_error=worst,initial_loss=loss,final_loss=final,padding_invariant=True)
if __name__=="__main__":
 print(gradient_check(),flush=True)
 samples,meta=load_data();s=schedule(8301,meta["task"],20)
 model=Model(8301,True,meta["morphemes"]);t=time.perf_counter()
 for ix in s[:10]:
  batch=make_batch(samples["structured"],ix);l,p,g=model.forward(batch,meta["labels"][ix],True);model.update(g)
 print("10 TRAIN PILOT STEPS",time.perf_counter()-t,"loss",l,"parameters",model.parameters(),flush=True)
