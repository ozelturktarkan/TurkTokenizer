
from common import *
import re,unicodedata,urllib.request,collections,math
from tokenizers import Tokenizer

def normalize(text):
 return " ".join(re.findall(r"\w+",unicodedata.normalize("NFC",text).replace("I","ı").replace("İ","i").lower()))
def shingles(s):
 w=s.split();return set(tuple(w[i:i+5]) for i in range(len(w)-4))
def fetch(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"TurkTokenizer-P120-research"}),timeout=120) as r:return r.read()
def sources():
 protocol=read(BASE/"controls/protocol.json")
 source=ROOT/"results_architecture_p56/bpe-training-texts.json";train=read(source)
 assert len(train)==12090
 write(BASE/"data/train.json",train)
 tok=Tokenizer.from_file(str(ROOT/"results_architecture_p56/bpe32k.json"))
 meta=json.loads(fetch("https://api.github.com/repos/TQuad/turkish-nlp-qa-dataset/commits/master"))
 commit=meta["sha"];assert re.fullmatch("[a-f0-9]{40}",commit)
 url=f"https://raw.githubusercontent.com/TQuad/turkish-nlp-qa-dataset/{commit}/dev-v0.1.json"
 raw=fetch(url);(BASE/"data/tquad-dev-source.json").write_bytes(raw)
 (BASE/"data/tquad-README.md").write_bytes(fetch(f"https://raw.githubusercontent.com/TQuad/turkish-nlp-qa-dataset/{commit}/README.md"))
 write(BASE/"data/source-provenance.json",dict(url=url,commit=commit,sha256=sha(BASE/"data/tquad-dev-source.json"),source_repository=protocol["evaluation"]["source"],use="context paragraphs only; QA annotations unused",fetched_utc=now()))
 known=[("P56TRAIN:"+str(x["id"]),x["text"]) for x in train]
 used=[source,ROOT/"results_architecture_p56/bpe32k.json"]
 for rel in ["training/a1-large-v1/train.jsonl","training/a1-large-v1/dev.jsonl","training/a1-large-v1/calib.jsonl"]:
  p=ROOT/rel;used.append(p)
  with p.open(encoding="utf8") as f:
   for line in f:
    x=json.loads(line);known.append((rel+":"+str(x["id"]),x["text"]))
 for rel in ["results_architecture_p56/p55-inputs.json","results_architecture_p56/task-eval.json"]:
  p=ROOT/rel;used.append(p);known.extend((rel+":"+str(x["id"]),x["text"]) for x in read(p))
 # Only a previously isolated TRAIN-derived artifact; never reopen the mixed corpus.
 import gzip
 p=ROOT/"results_architecture_p21/inner-aligned-source.jsonl.gz";used.append(p)
 unique_train=set()
 with gzip.open(p,"rt",encoding="utf8") as f:
  for line in f:
   row=json.loads(line);text=row["text"]
   if text not in unique_train:
    unique_train.add(text);known.append(("P21-INNER-TRAIN:"+str(len(unique_train)),text))
 normalized=[normalize(t) for _,t in known]; sets=[shingles(t) for t in normalized]
 inv=collections.defaultdict(set)
 for i,s in enumerate(sets):
  for sh in s:inv[sh].add(i)
 groups={};allrows=[];seen={};deduplicated=[];matches=[]
 data=json.loads(raw)
 for di,doc in enumerate(data["data"]):
  group=normalize(doc["title"]) or "untitled-"+str(di)
  for pi,para in enumerate(doc["paragraphs"]):
   text=para["context"];norm=normalize(text);ident=f"tquad-dev:{di}:{pi}"
   duplicate=norm in seen
   if duplicate:deduplicated.append(dict(id=ident,duplicate_of=seen[norm],group=group))
   else:
    seen[norm]=ident
    allrows.append(dict(id=ident,group=group,text=text))
   # Even a duplicate paragraph must propagate contamination to every title.
   s=shingles(norm);candidates=set()
   for sh in s:candidates.update(inv.get(sh,()))
   exacts=[i for i,v in enumerate(normalized) if norm==v or (min(len(v),len(norm))>=40 and (v in norm or norm in v))]
   candidates.update(exacts)
   for i in sorted(candidates):
    z=sets[i];inter=len(s&z);union=len(s|z);small=min(len(s),len(z))
    j=inter/union if union else 0;contain=inter/small if small else 0
    if i in exacts or j>=.8 or (inter>=5 and contain>=.8):
     matches.append(dict(eval_id=ident,group=group,known_id=known[i][0],exact_or_substring=i in exacts,jaccard=j,containment=contain,shared_shingles=inter))
  groups[group]=doc["title"]
 excluded={m["group"] for m in matches}
 evaluation=[r for r in allrows if r["group"] not in excluded]
 assert evaluation,"No untouched evaluation remains"
 for row in evaluation:
  e=tok.encode(row["text"],add_special_tokens=False)
  assert tok.decode(e.ids)==row["text"],row["id"]
  row["ids"]=e.ids
 write(BASE/"data/eval.json",evaluation)
 write(BASE/"data/overlap-audit.json",dict(known_texts=len(known),known_unique=len(set(normalized)),raw_documents=len(data["data"]),raw_paragraphs=sum(len(x["paragraphs"]) for x in data["data"]),deduplicated=deduplicated,matches=matches,excluded_groups=sorted(excluded),kept_groups=len({r["group"] for r in evaluation}),kept_paragraphs=len(evaluation),closed_internal_test_opened_in_this_execution=False,prior_P121_access_deviation="See P121-20260923/INVALIDATED.json; prior preparation read mixed corpus and was invalidated",overlap_scope_limit="P21 inner-aligned-source covers a filtered TrMor TRAIN subset, not all teacher training documents"))
 write(BASE/"data/external-input-hashes.json",{str(p):sha(p) for p in used})
 write(BASE/"data/source-summary.json",dict(train_documents=len(train),train_bytes=sum(len(r["text"].encode()) for r in train),eval_documents=len(evaluation),eval_groups=len({r["group"] for r in evaluation}),eval_bytes=sum(len(r["text"].encode()) for r in evaluation),eval_content_tokens=sum(len(r["ids"]) for r in evaluation),bpe_vocab=tok.get_vocab_size(),roundtrip_eval="PASS"))
 log("source selection and known-data overlap audit complete")

def pack():
 from teacher_features import feature_indices,surface_features
 train=read(BASE/"data/train.json");schema=read(BASE/"data/teacher-schema.json")
 raw=[json.loads(l) for l in (BASE/"data/teacher.jsonl").read_text(encoding="utf8").splitlines()]
 assert len(train)==len(raw)
 tok=Tokenizer.from_file(str(ROOT/"results_architecture_p56/bpe32k.json"));v=tok.get_vocab_size()
 config=dict(vocab_size=v+3,aux_labels=schema["dimension"],bos_id=v,eos_id=v+1,pad_id=v+2,**read(BASE/"controls/protocol.json")["model"])
 config.pop("tied_embedding")
 chunks=[];events=[];counts=collections.Counter();longest=0;align_examples=[]
 for textrow,trow in zip(train,raw):
  assert textrow["id"]==trow["id"]
  assert hashlib.sha256(textrow["text"].encode("utf8")).hexdigest()==trow["text_sha256"]
  text=textrow["text"];e=tok.encode(text,add_special_tokens=False);assert tok.decode(e.ids)==text,textrow["id"]
  offsets=e.offsets;longest=max(longest,len(e.ids));bypos={}
  for w in trow["words"]:
   counts["accepted_teacher_words"]+=1
   assert text[w["start"]:w["end"]]==w["surface"]
   # Last byte-piece with exact codepoint end. No token crossing into a following word.
   pos=[j for j,(a,b) in enumerate(offsets) if b==w["end"] and a<w["end"] and b>w["start"]]
   if not pos:counts["unalignable_teacher_words"]+=1;continue
   j=max(pos)+1
   if j in bypos:raise ValueError("Two teacher words map to one BPE boundary")
   m=feature_indices(w,schema);s=surface_features(w["surface"],schema["dimension"])
   idx=len(events);events.append(dict(morph=m,surface=s,train_id=textrow["id"],start=w["start"],end=w["end"]))
   bypos[j]=idx;counts["aligned_teacher_words"]+=1
   if len(align_examples)<32:align_examples.append(dict(id=textrow["id"],surface=w["surface"],span=[w["start"],w["end"]],token_position=j,bpe_offset=offsets[j-1]))
  seq=[v]+e.ids+[v+1]
  for start in range(0,len(seq)-1,256):
   stop=min(start+256,len(seq)-1)
   idxs=[[p-start,ev] for p,ev in bypos.items() if start<=p<stop]
   chunks.append(dict(id=textrow["id"],start=start,x=seq[start:stop],y=seq[start+1:stop+1],aux=idxs))
   counts["train_target_tokens"]+=stop-start
 write(BASE/"data/model-config.json",config)
 write(BASE/"data/train-packed.json",chunks);write(BASE/"data/train-events.json",events)
 assert counts["train_target_tokens"]==sum(len(tok.encode(r["text"]).ids)+1 for r in train)
 counts["chunks"]=len(chunks);counts["event_vectors"]=len(events);counts["longest_bpe_document"]=longest
 write(BASE/"data/packing-validation.json",dict(status="PASS",counts=dict(counts),sample_alignments=align_examples,roundtrip_train_documents=len(train),future_teacher_information_is_only_target=True))
 log("BPE and training-only teacher features packed")
if __name__=="__main__":
 if sys.argv[1]=="sources":sources()
 elif sys.argv[1]=="pack":pack()
 else:raise ValueError(sys.argv)

