"""Full DEV paired replay through the same ranker update and gate as the tokenizer."""
from collections import Counter, defaultdict

from candidates_p21 import encodable, encode_path
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import read
from experiments.p184_compound_gate.pilot import plan_and_verify
from experiments.p189_context_gate.pilot import P185_RUN, dev_sentences, source_state
from experiments.p193_structural import learn, model
from pipeline_p21 import propose, emit
from stable_p21 import digest


def key(span):
    d=span["proposal"]
    return d["path"]["key"] if d else None


def evaluate(out,parent,children,plan,tick):
    counts={arm:Counter() for arm in ("P185",*children)}
    metrics={arm:Counter() for arm in children}
    families={arm:defaultdict(Counter) for arm in children}
    gains={arm:(set(),set()) for arm in children}
    baseline_scope=Counter()
    controls={(r["id"],r["unit"]):r for r in read(P185_RUN/"decisions.json")["dev"]}
    seen_controls=set()
    review={(r["id"],r["unit"]):r["cohort"] for r in read(model.p185.PARENT/"inceleme-214.json")}
    changes=[]
    for n,(sid,rows,ctx) in enumerate(dev_sentences(plan),1):
        orig=propose(ctx,parent.ranker,parent.analyzer,parent.codec)
        _,oldspans=emit(ctx,orig,parent.gate,parent.codec)
        variants={arm:dict(orig) for arm in children}
        aligned={r["unit"]:r for r in rows if r["runtime_status"]=="EXACT_MORPH"}
        for j,p in orig.items():
            old=oldspans[j]
            verdict=old["admission"]
            if not p["boundary"]["allowed"]:
                verdict=parent.gate.decide(old["raw"],p["decision"],p["search_complete"],p["encodable"])
            if verdict["reason"]!="P180_BPE":
                continue
            raw=old["raw"]
            native=parent.analyzer.candidates(raw)
            if not model.scope(raw,native["paths"]):
                continue
            u=ctx.units[j]
            for arm,child in children.items():
                d=child.ranker.update(ctx.words(u),u.index,native["paths"],child.codec,p["decision"],
                                      verdict,p["search_complete"])
                if d and model.MARK in d:
                    variants[arm][j]=dict(p,decision=d,encodable=encodable(d["path"],child.codec))
        emitted={"P185":oldspans}
        for arm,child in children.items():
            _,spans=emit(ctx,variants[arm],child.gate,child.codec)
            emitted[arm]=spans
            for j,(a,b) in enumerate(zip(oldspans,spans,strict=True)):
                pos=(sid,j)
                if pos in controls:
                    ctl=controls[pos]
                    if any((v["input_ids"],v["reason"])!=(ctl["P185_ids"],ctl["P185_reason"]) for v in (a,b)):
                        raise ValueError("Korunan P185 kazanımı veya vetosu değişti")
                    seen_controls.add((arm,pos))
                if variants[arm].get(j) is orig.get(j) or not orig[j]["boundary"]["allowed"]:
                    if (a["input_ids"],a["admission"])!=(b["input_ids"],b["admission"]):
                        raise ValueError("Kapsam dışı P185 kararı değişti")
                    continue
                r=aligned.get(j)
                gold=r["gold_key"] if r and r["source_label_resolved"] else None
                before,after=key(a),key(b)
                opened=b["route"]=="MORPH"
                m=metrics[arm]
                m["eligible"]+=1
                if a["route"]!="BPE" or after not in orig[j]["candidate_keys"]:
                    raise ValueError("P185 kabulü veya A1 aday sözleşmesi değişti")
                if arm=="A2" and before!=after:
                    raise ValueError("Yalnız A2 kolunda A3 değişti")
                if arm=="A2" and r:
                    status=("unknown" if not gold else "hidden_name" if model.proper(gold) else
                            "A3_correct_A2_rejected" if before==gold else
                            "A3_missed" if gold in orig[j]["candidate_keys"] else "A1_missing")
                    baseline_scope[status]+=1
                if after!=before:
                    m["reranked"]+=1
                    if gold:
                        m["fixed_choice"]+=int(before!=gold and after==gold)
                        m["lost_choice"]+=int(before==gold and after!=gold)
                if not opened and after==before:
                    continue
                outcome=source_state(r,spans)[0] if r else "unaligned"
                fam=model.family(after)
                block=families[arm][fam]
                if model.proper(gold):
                    m["reference_name_touched"]+=1
                if opened:
                    if b["input_ids"]!=encode_path(b["proposal"]["path"],child.codec,b["raw"]):
                        raise ValueError("Yayımlanan fiziksel yol farklı")
                    block[outcome]+=1
                    m["opened_"+outcome]+=1
                    if review.get(pos) in ("suspect","open_reading"):
                        m["review_risk"]+=1
                    if outcome=="correct":
                        gains[arm][0].add(model.parse(after)[0])
                        gains[arm][1].add(r["document"])
                else:
                    block["reranked_bpe"]+=1
                changes.append(dict(arm=arm,id=sid,unit=j,word=b["raw"],document=rows[0]["document"],
                                    text=ctx.text,reference=gold,before=before,after=after,family=fam,
                                    old_reason=a["reason"],reason=b["reason"],outcome=outcome,
                                    prior_ids=a["input_ids"],ids=b["input_ids"],review=review.get(pos)))
        for r in rows:
            for arm,spans in emitted.items():
                state,partial=source_state(r,spans)
                counts[arm].update({state:1,"partial_morph":int(partial),"words":1})
        if n%250==0:
            tick(f"DEV {n} cümle")
    if counts["P185"]!=Counter(read(P185_RUN/"result.json")["source"]["P185"]):
        raise ValueError("P185 DEV sayımları uyuşmuyor")
    if len(controls)!=4 or len(seen_controls)!=4*len(children):
        raise ValueError("P185 koruma paydası eksik")
    for arm,m in metrics.items():
        m["correct_roots"],m["correct_docs"]=map(len,gains[arm])
    passed={}
    for arm,m in metrics.items():
        baseline,current=counts["P185"],counts[arm]
        passed[arm]=(current["correct"]>baseline["correct"] and current["bpe"]<baseline["bpe"]
                     and all(current[k]==baseline[k] for k in ("wrong","unknown","split","partial_morph"))
                     and all(m[k]==0 for k in ("opened_unaligned","review_risk","reference_name_touched"))
                     and m["correct_roots"]>=2 and m["correct_docs"]>=2)
    atomic_json(out/"changes.json",changes)
    return dict(counts=counts,metrics=metrics,by_family=families,baseline_scope=baseline_scope,
                controls=len(controls),passed=passed)


def execute(out,tick):
    plan=plan_and_verify()
    parent=model.p185.tokenizer()
    prior=read(P185_RUN/"result.json")
    if (parent.a1_contract_id,parent.scorer.model_id,parent.gate.model_id)!=(prior["a1"],prior["a3"],prior["gate"]):
        raise ValueError("P185 model kimlikleri uyuşmuyor")
    external,blocked=learn.overlap(plan)
    inv=model.Inventory(parent.analyzer)
    tick("Özgün TRAIN etiketlerinde kökten bağımsız ek zinciri ve iki komşunun türleri")
    structure=learn.train(parent,inv,plan,external,tick)
    atomic_json(out/"structure.json",structure)
    a3=model.Scorer(parent,inv,out/"structure.json")
    scorers={"A2":parent.scorer,"A3_A2":a3}
    tick("İki kapının ayrı uyumu ve belge dışı eşikler")
    gates=learn.calibrate(parent,scorers,plan,blocked,out,tick)
    frozen={name:digest(out/name) for name in ("structure.json","gates.json")}
    children={a:model.bind(parent,s,a,out) for a,s in scorers.items()}
    tick("P185 ve iki donmuş kol ile tam DEV")
    result=evaluate(out,parent,children,plan,tick)
    if any(digest(out/name)!=value for name,value in frozen.items()):
        raise ValueError("DEV sırasında model değişti")
    return dict(result,training=structure["stats"],calibration=gates,overlap_texts=len(blocked),
                frozen=frozen,a1=parent.a1_contract_id)
