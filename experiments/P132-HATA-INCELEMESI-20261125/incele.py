"""P132 33-case post-hoc audit: existing files only, no native/model/training calls."""
from pathlib import Path
import os,sys,json,hashlib,collections,math,re,struct,datetime
OUT=Path(__file__).resolve().parent
BASE=OUT.parent/"P132-20261125"
ROOT=Path("C:/TurkTokenizer")
os.environ.update(TEMP=str(OUT/"tmp"),TMP=str(OUT/"tmp"),TMPDIR=str(OUT/"tmp"),PYTHONDONTWRITEBYTECODE="1")
sys.dont_write_bytecode=True
class NoModel:
 def find_spec(self,fullname,path=None,target=None):
  if fullname.split(".")[0] in ("torch","transformers","peft","model_adapter","native"):
   raise RuntimeError("New model/native execution forbidden in this review")
sys.meta_path.insert(0,NoModel())
sys.path.insert(0,str(BASE/"scripts"))
from matcher import parse_question,context_view,route,select_field,render
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def rows(p):return [json.loads(s) for s in Path(p).read_text(encoding="utf8").splitlines()]
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def save(name,x):
 with (OUT/name).open("w",encoding="utf8",newline="\n") as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write("\n")
def timestamp():return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3))).isoformat()
def files():return {str(p):sha(p) for p in sorted(BASE.rglob("*")) if p.is_file()}
def verify_sources():
 receipt=read(BASE/"run-receipt.json")
 for rel,h in receipt["files_sha256"].items():assert sha(BASE/rel)==h,rel
 pins=read(BASE/"external-sources.json")["files_sha256"]
 for p,h in pins.items():assert sha(p)==h,p
 lock=read(ROOT/"releases/p21-stable/lock.json")
 assert sha(ROOT/"releases/p21-stable/lock.json")==receipt["p21_lock_sha256"]
 for rel,h in lock["files_sha256"].items():assert sha(ROOT/rel)==h,rel
 assert read(BASE/"STATUS.json")["phase"]=="COMPLETE"
 assert read(BASE/"STATUS.json")["model_predictions"]==2400
 assert not (BASE/"controls/inference-authorization.json").exists()
 return dict(status="PASS",p21_files=len(lock["files_sha256"]),external_files=len(pins),run_receipt_files=len(receipt["files_sha256"]),model_calls_still=2400)
def norm(s):return s.replace("I","ı").replace("İ","i").lower()
def ans(row,arm):
 i=row["predictions"][arm]
 return None if i is None else row["choices"][i]
def correctness(row,arm):return row["predictions"][arm]==row["target"]
def h64(x):return hashlib.sha256(struct.pack("<"+"q"*len(x),*x)).hexdigest()
def score(raw,gold):
 logits=raw["logits"];prob=raw["probabilities"];top=max(logits);ties=[i for i,v in enumerate(logits) if v==top]
 assert raw["prediction"]==ties[0]
 ex=[math.exp(v-top) for v in logits];den=sum(ex)
 assert all(abs(a/den-b)<2e-7 for a,b in zip(ex,prob))
 return dict(prediction=raw["prediction"],logits=logits,probabilities=prob,top_ties=ties,
  top_probability=prob[raw["prediction"]],gold_probability=prob[gold],
  chosen_minus_gold_logit=logits[raw["prediction"]]-logits[gold],
  top_minus_second_logit=top-sorted(logits)[-2])
def outcome(row):
 return dict(id=row["id"],order=row["order"],category=row["category"],answer=row["answer"],
  predictions={a:ans(row,a) for a in ("N","R","T","D")},correct={a:correctness(row,a) for a in ("N","R","T","D")})
def links(row,events):
 target=row["target_event_reference_only"];truth=events[target];value=ans(row,"T");found=[]
 for i,e in enumerate(events):
  if i==target:continue
  for role in ("subject","owner"):
   if e[role]==value:found.append(dict(event="C"+str(i+1),field=role,same_verb=e["verb"]==truth["verb"],
    same_object=e["object"]==truth["object"],source_text=e["text"]))
 return found
LABELS={
 "FALSE_ABSENCE_OWNER":"Açık sahibi varken Belirtilmedi",
 "FALSE_ABSENCE_SUBJECT":"Özne açıkken Belirtilmedi",
 "DUAL_ROLE_DISTRACTOR":"Aynı kişi: rakip sahip / başka fiilli özne",
 "OTHER_VERB_SUBJECT":"Başka fiilli olayın öznesi",
 "SAME_VERB_OWNER":"Aynı fiilli rakibin sahibi",
 "SAME_VERB_SUBJECT":"Aynı fiilli rakibin öznesi"}
def pattern(row,relations):
 if ans(row,"T")=="Belirtilmedi":
  assert row["category"] in ("subject","owner_present")
  return "FALSE_ABSENCE_SUBJECT" if row["category"]=="subject" else "FALSE_ABSENCE_OWNER"
 flags={(x["same_verb"],x["field"]) for x in relations}
 if flags=={(True,"owner"),(False,"subject")}:return "DUAL_ROLE_DISTRACTOR"
 if flags=={(False,"subject")}:return "OTHER_VERB_SUBJECT"
 if flags=={(True,"owner")}:return "SAME_VERB_OWNER"
 if flags=={(True,"subject")}:return "SAME_VERB_SUBJECT"
 raise AssertionError((row["id"],relations))
def main():
 external=verify_sources();before=files();notes=read(OUT/"vaka-notlari.json")["notes"]
 source=rows(BASE/"analysis/768-SORU.jsonl");ix={r["id"]:r for r in source}
 errors=[r for r in source if not correctness(r,"T")]
 assert len(errors)==33 and {r["id"] for r in errors}=={r["id"] for r in notes} and len(notes)==33
 notes={r["id"]:r for r in notes}
 raw={(r["id"],r["arm"]):r for r in rows(BASE/"results/predictions.jsonl") if r["phase"]=="main"}
 inputs={r["id"]:r for split in ("new_assessment","old_regression") for r in rows(BASE/f"data/inputs/{split}.jsonl")}
 public={r["id"]:r for split in ("new_assessment","old_regression") for r in rows(BASE/f"data/public/{split}.jsonl")}
 evidence={r["id"]:r for r in rows(BASE/"data/public/context-evidence.jsonl")}
 context_refs={r["id"]:r for r in read(BASE/"data/reference/contexts-new.json")+read(BASE.parent/"P131-20261125/data/contexts.json")}
 cases=[]
 for no,r in enumerate(errors,1):
  p=public[r["id"]];inp=inputs[r["id"]];ctx=evidence[p["context_id"]]
  cv=context_view(ctx["sentences"],ctx["bindings"]);q=parse_question(p["question"],inp["query_candidates"]);routing=route(q,cv)
  assert routing==inp["routing"] and q==inp["query"] and cv==ctx["view"]
  assert routing["routing_state"]=="UNIQUE" and routing["selected_event_id"]=="C"+str(r["target_event_reference_only"]+1)
  assert q["requested_role"]==("SUBJECT" if r["role"]=="subject" else "OVERT_OWNER")
  field=select_field(q,routing,cv);assert field==r["D"]["field"]
  events=context_refs[p["context_id"]]["events"];target=events[r["target_event_reference_only"]]
  ev=cv[r["target_event_reference_only"]];sid=routing["selected_event_id"]
  expected_person=target[r["role"]]
  if expected_person is None:
   assert field["state"]=="EXPLICIT_ABSENCE" and field["event_id"]==sid and ev["owner_state"]=="NO_OVERT_OWNER"
  else:
   k=target["word_identity"].index(expected_person)
   tokens=list(re.finditer(r"[^\W\d_]+",target["text"]))
   span=dict(sentence_id=sid,start=tokens[k].start(),end=tokens[k].end())
   assert field["source"]==span and field["value"]==target["text"][span["start"]:span["end"]]
   assert expected_person in {x[0] for x in field["anchor"]["lexical_identities"]}
  assert all(c["complete"] for c in cv)
  assert all(r[k] for k in ("query_role_correct","unique_correct_event","field_correct"))
  scores={}
  for arm in ("N","R","T"):
   pr=render(p["context"],[c["evidence"] for c in cv],p["question"],p["choices"],arm,q,routing)
   assert pr==inp["prompts"][arm]
   z=raw[r["id"],arm];ids=inp["ids"][arm];n=len(ids);sh=z["shape"]
   assert sh["shape"]==[1,512] and sh["active"]==n and sh["last_active"]==n-1
   assert sh["ids_sha256"]==h64(ids+[151643]*(512-n))
   assert sh["mask_sha256"]==hashlib.sha256(bytes([1]*n+[0]*(512-n))).hexdigest()
   assert sh["position_sha256"]==h64(list(range(n))+[n-1]*(512-n))
   scores[arm]=score(z,r["target"])
  trace=[line for line in inp["prompts"]["T"].splitlines() if line.startswith("Soru çözümlemesi:")]
  assert len(trace)==1 and "eşleşen_olay="+sid in trace[0]
  assert "kaynak_alanı" not in trace[0] and "kaynak_değeri" not in trace[0]
  swapped=ix[r["id"].replace(":"+r["order"]+":",":"+("B" if r["order"]=="A" else "A")+":")]
  assert r["question"]==swapped["question"] and r["choices"]==swapped["choices"] and r["target"]==swapped["target"]
  counterpart=ix[r["id"].replace(":present:",":absent:") if r["owner_present"] else r["id"].replace(":absent:",":present:")]
  other_role=ix[r["id"].rsplit(":",1)[0]+(":"+("owner" if r["role"]=="subject" else "subject"))]
  relations=links(r,events);pat=pattern(r,relations)
  field_support=[] if field["state"]=="EXPLICIT_ABSENCE" else field["anchor"]["lexical_identities"]
  if ans(r,"T")!="Belirtilmedi":
   assert all(x[0]!=ans(r,"T") for x in field_support),"Wrong answer cannot be an alternate lexical identity of the selected field"
   assert relations and all(x["event"]!=sid for x in relations)
  cases.append(dict(no=no,id=r["id"],split=r["split"],family_id=r["family_id"],category=r["category"],role=r["role"],
   pattern=pat,pattern_label=LABELS[pat],context=p["context"],question=p["question"],choices=p["choices"],
   target=r["target"],answer=r["answer"],selected_event=sid,target_event=target,events=events,
   source_field=field,owner_states={c["sentence_id"]:c["owner_state"] for c in cv},trace=trace[0],
   prompts=inp["prompts"],active_tokens={a:len(ids) for a,ids in inp["ids"].items()},
   predictions={a:ans(r,a) for a in ("N","R","T","D")},correct={a:correctness(r,a) for a in ("N","R","T","D")},
   scores=scores,D_state=r["D"]["state"],D_supported_options=r["D"]["supported_options"],wrong_source_relations=relations,
   other_order=outcome(swapped),owner_counterpart=outcome(counterpart),other_role=outcome(other_role),
   N_to_T_new_loss=correctness(r,"N"),R_to_T_new_loss=correctness(r,"R"),
   manual_review=notes[r["id"]],source_trace_verified=True,
   verified_failure_boundary="External query/event/field correct; SLM final option inconsistent; internal model attention/role selection unobserved"))
 famids={r["family_id"] for r in errors};cohort=[r for r in source if r["family_id"] in famids]
 assert len(famids)==20 and len(cohort)==160
 stats=dict(cases=len(cases),families=len(famids),family_neighborhood_questions=len(cohort),
  by_split=dict(collections.Counter(c["split"] for c in cases)),by_category=dict(collections.Counter(c["category"] for c in cases)),
  by_pattern={LABELS[k]:v for k,v in collections.Counter(c["pattern"] for c in cases).items()},
  D_correct=sum(c["correct"]["D"] for c in cases),D_abstain=sum(c["predictions"]["D"] is None for c in cases),
  other_order_T_correct=sum(c["other_order"]["correct"]["T"] for c in cases),
  other_role_T_correct=sum(c["other_role"]["correct"]["T"] for c in cases),
  N_to_T_new_loss=sum(c["N_to_T_new_loss"] for c in cases),R_to_T_new_loss=sum(c["R_to_T_new_loss"] for c in cases),
  T_top_softmax_ge90=sum(c["scores"]["T"]["top_probability"]>=.9 for c in cases),
  T_top_softmax_ge99=sum(c["scores"]["T"]["top_probability"]>=.99 for c in cases),
  all_query_event_source_checks_pass=True,SLM_selected_field_not_observed=True)
 owner_ledger={}
 for split in ("new_assessment","old_regression"):
  ss=[r for r in source if r["split"]==split and r["category"]=="owner_present"]
  transitions={}
  for arm in ("N","R"):
   transitions[arm+"-T"]=dict(fixed=[r["id"] for r in ss if not correctness(r,arm) and correctness(r,"T")],
    broken=[r["id"] for r in ss if correctness(r,arm) and not correctness(r,"T")])
  owner_ledger[split]=dict(n=len(ss),wrong={a:sum(not correctness(r,a) for r in ss) for a in ("N","R","T")},transitions=transitions)
 train=rows(BASE.parent/"P131-20261125/data/train.jsonl")
 manifest_labels=read(BASE/"data/manifest.json")["label_token_ids"]
 assert manifest_labels==read(BASE.parent/"P131-20261125/data/manifest.json")["label_token_ids"]
 traincontext={c["id"]:c for c in read(BASE.parent/"P131-20261125/data/contexts.json") if c["split"]=="train"}
 assert len(train)==512 and len(traincontext)==256
 triple=0;dual=0
 for c in traincontext.values():
  events=c["events"];personset={v for e in events for v in (e["subject"],e["owner"]) if v}
  triple+=len(personset)==3
  target=events[c["target_event"]]
  other=[e for i,e in enumerate(events) if i!=c["target_event"]]
  same=next(e for e in other if e["verb"]==target["verb"]);different=next(e for e in other if e["verb"]!=target["verb"])
  dual+=same["owner"]==different["subject"]
 training=dict(rows=512,contexts=256,trace_line_in_N_training=sum("Soru çözümlemesi:" in r["prompts"]["N"] for r in train),
  three_person_contexts=triple,competitor_owner_equals_other_verb_subject=dual,
  interpretation="Observed training input structure only; does not prove the internal shortcut learned by the model")
 assert training["trace_line_in_N_training"]==0 and triple==dual==256
 # Audit the narrow statements most likely to be overinterpreted.
 loss_owner=[c for c in cases if c["category"]=="owner_present" and c["N_to_T_new_loss"]]
 assert len(loss_owner)==3 and all(set(c["owner_states"].values())=={"OVERT_OWNER"} for c in loss_owner)
 assert {c["D_state"] for c in loss_owner}=={"ANSWER"}
 tie_case=next(c for c in cases if c["id"]=="new_assessment:F010:present:B:owner")
 assert tie_case["scores"]["R"]["top_ties"]==[2,3]
 assert stats["other_order_T_correct"]==21 and stats["T_top_softmax_ge90"]==20
 summary=dict(status="PASS",at=timestamp(),scope="AGENT_POSTHOC_EXISTING_OUTPUT_REVIEW_NOT_INDEPENDENT_HUMAN_GOLD",
  stats=stats,owner_ledger=owner_ledger,training_input_audit=training,case_ids=[c["id"] for c in cases],
  external=external,model_calls_added=0,native_calls_added=0,training_steps=0,
  certainty=dict(observed="Raw source spans, routed event, output options/logits, counterpart rows and serialization",
   supported_inference="No missing selected-event evidence; final SLM answer is not constrained to the computed field",
   unproven="Internal attention path, learned shortcut, semantic trace effect versus added tokens/positions"))
 save("inceleme.json",dict(summary=summary,cases=cases,family_neighborhood=[outcome(r) for r in cohort]))
 save("ozet.json",summary)
 save("kaynak-makbuzu.json",dict(at=timestamp(),p132_files_sha256=before,p21_lock_sha256=sha(ROOT/"releases/p21-stable/lock.json"),
  p131_train_sha256=sha(BASE.parent/"P131-20261125/data/train.jsonl"),p131_contexts_sha256=sha(BASE.parent/"P131-20261125/data/contexts.json")))
 from sunum import write_outputs
 write_outputs(OUT,summary,cases,cohort)
 assert before==files(),"Original P132 run changed during review"
 verify_sources()
 assert not {"torch","transformers","peft","model_adapter","native"}&set(sys.modules)
 save("inceleme-makbuzu.json",dict(status="PASS",at=timestamp(),model_calls_added=0,native_calls_added=0,training_steps=0,
  original_p132_unchanged=True,p21_unchanged=True,files_sha256={p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!="inceleme-makbuzu.json"}))
 print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
