"""Replay frozen public evidence on CPU. No native process or model loading."""
from common import *
from matcher import context_view,parse_question,route,deterministic
from views import render_views
from shape import ARMS
import collections
def materialize():
 from tokenizers import Tokenizer
 tok=Tokenizer.from_file(str(MODEL/"tokenizer.json"))
 selection=read(PLAN/"secim-listesi.json")
 public={};oldinputs={};refs={}
 for split in ("dev","new_assessment","old_regression"):
  public.update({r["id"]:r for r in rows(OLD/f"data/public/{split}.jsonl")})
  oldinputs.update({r["id"]:r for r in rows(OLD/f"data/inputs/{split}.jsonl")})
  refs.update({r["id"]:r for r in rows(OLD/f"data/reference/{split}.jsonl")})
 contexts={c["id"]:c for c in rows(OLD/"data/public/context-evidence.jsonl")}
 stress=set(selection["cohorts"]["stress"]["question_ids"])
 artifact={};lengths=collections.defaultdict(list);contexts_used=set();identities=[]
 for split,ids in (("main",selection["main_question_ids"]),("sentinel",selection["sentinel_ids"])):
  pp=[];ii=[];rr=[]
  for rid in ids:
   p=public[rid];old=oldinputs[rid];c=contexts[p["context_id"]];contexts_used.add(c["id"])
   cc=context_view(c["sentences"],c["bindings"]);assert cc==c["view"]
   q=parse_question(p["question"],old["query_candidates"]);rt=route(q,cc)
   assert q==old["query"] and rt==old["routing"]
   x=render_views(p["context"],p["question"],p["choices"],q,rt,cc)
   d=deterministic(q,rt,cc,p["choices"],old["option_candidates"]);assert d==old["D"]
   assert x["computed_field"]==d["field"]
   for a in ("N","T"):assert x["prompts"][a]==old["prompts"][a]
   tokenids={a:tok.encode(x["prompts"][a],add_special_tokens=False).ids for a in ARMS}
   assert all(0<len(v)<=512 for v in tokenids.values()),rid
   for a in ("N","T"):assert tokenids[a]==old["ids"][a]
   for a,v in tokenids.items():lengths[a].append(len(v))
   pp.append(p);ii.append(dict(id=rid,context_id=p["context_id"],**x,ids=tokenids,query=q,routing=rt,D=d,
    query_candidates=old["query_candidates"],option_candidates=old["option_candidates"]))
   if split=="main":rr.append({**refs[rid],"cohort":"stress" if rid in stress else "controls"})
  artifact[f"public/{split}.jsonl"]=pp;artifact[f"inputs/{split}.jsonl"]=ii
  if split=="main":artifact["reference/main.jsonl"]=rr
 artifact["public/context-evidence.jsonl"]=[contexts[k] for k in sorted(contexts_used)]
 artifact["sentinels.json"]=selection["sentinel_ids"]
 artifact["selection.json"]=selection
 # Frozen previously reviewed diagnostic labels are kept outside the inference input.
 prior={r["id"]:r for r in rows(OLD/"analysis/768-SORU.jsonl")}
 artifact["reference/prior-diagnostics.jsonl"]=[{k:v for k,v in prior[rid].items() if k in
  ("id","query_role_correct","unique_correct_event","field_correct","failure_stage","inventory_diagnostics")}
  for rid in selection["main_question_ids"]]
 focus=read(EXP/"P132-HATA-INCELEMESI-20261125/inceleme.json")["cases"]
 artifact["reference/focus.json"]=dict(prior_33=[r["id"] for r in focus],
  owner_losses=["new_assessment:F010:present:A:owner","new_assessment:F010:present:B:owner","assessment:F007:present:A:owner"])
 oldpred=rows(OLD/"results/predictions.jsonl")
 artifact["reference/archived-NT.jsonl"]=[r for r in oldpred if r["phase"]=="main" and r["id"] in set(selection["main_question_ids"]) and r["arm"] in ("N","T")]
 assert len(artifact["reference/archived-NT.jsonl"])==576
 labels=[tok.encode(" "+a,add_special_tokens=False).ids for a in "ABCD"];assert all(len(x)==1 for x in labels)
 from readout import validate_readout
 validate_readout([x[0] for x in labels])
 meta=dict(rows=dict(main=288,sentinel=16),contexts=len(contexts_used),prompt_views=1520,
  main_prompt_views=1440,sentinel_unique_views=80,label_token_ids=[x[0] for x in labels],
  token_lengths={a:dict(min=min(v),max=max(v)) for a,v in lengths.items()},
  routing_states=dict(collections.Counter(r["routing"]["routing_state"] for r in artifact["inputs/main.jsonl"])),
  D_states=dict(collections.Counter(r["D"]["state"] for r in artifact["inputs/main.jsonl"])),
  cropped_main=sum(r["cropping_applied"] for r in artifact["inputs/main.jsonl"]),
  status="SEEN_DEVELOPMENT_ONLY",model_predictions=0,native_calls=0)
 return artifact,meta
def prepare():
 deny_model_loading();verify_external()
 assert not (BASE/"controls/ready.json").exists()
 assert not any((BASE/"results").iterdir())
 artifact,meta=materialize()
 for name,value in artifact.items():
  if name.endswith(".jsonl"):jsonl(BASE/"data"/name,value)
  else:save(BASE/"data"/name,value)
 pins={p.relative_to(BASE/"data").as_posix():sha(p) for p in sorted((BASE/"data").rglob("*")) if p.is_file() and p.name!="manifest.json"}
 save(BASE/"data/manifest.json",{**meta,"files_sha256":pins,"sources":sources()})
 log("P133 data prepared from frozen P132 cache: 288 main + 16 sentinel; no native/model execution")
