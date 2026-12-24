from collections import Counter
from itertools import groupby
import json
from math import isclose

from a23.runtime import BoundGate
from experiments.p176_poss_acc_refit.model import target_id,reference_id
from experiments.p180_bulk_admission.run import P21,P25,eligible,np,expit,minimize,read,records,save,sig
from experiments.p181_path_support import combined
from experiments.p181_path_support.run import context,label
from experiments.p182_object_scope import model
from experiments.p182_object_scope.training import train
from stable_p21 import digest


class Replay:
    def __init__(self):
        self.parent = combined.CombinedReplay()
        self.parent_gate = self.parent.gate
        self.old = self.parent.main.old
        self.obs = model.Observations(self.old.analyzer,self.old.codec)

    def configure(self,out):
        self.scorer = model.Scorer(self.parent.scorer,self.obs,out/"scorer.json")
        self.ranker = model.Ranker(combined.WitnessRanker(self.parent),self.scorer)

    def decisions(self,r):
        old,old_can = self.parent.decisions(r)
        key = old["path"]["key"] if old else None
        keys = model.pair(key)
        if not keys or not r["search_complete"] or not self.obs.ids(r["raw"],keys):
            return old,old_can,old,old_can
        plan = context(r["text"])
        u = plan.units[r["unit"]]
        native = self.old.analyzer.candidates(r["raw"])
        new = self.ranker.update(plan.words(u),u.index,native["paths"],self.old.codec,old)
        return old,old_can,new,model.encodable(new["path"],self.old.codec)


def calibrate(engine,plan,out):
    x,y,cal = [],[],[]
    budget = Counter()
    support = Counter()
    def count(c,k,exact):
        c["unit_"+k] += 1
        c["source_"+k] += int(exact)
    for r in records(P21/"calib-aligned-units.jsonl.gz"):
        if sig(r["text"])!=plan["context_by_id"][r["id"]]:
            raise ValueError("CALIB imzası farklı")
        fit = r["document"] in plan["fit_documents"]
        if fit==(r["document"] in plan["threshold_documents"]):
            raise ValueError("CALIB belge rolü farklı")
        old,old_can,d,can = engine.decisions(r)
        if not d or model.MARK not in d or not r["boundary"]["allowed"]:
            continue
        exact = r["source_alignment"]=="EXACT_WORD"
        correct = d["path"]["key"]==r["gold_key"]
        if not fit:
            was = engine.parent_gate.decide(r["raw"],old,r["search_complete"],old_can)
            if was["accepted"]:
                count(budget,label(old["path"]["key"]==r["gold_key"],r["source_label_resolved"]),exact)
        if not eligible(dict(r,decision=d,encodable=can)):
            continue
        role = "fit" if fit else "threshold"
        support[role+"_eligible"] += 1
        support[role+"_switched"] += d[model.MARK]["switched"]
        if fit:
            if r["source_label_resolved"]:
                x.append(model.gate_inputs(d))
                y.append(int(correct))
        else:
            cal.append((d,label(correct,r["source_label_resolved"]),exact))
    if set(y)!={0,1} or not cal:
        raise ValueError("A2 için iki sınıflı eğitim ve ayrı kalibrasyon gerekli "+str(support))
    x,y = np.array(x),np.array(y)
    def loss(w):
        z = x@w
        return np.sum(np.logaddexp(0.,z)-y*z)+.5*(w@w),x.T@(expit(z)-y)+w
    fit = minimize(loss,np.zeros(x.shape[1]),jac=True,method="L-BFGS-B")
    if not fit.success or not np.isfinite(fit.x).all():
        raise ValueError("A2 eğitimi başarısız "+str(fit.message))
    weights = fit.x.tolist()
    ranked = sorted(((model.confidence(d,weights),k,exact) for d,k,exact in cal),reverse=True)
    cut,best,c = None,Counter(),Counter()
    for p,ties in groupby(ranked,key=lambda row:row[0]):
        for _,k,exact in ties:
            count(c,k,exact)
        if any(c[l+k]>budget[l+k] for l in ("source_","unit_") for k in ("wrong","unknown")):
            break
        if c["source_correct"]>best["source_correct"]:
            cut,best = p,c.copy()
    parent_id = "P181D:"+digest(combined.OUT/"gate.json")
    fitted = dict(weights=weights,threshold=cut,parent_gate=parent_id,scorer_id=engine.scorer.model_id,
                  a1=engine.scorer.a1_contract_id,fit_labels=len(y),P181D=budget,P182=best,support=support)
    save(out/"admission-model.json",fitted)
    gate = BoundGate(model.Gate(engine.parent_gate,fitted),scorer_id=engine.scorer.model_id,
                     a1_contract_id=fitted["a1"],model_id="P182-A2:"+digest(out/"admission-model.json"))
    return fitted,gate


def focus():
    numbers = {37,44,52,58,71,73,74,122,127,152,158}
    targets = {}
    for line in (combined.OUT/"inceleme-160.jsonl").read_text(encoding="utf8").splitlines():
        r = json.loads(line)
        n = r["number"]
        if n not in numbers|{107,124}:
            continue
        expected = r["P180_path"] if n==124 else r["reference"]
        targets[r["id"],r["token"]] = dict(number=n,word=r["word"],expected=expected,reference=r["reference"],
            group="hedef" if n in numbers else ("ters_yon" if n==107 else "tamlama"))
    if len(targets)!=13 or {v["number"] for v in targets.values()}!=numbers|{107,124}:
        raise ValueError("Hedef manifesti eksik")
    return targets


def evaluate(engine,gate,plan,out):
    targets = focus()
    units,review,changes = {},[],[]
    selected,paired = Counter(),Counter()
    counts = {k:Counter() for k in ("P181D","P182")}
    for r in records(P21/"dev-aligned-units.jsonl.gz"):
        if r["document"] not in plan["dev_documents"] or sig(r["text"])!=plan["context_by_id"][r["id"]]:
            raise ValueError("DEV belge ayrımı farklı")
        old,old_can,d,can = engine.decisions(r)
        states = []
        for arm,proposal,ok,g in (("P181D",old,old_can,engine.parent_gate),("P182",d,can,gate)):
            a = g.decide(r["raw"],proposal,r["search_complete"],ok)
            accepted = bool(a["accepted"] and r["boundary"]["allowed"])
            key = proposal["path"]["key"] if proposal else None
            states.append(dict(key=key,accepted=accepted,score=a["risk_score"]))
        active = bool(d and model.MARK in d)
        units[r["id"],r["unit"]] = (*states,active)
        ident = r["id"],r["token"]
        if ident in targets and r["source_alignment"]=="EXACT_WORD":
            t = targets[ident]
            if r["raw"]!=t["word"] or r["gold_key"]!=t["reference"]:
                raise ValueError("Hedef kaydı değişti")
            expected_id = reference_id(engine.old.analyzer.candidates(r["raw"]),t["expected"],engine.old.codec,r["raw"])
            for state,proposal in zip(states,(old,d),strict=True):
                physical = target_id(proposal["path"],engine.old.codec,r["raw"]) if proposal else None
                state.update(path_ok=state["key"]==t["expected"],emitted_id=physical if state["accepted"] else None)
                state["id_ok"] = bool(state["path_ok"] and expected_id is not None and state["emitted_id"]==expected_id)
            review.append(dict(**t,id=r["id"],token=r["token"],unit=r["unit"],text=r["text"],active=active,
                               evidence=d.get(model.MARK) if d else None,expected_id=expected_id,P181D=states[0],P182=states[1]))
    for r in records(P21/"dev-aligned-source.jsonl.gz"):
        status = r["runtime_status"]
        ident = r["id"],r["unit"]
        a,b,active = units[ident] if status=="EXACT_MORPH" else (None,None,False)
        outcomes = []
        for j,(arm,d) in enumerate((("P181D",a),("P182",b))):
            c = counts[arm]
            if status=="SPLIT_SOURCE_TOKEN":
                state = "split"
                c["partial_morph"] += any(units[(r["id"],i)][j]["accepted"] for i in r["overlapping_units"] if (r["id"],i) in units)
            else:
                correct = bool(d and d["key"]==r["gold_key"])
                state = label(correct,r["source_label_resolved"]) if d and d["accepted"] else "bpe"
                if active and r["source_label_resolved"]:
                    selected[arm+"_correct"] += correct
            c[state] += 1
            c["words"] += 1
            outcomes.append(state)
        paired["->".join(outcomes)] += 1
        if active:
            selected["scoped"] += 1
            selected["switched"] += a["key"]!=b["key"]
        if outcomes[0]!=outcomes[1] or (a and a["key"]!=b["key"]):
            if not active:
                raise ValueError("P182 kapsam dışı kararı değiştirdi")
            changes.append(dict(id=r["id"],token=r["token"],word=r["raw"],text=r["text"],reference=r["gold_key"],
                                states=outcomes,P181D=a,P182=b))
    if counts["P181D"]!=Counter(read(combined.OUT/"sonuc.json")["source"]["P181"]):
        raise ValueError("P181 birleşik pilotunun kaynak sayımı tekrarlanamadı")
    if len(review)!=13 or len({t["number"] for t in review})!=13:
        raise ValueError("Hedefler eksik veya yinelenmiş")
    save(out/"hedefler.json",sorted(review,key=lambda t:t["number"]))
    save(out/"degisimler.json",changes)
    return counts,paired,selected,review


def live_check(out,review):
    live = model.tokenizer(out)
    for t in review:
        result = live.analyze_sentence(t["text"])
        span = result["spans"][t["unit"]]
        d = t["P182"]
        accepted = span["route"]=="MORPH"
        if (live.decode(result["input_ids"])!=t["text"] or span["raw"]!=t["word"] or
                span["proposal"]["path"]["key"]!=d["key"] or accepted!=d["accepted"] or
                (accepted and span["input_ids"][-1]!=d["emitted_id"]) or
                (d["score"] is not None and not isclose(span["admission"]["risk_score"],d["score"],abs_tol=1e-10))):
            raise ValueError("Canlı çıktı uyuşmuyor "+t["word"])


def execute(out,tick):
    plan = read(P25/"document-plan.json")
    roles = [set(plan[k]) for k in ("fit_documents","threshold_documents","dev_documents")]
    if any(plan["overlap_signatures"].values()) or len(set.union(*roles))!=sum(map(len,roles)):
        raise ValueError("Belge ayrımı örtüşüyor")
    engine = Replay()
    stats = train(engine.obs,engine.parent.scorer,plan,out,tick)
    engine.configure(out)
    tick("Yeni A2 eğitimi ve ayrı CALIB belgelerinde eşik")
    fitted,gate = calibrate(engine,plan,out)
    files = [out/"scorer.json",out/"admission-model.json"]
    frozen = [digest(p) for p in files]
    tick("Sabit modellerle tüm DEV ve 13 hedef")
    counts,paired,selected,review = evaluate(engine,gate,plan,out)
    tick("13 hedefte canlı yol ve fiziksel ek ID denetimi")
    live_check(out,review)
    if frozen!=[digest(p) for p in files]:
        raise ValueError("DEV sırasında model değişti")
    return dict(source=counts,paired=paired,selected=selected,review=review,train=stats,calibration=fitted,
                live_checked=len(review),production_selected=False,
                P21=read(model.BASE.parents[1]/"releases/p21-stable/validation.json")["counts"])
