"""Small NumPy attention classifier; ordered local suffix encoder.
This is a classification experiment, not a generative LLM or KV-cache benchmark.
"""
from common import *
import numpy as np,math,collections
D=24; BUCKETS=8192; BATCH=16; FIXED_STEPS=1000; LR=.003; SEEDS=[8301,8302,8303]
ARMS=["fused_sum","fused_proj"]
ALL_ARMS=["bpe","space","fused_sum","fused_proj"]
def bucket(namespace,value):
 return 1+int.from_bytes(hashlib.blake2b((namespace+":"+str(value)).encode(),digest_size=8).digest(),"little")%(BUCKETS-1)
def feature(bb,sem):
 units=[];suffix=[];prefix=[];fused=[];keys=[]
 for b in bb:
  tag=b[0];value=b[1][0] if tag==2 else b[1];ns="bpe" if tag==0 else "physical"
  units.append(bucket(ns,value));prefix.append(b[2] if tag in [1,3] else 0);fused.append(tag==3);keys.append((ns,value))
  if tag in [2,3]:
   xs=b[1] if tag==2 else b[3]
   suffix.append((len(units)-1,np.array([bucket("physical",i) for i in xs],np.int32),np.array([sem[i] for i in xs],np.int32)))
   keys.extend(("physical",i) for i in xs)
 return dict(ids=np.asarray(units,np.int32),suffix=suffix,prefix=np.asarray(prefix,np.int32),fused=np.asarray(fused,bool)),keys

def load_data():
 cache=prepared();task=read(P80/"data/task-train.json")+read(P80/"data/task-eval.json")
 sem=np.frombuffer((P83/"data/semantic-u16.bin").read_bytes(),dtype="<u2");samples={a:[] for a in ALL_ARMS};keys={a:set() for a in ALL_ARMS}
 for row in task:
  c=cache[row["id"]]
  for arm in ALL_ARMS:
   if arm=="bpe":sample=dict(ids=np.asarray([bucket("bpe",i) for i in c["bpe"]],np.int32),suffix=[]);kk=[("bpe",i) for i in c["bpe"]]
   else:sample,kk=feature(c['space'] if arm=='space' else fuse(c['space']),sem)
   assert len(sample['ids']);samples[arm].append(sample);keys[arm].update(kk)
 meta=dict(labels=np.array([r['label'] for r in task],np.float32),task=task,morphemes=read(P83/'data/semantic-registry.json')['semantic_count']+1,
 collision_summary={a:dict(distinct_keys_including_local_atoms=len(keys[a]),occupied_buckets=len({bucket(n,v) for n,v in keys[a]})) for a in ALL_ARMS})
 return samples,meta

def make_batch(samples,indices):
 rows=[samples[int(i)] for i in indices];lengths=np.asarray([len(r["ids"]) for r in rows],dtype=np.int32)
 n=len(rows);L=int(max(lengths));ids=np.zeros((n,L),np.int32);mask=np.arange(L)[None,:]<lengths[:,None]
 ss=[];prefix=np.zeros((n,L),np.int32);fused=np.zeros((n,L),bool)
 for j,row in enumerate(rows):
  ids[j,:lengths[j]]=row["ids"]
  prefix[j,:lengths[j]]=row.get("prefix",0)
  fused[j,:lengths[j]]=row.get("fused",False)
  ss.extend((j,pos,a,m) for pos,a,m in row["suffix"])
 if ss:
  maxatoms=max(len(a) for _,_,a,_ in ss);atoms=np.zeros((len(ss),maxatoms),np.int32);morph=atoms.copy()
  sl=np.array([len(a) for _,_,a,_ in ss],np.int32);loc=np.asarray([(j,p) for j,p,_,_ in ss],np.int32)
  for j,(_,_,a,m) in enumerate(ss):atoms[j,:len(a)]=a;morph[j,:len(m)]=m
 else:atoms=np.zeros((0,0),np.int32);morph=atoms.copy();sl=np.zeros(0,np.int32);loc=np.zeros((0,2),np.int32)
 return dict(fused=fused,prefix=prefix,ids=ids,mask=mask,lengths=lengths,atoms=atoms,morph=morph,sl=sl,loc=loc)
class Model:
 def __init__(self,seed,structured,morphemes,dimension=D,buckets=BUCKETS,dtype=np.float32,prefix=False,fusion=None):
  self.fusion=fusion;self.prefix=prefix;self.structured=structured;self.d=dimension;self.dtype=dtype;r=np.random.default_rng(seed);d=dimension
  def normal(shape,scale):return r.normal(0,scale,shape).astype(dtype)
  self.p={"E":normal((buckets,d),.08),"Q":normal((d,d),1/math.sqrt(d)),"K":normal((d,d),1/math.sqrt(d)),
   "V":normal((d,d),1/math.sqrt(d)),"O":normal((d,d),1/math.sqrt(d)),"w":normal((d,),.1),"b":np.zeros((),dtype)}
  if structured:self.p.update(S=normal((morphemes,d),.05),C=normal((d,d),.1/math.sqrt(d)),c=np.zeros((d,),dtype))
  if prefix:self.p["P"]=normal((d,),.05)
  if fusion=="proj":self.p.update(R=np.eye(d,dtype=dtype)/math.sqrt(2),T=np.eye(d,dtype=dtype)/math.sqrt(2),f=np.zeros(d,dtype))
  self.first={k:np.zeros_like(v) for k,v in self.p.items()};self.second={k:np.zeros_like(v) for k,v in self.p.items()};self.step=0
 def forward(self,batch,labels=None,grad=False):
  p=self.p;d=self.d;ids=batch["ids"];mask=batch["mask"];lengths=batch["lengths"];N,L=ids.shape
  x=p["E"][ids].copy();loc=batch["loc"];hist=[];atoms=batch["atoms"];morph=batch["morph"];sl=batch["sl"]
  fi=np.zeros(0,np.int32);root_x=word_h=None
  if self.structured and len(loc):
   h=np.zeros((len(loc),d),self.dtype)
   for k in range(atoms.shape[1]):
    active=np.where(sl>k)[0];old=h[active].copy()
    h[active]=np.tanh(p["E"][atoms[active,k]]+p["S"][morph[active,k]]+old@p["C"]+p["c"])
    hist.append((active,old,h[active].copy()))
   x[loc[:,0],loc[:,1]]=h
   if self.fusion:
    fi=np.where(batch['fused'][loc[:,0],loc[:,1]])[0]
    root_x=p['E'][ids[loc[fi,0],loc[fi,1]]]
    if self.fusion=='sum':word_h=(root_x+h[fi])/math.sqrt(2)
    else:word_h=np.tanh(root_x@p['R']+h[fi]@p['T']+p['f'])
    x[loc[fi,0],loc[fi,1]]=word_h
  if self.prefix:x+=batch["prefix"][:,:,None]*p["P"]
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
  if self.prefix:g["P"]=(dx*batch["prefix"][:,:,None]).sum(axis=(0,1))
  base_mask=mask.copy()
  if self.structured and len(loc):
   dh=dx[loc[:,0],loc[:,1]].copy();base_mask[loc[:,0],loc[:,1]]=False
   if len(fi):
    incoming=dh[fi].copy()
    if self.fusion=='sum':root_grad=incoming/math.sqrt(2);dh[fi]=incoming/math.sqrt(2)
    else:
     dt=incoming*(1-word_h*word_h);g['R']=root_x.T@dt
     # Reconstruct suffix hidden states before root/suffix fusion.
     final_suffix=np.zeros((len(loc),d),self.dtype)
     for active,_,current in hist:final_suffix[active]=current
     g['T']=final_suffix[fi].T@dt;g['f']=dt.sum(axis=0);root_grad=dt@p['R'].T;dh[fi]=dt@p['T'].T
    np.add.at(g['E'],ids[loc[fi,0],loc[fi,1]],root_grad)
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
def macs(samples,indices,structured,fusion=None):
 rows=[samples[int(i)] for i in indices];N=len(rows);L=max(len(r["ids"]) for r in rows);d=D
 # Forward + backward dense matrix multiplies, including padding. Excludes Adam,
 # embeddings/scatter, nonlinearities, softmax and tokenization; actual wall time reported separately.
 dense=N*(4*L*d*d+2*L*L*d+d)*3
 local=sum(len(a) for r in rows for _,a,_ in r["suffix"])*d*d*3 if structured else 0
 extra=sum(int(np.sum(r.get("fused",False))) for r in rows)*2*d*d*3 if fusion=="proj" else 0
 return dense+local+extra
def predict(model,samples,indices):
 probs=[];seconds=0
 for at in range(0,len(indices),BATCH):
  ix=indices[at:at+BATCH];batch=make_batch(samples,ix);start=time.perf_counter();p=model.forward(batch);seconds+=time.perf_counter()-start
  probs.extend(p.tolist())
 return np.asarray(probs),seconds
def gradient_check(fusion):
 m=Model(1,True,8,dimension=4,buckets=16,dtype=np.float64,prefix=True,fusion=fusion)
 samples=[dict(ids=np.array([2,8,4]),suffix=[(1,np.array([3,5]),np.array([2,4]))]),dict(ids=np.array([6,7]),suffix=[(1,np.array([7]),np.array([3]))])]
 samples[0]["fused"]=np.array([False,True,False]);samples[0]["prefix"]=np.array([0,1,0]);samples[1]["prefix"]=np.array([1,0])
 b=make_batch(samples,[0,1]);y=np.array([0.,1.]);loss,_,g=m.forward(b,y,True);worst=0.;tested=0
 for key,param in m.p.items():
  choices=list(np.ndindex(param.shape)) if param.shape else [()]
  rng=np.random.default_rng(83);rng.shuffle(choices)
  if key=="E":choices=[(i,j) for i in [2,3,4,5,6,7,8] for j in range(4)]
  for ix in choices[:32]:
   old=param[ix].copy();eps=1e-5;param[ix]=old+eps;plus=m.forward(b,y)[0];param[ix]=old-eps;minus=m.forward(b,y)[0];param[ix]=old
   numeric=(plus-minus)/(2*eps);error=abs(numeric-g[key][ix]);worst=max(worst,float(error));tested+=1
   assert error<2e-7,(key,ix,numeric,g[key][ix])
 # Padding and batch composition must not affect one document's probability.
 single=make_batch(samples,[1]);assert abs(m.forward(single)[0]-m.forward(b)[1])<1e-10
 for _ in range(80):_,_,g=m.forward(b,y,True);m.update(g)
 final=m.forward(b,y)[0];assert final<loss*.5,(loss,final)
 return dict(status="PASS",fusion=fusion,coordinates=tested,max_absolute_gradient_error=worst,initial_loss=loss,final_loss=final,padding_invariant=True)
if __name__=="__main__":
 checks=[gradient_check(f) for f in ['sum','proj']];write(BASE/'results/gradient-check.json',dict(status='PASS',checks=checks));print(checks,flush=True)
