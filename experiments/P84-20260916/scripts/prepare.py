from common import *
import functools,collections
from tokenizers import Tokenizer,Regex,pre_tokenizers
def export_bpe():
 model=read(ROOT/"results_architecture_p56/bpe32k.json");v=model["model"]["vocab"];merges=model["model"]["merges"]
 bs=list(range(33,127))+list(range(161,173))+list(range(174,256));cs=bs.copy();n=0
 for b in range(256):
  if b not in bs:bs.append(b);cs.append(256+n);n+=1
 enc={b:chr(c) for b,c in zip(bs,cs)};dec={c:b for b,c in enc.items()}
 pieces=[None]*len(v)
 for text,idx in v.items():pieces[idx]=bytes(dec[c] for c in text)
 ranges=[]
 scalars="".join(chr(i) for i in range(0x110000) if not 0xD800<=i<=0xDFFF)
 for pattern in [r"[^\p{L}]+",r"[^\p{N}]+",r"[^\s]+"]:
  groups=pre_tokenizers.Split(Regex(pattern),"removed").pre_tokenize_str(scalars)
  rr=[(ord(s[0]),ord(s[-1])+1) for s,_ in groups]
  assert all(len(s)==hi-lo for (s,_),(lo,hi) in zip(groups,rr))
  ranges.append(rr)
 with (BASE/"data/bpe.bin").open("xb") as f:
  f.write(b"P84BPE1\0"+struct.pack("<I",len(pieces)))
  for p in pieces:f.write(struct.pack("<I",len(p))+p)
  f.write(struct.pack("<256I",*(v[enc[i]] for i in range(256))))
  f.write(struct.pack("<I",len(merges)))
  for rank,pair in enumerate(merges):
   a,b=pair if isinstance(pair,list) else pair.split(" ")
   f.write(struct.pack("<4I",v[a],v[b],rank,v[a+b]))
  for rr in ranges:
   f.write(struct.pack("<I",len(rr)))
   for lo,hi in rr:f.write(struct.pack("<II",lo,hi))
 write(BASE/"data/bpe-export.json",dict(source_sha256=sha(ROOT/"results_architecture_p56/bpe32k.json"),vocabulary=len(pieces),merges=len(merges),unicode_property_ranges=[len(r) for r in ranges],unicode_source="Exhaustive valid Unicode scalars classified using installed tokenizers.Regex engine, same engine as oracle ByteLevel pretokenizer.",retrained=False))
 return pieces
def main():
 pieces=export_bpe();bpe=Tokenizer.from_file(str(ROOT/"results_architecture_p56/bpe32k.json"))
 kinds=(P83/"data/kinds.bin").read_bytes();f=(DATA/"codec/surfaces.bin").open("rb");assert f.read(8)==b"P74SUR1\0"
 count=struct.unpack("<Q",f.read(8))[0];offset=struct.unpack("<"+"Q"*(count+1),f.read(8*(count+1)))
 @functools.lru_cache(maxsize=65536)
 def surface(i):f.seek(offset[i]);return f.read(offset[i+1]-offset[i])
 def transform(ids,fold):
  bb=[];pending=bytearray();j=0
  def flush():
   if pending:bb.extend([0,i] for i in bpe.encode(pending.decode("utf8"),add_special_tokens=False).ids);pending.clear()
  while j<len(ids):
   token=ids[j];kind=kinds[token]
   if kind==0:pending+=surface(token);j+=1;continue
   prefix=0
   if kind==1 and fold and pending.endswith(b" "):pending.pop();prefix=1
   flush()
   if kind==1:bb.append([1,token,prefix]);j+=1
   else:
    k=j+1
    while k<len(ids) and kinds[ids[k]]==2:k+=1
    bb.append([2,ids[j:k]]);j=k
  flush();return bb
 def decode(bb):
  out=bytearray()
  for b in bb:
   if b[0]==0:out+=pieces[b[1]]
   elif b[0]==1:
    if b[2]:out+=b" "
    out+=surface(b[1])
   else:
    for i in b[1]:out+=surface(i)
  return out
 docs=read(P82/"fixtures/corpus.json");allrows={};counts={}
 train={r["id"] for r in read(P80/"data/task-train.json")};ev={r["id"] for r in read(P80/"data/task-eval.json")}
 for idx,d in enumerate(docs):
  row=dict(bpe=bpe.encode(d["text"],add_special_tokens=False).ids)
  oldm=[i for i in d["expected"] if kinds[i] in [1,2]]
  for arm,fold in [("strong",False),("space",True)]:
   bb=transform(d["expected"],fold);assert decode(bb)==d["text"].encode();assert morph_ids(bb)==oldm;assert unwire(wire(bb))==bb
   row[arm]=bb
  allrows[d["id"]]=row
  group="train" if d["id"] in train else "evaluation" if d["id"] in ev else "panel"
  c=counts.setdefault(group,collections.Counter());c["documents"]+=1;c["bpe_positions"]+=len(row["bpe"]);c["p82_positions"]+=len(d["expected"])
  for arm in ["strong","space"]:
   c[arm+"_positions"]+=len(row[arm]);c[arm+"_wire_bytes"]+=len(wire(row[arm]));c[arm+"_prefix_flags"]+=sum(b[2] for b in row[arm] if b[0]==1)
  if (idx+1)%500==0:print("PREPARE",idx+1,flush=True)
 with gzip.open(BASE/"data/prepared.json.gz","xt",encoding="utf8") as z:json.dump(allrows,z,separators=(",",":"),ensure_ascii=False)
 f.close()
 write(BASE/"results/representation.json",dict(status="PASS",groups=counts,documents=len(docs),raw_utf8_roundtrip=True,selected_morph_ids_exact=True,old_fallback_ids_represented_by_new_bpe=True,arm_semantics=dict(strong="All consecutive old fallback/layout bytes re-encoded with existing standard BPE; morphology and suffix grouping unchanged.",space="strong plus at most one immediate ASCII space folded into following root with explicit model-visible flag.")))
 print(json.dumps(counts,indent=2),flush=True)
if __name__=="__main__":main()
