from common import *
import ast,random,itertools,sqlite3,subprocess,collections,time
from evidence import build_evidence,render,ABSENT,PRESENT,UNKNOWN
def vocabulary():
 tree=ast.parse((OLD/"scripts/dataset.py").read_text(encoding="utf8"));out={}
 for node in tree.body:
  if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
   name=node.targets[0].id
   if name in ("PEOPLE","OBJECTS","PAST"):out[name]=ast.literal_eval(node.value)
 assert set(out)=={"PEOPLE","OBJECTS","PAST"};return out
def cap(s):return s[0].replace("i","İ").upper()+s[1:]
def normalize(s):return " ".join(s.replace("I","ı").replace("İ","i").lower().split())
def event_signature(events):return digest(sorted([e["identity"] for e in events],key=str))
def event(person,owner,obj,verb,order,past):
 chunks={"s":[person[0]],"o":[owner[1],obj[2]] if owner else [obj[1]],"v":[past[verb]]}
 words=[w for unit in order for w in chunks[unit]]
 labels=[person[0] if unit=="s" else verb if unit=="v" else owner[0] if owner and k==0 else obj[0]
         for unit in order for k,w in enumerate(chunks[unit])]
 return dict(text=cap(" ".join(words))+".",subject=person[0],owner=owner[0] if owner else None,
  object=obj[0],object_phrase=" ".join(chunks["o"]),possacc=obj[2],verb=verb,past=past[verb],
  identity=[verb,person[0],obj[0],owner[0] if owner else None],word_identity=labels)
def generate():
 v=vocabulary();rng=random.Random(config()["data"]["generator_seed"]);used=set();families=[];contexts=[]
 orders=list(itertools.permutations(("s","o","v")))
 for split,count in (("train",64),("dev",16),("assessment",64)):
  for i in range(count):
   while True:
    people=rng.sample(v["PEOPLE"],3);v0,v1=rng.sample(list(v["PAST"]),2)
    o0,o1=rng.sample(v["OBJECTS"][v0],2);o2=rng.choice(v["OBJECTS"][v1])
    signature=digest([sorted(p[0] for p in people),sorted([[v0,o0[0]],[v0,o1[0]],[v1,o2[0]]])])
    if signature not in used:used.add(signature);break
   fid=f"{split}:F{i:03}";order=[rng.choice(orders) for j in range(3)]
   choices=[None]*4
   for val,pos in ((people[1][0],i%4),("Belirtilmedi",(i+1)%4),(people[0][0],(i+2)%4),(people[2][0],(i+3)%4)):choices[pos]=val
   others=[1,2];rng.shuffle(others);perm=others[:];perm.insert(i%3,0)
   families.append(dict(id=fid,split=split,signature=signature,people=people,verbs=[v0,v0,v1],
    objects=[o0,o1,o2],word_orders=order,order_A=perm,choices=choices,reference_status="AGENT_SYNTHETIC_DRAFT"))
   for present in (True,False):
    ee=[event(people[0],people[1] if present else None,o0,v0,order[0],v["PAST"]),
        event(people[1],people[2],o1,v0,order[1],v["PAST"]),
        event(people[2],people[0],o2,v1,order[2],v["PAST"])]
    for name,indexes in (("A",perm),("B",[perm[-1]]+perm[:-1])):
     events=[ee[j] for j in indexes];target=indexes.index(0)
     contexts.append(dict(id=fid+(":"+("present" if present else "absent"))+":"+name,
      family_id=fid,family_signature=signature,split=split,owner_present=present,order=name,
      target_event=target,events=events,choices=choices,
      context="\n".join(f"[C{j+1}] "+e["text"] for j,e in enumerate(events))))
 return families,contexts
class Native:
 def __init__(self):
  self.db=sqlite3.connect(BASE/"data/native-cache.sqlite")
  self.db.execute("CREATE TABLE IF NOT EXISTS cache(text TEXT PRIMARY KEY,binding TEXT,source TEXT,seconds REAL)")
  self.db.execute("CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY,v TEXT)")
  pin=sha(BASE/"external-sources.json");old=self.db.execute("SELECT v FROM meta WHERE k='identity'").fetchone()
  assert old is None or old[0]==pin,"Native cache identity mismatch"
  self.db.execute("INSERT OR IGNORE INTO meta VALUES('identity',?)",(pin,));self.db.commit()
  self.old=sqlite3.connect((OLD/"data/native-cache.sqlite").as_uri()+"?mode=ro&immutable=1",uri=True)
  assert self.old.execute("SELECT v FROM meta WHERE k='binary'").fetchone()[0]==sha(NATIVE/"bin/binding.exe")
  self.proc=None;self.err=None;self.counts=collections.Counter();self.seconds=collections.defaultdict(list)
 def get(self,text):
  begin=time.perf_counter()
  found=self.db.execute("SELECT binding,source FROM cache WHERE text=?",(text,)).fetchone()
  if found:
   b=json.loads(found[0]);source="new_cache"
  else:
   cached=self.old.execute("SELECT payload FROM cache WHERE text=?",(text,)).fetchone()
   if cached:b=json.loads(cached[0])["binding"];source="p129_read_only_cache"
   else:
    if self.proc is None:
     self.err=(BASE/"logs/native-stderr.log").open("ab")
     self.proc=subprocess.Popen([str(NATIVE/"bin/binding.exe"),str(EXP/"P81-20260916/data"),
      str(NATIVE/"data/frames.json"),str(EXP/"P84-20260916/data/bpe.bin")],
      stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.err,creationflags=subprocess.CREATE_NO_WINDOW)
    self.proc.stdin.write((json.dumps(dict(op="analyze",text=text),ensure_ascii=False)+"\n").encode());self.proc.stdin.flush()
    line=self.proc.stdout.readline();assert line,"Native process exited"
    raw=json.loads(line);assert raw["ok"],raw;b=raw["result"]["binding"];source="fresh_native"
   self.db.execute("INSERT INTO cache VALUES(?,?,?,?)",(text,json.dumps(b,ensure_ascii=False),source,time.perf_counter()-begin))
   self.db.commit()
  self.counts[source]+=1;self.seconds[source].append(time.perf_counter()-begin);return b
 def close(self):
  self.old.close();self.db.close()
  if self.proc:
   self.proc.stdin.close();self.proc.wait(timeout=60);assert self.proc.returncode==0
   self.err.close()
def overlap(families,contexts):
 old=read(OLD/"data/episodes.json")
 oldtext={normalize(e["context"]) for e in old};oldsign={event_signature(e["events"]) for e in old}
 oldclauses={normalize(x["text"]) for e in old for x in e["events"]}
 seen={};by_split=collections.defaultdict(set);signsplit={};shared=0
 for c in contexts:
  text=normalize(" ".join(e["text"] for e in c["events"]));signature=event_signature(c["events"])
  assert text not in oldtext and signature not in oldsign,"Old P129 episode overlap"
  if text in seen:assert seen[text]==c["split"]
  if signature in signsplit:assert signsplit[signature]==c["split"]
  seen[text]=c["split"];signsplit[signature]=c["split"]
  for e in c["events"]:
   t=normalize(e["text"]);by_split[c["split"]].add(t);shared+=t in oldclauses
 assert len({f["signature"] for f in families})==144
 return dict(full_context_cross_split=0,event_signature_cross_split=0,family_signature_cross_split=0,
  old_p129_full_context_overlap=0,old_p129_event_set_overlap=0,old_p129_clause_occurrences_shared=shared,
  unique_clauses={k:len(v) for k,v in by_split.items()},
  shared_unique_clauses={a+"--"+b:len(by_split[a]&by_split[b]) for a,b in itertools.combinations(by_split,2)},
  templates_shared=True,independent_natural_language_claim=False)
def prepare():
 if (BASE/"data/manifest.json").exists():verify_data();log("DATA reused, verified");return
 from tokenizers import Tokenizer
 families,contexts=generate();ov=overlap(families,contexts)
 tok=Tokenizer.from_file(str(MODEL/"tokenizer.json"))
 labels=[tok.encode(" "+a,add_special_tokens=False).ids for a in "ABCD"]
 assert all(len(a)==1 for a in labels) and len({a[0] for a in labels})==4
 native=Native();counts=collections.Counter();lengths={a:[] for a in ARMS};records=collections.defaultdict(list)
 statuses=collections.Counter();source_compare=collections.Counter();start=time.perf_counter()
 try:
  for ci,c in enumerate(contexts):
   sentences=[e["text"] for e in c["events"]];native_start=time.perf_counter()
   bindings=[native.get(s) for s in sentences]
   evidence=build_evidence(sentences,bindings);c["evidence"]=evidence
   c["native_and_evidence_seconds"]=time.perf_counter()-native_start
   statuses.update(e["status"] for e in evidence)
   # Diagnostic only; these reference roles never enter build_evidence.
   for e,b in zip(c["events"],bindings):
    a=b.get("conditional_role_answer")
    if not a:source_compare["unavailable"]+=1;continue
    expected={"subject":e["subject"],"object":e["object"],"predicate":e["verb"],"possessor":e["owner"]}
    valid=all((e["word_identity"][a[k]] if a[k] is not None else None)==val for k,val in expected.items())
    source_compare["roles_match" if valid else "roles_differ"]+=1
   target=c["events"][c["target_event"]]
   for role in ("owner","subject"):
    question=(cap(target["subject"])+f' kimin {target["possacc"]} {target["past"]}?' if role=="owner"
      else cap(target["object_phrase"])+f' kim {target["past"]}?')
    answer=target[role] or "Belirtilmedi"
    category="subject" if role=="subject" else "owner_present" if c["owner_present"] else "owner_absent"
    prompts={};ids={};prep_seconds={}
    for a in ARMS:
     tick=time.perf_counter();prompts[a]=render(c["context"],evidence,question,c["choices"],a)
     ids[a]=tok.encode(prompts[a],add_special_tokens=False).ids;prep_seconds[a]=time.perf_counter()-tick
    assert all(0<len(x)<=512 for x in ids.values()),(c["id"],{a:len(x) for a,x in ids.items()})
    row=dict(id=c["id"]+":"+role,context_id=c["id"],family_id=c["family_id"],family_signature=c["family_signature"],
      split=c["split"],role=role,category=category,owner_present=c["owner_present"],order=c["order"],
      context=c["context"],question=question,choices=c["choices"],target=c["choices"].index(answer),
      answer=answer,evidence=evidence,prompts=prompts,ids=ids,
      native_and_evidence_seconds=c["native_and_evidence_seconds"],serialization_tokenization_seconds=prep_seconds,
      target_event_reference_only=c["target_event"],reference_status="AGENT_SYNTHETIC_DRAFT")
    records[c["split"]].append(row);counts[c["split"]]+=1
    for a in ARMS:lengths[a].append(len(ids[a]))
   if ci%64==0:log(f"PREPARE {ci}/{len(contexts)}")
 finally:native.close()
 assert dict(counts)==dict(train=512,dev=128,assessment=512)
 for part,rr in records.items():
  with (BASE/"data"/(part+".jsonl")).open("w",encoding="utf8",newline="\n") as f:
   for r in rr:f.write(json.dumps(r,ensure_ascii=False)+"\n")
 save(BASE/"data/families.json",families);save(BASE/"data/contexts.json",contexts)
 save(BASE/"data/overlap.json",ov)
 review=["P131 — Ajan tasarımı referans dökümü; insan gold değildir.\n"]
 for c in contexts:
  review.extend([c["id"],c["context"]])
  for r in records[c["split"]]:
   if r["context_id"]==c["id"]:review.append(r["question"]+" -> "+r["answer"])
  review.append("")
 (BASE/"data/REFERENCE-REVIEW.txt").write_text("\n".join(review),encoding="utf8")
 source_names=["scripts/dataset.py","scripts/evidence.py","scripts/common.py"]
 files=[p for p in (BASE/"data").iterdir() if p.is_file() and p.name!="manifest.json"]
 save(BASE/"data/manifest.json",dict(status="PASS",at=now(),protocol_sha256=sha(BASE/"protocol.json"),
  preparation_sources={n:sha(BASE/n) for n in source_names},files_sha256={p.name:sha(p) for p in files},
  rows=dict(counts),families=dict(train=64,dev=16,assessment=64),contexts=576,label_token_ids=[x[0] for x in labels],
  token_lengths={a:dict(min=min(v),max=max(v),mean=sum(v)/len(v)) for a,v in lengths.items()},
  native_statuses=dict(statuses),native_reference_comparison=dict(source_compare),native_calls=dict(native.counts),
  preparation_seconds=time.perf_counter()-start,native_lookup_seconds={k:dict(total=sum(v),count=len(v)) for k,v in native.seconds.items()},
  overlap=ov,annotation="AGENT_SYNTHETIC_DRAFT",training_started=False,closed_test_accessed=False))
 log("DATA ready "+str(dict(counts)))
if __name__=="__main__":prepare()
