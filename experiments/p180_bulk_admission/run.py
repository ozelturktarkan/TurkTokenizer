"""One fixed A2 fit. Freeze the decision rule before scoring DEV."""
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
import json
import math
from pathlib import Path
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from stable_p21 import ROOT, digest, verify_lock
from context_p21 import prepare_text, signature
from a23.runtime import P21Scorer
from confidence_p21 import Gate as BaseGate
from experiments.p180_bulk_admission.model import BASE, Gate, evidence_keys, inputs, probability
from training_controls.architecture_p21.gate_train import eligible, np, minimize, expit

P21 = ROOT/"results_architecture_p21"
P25 = ROOT/"results_architecture_p25"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def save(path, obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf8")


def records(file):
    with gzip.open(file,"rt",encoding="utf8") as f:
        yield from map(json.loads,f)


@lru_cache(maxsize=256)
def sig(text):
    return signature(prepare_text(text))


def tables(plan):
    external = set(plan["context_by_id"].values())
    dev_docs = set(plan["dev_documents"])
    cal_docs = set(plan["fit_documents"]) | set(plan["threshold_documents"])
    if cal_docs & dev_docs or set(plan["fit_documents"]) & set(plan["threshold_documents"]):
        raise ValueError("Belge ayrımı geçersiz")
    counts = [defaultdict(lambda:defaultdict(Counter)) for _ in range(4)]
    total = Counter()
    docs = set()
    for r in records(P21/"inner-aligned-units.jsonl.gz"):
        if r["document"] in cal_docs | dev_docs:
            raise ValueError("TRAIN belgesi değerlendirmeye taşmış")
        if not eligible(r) or not r["source_label_resolved"] or r["source_alignment"] != "EXACT_WORD":
            continue
        if sig(r["text"]) in external:
            continue
        good = bool(r["correct"])
        docs.add(r["document"])
        total[good] += 1
        for tab,key in zip(counts,evidence_keys(r["raw"],r["decision"]),strict=True):
            tab[key][r["document"]][good] += 1
    prior = total[True]/sum(total.values())
    result = []
    for tab in counts:
        table = {}
        for key, by_doc in tab.items():
            # Each document has one vote, irrespective of repeated tokens.
            hits = sum(c[True]/sum(c.values()) for c in by_doc.values())
            rate = (hits+6*prior)/(len(by_doc)+6)
            table[key] = math.log(rate/(1-rate))-math.log(prior/(1-prior))
        result.append(table)
    return result, dict(examples=sum(total.values()),documents=len(docs),base_agreement=prior)


def learn(fit_rows, plan, base, scorer, tab):
    lookup = {(r["id"],r["unit"]):r for r in fit_rows if eligible(r) and r["source_label_resolved"]}
    x,y,offset = [],[],[]
    for w in records(P25/"oof-witnesses.jsonl.gz"):
        r = lookup.pop((w["id"],w["unit"]))
        if (w["document"],w["raw"],w["correct"],w["fold"]) != (
                r["document"],r["raw"],r["correct"],plan["folds"][r["document"]]):
            raise ValueError("Belge dışı eğitim tanığı farklı")
        x.append(inputs(r["raw"],r["decision"],tab))
        y.append(float(r["correct"]))
        offset.append(w["features"][0])
    if lookup:
        raise ValueError("Eksik eğitim tanığı")
    x,y,offset = np.asarray(x),np.asarray(y),np.asarray(offset)
    def objective(w):
        z = offset + x@w
        return np.mean(np.logaddexp(0.,z)-y*z)+.001*(w@w), x.T@(expit(z)-y)/len(y)+.002*w
    fitted = minimize(objective,np.zeros(x.shape[1]),jac=True,method="L-BFGS-B")
    if not fitted.success or not np.isfinite(fitted.x).all():
        raise ValueError("A2 eğitimi tamamlanamadı")
    return dict(weights=fitted.x.tolist(),tables=tab,fit_examples=len(y),code=digest(BASE/"model.py"),
                scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,base_gate=digest(base.path))


def kind(row):
    if not row["source_label_resolved"]:
        return "unknown"
    return "correct" if row["correct"] else "wrong"


def choose_threshold(rows, base, model):
    # Whole ties only. Count source-word and runtime-unit risks separately.
    ranked = []
    budget = Counter()
    for r in rows:
        if not eligible(r):
            continue
        d = r["decision"]
        old = base.decide(r["raw"],d,r["search_complete"],r["encodable"])
        if old["risk_score"] is None:
            raise ValueError("Kapı uygunluğu uyuşmuyor")
        p = probability(old["risk_score"],inputs(r["raw"],d,model["tables"]),model["weights"])
        k, exact = kind(r), r["source_alignment"] == "EXACT_WORD"
        ranked.append((p,k,exact))
        if old["accepted"]:
            budget["unit_"+k] += 1
            budget["source_"+k] += int(exact)
    ranked.sort(reverse=True)
    c,best,cut = Counter(), (0,0,0),None
    for i,(p,k,exact) in enumerate(ranked):
        c["unit_"+k] += 1
        c["source_"+k] += int(exact)
        if i+1<len(ranked) and p==ranked[i+1][0]:
            continue
        if any(c[level+"_"+k]>budget[level+"_"+k] for level in ("source","unit") for k in ("wrong","unknown")):
            break
        quality = (c["source_correct"],-c["unit_wrong"],-c["unit_unknown"])
        if quality>best:
            best,cut = quality,p
    return cut,dict(P21=dict(budget),P180_source_correct=best[0],eligible=len(ranked))


def evaluate(out,base,model,plan):
    gate = Gate(base,model)
    units = {}
    risk = {k:Counter() for k in ("P21","P180")}
    for r in records(P21/"dev-aligned-units.jsonl.gz"):
        if r["document"] not in plan["dev_documents"] or plan["context_by_id"][r["id"]]!=sig(r["text"]):
            raise ValueError("DEV kapsamı farklı")
        args=(r["raw"],r["decision"],r["search_complete"],r["encodable"])
        old,new=base.decide(*args),gate.decide(*args)
        aa,bb=[bool(s["accepted"] and r["boundary"]["allowed"]) for s in (old,new)]
        units[r["id"],r["unit"]] = aa,bb,old["reason"],old["risk_score"],new["risk_score"]
        for name,accepted in (("P21",aa),("P180",bb)):
            if accepted:risk[name][kind(r)]+=1
    counts = {k:Counter() for k in risk}
    funnel, delta, errors = Counter(),Counter(),Counter()
    live = {(r["id"],r["token"]):r for r in records(P21/"live-dev-decisions.jsonl.gz")}
    with (out/"P21-yanlis-kabuller.jsonl").open("w",encoding="utf8") as wrong, (out/"P21-diger-kayitlar.jsonl").open("w",encoding="utf8") as other, (out/"P180-degisen-kararlar.jsonl").open("w",encoding="utf8") as changes:
        for r in records(P21/"dev-aligned-source.jsonl.gz"):
            archived=live.pop((r["id"],r["token"]))
            status=r["runtime_status"]
            key=(r["decision"] or {}).get("path",{}).get("key")
            aa,bb,reason,old_score,new_score=(units[r["id"],r["unit"]] if status=="EXACT_MORPH"
                                              else (False,False,status,None,None))
            if (archived["gold_key"],archived["P21"]["accepted"],archived["raw"])!=(r["gold_key"],aa,r["raw"]):
                raise ValueError("P21 canlı kaynak kararı farklı")
            if status=="EXACT_MORPH" and key!=archived["P21"]["selected_key"]:
                raise ValueError("P21 seçili yol farklı")
            label=kind(r)
            for arm,accepted in (("P21",aa),("P180",bb)):
                c=counts[arm]
                c["words"]+=1
                if status=="SPLIT_SOURCE_TOKEN":
                    c["split"]+=1
                    ix=0 if arm=="P21" else 1
                    c["partial_morph"]+=any(units.get((r["id"],j),(False,False))[ix] for j in r["overlapping_units"])
                else:
                    c[label if accepted else "bpe"]+=1
            if status != "EXACT_MORPH": category=status
            elif label=="unknown": category="referans_belirsiz"
            elif r["correct"]: category="dogru_yol"
            elif not r["reachable"]: category="aday_eksik"
            else: category="secim_uyusmaz"
            funnel[category+("_kabul" if aa else "_ret")]+=1
            if aa != bb:delta[label+("_eklenen" if bb else "_kalkan")]+=1
            row=dict(id=r["id"],token=r["token"],document=r["document"],word=r["raw"],text=r["text"],
                     category=category,gate_reason=reason,reference_path=r["gold_key"],selected_path=key,
                     P21_accept=aa,P180_accept=bb,P21_score=old_score,P180_score=new_score)
            line=json.dumps(row,ensure_ascii=False)+"\n"
            if aa and label=="wrong":
                wrong.write(line)
                a,b=map(json.loads,(key,r["gold_key"]))
                family="kök/başlangıç türü" if a[:2]!=b[:2] else "ek zinciri/son tür"
                errors[family]+=1
            elif not (aa and label=="correct"):other.write(line)
            if aa!=bb:changes.write(line)
    expected=read(ROOT/"releases/p21-stable/validation.json")["counts"]
    c=counts["P21"]
    if live or any(c[k]!=expected[old] for k,old in (("words","words"),("correct","correct"),("wrong","mismatch"),("unknown","unknown"),("bpe","bpe"),("split","split_source_tokens"),("partial_morph","split_source_tokens_with_some_morph_ids"))):
        raise ValueError("Sabit P21 sayımları uyuşmuyor")
    return dict(source=counts,units=risk,funnel=funnel,paired=delta,accepted_mismatch_kinds=errors)


def main():
    final=BASE/"results"
    if final.exists():
        receipt=read(final/"receipt.json")
        if not all(digest(final/k)==v for k,v in receipt["outputs"].items()):
            raise ValueError("P180 sonuç makbuzu farklı")
        print((final/"SONUC.md").read_text(encoding="utf8"))
        return
    verify_lock()
    plan=read(P25/"document-plan.json")
    if any(plan["overlap_signatures"].values()):raise ValueError("Belge bölümleri örtüşüyor")
    scorer=P21Scorer()
    base=BaseGate()
    table,train=tables(plan)
    rows=list(records(P21/"calib-aligned-units.jsonl.gz"))
    if any(plan["context_by_id"][r["id"]]!=sig(r["text"]) for r in rows):
        raise ValueError("CALIB cümleleri değişmiş")
    model=learn([r for r in rows if r["document"] in plan["fit_documents"]],plan,base,scorer,table)
    model["threshold"],cal=choose_threshold([r for r in rows if r["document"] in plan["threshold_documents"]],base,model)
    del rows
    with tempfile.TemporaryDirectory(dir=BASE) as tmp:
        out=Path(tmp)/"results"
        out.mkdir()
        save(out/"model.json",model)
        frozen=digest(out/"model.json")
        results=evaluate(out,base,model,plan)
        if frozen!=digest(out/"model.json"):raise ValueError("DEV sırasında model değişti")
        results.update(train=train,fit_examples=model["fit_examples"],calibration=cal,production_selected=False)
        save(out/"result.json",results)
        from experiments.p180_bulk_admission.report import render
        (out/"SONUC.md").write_text(render(results),encoding="utf8")
        artifacts={p.name:digest(p) for p in out.iterdir()}
        sources=[BASE/"run.py",BASE/"model.py",BASE/"report.py",P25/"document-plan.json",P25/"oof-witnesses.jsonl.gz",
                 P21/"inner-aligned-units.jsonl.gz",P21/"calib-aligned-units.jsonl.gz",P21/"dev-aligned-units.jsonl.gz",
                 P21/"dev-aligned-source.jsonl.gz",P21/"live-dev-decisions.jsonl.gz",ROOT/"releases/p21-stable/lock.json"]
        save(out/"receipt.json",dict(outputs=artifacts,inputs={str(p.relative_to(ROOT)):digest(p) for p in sources}))
        out.rename(final)
    print((final/"SONUC.md").read_text(encoding="utf8"))


if __name__=="__main__":main()
