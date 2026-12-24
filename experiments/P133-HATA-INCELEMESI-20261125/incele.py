"""Frozen-output audit only; no model/native execution, training or fresh predictions."""
from pathlib import Path
import os,sys,json,hashlib,collections,re,array,datetime
OUT=Path(__file__).resolve().parent;E=OUT.parent;R=E/"P133-R1-20261125";P132=E/"P132-20261125";P131=E/"P131-20261125"
os.environ.update(TEMP=str(OUT/"tmp"),TMP=str(OUT/"tmp"),TMPDIR=str(OUT/"tmp"),PYTHONDONTWRITEBYTECODE="1")
sys.dont_write_bytecode=True
class NoExecution:
 def find_spec(self,name,path=None,target=None):
  if name.split(".")[0] in ("torch","transformers","peft","model_adapter","native"):
   raise RuntimeError("No model/native execution during frozen-output review")
sys.meta_path.insert(0,NoExecution());sys.path.insert(0,str(R/"scripts"))
from views import render_views
from matcher import context_view,parse_question,route,deterministic
from evidence_legacy import INSTRUCTION
from tokenizers import Tokenizer
ARMS=("N","T","F","S","SF")
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def rows(p):return [json.loads(x) for x in p.read_text(encoding="utf8").splitlines()]
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def save(name,x):(OUT/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
def verify():
 pins=read(OUT/"kaynak-makbuzu.json")["files_sha256"]
 for path,h in pins.items():assert sha(path)==h,path
 root=Path("C:/TurkTokenizer")
 lock=read(root/"releases/p21-stable/lock.json")
 for path,h in lock["files_sha256"].items():assert sha(root/path)==h,path
 assert read(R/"STATUS.json")["model_predictions"]==1600 and read(R/"STATUS.json")["phase"]=="COMPLETE"
 return dict(status="PASS",pinned_sources=len(pins),P21_files=len(lock["files_sha256"]),R1_calls_unchanged=1600)
def shape(ids):
 n=len(ids);assert 0<n<=512 and array.array("q").itemsize==8 and sys.byteorder=="little"
 digest=lambda data:hashlib.sha256(data).hexdigest()
 return dict(shape=[1,512],active=n,pad=151643,padding_side="right",mask_dtype="torch.bool",last_active=n-1,
  ids_sha256=digest(array.array("q",ids+[151643]*(512-n)).tobytes()),
  mask_sha256=digest(bytes([1]*n+[0]*(512-n))),
  position_sha256=digest(array.array("q",list(range(n))+[n-1]*(512-n)).tobytes()))
def summary(rr,arm="SF"):
 return dict(rows=len(rr),families=len({x["family_id"] for x in rr}),correct=sum(x["predictions"][arm]==x["target"] for x in rr),ids=[x["id"] for x in rr])
def compact(r):
 return {k:r[k] for k in ("id","family_id","role","owner_present","order","question","choices","target","answer","context")}
def main():
 external=verify()
 rr=rows(R/"results/all-288-questions.jsonl");errors=[r for r in rr if r["predictions"]["SF"]!=r["target"]];assert len(errors)==4
 families={r["family_id"] for r in errors};assert families=={"new_assessment:F018","assessment:F029"}
 inputs={r["id"]:r for r in rows(R/"data/inputs/main.jsonl")}
 public={r["id"]:r for r in rows(R/"data/public/main.jsonl")}
 cv={r["id"]:r for r in rows(R/"data/public/context-evidence.jsonl")}
 raw={(r["id"],r["arm"]):r for r in rows(R/"results/predictions.jsonl") if r["phase"]=="main"}
 tok=Tokenizer.from_file(str(E/"hf-runtime-v1/Qwen3-0.6B-Base/tokenizer.json"))
 assert read(R/"data/manifest.json")["label_token_ids"]==[362,425,356,422]
 cases=[]
 for r in errors:
  rid=r["id"];i=inputs[rid];p=public[rid];c=cv[i["context_id"]]
  computed=context_view(c["sentences"],c["bindings"]);assert computed==c["view"]
  q=parse_question(p["question"],i["query_candidates"]);routing=route(q,computed)
  assert q==i["query"] and routing==i["routing"]
  assert q["requested_role"]=="SUBJECT" and routing["routing_state"]=="UNIQUE"
  sid=routing["selected_event_id"];chosen=next(x for x in computed if x["sentence_id"]==sid)
  d=deterministic(q,routing,computed,p["choices"],i["option_candidates"])
  assert d==i["D"] and d["prediction"]==r["target"]
  x=render_views(p["context"],p["question"],p["choices"],q,routing,computed)
  assert x["prompts"]==i["prompts"] and x["computed_field"]==i["computed_field"] and x["cropping_applied"]
  field=x["display_field"];src=field["source"]
  assert field["state"]=="SOURCE_FIELD" and field["field"]=="subject"
  assert chosen["text"][src["start"]:src["end"]]==field["value"] and field["value"].lower()=="ressam"
  assert chosen["owner_state"]=="NO_OVERT_OWNER" and field["anchor"]["complete"]
  assert r["predictions"]["SF"]==r["predictions"]["S"]==r["choices"].index("Belirtilmedi")
  assert r["predictions"]["N"]!=r["target"]
  per_arm={}
  absent=r["choices"].index("Belirtilmedi");gold=r["target"]
  for arm in ARMS:
   ids=tok.encode(i["prompts"][arm],add_special_tokens=False).ids
   assert ids==i["ids"][arm] and shape(ids)==raw[rid,arm]["shape"]
   assert r["logits"][arm]==raw[rid,arm]["logits"] and r["probabilities"][arm]==raw[rid,arm]["probabilities"]
   per_arm[arm]=dict(answer=r["choices"][r["predictions"][arm]],prediction=r["predictions"][arm],
    logits=r["logits"][arm],probabilities=r["probabilities"][arm],P_gold=r["probabilities"][arm][gold],
    P_absence=r["probabilities"][arm][absent],absence_minus_gold_logit=r["logits"][arm][absent]-r["logits"][arm][gold],
    active_tokens=len(ids),shape=raw[rid,arm]["shape"])
  assert per_arm["SF"]["P_absence"]>per_arm["S"]["P_absence"]
  pairs=dict(same_context_owner=rid.rsplit(":",1)[0]+":owner",
   present_subject=rid.replace(":absent:",":present:"),other_order=rid.replace(":A:",":B:") if ":A:" in rid else rid.replace(":B:",":A:"))
  neighbors={name:next(z for z in rr if z["id"]==other) for name,other in pairs.items()}
  assert neighbors["same_context_owner"]["predictions"]["SF"]==neighbors["same_context_owner"]["target"]
  assert neighbors["present_subject"]["predictions"]["SF"]==neighbors["present_subject"]["target"]
  norm=lambda text:re.sub(r"C[123]","C#",text)
  assert norm(i["prompts"]["SF"])==norm(inputs[pairs["other_order"]]["prompts"]["SF"])
  assert norm(i["prompts"]["S"])==norm(inputs[pairs["other_order"]]["prompts"]["S"])
  cases.append(dict(**compact(r),cohort=r["cohort"],selected_clause=chosen["text"],selected_event_id=sid,
   field_line=i["field_line"],computed_field=field,subject_candidates=chosen["anchors"]["subject"],
   object_candidates=chosen["anchors"]["object"],query_object_candidates=q["anchors"]["object"],
   routing=routing,D=d,prompts=i["prompts"],arms=per_arm,
   field_append_increases_absence_gap=per_arm["SF"]["absence_minus_gold_logit"]-per_arm["S"]["absence_minus_gold_logit"],
   SF_A_B_equal_except_C_id=True,counterparts=neighbors))
 neighborhood=[r for r in rr if r["family_id"] in families];assert len(neighborhood)==16
 cohorts={
  "all_subject":[r for r in rr if r["role"]=="subject"],
  "subject_owner_present":[r for r in rr if r["role"]=="subject" and r["owner_present"]],
  "subject_owner_absent":[r for r in rr if r["role"]=="subject" and not r["owner_present"]],
  "exact_question":[r for r in rr if r["question"]=="Resmi kim sildi?"],
  "exact_question_other_subject":[r for r in rr if r["question"]=="Resmi kim sildi?" and r["answer"]!="ressam"],
  "ressam_subject":[r for r in rr if r["role"]=="subject" and r["answer"]=="ressam"],
  "ressam_other_question":[r for r in rr if r["role"]=="subject" and r["answer"]=="ressam" and r["question"]!="Resmi kim sildi?"],
  "same_families_owner":[r for r in neighborhood if r["role"]=="owner"],
  "same_families_present_subject":[r for r in neighborhood if r["role"]=="subject" and r["owner_present"]],
  "ressam_yaziyi":[r for r in rr if r["question"]=="Yazıyı kim sildi?" and r["answer"]=="ressam"]}
 counts={name:summary(rs) for name,rs in cohorts.items()}
 assert (counts["subject_owner_absent"]["correct"],counts["subject_owner_absent"]["rows"])==(68,72)
 assert (counts["exact_question_other_subject"]["correct"],counts["exact_question_other_subject"]["rows"])==(2,2)
 assert counts["ressam_other_question"]["correct"]==counts["ressam_other_question"]["rows"]==16
 train=rows(P131/"data/train.jsonl");tc=[c for c in read(P131/"data/contexts.json") if c["split"]=="train"]
 trainq=[r for r in train if r["question"]=="Resmi kim sildi?"]
 trainressam=[r for r in train if r["role"]=="subject" and r["answer"]=="ressam"]
 events=[dict(context_id=c["id"],family_id=c["family_id"],**ev) for c in tc for ev in c["events"]]
 training=dict(rows=len(train),contexts=len(tc),subject_rows=sum(r["role"]=="subject" for r in train),
  subject_absence_labels=sum(r["role"]=="subject" and r["answer"]=="Belirtilmedi" for r in train),
  exact_question_rows=len(trainq),exact_question_families=len({r["family_id"] for r in trainq}),
  exact_question_answers=dict(collections.Counter(r["answer"] for r in trainq)),
  exact_question_ressam=sum(r["answer"]=="ressam" for r in trainq),
  ressam_subject_rows=len(trainressam),ressam_absent_subject_rows=sum(not r["owner_present"] for r in trainressam),
  ressam_resim_event_occurrences=sum(e["subject"]=="ressam" and e["object"]=="resim" for e in events),
  ressam_resim_sil_event_occurrences=sum(e["subject"]=="ressam" and e["object"]=="resim" and e["verb"]=="sil" for e in events),
  all_N_prompts_same_instruction=all(r["prompts"]["N"].startswith(INSTRUCTION) for r in train),
  new_role_trace_prompts=sum("Soru çözümlemesi:" in r["prompts"]["N"] for r in train),
  exact_question_examples=[compact(r) for r in trainq],
  ressam_absent_examples=[compact(r) for r in trainressam if not r["owner_present"]],
  boundary="P131 task training only; unknown base-model pretraining is not characterized.")
 assert training["exact_question_rows"]==10 and training["exact_question_families"]==5
 assert training["exact_question_ressam"]==training["ressam_resim_event_occurrences"]==training["subject_absence_labels"]==0
 oldall=rows(P132/"analysis/768-SORU.jsonl")
 archived_exact=[r for r in oldall if r["question"]=="Resmi kim sildi?"];assert len(archived_exact)==10
 crossbase=E/"P131-CAPRAZ-KONTROL-20261125/v2";cross=read(crossbase/"all-512.json")
 instruction=dict(original=read(crossbase/"protocol.json")["original_instruction"],
  scoped=read(crossbase/"protocol.json")["scoped_instruction"],current_instruction=INSTRUCTION,
  scope="Historical N/N old-vs-scoped wording, shared microbatch=2 with variable batch widths; not P133 SF [1,512].")
 for arm in ("N-NO","N-NS"):
  instruction[arm]=dict(errors=sum(not r["cells"][arm]["correct"] for r in cross),
   owner_absent_errors=sum(not r["cells"][arm]["correct"] and r["category"]=="owner_absent" for r in cross),
   subject_errors=sum(not r["cells"][arm]["correct"] and r["category"]=="subject" for r in cross))
 instruction["fixed"]=sum(not r["cells"]["N-NO"]["correct"] and r["cells"]["N-NS"]["correct"] for r in cross)
 instruction["broken"]=sum(r["cells"]["N-NO"]["correct"] and not r["cells"]["N-NS"]["correct"] for r in cross)
 instruction["F029_cases"]=[{k:r[k] for k in ("id","question","answer","choices","cells")} for r in cross if r["id"] in {x["id"] for x in errors}]
 assert (instruction["N-NO"]["errors"],instruction["N-NS"]["errors"],instruction["fixed"],instruction["broken"])==(14,31,4,21)
 result=dict(status="FROZEN_OUTPUT_REVIEW",cases=cases,family_neighborhood=neighborhood,cohorts=cohorts,
  cohort_counts=counts,training=training,archived_P132_exact_question=archived_exact,prior_instruction=instruction,
  note="Four errors are two family variants, not four independent failures. Probabilities are conditional over four option tokens, not calibrated confidence.",
  new_model_calls=0,new_native_calls=0,training_steps=0)
 save("inceleme.json",result)
 overview=dict(status="PASS",cases=4,families=2,neighborhood=16,cohort_counts=counts,
  training={k:v for k,v in training.items() if not k.endswith("examples")},
  cases_numeric=[dict(id=c["id"],clause=c["selected_clause"],field=c["field_line"],
   SF_P_absence=c["arms"]["SF"]["P_absence"],SF_P_gold=c["arms"]["SF"]["P_gold"],
   S_gap=c["arms"]["S"]["absence_minus_gold_logit"],SF_gap=c["arms"]["SF"]["absence_minus_gold_logit"],
   added_field_gap_increase=c["field_append_increases_absence_gap"]) for c in cases],
  prior_scope_counts={k:v for k,v in instruction.items() if k in ("N-NO","N-NS","fixed","broken")},
  recomputed_prompt_token_shape_views=20,wrong_readout_excluded=True,current_output_ids=[362,425,356,422],
  source_integrity=external,new_model_calls=0,new_native_calls=0,training_steps=0)
 save("ozet.json",overview)
 after=verify();assert after==external
 assert not {"torch","transformers","peft","model_adapter","native"}&set(sys.modules)
 print(json.dumps({k:overview[k] for k in ("status","cases_numeric","cohort_counts","training","prior_scope_counts","source_integrity","new_model_calls")},ensure_ascii=False,indent=2))
if __name__=="__main__":main()
