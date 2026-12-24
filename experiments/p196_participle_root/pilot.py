"""Replay P185 once and compare full proposals, physical paths and emitted IDs on DEV."""
from collections import Counter
import json

from candidates_p21 import encodable, encode_path
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import read
from experiments.p184_compound_gate.pilot import plan_and_verify
from experiments.p189_context_gate.pilot import P185_RUN, dev_sentences, source_state
from experiments.p196_participle_root import learn, model
from pipeline_p21 import emit, propose
from stable_p21 import digest

ARCHIVE=model.BASE.parent/"p195_chain_selector/inceleme-63.json"
TARGETS={("3.86.35",40):"varanlar",("3.260.33",14):"doğanlar"}


def cohorts():
    rows=[r for r in read(ARCHIVE)["rows"] if r["split"]=="DEV"]
    controls={(r["id"],r["unit"]):r for r in rows if r["cohort"]=="correct"}
    targets={(r["id"],r["unit"]):r for r in rows if (r["id"],r["unit"]) in TARGETS}
    if (len(rows)!=324 or len(controls)!=261 or controls.keys() & targets.keys()
            or {loc:r["word"] for loc,r in targets.items()}!=TARGETS):
        raise ValueError("P195 hedef veya kontrol paydası farklı")
    return controls,targets


def paired(ctx,parent,child):
    original=[]
    class Both:
        def choose(self,words,i,paths,codec):
            old,new=child.ranker.pair(words,i,paths,codec)
            original.append(old)
            return new
    new=propose(ctx,Both(),parent.analyzer,parent.codec)
    old={j:dict(p,decision=d,encodable=bool(d and encodable(d["path"],parent.codec)))
         for (j,p),d in zip(new.items(),original,strict=True)}
    _,before=emit(ctx,old,parent.gate,parent.codec)
    _,after=emit(ctx,new,child.gate,child.codec)
    return new,before,after


def key(span):
    return span["proposal"]["path"]["key"] if span["proposal"] else None


def path_ids(span,codec):
    d=span["proposal"]
    return encode_path(d["path"],codec,span["raw"]) if d and encodable(d["path"],codec) else None


def evaluate(parent,child,out,plan,tick):
    controls,targets=cohorts()
    guards={(r["id"],r["unit"]):r for r in read(P185_RUN/"decisions.json")["dev"]}
    review={(r["id"],r["unit"]):r["cohort"] for r in read(model.p185.PARENT/"inceleme-214.json")}
    old_counts,new_counts,seen_guards=Counter(),Counter(),set()
    control_log,target_log,changes=[],[],[]
    risk=Counter()
    for n,(sid,rows,ctx) in enumerate(dev_sentences(plan),1):
        proposals,before,after=paired(ctx,parent,child)
        aligned={r["unit"]:r for r in rows if r["runtime_status"]=="EXACT_MORPH"}
        for j,(a,b) in enumerate(zip(before,after,strict=True)):
            at=sid,j
            if at in guards:
                ctl=guards[at]
                if any((v["input_ids"],v["reason"])!=(ctl["P185_ids"],ctl["P185_reason"]) for v in (a,b)):
                    raise ValueError("P185 eski kazanımı veya vetosu değişti")
                seen_guards.add(at)
            old,new=key(a),key(b)
            row=aligned.get(j)
            gold=row["gold_key"] if row and row["source_label_resolved"] else None
            if at in controls or at in targets:
                ref=(controls if at in controls else targets)[at]
                if not (row and gold and old and ref["text"]==ctx.text and ref["word"]==a["raw"]
                        and old==canonical(ref["selected"])
                        and gold==canonical(ref["reference"]) and a["reason"]=="P180_BPE" and a["route"]=="BPE"):
                    raise ValueError(f"P185 arşiv kaydı uyuşmuyor {at}")
                old_ids,new_ids=path_ids(a,parent.codec),path_ids(b,child.codec)
                if at in controls:
                    same=(old==gold==new and old_ids==new_ids and a["route"]==b["route"]
                          and a["input_ids"]==b["input_ids"] and a["reason"]==b["reason"])
                    control_log.append(dict(id=sid,unit=j,word=a["raw"],reference=gold,before=old,after=new,
                                            old_path_ids=old_ids,path_ids=new_ids,old_emitted=a["input_ids"],
                                            emitted=b["input_ids"],reason=b["reason"],preserved=same))
                else:
                    candidates=child.analyzer.candidates(b["raw"])["paths"]
                    physical=model.physical_paths(b["raw"],candidates,child.codec)
                    if gold not in physical:
                        raise ValueError("Hedefin referans fiziksel yolu yok")
                    w=b["proposal"].get(model.MARK)
                    target_log.append(dict(id=sid,unit=j,word=b["raw"],text=ctx.text,before=old,after=new,
                                reference=gold, root_correct=bool(new and model.parse(new)[:2]==model.parse(gold)[:2]),
                                full_correct=new==gold, physical_correct=new_ids==list(physical[gold]),
                                accepted=b["route"]=="MORPH",correct_accept=b["route"]=="MORPH" and new==gold
                                and b["input_ids"]==list(physical[gold]),reason=b["reason"],proof=w,
                                old_path_ids=old_ids,path_ids=new_ids,gold_ids=physical[gold],
                                emitted=b["input_ids"],bucket=model.bucket(w) if w else None))
            w=b["proposal"].get(model.MARK) if b["proposal"] else None
            if not w or not proposals[j]["boundary"]["allowed"]:
                if (a["admission"],a["input_ids"])!=(b["admission"],b["input_ids"]) or (not w and old!=new):
                    raise ValueError("P196 kapsamı dışında değişiklik")
                continue
            if (a["reason"]!="P180_BPE" or a["route"]!="BPE" or not proposals[j]["search_complete"]
                    or old!=w["old_key"] or new!=w["key"] or new not in proposals[j]["candidate_keys"]
                    or model.parse(old)[:2]==model.parse(new)[:2] or new not in {x["key"] for x in w["options"]}):
                raise ValueError("P196 seçimi veya kapsamı uyuşmuyor")
            ids=path_ids(b,child.codec)
            if tuple(ids)!=w["ids"] or b["input_ids"]!=(ids if b["route"]=="MORPH" else a["input_ids"]):
                raise ValueError("P196 yayımlanan fiziksel yol uyuşmuyor")
            opened=b["route"]=="MORPH"
            if opened:
                state=source_state(row,after)[0] if row else "unaligned"
                risk["opened_"+state]+=1
                risk["review_risk"]+=int(review.get(at) in ("suspect","open_reading"))
            if gold:
                risk["lost_choice"]+=int(old==gold and new!=gold)
                risk["fixed_choice"]+=int(old!=gold and new==gold)
                risk["hidden_name_touched"]+=int(model.proper(gold))
            changes.append(dict(id=sid,unit=j,word=b["raw"],text=ctx.text,reference=gold,proof=w,
                                route=b["route"],reason=b["reason"],emitted=b["input_ids"]))
        for layer,spans in ((old_counts,before),(new_counts,after)):
            for row in rows:
                state,part=source_state(row,spans)
                layer.update({state:1,"words":1,"partial_morph":int(part)})
        if n%250==0:
            tick(f"DEV {n} cümle")
    if (old_counts!=Counter(read(P185_RUN/"result.json")["source"]["P185"])
            or len(seen_guards)!=len(guards) or len(guards)!=4
            or {(r["id"],r["unit"]) for r in control_log}!=set(controls) or len(control_log)!=261
            or {(r["id"],r["unit"]) for r in target_log}!=set(targets) or len(target_log)!=2):
        raise ValueError("Tam DEV veya koruma paydası eksik")
    atomic_json(out/"controls.json",control_log)
    atomic_json(out/"targets.json",target_log)
    atomic_json(out/"changes.json",changes)
    kept=sum(r["preserved"] for r in control_log)
    safe=(kept==261 and all(new_counts[k]==old_counts[k] for k in ("wrong","unknown","partial_morph","split"))
          and not any(risk[k] for k in ("opened_unaligned","review_risk","lost_choice","hidden_name_touched")))
    return dict(counts={"P185":old_counts,"P196":new_counts},targets=target_log,preserved=kept,
                prior_controls=len(seen_guards),risk=risk,changed=len(changes),safe=safe,
                passed=safe and all(r["correct_accept"] for r in target_log))


def canonical(parts):
    return json.dumps(parts,ensure_ascii=False,separators=(",",":"))


def execute(out,tick):
    plan=plan_and_verify()
    parent=model.p185.tokenizer()
    prior=read(P185_RUN/"result.json")
    if (parent.a1_contract_id,parent.scorer.model_id,parent.gate.model_id)!=(prior["a1"],prior["a3"],prior["gate"]):
        raise ValueError("P185 çalışma zamanı kimlikleri uyuşmuyor")
    scorer=model.Scorer(parent)
    tick("Yeni A3 için ayrı belgelerde tam yol A2 kalibrasyonu")
    cfg=learn.calibrate(parent,scorer,plan,out,tick)
    frozen=digest(out/"gate.json")
    child=model.bind(parent,scorer,out)
    tick("Tam DEV, iki hedef ve 261 doğru kontrol")
    result=evaluate(parent,child,out,plan,tick)
    if frozen!=digest(out/"gate.json"):
        raise ValueError("DEV sırasında A2 değişti")
    return dict(result,a1=child.a1_contract_id,a3=scorer.model_id,a2=child.gate.model_id,rules=cfg["rules"])
