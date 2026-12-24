import os,sys,json,hashlib,struct,subprocess,math
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];SOURCE=Path("C:/TurkTokenizer")
P70=BASE.parent/"P70-20260915";P71=BASE.parent/"P71-20260915";P72=BASE.parent/"P72-20260915"
RUST=Path("C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe")
sys.dont_write_bytecode=True
os.environ.update(TEMP=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TMPDIR=str(BASE/"tmp"),PYTHONDONTWRITEBYTECODE="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
sys.path[:0]=[str(SOURCE),str(SOURCE/".deps-s06"),str(SOURCE/"training_controls/architecture_p60")]
import bootstrap
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def write(p,obj):
 with Path(p).open("x",encoding="utf8") as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def verify_old():
 counts={}
 for stage,b,key in [("P70",P70,"experiment_files_sha256"),("P71",P71,"files_sha256"),("P72",P72,"files_sha256")]:
  r=read(b/"release-receipt.json")
  for name,h in r[key].items():assert sha(b/name)==h,(stage,name)
  counts[stage]=len(r[key])
 for key,b in [("c_source",SOURCE),("p69",BASE.parent/"P69-20260915")]:
  mapping=read(P70/"source-protection.json")[key]
  for name,h in mapping.items():assert sha(b/name)==h,(key,name)
  counts[key]=len(mapping)
 return counts
def verify_protocol():
 p=read(BASE/"protocol-v1.json")
 for name,h in p["files_sha256"].items():assert sha(BASE/name)==h,name
 assert sha(P71/"data/weights-f32.bin")==p["raw_weights_sha256"]
 return p
def packed(s):
 b=s.encode("utf8");return struct.pack("<I",len(b))+b
def uint(n):return struct.pack("<I",n)
def double(v):return struct.pack("<d",v)
def f32(v):return struct.pack("<f",v)
def identical(a,b,where="root"):
 if isinstance(a,float) and isinstance(b,float):
  if double(a)!=double(b):raise AssertionError((where,a,b,double(a).hex(),double(b).hex()))
 elif type(a) is not type(b):raise AssertionError((where,type(a).__name__,type(b).__name__))
 elif isinstance(a,dict):
  assert a.keys()==b.keys(),(where,a.keys(),b.keys())
  for k in a:identical(a[k],b[k],where+"."+str(k))
 elif isinstance(a,(list,tuple)):
  assert len(a)==len(b),(where,len(a),len(b))
  for i,(x,y)in enumerate(zip(a,b)):identical(x,y,where+"["+str(i)+"]")
 else:assert a==b,(where,a,b)
def flags(path):
 provenance=path.get("name_reading_provenance",{})
 return int(bool(path.get("lexical_structure")))|int(bool(provenance))*2|int(provenance.get("kind")=="INFLECTED_TITLE")*4|int(bool(path.get("parts")))*8
def payload(value,kind):
 if kind=="paths":return struct.pack("<Q",value)
 return uint(len(value))+b"".join(packed(k)+struct.pack("<Q",n) for k,n in value.items())
class Client:
 def __init__(self):
  verify_protocol();self.process=subprocess.Popen([str(BASE/"bin/a23_v1.exe"),str(P71/"data/weights-f32.bin"),str(BASE/"data")],
   cwd=BASE,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=os.environ,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
  self.digest=hashlib.sha256();self.calls=dict(rank=0,rank_vectors=0,gate=0,scored_gate=0)
  assert self.take(8)==b"P73A23v1";self.loaded=self.memory()
 def take(self,n):
  b=self.process.stdout.read(n)
  if len(b)!=n:raise RuntimeError((self.process.poll(),self.process.stderr.read().decode(errors="replace")))
  return b
 def u32(self):return struct.unpack("<I",self.take(4))[0]
 def f64(self):return struct.unpack("<d",self.take(8))[0]
 def text(self):return self.take(self.u32()).decode("utf8")
 def fs(self):
  result={}
  for _ in range(self.u32()):
   key=self.text();value=self.f64();assert key not in result;result[key]=value
  return result
 def memory(self):return dict(zip(("rss_bytes","private_bytes","peak_rss_bytes"),struct.unpack("<QQQ",self.take(24))))
 def checkpoint(self):self.send(uint(7));return self.memory()
 def send(self,b):self.process.stdin.write(b);self.process.stdin.flush();self.digest.update(b)
 def rank(self,words,index,paths,codec=None,forced=None):
  from candidates_p21 import encodable
  buf=uint(3 if forced is not None else 1)+uint(len(words))+uint(index)+uint(bool(codec))+uint(len(paths))+b"".join(packed(w) for w in words)
  for j,p in enumerate(paths):
   root,rp,events,fp=json.loads(p["key"])
   assert (root,rp,events,fp)==(p["root"],p["root_pos"],[list(e) for e in p["events"]],p["final_pos"])
   parts=p.get("parts",[])
   buf+=packed(p["key"])+packed(json.dumps(parts,sort_keys=True,ensure_ascii=False))+uint(bool(codec and encodable(p,codec)))+uint(flags(p))
   buf+=packed(parts[0]["surface"] if parts else "")+packed(p.get("registry_analysis",{}).get("lexeme_id",""))
   if forced is not None:buf+=b"".join(f32(v) for v in forced[j])
  self.send(buf);scores={}
  for _ in range(self.u32()):
   j=self.u32();values=tuple(float(v) for v in struct.unpack("<fff",self.take(12)));scores[paths[j]["key"]]=values
  selected=self.u32();self.calls["rank"]+=1;self.calls["rank_vectors"]+=len(scores)
  if selected==0xffffffff:return None,scores
  score=self.f64();margin=self.f64() if self.u32() else None;probability=self.f64();evidence=self.fs();conflicts=[]
  for _ in range(self.u32()):
   j=self.u32();lexeme=self.text();conflicts.append(dict(key=paths[j]["key"],lexeme_id=lexeme))
  d=dict(path=paths[selected],score=score,margin=margin,model_probability=probability,calibrated_probability=None,candidate_paths=len(scores),
   context_evidence=dict(version="P18-OBSERVABLE-PATH-COMPETITION-1",features=evidence),
   known_name_ambiguity=dict(veto=bool(conflicts),literal_name_candidates=conflicts,version="P11S-KNOWN-NAME-AMBIGUITY-1"))
  return d,scores
 def gate(self,raw,d,complete,can_encode):
  buf=uint(2)+packed(raw)+uint(d is not None)+uint(complete)+uint(can_encode)
  if d is not None:
   p=d["path"];safety=d.get("known_name_ambiguity");ev=d.get("context_evidence")
   # Version validation belongs to the same frozen runtime contract.
   if ev:assert ev["version"]=="P18-OBSERVABLE-PATH-COMPETITION-1"
   buf+=packed(p["key"])+uint(d["candidate_paths"])+uint(d["margin"] is not None)
   if d["margin"] is not None:buf+=double(d["margin"])
   buf+=double(d["model_probability"])+uint(flags(p))+uint(0 if safety is None else 2 if safety.get("veto") else 1)+uint(bool(ev))
   if ev:buf+=uint(len(ev["features"]))+b"".join(packed(k)+double(v) for k,v in ev["features"].items())
  self.send(buf);reason=self.text();accepted=bool(self.u32());scored=bool(self.u32())
  admission=dict(accepted=accepted,reason=reason,risk_score=None,calibrated_probability=None);details=None
  if scored:
   risk=self.f64();threshold=self.f64() if self.u32() else None;z=self.f64();base=self.fs();ev=self.fs()
   admission.update(risk_score=risk,threshold=threshold,score_target="SEMI_AUTOMATIC_CANONICAL_FUNCTIONAL_PATH_AGREEMENT")
   details=dict(logit=z,baseline=base,evidence=ev);self.calls["scored_gate"]+=1
  self.calls["gate"]+=1
  return admission,details
 def lookup(self,keys,kind):
  self.send(uint(4)+uint(0 if kind=="words" else 1)+uint(len(keys))+b"".join(packed(k) for k in keys));result=[]
  for _ in keys:result.append(self.take(self.u32()) if self.u32() else None)
  return result
 def close(self):
  self.send(uint(0xffffffff));final=self.memory();self.process.stdin.close();code=self.process.wait(timeout=30);stderr=self.process.stderr.read().decode(errors="replace");assert code==0,(code,stderr)
  return dict(loaded=self.loaded,final=final,calls=self.calls,request_sha256=self.digest.hexdigest(),returncode=code,stderr=stderr,
   scope="Native A3 feature extraction, scores, canonical selection, evidence, name ambiguity and A2 features/risk/admission; all 4 MiB weights, coefficients and disk frequency access included. Python A1 candidate generation, encodability/codec, boundaries and verifier are outside; this is not complete tokenizer memory.")
