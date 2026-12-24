"""Authorized CPU-only data/native preparation. No SLM inference."""
from common import *
import time,collections
from dataset import generate,audit
from matcher import parse_question,context_view,route,deterministic,render,WORDS,norm
from contracts import run_contracts
from native import Native
PIPELINE=("protocol.json","scripts/common.py","scripts/native.py","scripts/dataset.py","scripts/evidence_legacy.py","scripts/matcher.py","scripts/prepare.py")
def prepare():
 deny_model_loading()
 if (BASE/"data/manifest.json").exists():verify_data();log("DATA reused; no model loaded");return
 if (BASE/"controls/ready.json").exists():raise RuntimeError("Sealed package cannot be regenerated")
 begin=time.perf_counter();verify_external()
 from tokenizers import Tokenizer
 fam,ctx,pub,ref=generate();aud=audit(fam,ctx,pub,ref)
 # References are committed before native or router results and never exposed to their APIs.
 for name,obj in (("families",fam),("contexts-new",ctx)):save(BASE/f"data/reference/{name}.json",obj)
 for split in ("dev","new_assessment","old_regression"):
  ids={r["id"] for r in ref if r["split"]==split}
  jsonl(BASE/f"data/public/{split}.jsonl",[r for r in pub if r["id"] in ids])
  jsonl(BASE/f"data/reference/{split}.jsonl",[r for r in ref if r["split"]==split])
 save(BASE/"data/overlap-and-balance.json",aud)
 save(BASE/"tests/contracts.json",run_contracts())
 pipeline={p:sha(BASE/p) for p in PIPELINE}
 save(BASE/"controls/algorithm-freeze.json",dict(at=now(),sources=pipeline,fixtures_sha256=sha(BASE/"tests/contracts.json"),
  rule="No adjustment using new assessment outputs; preserve UNKNOWN and abstentions"))
 tok=Tokenizer.from_file(str(MODEL/"tokenizer.json"))
 labels=[tok.encode(" "+x,add_special_tokens=False).ids for x in "ABCD"]
 assert all(len(x)==1 for x in labels) and len({x[0] for x in labels})==4
 old={r["id"]:r for r in rows(OLD/"data/assessment.jsonl")}
 splits={r["id"]:r["split"] for r in ref};contexts={};out=collections.defaultdict(list)
 lengths={a:[] for a in ("N","R","T")};native_states=collections.Counter();old_exact=0
 with Native() as native:
  for index,r in enumerate(pub):
   start=time.perf_counter();cid=r["context_id"]
   if cid not in contexts:
    bindings=[native.binding(s) for s in r["sentences"]]
    cv=context_view(r["sentences"],bindings)
    contexts[cid]=dict(id=cid,sentences=r["sentences"],bindings=bindings,view=cv)
    native_states.update(c["owner_state"] for c in cv)
   cv=contexts[cid]["view"];evidence=[c["evidence"] for c in cv]
   cb={m.group():native.candidates(m.group()) for m in WORDS.finditer(r["question"]) if norm(m.group()) not in ("kim","kimin")}
   tick=time.perf_counter();q=parse_question(r["question"],cb);rt=route(q,cv);route_seconds=time.perf_counter()-tick
   options={s:native.candidates(s) for s in r["choices"] if s!="Belirtilmedi"}
   d=deterministic(q,rt,cv,r["choices"],options)
   prompts={a:render(r["context"],evidence,r["question"],r["choices"],a,q,rt) for a in ("N","R","T")}
   ids={a:tok.encode(p,add_special_tokens=False).ids for a,p in prompts.items()}
   assert all(0<len(x)<=512 for x in ids.values()),("OVERFLOW - no truncation, revision required",r["id"],{a:len(x) for a,x in ids.items()})
   if r["id"] in old:
    assert prompts["N"]==old[r["id"]]["prompts"]["N"] and ids["N"]==old[r["id"]]["ids"]["N"]
    assert evidence==old[r["id"]]["evidence"];old_exact+=1
   for a,x in ids.items():lengths[a].append(len(x))
   out[splits[r["id"]]].append(dict(id=r["id"],context_id=cid,prompts=prompts,ids=ids,query=q,routing=rt,
    D=d,query_candidates=cb,option_candidates=options,preparation_seconds=time.perf_counter()-start,route_seconds=route_seconds))
   if index%64==0:log(f"PREPARE {index}/896; native/cache only; SLM=0")
  native_counts=dict(native.counts)
 assert old_exact==512
 for split,rr in out.items():jsonl(BASE/f"data/inputs/{split}.jsonl",rr)
 jsonl(BASE/"data/public/context-evidence.jsonl",contexts.values())
 # Stable predetermined family/variant positions: two per first eight DEV families.
 dev=out["dev"];sentinels=[dev[i] for f in range(8) for i in (f*8,f*8+7)]
 assert len(sentinels)==16 and len({r["id"] for r in sentinels})==16
 save(BASE/"data/sentinels.json",[r["id"] for r in sentinels])
 review=["P132 — Ajan tasarımı sentetik referans; insan gold değildir.",
         "Referanslar native/eşleyici/model girdisi değildir. Eski 512 soru görülmüş regresyondur.",""]
 byid={r["id"]:r for r in ref}
 for r in pub[:384]:
  rr=byid[r["id"]]
  review.extend([r["id"],r["context"],r["question"]," | ".join(f'{chr(65+i)}) {c}' for i,c in enumerate(r["choices"])),
                 f'REFERANS: {chr(65+rr["target"])} / {rr["answer"]}; olay C{rr["target_event_reference_only"]+1}',""])
 (BASE/"data/REFERENCE-REVIEW.txt").write_text("\n".join(review),encoding="utf8")
 assert pipeline=={p:sha(BASE/p) for p in PIPELINE},"Pipeline changed while preparing"
 files=sorted(p for p in (BASE/"data").rglob("*") if p.is_file() and p.name!="manifest.json")
 manifest=dict(status="PASS",at=now(),sources=pipeline,files_sha256={p.relative_to(BASE/"data").as_posix():sha(p) for p in files},
  rows={k:len(v) for k,v in out.items()},families=dict(dev=16,new_assessment=32,old_regression=64),label_token_ids=[x[0] for x in labels],
  token_lengths={a:dict(min=min(v),max=max(v),mean=sum(v)/len(v)) for a,v in lengths.items()},native_states=dict(native_states),
  native_calls=native_counts,old_N_exact_prompts_and_ids=old_exact,preparation_seconds=time.perf_counter()-begin,
  reference_status="AGENT_SYNTHETIC_DRAFT_NOT_HUMAN_GOLD",model_loaded=False,model_predictions=0,optimizer_steps=0,
  router_failure_filtering=False,overlap_and_balance=aud,planned_main_rows=768,planned_model_calls=2400)
 save(BASE/"data/manifest.json",manifest);state("DATA_PREPARED",model_loaded=False)
 log("DATA ready "+str(manifest["rows"])+"; SLM=0")
if __name__=="__main__":
 with job_lock():prepare()
