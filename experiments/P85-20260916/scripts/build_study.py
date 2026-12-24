from pathlib import Path
import hashlib
SOURCE=Path('V:/TurkTokenizer/Deneyler/P84-20260916/scripts')
DESTINATION=Path('V:/TurkTokenizer/Deneyler/P85-20260916/scripts')
assert SOURCE.resolve()!=DESTINATION.resolve()
before={name:hashlib.sha256((SOURCE/name).read_bytes()).hexdigest() for name in ['neural.py','train.py']}
def save(name,text):
 target=(DESTINATION/name).resolve();assert target.parent==DESTINATION.resolve()
 with target.open('x',encoding='utf8') as f:f.write(text)
s=(SOURCE/'neural.py').read_text(encoding='utf8')
s=s.replace('ARMS=["strong","space"]','ARMS=["fused_sum","fused_proj"]').replace('ALL_ARMS=["bpe","structured","strong","space"]','ALL_ARMS=["bpe","space","fused_sum","fused_proj"]')
a=s.index('def feature(');b=s.index('def make_batch(',a)
s=s[:a]+'''def feature(bb,sem):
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

''' + s[b:]
s=s.replace('ss=[];prefix=np.zeros((n,L),np.int32)','ss=[];prefix=np.zeros((n,L),np.int32);fused=np.zeros((n,L),bool)')
s=s.replace('prefix[j,:lengths[j]]=row.get("prefix",0)','prefix[j,:lengths[j]]=row.get("prefix",0)\n  fused[j,:lengths[j]]=row.get("fused",False)')
s=s.replace('return dict(prefix=prefix,','return dict(fused=fused,prefix=prefix,')
s=s.replace('dtype=np.float32,prefix=False):','dtype=np.float32,prefix=False,fusion=None):',1).replace('self.prefix=prefix;','self.fusion=fusion;self.prefix=prefix;',1)
s=s.replace('  self.first={','  if fusion=="proj":self.p.update(R=np.eye(d,dtype=dtype)/math.sqrt(2),T=np.eye(d,dtype=dtype)/math.sqrt(2),f=np.zeros(d,dtype))\n  self.first={',1)
s=s.replace('  if self.structured and len(loc):\n   h=','  fi=np.zeros(0,np.int32);root_x=word_h=None\n  if self.structured and len(loc):\n   h=',1)
s=s.replace('   x[loc[:,0],loc[:,1]]=h','''   x[loc[:,0],loc[:,1]]=h
   if self.fusion:
    fi=np.where(batch['fused'][loc[:,0],loc[:,1]])[0]
    root_x=p['E'][ids[loc[fi,0],loc[fi,1]]]
    if self.fusion=='sum':word_h=(root_x+h[fi])/math.sqrt(2)
    else:word_h=np.tanh(root_x@p['R']+h[fi]@p['T']+p['f'])
    x[loc[fi,0],loc[fi,1]]=word_h''',1)
s=s.replace('   for j in reversed(range(len(hist))):','''   if len(fi):
    incoming=dh[fi].copy()
    if self.fusion=='sum':root_grad=incoming/math.sqrt(2);dh[fi]=incoming/math.sqrt(2)
    else:
     dt=incoming*(1-word_h*word_h);g['R']=root_x.T@dt
     # Reconstruct suffix hidden states before root/suffix fusion.
     final_suffix=np.zeros((len(loc),d),self.dtype)
     for active,_,current in hist:final_suffix[active]=current
     g['T']=final_suffix[fi].T@dt;g['f']=dt.sum(axis=0);root_grad=dt@p['R'].T;dh[fi]=dt@p['T'].T
    np.add.at(g['E'],ids[loc[fi,0],loc[fi,1]],root_grad)
   for j in reversed(range(len(hist))):''',1)
s=s.replace('def macs(samples,indices,structured):','def macs(samples,indices,structured,fusion=None):')
s=s.replace(' return dense+local',' extra=sum(int(np.sum(r.get("fused",False))) for r in rows)*2*d*d*3 if fusion=="proj" else 0\n return dense+local+extra')
s=s.replace('def gradient_check():','def gradient_check(fusion):').replace('dtype=np.float64,prefix=True)','dtype=np.float64,prefix=True,fusion=fusion)')
s=s.replace('ids=np.array([2,3,4])','ids=np.array([2,8,4])').replace('samples[0]["prefix"]=np.array([1,0,0])','samples[0]["fused"]=np.array([False,True,False]);samples[0]["prefix"]=np.array([0,1,0])')
s=s.replace('for i in [2,3,4,5,6,7]','for i in [2,3,4,5,6,7,8]').replace('for ix in choices[:24]:','for ix in choices[:32]:')
s=s.replace('dict(status="PASS",coordinates=','dict(status="PASS",fusion=fusion,coordinates=')
s=s[:s.index('if __name__=="__main__":')]+'''if __name__=="__main__":
 checks=[gradient_check(f) for f in ['sum','proj']];write(BASE/'results/gradient-check.json',dict(status='PASS',checks=checks));print(checks,flush=True)
'''
save('neural.py',s)
s=(SOURCE/'train.py').read_text(encoding='utf8')
s=s.replace('costs={a:[macs(samples[a],ix,a!="bpe") for ix in sched[:FIXED_STEPS]] for a in ARMS}','costs={a:[macs(samples[a],ix,True,a.removeprefix("fused_")) for ix in sched[:FIXED_STEPS]] for a in ARMS}')
s=s.replace('Model(seed,True,meta["morphemes"],prefix=arm=="space")','Model(seed,True,meta["morphemes"],prefix=True,fusion=arm.removeprefix("fused_"))').replace('macs(samples[arm],ix,arm!="bpe")','macs(samples[arm],ix,True,arm.removeprefix("fused_"))')
save('train.py',s)
assert before=={name:hashlib.sha256((SOURCE/name).read_bytes()).hexdigest() for name in before}
print('Only P85 sources created; frozen P84 source hashes unchanged')