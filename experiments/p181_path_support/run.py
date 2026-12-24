"""Fit on CALIB-fit, set one cut on CALIB-threshold, then evaluate frozen rules."""
from collections import Counter
from functools import lru_cache
from itertools import groupby
import json
import math

from a23.runtime import Tokenizer, checked_ranker
from candidates_p21 import encodable
from confidence_p21 import model_logit
from context_p21 import prepare_text
from experiments.p180_bulk_admission.model import Gate as ParentGate, inputs, probability
from experiments.p180_bulk_admission.run import P21, P25, BaseGate, eligible, expit, minimize, np, read, records, save, sig
from experiments.p181_path_support.audit import BASE, P180
from experiments.p181_path_support.model import Gate, Scorer, features
from stable_p21 import digest

context = lru_cache(maxsize=16)(prepare_text)


def label(correct, resolved):
    return ("correct" if correct else "wrong") if resolved else "unknown"


class Replay:
    def __init__(self):
        self.old = Tokenizer()
        self.table = read(BASE/"train-support.json")["votes"]
        self.scorer = Scorer(self.old.scorer,self.table)
        self.ranker = checked_ranker(self.scorer)
        self.base = BaseGate()
        self.pm = read(P180/"model.json")
        self.parent = ParentGate(self.base,self.pm)

    def decisions(self,r):
        d,raw = r["decision"],r["raw"]
        can = r["encodable"]
        if d and raw in self.table and d["candidate_paths"] > 1:
            plan = context(r["text"])
            u = plan.units[r["unit"]]
            words = plan.words(u)
            target,_ = self.scorer.support(words,u.index)
            if target and target != d["path"]["key"]:
                native = self.old.analyzer.candidates(raw)
                if any(p["key"] == target for p in native["paths"]):
                    if r["search_complete"] != native["search_complete"]:
                        raise ValueError("A1 arama durumu değişmiş")
                    d = self.ranker.choose(words,u.index,native["paths"],self.old.codec)
                    can = bool(d and encodable(d["path"],self.old.codec))
        return d,can


def fit(engine, plan, directory=BASE):
    rows = records(P21/"calib-aligned-units.jsonl.gz")
    folds = {int(k):read(P25/f"fold-{k}-gate.json") for k in set(plan["folds"].values())}
    x,y,offset,cal = [],[],[],[]
    for r in rows:
        if sig(r["text"]) != plan["context_by_id"][r["id"]]:
            raise ValueError("CALIB bağlamı değişmiş")
        d,can = engine.decisions(r)
        raw = r["raw"]
        active = raw in engine.table
        updated = dict(r,decision=d,encodable=can)
        key = d["path"]["key"] if d else None
        correct = key is not None and key == r["gold_key"]
        if r["document"] in plan["fit_documents"]:
            if active and eligible(updated) and r["source_label_resolved"]:
                z = model_logit(raw,d,engine.base.frequencies,folds[plan["folds"][r["document"]]])
                parent_terms = inputs(raw,d,engine.pm["tables"])
                z = np.clip(z,-12,12) + np.dot(parent_terms,engine.pm["weights"])
                x.append(features(engine.table,raw,key))
                y.append(int(correct))
                offset.append(np.clip(z,-12,12))
        elif r["document"] in plan["threshold_documents"]:
            boundary = r["boundary"]["allowed"]
            old = engine.parent.decide(raw,r["decision"],r["search_complete"],r["encodable"])
            new = engine.parent.decide(raw,d,r["search_complete"],can)
            feat = features(engine.table,raw,key) if active and key else None
            cal.append((r["source_alignment"]=="EXACT_WORD",boundary and old["accepted"],
                label(r["correct"],r["source_label_resolved"]),boundary and new["accepted"],
                label(correct,r["source_label_resolved"]),new["risk_score"] if boundary else None,feat))
        else:
            raise ValueError("CALIB belge ayrımı geçersiz")
    x,y,offset = np.asarray(x),np.asarray(y),np.asarray(offset)
    def loss(w):
        z = offset + x@w
        return np.mean(np.logaddexp(0.,z)-y*z)+.001*(w@w), x.T@(expit(z)-y)/len(y)+.002*w
    result = minimize(loss,np.zeros(x.shape[1]),jac=True,method="L-BFGS-B")
    if not result.success or not np.isfinite(result.x).all():
        raise ValueError("A2 eğitimi başarısız")
    weights = result.x.tolist()
    budget,c,ranked = Counter(),Counter(),[]
    def add(c,exact,k):
        c["unit_"+k] += 1
        c["source_"+k] += int(exact)
    for exact,accept,k,proposed,k2,p,feat in cal:
        if accept:
            add(budget,exact,k)
        if feat is not None and p is not None:
            ranked.append((probability(p,feat,weights),exact,k2))
        elif proposed:
            add(c,exact,k2)
    best = c.copy()
    cut = None
    for p,group in groupby(sorted(ranked,reverse=True),key=lambda v:v[0]):
        for _,exact,k in group:
            add(c,exact,k)
        if any(c[l+"_"+k] > budget[l+"_"+k] for l in ("source","unit") for k in ("wrong","unknown")):
            break
        if c["source_correct"] > best["source_correct"]:
            best,cut = c.copy(),p
    m = dict(weights=weights,threshold=cut,fit_examples=len(y),scorer_id=engine.scorer.model_id,
             a1_contract_id=engine.scorer.a1_contract_id,parent=digest(P180/"model.json"),
             calibration=dict(P180=budget,P181=best))
    save(directory/"gate.json",m)
    return m


def evaluate(engine,model,plan,directory=BASE,gate=None):
    gate = gate or Gate(engine.parent,engine.table,model)
    units = {}
    for r in records(P21/"dev-aligned-units.jsonl.gz"):
        if r["document"] not in plan["dev_documents"] or sig(r["text"]) != plan["context_by_id"][r["id"]]:
            raise ValueError("DEV belge veya bağlamı değişmiş")
        d,can = engine.decisions(r)
        raw,done,allowed = r["raw"],r["search_complete"],r["boundary"]["allowed"]
        old = engine.parent.decide(raw,r["decision"],done,r["encodable"])
        new = gate.decide(raw,d,done,can)
        units[r["id"],r["unit"]] = (bool(allowed and old["accepted"]),bool(allowed and new["accepted"]),
                                     d["path"]["key"] if d else None,new["risk_score"])
    queue = {(r["id"],r["token"]):r for r in read(BASE/"puanlar-160.json")}
    ledger,changes = [],[]
    count = {"P180":Counter(),"P181":Counter()}
    delta = Counter()
    for r in records(P21/"dev-aligned-source.jsonl.gz"):
        a,b,key,p = units[r["id"],r["unit"]] if r["runtime_status"]=="EXACT_MORPH" else (False,False,None,None)
        old_key = r["decision"]["path"]["key"] if r["decision"] else None
        l1 = label(r["correct"],r["source_label_resolved"])
        l2 = label(key is not None and key==r["gold_key"],r["source_label_resolved"])
        states = []
        for j,(arm,ok,k) in enumerate((("P180",a,l1),("P181",b,l2))):
            if r["runtime_status"]=="SPLIT_SOURCE_TOKEN":
                state = "split"
                count[arm]["partial_morph"] += any(units.get((r["id"],i),(False,False))[j] for i in r["overlapping_units"])
            else:
                state = k if ok else "bpe"
            count[arm][state] += 1
            count[arm]["words"] += 1
            states.append(state)
        delta["->".join(states)] += 1
        case = queue.get((r["id"],r["token"]))
        record = dict(id=r["id"],token=r["token"],unit=r["unit"],document=r["document"],word=r["raw"],
                      text=r["text"],ref=r["gold_key"],old_path=old_key,new_path=key,
                      P180=states[0],P181=states[1],new_score=p)
        if states[0] != states[1] or (a or b) and key!=old_key:
            changes.append(record)
        if case:
            if states[0]!="wrong" or case["selected_path"]!=old_key:
                raise ValueError("Uyuşmazlık kuyruğu tekrar edilemedi")
            ledger.append(dict(number=case["number"],new_in_P180=not case["P21_accept"],
                               reachable=bool(r["reachable"]),**record))
    if dict(count["P180"]) != read(P180/"result.json")["source"]["P180"] or len(ledger)!=160:
        raise ValueError("P180 sayımı farklı")
    ledger.sort(key=lambda x:x["number"])
    for name, data in (("kararlar-160",ledger),("tum-degisimler",changes)):
        (directory/(name+".jsonl")).write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in data),encoding="utf8")
    save(directory/"sonuc.json",dict(source=count,paired=delta,gate_sha=digest(directory/"gate.json"),
         queue=Counter(r["P181"] for r in ledger),new24=Counter(r["P181"] for r in ledger if r["new_in_P180"])))


def main():
    plan = read(P25/"document-plan.json")
    if any(plan["overlap_signatures"].values()):
        raise ValueError("Belge bölümleri örtüşüyor")
    engine = Replay()
    model = fit(engine,plan)
    frozen = digest(BASE/"gate.json")
    evaluate(engine,model,plan)
    if digest(BASE/"gate.json")!=frozen:
        raise ValueError("DEV sırasında model değişmiş")
    print((BASE/"sonuc.json").read_text(encoding="utf8"))


if __name__ == "__main__":
    main()
