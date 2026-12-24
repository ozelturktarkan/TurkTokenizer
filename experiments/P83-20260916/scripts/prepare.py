from common import *
import collections,gzip
def lookup_rows():
 with (DATA/"codec/lookup.bin").open("rb") as f:
  assert f.read(8)==b"P73TAB1\0"
  count=struct.unpack("<Q",f.read(8))[0];offsets=struct.unpack("<"+"Q"*count,f.read(8*count))
  for off in offsets:
   f.seek(off);n=struct.unpack("<I",f.read(4))[0];key=f.read(n).decode()
   n=struct.unpack("<I",f.read(4))[0];v=f.read(n);assert len(v)==4
   yield struct.unpack("<I",v)[0],key
def run():
 kinds=bytearray(345127);pairs={};seen=set();roots=0
 for i,key in lookup_rows():
  assert i not in seen;seen.add(i)
  kind,raw=key.split("\0",1);parts=json.loads(raw)
  if kind=="ROOT":kinds[i]=1;roots+=1
  elif kind=="AFFIX":kinds[i]=2;pairs[i]=(parts[0],parts[1])
  else:raise ValueError(kind)
 assert len(seen)==345127-2312
 semantic=sorted(set(pairs.values()));index={tuple(p):i+1 for i,p in enumerate(semantic)}
 assert len(semantic)<65535
 (BASE/"data/kinds.bin").write_bytes(kinds)
 sem=[index.get(pairs.get(i),0) for i in range(345127)]
 (BASE/"data/semantic-u16.bin").write_bytes(struct.pack("<"+"H"*len(sem),*sem))
 write(BASE/"data/semantic-registry.json",dict(pairs=semantic,source="Frozen P82 physical AFFIX keys: record_id + morpheme_id. IDs 1-based, 0 none.",semantic_count=len(semantic),root_ids=roots,affix_ids=len(pairs)))
 docs=read(P82/"fixtures/corpus.json");cache=read(P80/"data/verified-task-ids.json")
 groups={};rows=[];train_templates=set();train_semantic=set();maxchain=0
 with (DATA/"codec/surfaces.bin").open("rb") as f:
  assert f.read(8)==b"P74SUR1\0";count=struct.unpack("<Q",f.read(8))[0];off=struct.unpack("<"+"Q"*(count+1),f.read(8*(count+1)))
  for d in docs:
   ids=d["expected"];bb=blocks(ids,kinds);expanded=[i for b in bb for i in b];assert ids==expanded
   raw=bytearray()
   for b in bb:
    if kinds[b[0]]==2:assert unpacket(packet(b))==b;maxchain=max(maxchain,len(b))
    for i in b:f.seek(off[i]);raw+=f.read(off[i+1]-off[i])
   assert bytes(raw)==d["text"].encode()
   group="panel" if d["corpus"]!="task" else "task"
   # Corpus field is audited below; determine split by source membership, never labels.
   row=dict(id=d["id"],old_positions=len(ids),packed_positions=len(bb),packed_wire_bytes=len(wire(ids,kinds)),u32_bytes=4*len(ids),varint_bytes=sum(len(varint(i)) for i in ids),affix_blocks=sum(kinds[b[0]]==2 for b in bb),affix_atoms=sum(len(b) for b in bb if kinds[b[0]]==2))
   rows.append(row)
 write(BASE/"results/representation-documents.json",rows)
 train=read(P80/"data/task-train.json");ev=read(P80/"data/task-eval.json")
 assert len(train)==1600 and len(ev)==400 and not ({d["movie"] for d in train}&{d["movie"] for d in ev})
 train_ids={d["id"] for d in train};eval_ids={d["id"] for d in ev};panel_ids={d["id"] for d in docs}-train_ids-eval_ids
 byid={d["id"]:d for d in docs}
 for d in train+ev:
  assert byid[d["id"]]["text"]==d["text"]
  for arm in ["p78","bpe32k"]:assert cache[arm][d["id"]]["text_sha256"]==hashlib.sha256(d["text"].encode()).hexdigest()
 for d in train:
  for b in blocks(byid[d["id"]]["expected"],kinds):
   if kinds[b[0]]==2:train_templates.add(tuple(b));train_semantic.add(tuple(sem[i] for i in b))
 unseen=collections.Counter()
 for d in ev:
  for b in blocks(byid[d["id"]]["expected"],kinds):
   if kinds[b[0]]==2:
    unseen["blocks"]+=1;unseen["physical_unseen"]+=tuple(b) not in train_templates;unseen["semantic_unseen"]+=tuple(sem[i] for i in b) not in train_semantic
 from tokenizers import Tokenizer
 bpe=Tokenizer.from_file(str(ROOT/"results_architecture_p56/bpe32k.json"))
 for label,select in [("panel",panel_ids),("train",train_ids),("evaluation",eval_ids)]:
  rr=[r for r in rows if r["id"] in select]
  sums={k:sum(r[k] for r in rr) for k in rr[0] if k!="id"}
  bpe_positions=0
  for rid in select:
   ids=bpe.encode(byid[rid]["text"],add_special_tokens=False).ids
   assert bpe.decode(ids,skip_special_tokens=False)==byid[rid]["text"]
   if rid in train_ids|eval_ids:assert ids==cache["bpe32k"][rid]["ids"]
   bpe_positions+=len(ids)
  groups[label]=dict(documents=len(rr),**sums,bpe_positions=bpe_positions,packed_vs_original_ratio=sums["packed_positions"]/sums["old_positions"],packed_vs_bpe_ratio=sums["packed_positions"]/bpe_positions)
 write(BASE/"results/representation-summary.json",dict(status="PASS",groups=groups,max_affix_chain=maxchain,semantic_atoms=len(semantic),physical_affix_ids=len(pairs),train_physical_templates=len(train_templates),train_semantic_templates=len(train_semantic),evaluation_template_coverage=dict(unseen),documents=2084,roundtrip=2084,new_independent_accuracy_claim=False))
 print(json.dumps(read(BASE/"results/representation-summary.json"),indent=2),flush=True)
if __name__=="__main__":run()
