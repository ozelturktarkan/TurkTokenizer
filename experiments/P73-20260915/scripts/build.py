from pathlib import Path
import json,hashlib,struct,sys,os
BASE=Path(__file__).resolve().parents[1]
SOURCE=Path("C:/TurkTokenizer")
PREV=BASE.parent/"P72-20260915"
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def write(p,obj):
 with Path(p).open("x",encoding="utf8") as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def packed(s):
 b=s.encode("utf8");return struct.pack("<I",len(b))+b
def val(value,kind):
 if kind=="paths":assert type(value) is int and 0<=value<2**53;return struct.pack("<Q",value)
 out=struct.pack("<I",len(value))
 for key,n in value.items():
  assert type(n) is int and 0<=n<2**53
  out+=packed(key)+struct.pack("<Q",n)
 assert sum(value.values())<2**53
 return out
prior=read(PREV/"release-receipt.json")
for name,h in prior["files_sha256"].items():assert sha(PREV/name)==h,name
for name in ("unicode14_data.rs","numeric.rs"):
 with (BASE/"src"/name).open("xb") as f:f.write((PREV/"src"/name).read_bytes())
s=(PREV/"src/unicode.rs").read_text(encoding="utf8")
s+='\npub fn all_upper(raw:&str)->bool {let mut cased=false;for c in raw.chars(){let f=props(c as u32).0;if f&1!=0{if f&4==0{return false;}cased=true;}}cased}\n'
with (BASE/"src/unicode.rs").open("x",encoding="utf8") as f:f.write(s)
s=(PREV/"src/features.rs").read_text(encoding="utf8")
assert s.count("fn path(key:")==1
s=s.replace("fn path(key:","pub fn path(key:")
with (BASE/"src/features.rs").open("x",encoding="utf8") as f:f.write(s)
model=read(SOURCE/"results_architecture_p21/admission-model.json")
assert model["mode"]=="anchored_evidence" and model["anchor"]["mode"]=="baseline"
def f64bits(v):return str(struct.unpack("<Q",struct.pack("<d",v))[0])
lines=[]
for name,m in [("EVIDENCE",model),("ANCHOR",model["anchor"])]:
 assert len({len(m[k]) for k in ("keys","weights","means","scales")})==1
 lines.append("pub static "+name+": &[(&str,u64,u64,u64)] = &[")
 for k,w,mean,scale in zip(m["keys"],m["weights"],m["means"],m["scales"]):
  assert scale>0
  lines.append("("+json.dumps(k,ensure_ascii=False)+","+f64bits(w)+","+f64bits(mean)+","+f64bits(scale)+"),")
 lines.append("];")
lines.append("pub const THRESHOLD: Option<u64> = "+("None" if model["threshold"] is None else "Some("+f64bits(model["threshold"])+")")+";")
with (BASE/"src/gate_model.rs").open("x",encoding="utf8") as f:f.write("\n".join(lines)+"\n")
freqpath=SOURCE/"results_architecture_p21/full-frequencies.json";frequencies=read(freqpath);records={}
for kind in ("words","paths"):
 data=frequencies[kind];keys=sorted(data);destination=BASE/"data"/(kind+".bin");offsets=[]
 with destination.open("xb") as f:
  f.write(b"P73TAB1\0"+struct.pack("<Q",len(keys)));f.write(b"\0"*(len(keys)*8))
  for key in keys:
   offsets.append(f.tell());payload=val(data[key],kind)
   f.write(packed(key)+struct.pack("<I",len(payload))+payload)
  f.seek(16);f.write(struct.pack("<"+"Q"*len(offsets),*offsets))
 with destination.open("rb") as f:
  assert f.read(8)==b"P73TAB1\0";n=struct.unpack("<Q",f.read(8))[0];saved=struct.unpack("<"+"Q"*n,f.read(8*n))
  assert list(saved)==offsets
  for i,key in enumerate(keys):
   f.seek(saved[i]);k=f.read(struct.unpack("<I",f.read(4))[0]).decode("utf8");payload=f.read(struct.unpack("<I",f.read(4))[0])
   assert k==key and payload==val(data[key],kind),key
 records[kind]=dict(records=len(keys),bytes=destination.stat().st_size,sha256=sha(destination))
write(BASE/"data/build.json",dict(status="PASS",tables=records,model_sha256=sha(SOURCE/"results_architecture_p21/admission-model.json"),frequency_sha256=sha(freqpath),p72_receipt_sha256=sha(PREV/"release-receipt.json"),
 p72_source_sha256={name:sha(PREV/"src"/name) for name in ("unicode.rs","features.rs","numeric.rs","unicode14_data.rs")},model_values_changed=False,exhaustive_binary_payloads_equal=True))
print(json.dumps(records,indent=2))
