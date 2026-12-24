"""P133 design artifact builder only. No pilot data package, native process or model execution."""
from pathlib import Path
import os,sys,json,hashlib,itertools,collections,datetime,html,importlib.metadata
OUT=Path(__file__).resolve().parent;EXP=OUT.parent
BASE=EXP/"P132-20261125";REVIEW=EXP/"P132-HATA-INCELEMESI-20261125"
ROOT=Path("C:/TurkTokenizer")
os.environ.update(TEMP=str(OUT/"tmp"),TMP=str(OUT/"tmp"),TMPDIR=str(OUT/"tmp"),
 PYTHONDONTWRITEBYTECODE="1",HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",TOKENIZERS_PARALLELISM="false")
sys.dont_write_bytecode=True
class NoExecution:
 def find_spec(self,name,path=None,target=None):
  if name.split(".")[0] in ("torch","transformers","peft","model_adapter","native"):
   raise RuntimeError("Model/native execution forbidden in plan-only task")
sys.meta_path.insert(0,NoExecution())
sys.path.insert(0,str(BASE/"scripts"))
from matcher import render,select_field
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def rows(p):return [json.loads(s) for s in Path(p).read_text(encoding="utf8").splitlines()]
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def save(name,x):
 with (OUT/name).open("w",encoding="utf8",newline="\n") as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write("\n")
def now():return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3))).isoformat()
def rank(text):return hashlib.sha256(("13320261125|"+text).encode()).hexdigest()
def source_files():
 pins=read(BASE/"external-sources.json")["files_sha256"].copy()
 for folder in (BASE,REVIEW):
  for p in sorted(folder.rglob("*")):
   if p.is_file():pins[str(p)]=sha(p)
 return pins
def verify(pins):
 for p,h in pins.items():assert sha(p)==h,p
 for folder,receipt in ((BASE,"run-receipt.json"),(REVIEW,"tamamlama-makbuzu.json")):
  for rel,h in read(folder/receipt)["files_sha256"].items():assert sha(folder/rel)==h,rel
 lock=read(ROOT/"releases/p21-stable/lock.json")
 assert sha(ROOT/"releases/p21-stable/lock.json")==read(OUT/"protocol.json")["frozen"]["p21_lock_sha256"]
 for rel,h in lock["files_sha256"].items():assert sha(ROOT/rel)==h,rel
 model=read(OUT/"protocol.json")["model"]
 assert sha(model["checkpoint"])==model["checkpoint_sha256"]
 assert read(BASE/"STATUS.json")["model_predictions"]==2400 and not (BASE/"controls/inference-authorization.json").exists()
 return dict(status="PASS",p21_files=len(lock["files_sha256"]),pinned_sources=len(pins),checkpoint_verified=True,P132_model_calls_unchanged=2400)
def select_cohort():
 allrows=rows(BASE/"analysis/768-SORU.jsonl")
 review=read(REVIEW/"inceleme.json");focus={r["family_id"] for r in review["cases"]}
 assert len(focus)==20
 families={f["id"]:f for f in read(BASE/"data/reference/families.json") if f["split"]=="new_assessment"}
 cells=((1,1),(1,2),(2,1),(2,2))
 pools={cell:sorted([fid for fid,f in families.items() if fid not in focus and (f["pattern"],f["panel"])==cell],key=rank) for cell in cells}
 def balance(ids,cat):return collections.Counter(r["target"] for r in allrows if r["family_id"] in ids and r["category"]==cat)
 combos=[]
 for cell in cells:
  combos.append([x for x in itertools.combinations(pools[cell],2) if cell!=(1,2) or "new_assessment:F013" in x])
 feasible=[]
 for parts in itertools.product(*combos):
  ids=tuple(sorted(itertools.chain.from_iterable(parts)))
  if all(len(balance(ids,c))==4 and len(set(balance(ids,c).values()))==1 for c in ("owner_present","owner_absent","subject")):feasible.append(ids)
 assert feasible
 new=min(feasible,key=lambda ids:rank("|".join(ids)))
 available={r["family_id"] for r in allrows if r["split"]=="old_regression"}-focus
 old=[]
 for letter in range(4):
  pool=sorted([fid for fid in available if next(r["target"] for r in allrows if r["family_id"]==fid and r["category"]=="owner_present")==letter],key=rank)
  forced=["assessment:F051"] if letter==3 else []
  old+=forced+[fid for fid in pool if fid not in forced][:2-len(forced)]
 controls=set(new)|set(old);assert len(controls)==16 and not focus&controls
 main=[r for r in allrows if r["family_id"] in focus|controls]
 assert len(main)==288 and len({r["id"] for r in main})==288
 sentinel_ids=[f"dev:F{i:03}:{tail}" for i in range(4) for tail in ("present:A:owner","present:B:subject","absent:B:owner","absent:A:subject")]
 dev={r["id"]:r for r in rows(BASE/"data/inputs/dev.jsonl")}
 assert len(sentinel_ids)==16 and all(x in dev for x in sentinel_ids)
 cohorts={}
 for name,ids in (("stress",focus),("controls",controls)):
  subset=[r for r in main if r["family_id"] in ids]
  cohorts[name]=dict(family_ids=sorted(ids),question_ids=[r["id"] for r in subset],families=len(ids),questions=len(subset),
   source_counts=dict(collections.Counter(r["split"] for r in subset)),categories=dict(collections.Counter(r["category"] for r in subset)))
 assert cohorts["stress"]["questions"]==160 and cohorts["controls"]["questions"]==128
 boundaries=[r["id"] for r in main if r["routing"]["routing_state"]!="UNIQUE"];assert len(boundaries)==4
 categories=collections.Counter(r["category"] for r in main)
 assert dict(categories)==dict(owner_present=72,owner_absent=72,subject=144)
 return dict(status="PLANNED_ID_LIST_ONLY_NOT_WORKING_DATASET",seed="13320261125",cohorts=cohorts,
  new_controls=list(new),old_controls=sorted(old),new_feasible_balanced_sets=len(feasible),
  control_balance={name:{c:dict(balance(ids,c)) for c in ("owner_present","owner_absent","subject")} for name,ids in (("new",new),("old",old))},
  main_question_ids=[r["id"] for r in main],main_count=288,family_count=36,
  routing_states=dict(collections.Counter(r["routing"]["routing_state"] for r in main)),D_states=dict(collections.Counter(r["D"]["state"] for r in main)),
  ambiguous_question_ids=boundaries,sentinel_ids=sentinel_ids,sentinel_field_states=dict(collections.Counter(dev[x]["D"]["field"]["state"] for x in sentinel_ids)),
  selection_bias="Seen error-family stress set plus prior-T-correct success controls and explicit ambiguity boundaries; no independent performance claim")
def field_line(query,field):
 # Design illustration only; future runtime must validate the full field/span contract.
 name={"SUBJECT":"özne","OVERT_OWNER":"açık_sahip","UNKNOWN":"belirsiz"}[query["requested_role"]]
 if field["state"]=="SOURCE_FIELD":
  p=field["source"];k=len(field["anchor"]["lexical_identities"]);assert k>0
  return f'Alan kanıtı: {name}={field["value"]} ({p["sentence_id"]}:{p["start"]}-{p["end"]}); durum=VAR; G0_kök='+("tek" if k==1 else "çoklu")+"."
 if field["state"]=="EXPLICIT_ABSENCE":
  assert query["requested_role"]=="OVERT_OWNER"
  return f'Alan kanıtı: açık_sahip=açık sahip belirtilmemiş ({field["event_id"]}); durum=YOK; G0_kök=uygulanmaz.'
 return f"Alan kanıtı: {name}=ÇÖZÜLEMEDİ; durum=BELİRSİZ; kaynak=—."
def illustration(public,query,routing,context_view):
 # Does not receive a reference, family ID, target event, D answer or reference root.
 field=select_field(query,routing,context_view);line=field_line(query,field)
 full=[c["evidence"] for c in context_view]
 n=render(public["context"],full,public["question"],public["choices"],"N",query,routing)
 t=render(public["context"],full,public["question"],public["choices"],"T",query,routing)
 eligible=routing["routing_state"]=="UNIQUE" and field["state"] in ("SOURCE_FIELD","EXPLICIT_ABSENCE")
 if eligible:
  selected=next(c for c in context_view if c["sentence_id"]==routing["selected_event_id"])
  assert selected["complete"]
  if field["state"]=="SOURCE_FIELD":
   p=field["source"];assert p["sentence_id"]==selected["sentence_id"]
   assert selected["text"][p["start"]:p["end"]]==field["value"]
  selected_context="["+selected["sentence_id"]+"] "+selected["text"]
  s=render(selected_context,[selected["evidence"]],public["question"],public["choices"],"T",query,routing)
 else:s=t
 def add(text):assert text.count("\nSoru: ")==1;return text.replace("\nSoru: ","\n"+line+"\nSoru: ",1)
 prompts=dict(N=n,T=t,F=add(t),S=s,SF=add(s))
 assert line in prompts["F"] and line in prompts["SF"]
 if not eligible:assert prompts["S"]==prompts["T"] and prompts["SF"]==prompts["F"]
 return dict(prompts=prompts,computed_field=field,field_line=line,cropping_applied=eligible)
def main():
 protocol=read(OUT/"protocol.json");pins=source_files();external=verify(pins)
 versions={k:importlib.metadata.version(k) for k in ("torch","transformers","peft","tokenizers")}
 assert versions==protocol["runtime"]["versions"]
 selection=select_cohort();save("secim-listesi.json",selection)
 from tokenizers import Tokenizer
 tok=Tokenizer.from_file(str(EXP/"hf-runtime-v1/Qwen3-0.6B-Base/tokenizer.json"))
 public={r["id"]:r for split in ("new_assessment","old_regression") for r in rows(BASE/f"data/public/{split}.jsonl")}
 inputs={r["id"]:r for split in ("new_assessment","old_regression") for r in rows(BASE/f"data/inputs/{split}.jsonl")}
 cv={r["id"]:r["view"] for r in rows(BASE/"data/public/context-evidence.jsonl")}
 selected_ids=["new_assessment:F010:present:A:owner","new_assessment:F016:absent:B:subject",
  "new_assessment:F003:absent:A:owner","new_assessment:F007:present:B:owner","new_assessment:F013:absent:A:owner"]
 examples=[];lengths=collections.defaultdict(list)
 for rid in selected_ids:
  assert rid in selection["main_question_ids"]
  p=public[rid];i=inputs[rid];x=illustration(p,i["query"],i["routing"],cv[p["context_id"]])
  assert x["computed_field"]==i["D"]["field"]
  for a in ("N","T"):
   assert x["prompts"][a]==i["prompts"][a]
   assert tok.encode(x["prompts"][a],add_special_tokens=False).ids==i["ids"][a]
  sizes={a:len(tok.encode(text,add_special_tokens=False).ids) for a,text in x["prompts"].items()}
  assert max(sizes.values())<=512
  for a,v in sizes.items():lengths[a].append(v)
  # The field cannot depend on choices; check one illustrative permutation.
  changed={**p,"choices":list(reversed(p["choices"]))}
  swapped=illustration(changed,i["query"],i["routing"],cv[p["context_id"]])
  assert swapped["field_line"]==x["field_line"] and swapped["computed_field"]==x["computed_field"]
  examples.append(dict(id=rid,status="DESIGN_VIEW_ONLY_NOT_MODEL_TESTED_NOT_RUNTIME_IMPLEMENTATION",
   provenance="Computed from frozen public P132 query/context without reference labels",question=p["question"],choices=p["choices"],
   field_line=x["field_line"],computed_field=x["computed_field"],cropping_applied=x["cropping_applied"],
   prompts=x["prompts"],token_counts=sizes))
 assert len(examples)==5 and sum(not x["cropping_applied"] for x in examples)==1
 save("tasarim-ornekleri.json",dict(status="DESIGN_ONLY",questions=5,prompts=25,examples=examples,
  actual_pilot_inputs_not_generated=True,model_calls=0))
 b=protocol["budget"]
 assert b["factorial_main_calls"]==288*4==1152
 assert b["main_calls"]==288*5==1440 and b["sentinel_calls"]==16*5*2==160
 assert b["total_model_calls"]==b["main_calls"]+b["sentinel_calls"]==1600
 assert protocol["preparation_checks"]["total_planned_CPU_cases"]==32+len(protocol["preparation_checks"]["new_cases"])==48
 assert {(x["field_display"],x["competing_events_removed"]) for x in protocol["arms"].values()}=={(0,0),(1,0),(0,1),(1,1)}
 # Algebra check only, not scoring candidate outputs.
 c=dict(T=0,F=1,S=0,SF=1)
 assert .5*((c["F"]-c["T"])+(c["SF"]-c["S"]))==1
 assert .5*((c["S"]-c["T"])+(c["SF"]-c["F"]))==0
 assert c["SF"]-c["S"]-c["F"]+c["T"]==0
 counts={a:dict(min=min(v),max=max(v)) for a,v in lengths.items()}
 checked=dict(status="PASS",at=now(),kind="PLAN_ARITHMETIC_SOURCE_AND_5_ILLUSTRATION_CHECKS_ONLY",
  external=external,versions=versions,cohort_questions=288,cohort_families=36,balanced_control_sources=True,
  ambiguous_main_rows=4,D_ambiguous_main_rows=10,sentinel_questions=16,sentinel_pairs_planned=80,
  factorial_cells=4,reference_model_view="N",planned_model_calls=1600,
  illustration_prompts=25,illustration_token_lengths=counts,N_T_illustrations_exact_P132=True,
  unknown_fallback_equalities=True,field_choice_permutation_invariance=True,
  all_actual_pilot_prompts_checked=False,planned_48_CPU_contracts_executed=False,
  model_calls=0,native_calls=0,training_steps=0,new_checkpoints=0)
 save("PLAN-KONTROL.json",checked)
 save("kaynak-makbuzu.json",dict(at=now(),files_sha256=pins,p21_lock_sha256=protocol["frozen"]["p21_lock_sha256"],
  N_checkpoint_sha256=protocol["model"]["checkpoint_sha256"],P21_files=166,source_status="READ_ONLY_FROZEN"))
 doc=(OUT/"DENEY-PLANI.txt").read_text(encoding="utf8")
 table='<table><tr><th>Bağlam</th><th>Alan eki yok</th><th>Alan eki var</th></tr><tr><th>Tam</th><td>T</td><td>F</td></tr><tr><th>Seçili olay</th><td>S</td><td>SF</td></tr></table>'
 body="<h1>P133 · Alan gösterimi ve rakip olay kontrolü</h1><p>PLAN_ONLY · Mevcut N modeli · Çıkarım ve eğitim başlatılmadı.</p>"+table
 body+="<p>160 stres + 128 kontrol = 288 görülmüş soru. N ayrı referans, D ayrı CPU kontrolü. Önerilen üst sınır 1.600 ileri hesap; şu anda çalıştırılan 0.</p>"
 body+="<details open><summary>Planın tamamı</summary><pre>"+html.escape(doc)+"</pre></details><h2>Beş tasarım örneği</h2><p>Bunlar yalnız sunum örnekleri ve CPU token ölçümleridir. Yeni model cevabı veya hazır çalışma paketi değildir.</p>"
 for x in examples:
  body+="<article><h3>"+html.escape(x["id"])+"</h3><p>"+html.escape(x["question"])+"</p><pre>"+html.escape(x["field_line"])+"</pre><p>Tokenlar: "+html.escape(str(x["token_counts"]))+"</p>"
  for arm,text in x["prompts"].items():body+="<details><summary>"+arm+"</summary><pre>"+html.escape(text)+"</pre></details>"
  body+="</article>"
 style="body{font:16px/1.6 system-ui,sans-serif;max-width:1100px;margin:30px auto;padding:0 20px;color:#20323c;background:#f7fafc}table{border-collapse:collapse;width:100%;background:white}th,td{border:1px solid #cad5dd;padding:12px;text-align:center}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:15px/1.65 system-ui,sans-serif;background:#edf3f7;padding:16px}article{background:white;padding:15px;margin:20px 0;border:1px solid #d1dce4}summary{cursor:pointer;font-weight:600}"
 page='<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>P133 pilot planı</title><style>'+style+"</style><body>"+body+"</body></html>"
 assert page.count("<article>")==5
 (OUT/"DENEY-PLANI.html").write_text(page,encoding="utf8")
 (OUT/"DURUM.txt").write_text("PLAN_ONLY\nPlan ve seçim listesi hazır. Çalışma verisi/paketi oluşturulmadı.\n5 tasarım sorusunun 25 görünümü CPU tokenizer ile kontrol edildi; bütün pilot girdileri henüz üretilmedi.\nModel/native çıkarımı 0; eğitim 0; yeni checkpoint 0.\n",encoding="utf8")
 verify(pins)
 assert not {"torch","transformers","peft","model_adapter","native"}&set(sys.modules)
 save("plan-makbuzu.json",dict(status="PLAN_ONLY",at=now(),files_sha256={p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!="plan-makbuzu.json"},
  P21_unchanged=True,old_experiments_unchanged=True,model_inference_started=False,native_execution_started=False,training_started=False))
 print(json.dumps(checked,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
