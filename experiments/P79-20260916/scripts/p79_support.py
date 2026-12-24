import os,sys,json,hashlib,struct,subprocess,math
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];SOURCE=Path("C:/TurkTokenizer")
P70=BASE.parent/"P70-20260915";P71=BASE.parent/"P71-20260915";P72=BASE.parent/"P72-20260915";P73=BASE.parent/"P73-20260915";P74=BASE.parent/"P74-20260915";P75=BASE.parent/"P75-20260915";P76=BASE.parent/"P76-20260915";P77=BASE.parent/"P77-20260915"
RUST=Path("C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe")
P78=BASE.parent/"P78-20260915"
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
 for stage,b,key in [("P70",P70,"experiment_files_sha256"),("P71",P71,"files_sha256"),("P72",P72,"files_sha256"),("P73",P73,"files_sha256"),("P74",P74,"files_sha256"),("P75",P75,"files_sha256"),("P76",P76,"files_sha256"),("P77",P77,"files_sha256"),("P78",P78,"files_sha256")]:
  r=read(b/("closure-receipt.json" if stage=="P78" else "release-receipt.json"))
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
 for name,h in p["shared_files_sha256"].items():assert sha(BASE.parent/name)==h,name
 return p
def packed(s):
 b=s.encode("utf8");return struct.pack("<I",len(b))+b
def uint(n):return struct.pack("<I",n)
def raw_blob(b):return uint(len(b))+b
def parts_blob(parts):
 return uint(len(parts))+b"".join(packed(p["kind"])+packed(p.get("key",""))+packed(p.get("surface","")) for p in parts)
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
 def __init__(self,*,development=False):
  if not development:verify_protocol()
  executable=BASE/('bin/a1_search_dev.exe' if development else 'bin/a1_search_v1.exe')
  self.process=subprocess.Popen([str(executable),str(P71/"data/weights-f32.bin"),str(P73/"data"),str(P74/"data"),str(P76/"data"),str(P77/"data")],
   cwd=BASE,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=os.environ,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
  self.digest=hashlib.sha256();self.calls=dict(rank=0,rank_vectors=0,rank_encodable=0,gate=0,scored_gate=0,bpe=0,surface_ids=0,lookup=0,decode=0,encodable=0,encode_path=0,boundary=0,plan=0,segmentation=0,protected=0,lex_lookup=0,lex_seeds=0,lex_variants=0,initial=0,classes=0,surface_steps=0,prefix=0,phonetic=0)
  self.calls.update({k:0 for k in ["rule_transitions","rule_contexts","predicates","record_checks","final_checks","next_checks","expansions","replay_steps"]+["internal_"+k for k in AUDIT_KEYS]})
  assert self.take(8)==b"P79A23v1";self.loaded=self.memory()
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
   buf+=packed(p["key"])+packed(json.dumps(parts,sort_keys=True,ensure_ascii=False))+parts_blob(parts)+uint(flags(p))
   buf+=packed(parts[0]["surface"] if parts else "")+packed(p.get("registry_analysis",{}).get("lexeme_id",""))
   if forced is not None:buf+=b"".join(f32(v) for v in forced[j])
  self.send(buf);scores={}
  for p in paths:
   assert bool(self.u32())==bool(codec and encodable(p,codec)),("rank encodable",p["key"])
   self.calls["rank_encodable"]+=1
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
 def ids(self):
  n=self.u32();return list(struct.unpack("<"+"I"*n,self.take(n*4)))
 def bpe(self,rows):
  self.send(uint(8)+uint(len(rows))+b"".join(raw_blob(b) for b in rows))
  out=[self.ids() for _ in rows];self.calls["bpe"]+=len(rows);return out
 def morph_lookup(self,keys):
  self.send(uint(9)+uint(len(keys))+b"".join(packed(k) for k in keys))
  out=[self.u32() for _ in keys];self.calls["lookup"]+=len(keys);return [None if x==0xffffffff else x for x in out]
 def surfaces(self,ids):
  self.send(uint(10)+uint(len(ids))+b"".join(uint(i) for i in ids))
  out=[self.take(self.u32()) if self.u32() else None for _ in ids];self.calls["surface_ids"]+=len(ids);return out
 def decode_bytes(self,ids):
  self.send(uint(11)+uint(len(ids))+b"".join(uint(i) for i in ids));self.calls["decode"]+=1
  if not self.u32():raise ValueError("UNKNOWN_OR_RESERVED_TOKEN_ID")
  return self.take(self.u32())
 def encodable(self,paths):
  self.send(uint(12)+uint(len(paths))+b"".join(parts_blob(p["parts"]) for p in paths))
  out=[bool(self.u32()) for _ in paths];self.calls["encodable"]+=len(paths);return out
 def encode_path(self,path,raw):
  self.send(uint(13)+parts_blob(path["parts"])+raw_blob(raw.encode("utf8")));self.calls["encode_path"]+=1
  status=self.u32()
  if status:raise ValueError({1:"P11_MORPH_VOCAB_MISS",2:"P11_MORPH_ROUNDTRIP"}[status])
  return self.ids()
 def boundaries(self,plan):
  self.send(uint(14)+packed(plan.text)+uint(len(plan.units))+b"".join(uint(u.start)+uint(u.end)+uint({"WORD":1,"ABBREVIATION":2}.get(u.kind,0)) for u in plan.units))
  out={}
  for _ in range(self.u32()):
   j,reason,lo,hi,n=struct.unpack("<IIIII",self.take(20))
   out[j]=dict(allowed=reason==0,reason=["P20_SINGLE_WORD_BOUNDARY","P20_UNRESOLVED_ORTHOGRAPHIC_GROUP","P20_UNRESOLVED_ABBREVIATION"][reason],group_start=lo,group_end=hi,morph_members=n)
  self.calls["boundary"]+=1;return out
 def span_rows(self):
  kinds=read(P75/"data/kinds.json");out=[]
  for _ in range(self.u32()):
   lo,hi,kind=struct.unpack("<III",self.take(12));out.append((lo,hi,kinds[kind]))
  return out
 def boundary_rows(self):
  out={}
  for _ in range(self.u32()):
   j,reason,lo,hi,n=struct.unpack("<IIIII",self.take(20))
   out[j]=dict(allowed=reason==0,reason=["P20_SINGLE_WORD_BOUNDARY","P20_UNRESOLVED_ORTHOGRAPHIC_GROUP","P20_UNRESOLVED_ABBREVIATION"][reason],group_start=lo,group_end=hi,morph_members=n)
  return out
 def plans(self,texts):
  from context_p21 import Context,Unit
  kinds=read(P75/"data/kinds.json")
  for text in texts:
   if not isinstance(text,str):raise TypeError("P19_EXPECTS_UNICODE_TEXT")
   text.encode("utf8")
  self.send(uint(16)+uint(len(texts))+b"".join(packed(t) for t in texts));out=[]
  for text in texts:
   protected=self.span_rows();units=[]
   for _ in range(self.u32()):
    lo,hi,kind,group,index=struct.unpack("<IIIII",self.take(20))
    units.append(Unit(lo,hi,kinds[kind],None if group==0xffffffff else group,None if index==0xffffffff else index))
   groups=tuple(tuple(self.text() for _ in range(self.u32())) for _ in range(self.u32()))
   boundary=self.boundary_rows()
   out.append(dict(plan=Context(text,tuple(units),groups),protected=protected,boundary=boundary))
  self.calls["plan"]+=len(texts);self.calls["boundary"]+=len(texts);return out
 def segment(self,texts,abbreviations=()):
  self.send(uint(17)+uint(len(texts))+b"".join(packed(t) for t in texts)+uint(len(abbreviations))+b"".join(packed(a) for a in abbreviations))
  out=[self.span_rows() for _ in texts];self.calls["segmentation"]+=len(texts);return out
 def protected(self,texts):
  self.send(uint(18)+uint(len(texts))+b"".join(packed(t) for t in texts))
  out=[self.span_rows() for _ in texts];self.calls["protected"]+=len(texts);return out
 def close(self):
  cache=self.lex_cache()
  self.send(uint(0xffffffff));final=self.memory();self.process.stdin.close();code=self.process.wait(timeout=30);stderr=self.process.stderr.read().decode(errors="replace");assert code==0,(code,stderr)
  return dict(loaded=self.loaded,final=final,calls=self.calls,cache_stats=cache,request_sha256=self.digest.hexdigest(),returncode=code,stderr=stderr,
   scope="Native A3+A2+encodability+BPE+morph ID lookup/surfaces+encode/decode+P20 orthographic boundaries. All 4 MiB A3 weights and disk tables included. P19 raw planning/protected spans and default segmentation now run natively. A1 lexicon reads, seed selection and entry admission now run natively. A1 initial state, class order, changed stem and prefix viability run natively. P78 transitions/context/predicates/local/next/final checks and each state expansion run natively. P79 native DFS/raw analysis/fingerprint and typed replay are added; Python candidate projection, JSON preference serialization, sentence result assembly, type/text adapter and verifier remain outside; not full tokenizer memory.")

 def lexeme(self):
  from r5.lexicon import Lexeme
  fields=[self.text() for _ in range(6)];line=self.u32();attrs=frozenset(self.text() for _ in range(self.u32()))
  return Lexeme(fields[0],fields[1],fields[2],fields[3],attrs,fields[4],line,fields[5])
 def lex_lookup(self,kind,keys):
  self.send(uint(20)+uint(kind)+uint(len(keys))+b"".join(packed(k) for k in keys));out=[]
  for key in keys:
   if not self.u32():out.append(None);continue
   if kind==4:out.append(json.loads(self.text()))
   else:
    es=[self.lexeme() for _ in range(self.u32())];out.append(es[0] if kind in (0,3) else es)
  self.calls["lex_lookup"]+=len(keys);return out
 def lex_seeds(self,queries):
  self.send(uint(21)+uint(len(queries))+b"".join(packed(w)+packed(raw)+uint(q&0xffffffff) for w,raw,q in queries));out=[]
  for _ in queries:
   ordinary=self.u32();es=[];allowed=[]
   for _ in range(self.u32()):es.append(self.lexeme());allowed.append(bool(self.u32()))
   out.append((ordinary,es,allowed))
  self.calls["lex_seeds"]+=len(queries);return out
 def lex_variants(self,entries):
  from p79_data import lex_blob
  self.send(uint(22)+uint(len(entries))+b"".join(lex_blob(e) for e in entries))
  out=[set(self.text() for _ in range(self.u32())) for _ in entries];self.calls["lex_variants"]+=len(entries);return out
 def lex_cache(self):
  self.send(uint(23));values=struct.unpack("<QQQQQQQ",self.take(56))
  result=dict(zip(("hits","misses","entries","retained_bytes","peak_retained_bytes","evictions","oversize_skips"),values))
  assert result["entries"]<=128 and result["retained_bytes"]<=65536 and result["peak_retained_bytes"]<=65536
  return result

 def initial(self,entries):
  from p79_data import lex_blob
  from r5.engine import Node
  self.send(uint(24)+uint(len(entries))+b"".join(lex_blob(e) for e in entries));out=[]
  for _ in entries:
   surface,pos,phase=[self.text() for _ in range(3)]
   feats=tuple((self.text(),self.text()) for _ in range(self.u32()))
   par,num,poss=[self.text() for _ in range(3)];cop,deriv=self.u32(),self.u32()
   node=Node(surface,pos,phase,feats=feats,paradigm=par,nominal_number=num,possessive=poss,cop_count=cop,derivations=deriv)
   classes=[self.text() for _ in range(self.u32())];out.append((node,classes))
  self.calls["initial"]+=len(entries);self.calls["classes"]+=len(entries);return out
 def classes(self,rows):
  from p79_data import lex_blob
  self.send(uint(25)+uint(len(rows))+b"".join(node_blob(n)+lex_blob(e) for n,e in rows))
  out=[[self.text() for _ in range(self.u32())] for _ in rows];self.calls["classes"]+=len(rows);return out
 def steps(self,n,e,target,rows):
  from p79_data import lex_blob
  b=uint(26)+node_blob(n)+lex_blob(e)+packed(target)+uint(len(rows))
  for r,mid,outputs in rows:
   b+=row_blob(r)+packed(mid)+uint(len(outputs))+b"".join(packed(p)+packed(phase) for p,phase in outputs)
  self.send(b);out=[]
  for r,mid,outputs in rows:
   stem=self.text();trace=tuple(self.text() for _ in range(self.u32()));ok=bool(self.u32())
   classes=[[self.text() for _ in range(self.u32())] for _ in outputs] if ok else []
   out.append((stem,trace,ok,classes));self.calls["classes"]+=len(classes)
  self.calls["surface_steps"]+=len(rows);return out
 def phonetic(self,values):
  self.send(uint(27)+uint(len(values))+b"".join(packed(x) for x in values));out=[]
  for _ in values:
   p=self.text();lv=self.u32();hi=self.u32();out.append((p,None if lv==0xffffffff else chr(lv),None if hi==0xffffffff else chr(hi)))
  self.calls["phonetic"]+=len(values);return out
 def prefix(self,queries):
  from p79_data import lex_blob
  self.send(uint(28)+uint(len(queries))+b"".join(node_blob(n)+lex_blob(e)+row_blob(r)+packed(mid)+packed(surface)+packed(target) for n,e,r,mid,surface,target in queries))
  out=[bool(self.u32()) for _ in queries];self.calls["prefix"]+=len(queries);return out


 def value(self):
  tag=self.u32()
  if tag==0:return None
  if tag==1:return self.text()
  if tag==2:return bool(self.u32())
  if tag==3:return set(self.text() for _ in range(self.u32()))
  if tag==4:return [self.value() for _ in range(self.u32())]
  if tag==5:return struct.unpack("<q",self.take(8))[0]
  raise AssertionError(("value tag",tag))
 def context_value(self):
  out={}
  for _ in range(self.u32()):
   key=self.text();v=self.value();assert key not in out;out[key]=v
  return out
 def rule_out(self):
  pos,phase=self.text(),self.text();feats=self.context_value()
  return (pos,phase,feats,self.text(),self.text(),self.text(),self.u32(),self.u32())
 def rule_transitions(self,n,e,pairs):
  from p79_data import lex_blob
  self.send(uint(29)+full_node_blob(n)+lex_blob(e)+uint(len(pairs))+b"".join(rule_pair(r,m) for r,m in pairs))
  result=[]
  for _ in pairs:result.append([self.rule_out() for _ in range(self.u32())] if self.u32() else None)
  self.calls["rule_transitions"]+=len(pairs);return result
 def rule_contexts(self,n,e,target,rows):
  from p79_data import lex_blob
  self.send(uint(30)+full_node_blob(n)+lex_blob(e)+packed(target)+uint(len(rows))+b"".join(rule_pair(r,m)+packed(s) for r,m,s in rows))
  self.calls["rule_contexts"]+=len(rows);return [self.context_value() for _ in rows]
 def predicates(self,queries):
  self.send(uint(31)+uint(0)+uint(len(queries))+b"".join(packed(c["field"])+packed(c["op"])+value_blob(c["value"])+context_blob(ctx) for c,ctx in queries))
  self.calls["predicates"]+=len(queries);return [{0:False,1:True,2:None}[self.u32()] for _ in queries]
 def rule_checks(self,queries):
  self.send(uint(31)+uint(1)+uint(len(queries))+b"".join(uint(ROW_INDEX[r["id"]])+context_blob(ctx) for r,ctx in queries))
  out=[]
  for _ in queries:
   errors=[self.text() for _ in range(self.u32())];local=bool(self.u32());out.append((dict(accepted=not errors,errors=errors),local))
  self.calls["record_checks"]+=len(queries);return out
 def state_checks(self,n,pairs=()):
  self.send(uint(32)+full_node_blob(n)+uint(len(pairs))+b"".join(rule_pair(r,m) for r,m in pairs))
  final=bool(self.u32());next_values=[bool(self.u32()) for _ in pairs];self.calls["final_checks"]+=1;self.calls["next_checks"]+=len(pairs)
  return final,next_values
 def rule_step(self):
  i=self.u32();mid=self.text();out=[self.rule_out() for _ in range(self.u32())]
  stem=self.text();trace=tuple(self.text() for _ in range(self.u32()));ctx=self.context_value()
  return dict(row_index=i,mid=mid,transitions=out,stem=stem,rules=trace,context=ctx)
 def expansion(self,n,e,target,quote=-1,pair=None):
  from p79_data import lex_blob
  self.send(uint(33 if pair is None else 34)+full_node_blob(n)+lex_blob(e)+packed(target)+(uint(quote&0xffffffff) if pair is None else rule_pair(*pair)))
  audit=list(struct.unpack("<10Q",self.take(80)));steps=[self.rule_step() for _ in range(self.u32())]
  self.calls["expansions" if pair is None else "replay_steps"]+=1
  for key,v in zip(AUDIT_KEYS,audit):self.calls["internal_"+key]+=v
  return audit,steps
 def search(self,raw,limits=(20000,256,20)):
  self.send(uint(35)+packed(raw)+b"".join(uint(x) for x in limits))
  result=json.loads(self.text());stats=json.loads(self.text())
  self.calls["search"]=self.calls.get("search",0)+1
  return result,stats
 def replay(self,raw,path):
  a=path["registry_analysis"];ids=a["record_ids"];mids=a["morpheme_ids"]
  self.send((uint(36)+packed(raw)+packed(a["lexeme_id"])+packed(path["final_pos"])+uint(bool(path.get("inherited_events")))
   +uint(len(ids))+b"".join(uint(ROW_INDEX.get(rid,0xffffffff)) for rid in ids)
   +uint(len(mids))+b"".join(packed(mid) for mid in mids)+context_blob(a["features"])))
  result=json.loads(self.text());stats=json.loads(self.text());self.calls["replay"]=self.calls.get("replay",0)+1
  return {tuple(tuple(e) for e in events) for events in result},stats
 def json_sha(self,values):
  self.send(uint(37)+uint(len(values))+b"".join(packed(s) for s in values));self.calls["json_sha"]=self.calls.get("json_sha",0)+len(values)
  return [(self.text(),self.text()) for s in values]

def node_blob(n):
 return packed(n.surface)+packed(n.pos)+packed(n.phase)+uint(bool(n.ids))+uint(len(n.mids))+b"".join(packed(mid) for mid in n.mids)
def row_blob(r):
 return packed(r["id"])+packed(r["surface"])+packed(r["class_tag"])+uint(r["generator_policy"]=="EXACT_LEXICAL_BASES_ONLY")+uint("VERB" in r["output_pos"])
ROW_INDEX=read(BASE/"data/row-indices.json")
AUDIT_KEYS=["attempts","none","empty","transition_outputs","surface_steps","prefix_true","next_true","license_true","contexts","accepted"]
def value_blob(v):
 if v is None:return uint(0)
 if type(v)is str:return uint(1)+packed(v)
 if type(v)is bool:return uint(2)+uint(v)
 if isinstance(v,(set,frozenset)):
  assert all(type(x)is str for x in v)
  return uint(3)+uint(len(v))+b"".join(packed(x) for x in sorted(v))
 if isinstance(v,(list,tuple)):return uint(4)+uint(len(v))+b"".join(value_blob(x) for x in v)
 if type(v)is int:return uint(5)+struct.pack("<q",v)
 raise TypeError(("wire value",type(v)))
def context_blob(c):return uint(len(c))+b"".join(packed(k)+value_blob(v) for k,v in c.items())
def full_node_blob(n):
 return (packed(n.surface)+packed(n.pos)+packed(n.phase)+uint(len(n.ids))+b"".join(uint(ROW_INDEX[rid]) for rid in n.ids)
  +uint(len(n.mids))+b"".join(packed(mid) for mid in n.mids)+uint(len(n.contexts))+b"".join(context_blob(c) for c in n.contexts)
  +context_blob(dict(n.feats))+packed(n.paradigm)+packed(n.nominal_number)+packed(n.possessive)+uint(n.cop_count)+uint(n.derivations))
def rule_pair(r,mid):return uint(ROW_INDEX[r["id"]])+packed(mid)