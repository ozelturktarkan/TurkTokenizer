"""A3 for competing functional paths; fit and calibrate one A2 per active family."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import groupby
import json
import math

from a23.runtime import BoundGate,P21Scorer,Scores,Tokenizer,checked_ranker
from candidates_p21 import encodable
from confidence_p21 import model_logit
from experiments.p181_path_support.audit import BASE,P180
from experiments.p181_path_support.run import BaseGate,ParentGate,P21,P25,Replay,context,eligible,evaluate,expit,inputs,label,minimize,np,read,records,save,sig
from experiments.p181_path_support.syntax import OUT,pair,signals
from stable_p21 import digest


class FunctionalScorer:
    def __init__(self,base,enabled):
        model = read(OUT/"train.json")
        self.base,self.enabled,self.models,self.roots = base,set(enabled),model["models"],set(model["roots"])
        self.types = read(BASE/"context-support.json")["types"]
        self.a1_contract_id = base.a1_contract_id
        self.model_id = ":".join(("P181C",base.model_id,digest(OUT/"train.json"),digest(BASE/"context-support.json"),
                                  digest(BASE/"syntax.py"),digest(BASE/"functional.py"),"+".join(sorted(enabled))))

    @lru_cache(maxsize=32768)
    def family(self,key):
        spec = pair(key)
        if spec and spec[0] in self.enabled and (spec[0]!="isaret" or json.loads(key)[0] in self.roots):
            return spec[0]
        return None

    def proposal(self,words,i,key):
        fam = self.family(key)
        if not fam:
            return None,0.
        _,positive,other = pair(key)
        weights = self.models[fam]["weights"]
        z = sum(weights.get(k,0.) for k in signals(words,i,self.types,fam))
        if abs(z)>=math.log(9.) and positive!=(z>0):
            return other,min(12.,abs(z))
        return None,0.

    def score(self,words,index,keys):
        s = self.base.score(words,index,keys)
        if not keys:
            return s
        top = min(range(len(keys)),key=lambda j:(-s.total[j],keys[j]))
        other,log_odds = self.proposal(words,index,keys[top])
        if other not in keys:
            return s
        j = keys.index(other)
        delta = s.total[top]-s.total[j]+log_odds
        t,c = list(s.total),list(s.context)
        t[j] += delta
        c[j] += delta
        return Scores(tuple(t),s.local,tuple(c))


class FunctionalReplay(Replay):
    def __init__(self,enabled):
        super().__init__()
        self.scorer = FunctionalScorer(self.old.scorer,enabled)
        self.ranker = checked_ranker(self.scorer)

    def decisions(self,r):
        d = r["decision"]
        if d and self.scorer.family(d["path"]["key"]) and d["candidate_paths"]>1:
            plan = context(r["text"])
            unit = plan.units[r["unit"]]
            words = plan.words(unit)
            other,_ = self.scorer.proposal(words,unit.index,d["path"]["key"])
            if other:
                native = self.old.analyzer.candidates(r["raw"])
                if any(p["key"]==other for p in native["paths"]):
                    d = self.ranker.choose(words,unit.index,native["paths"],self.old.codec)
                    return d, bool(d and encodable(d["path"],self.old.codec))
        return d,r["encodable"]


def clipped_logit(p):
    p = min(1.-1e-12,max(1e-12,p))
    return max(-12.,min(12.,math.log(p/(1.-p))))


def gate_features(d):
    return np.array([1.,min(10.,d["margin"] or 0.)/5.,float(pair(d["path"]["key"])[1])])


class FunctionalGate:
    def __init__(self,parent,scorer,m):
        self.parent,self.scorer,self.m = parent,scorer,m

    def decide(self,raw,d,done,can):
        parent = self.parent.decide(raw,d,done,can)
        fam = self.scorer.family(d["path"]["key"]) if d else None
        if not fam or parent["risk_score"] is None:
            return parent
        rule = self.m["families"][fam]
        p = float(expit(clipped_logit(parent["risk_score"])+gate_features(d)@rule["fit"]))
        accepted = p>=rule["cut"]
        return dict(accepted=accepted,reason="P181C_ACCEPT" if accepted else "P181C_BPE",
                    threshold=rule["cut"],risk_score=p,calibrated_probability=None)


def train_gate(engine,plan):
    fit,cal = defaultdict(list),defaultdict(list)
    folds = {i:read(P25/f"fold-{i}-gate.json") for i in set(plan["folds"].values())}
    for r in records(P21/"calib-aligned-units.jsonl.gz"):
        if sig(r["text"])!=plan["context_by_id"][r["id"]]:
            raise ValueError("CALIB bağlamı farklı")
        d = r["decision"]
        fam = engine.scorer.family(d["path"]["key"]) if d else None
        if not fam or not r["boundary"]["allowed"]:
            continue
        new,can = engine.decisions(r)
        good = new["path"]["key"]==r["gold_key"]
        if r["document"] in plan["fit_documents"]:
            if not eligible(dict(r,decision=new,encodable=can)) or not r["source_label_resolved"]:
                continue
            z = model_logit(r["raw"],new,engine.base.frequencies,folds[plan["folds"][r["document"]]])
            z = np.clip(z,-12.,12.) + np.dot(inputs(r["raw"],new,engine.pm["tables"]),engine.pm["weights"])
            fit[fam].append((gate_features(new),np.clip(z,-12.,12.),float(good)))
        elif r["document"] in plan["threshold_documents"]:
            args = r["raw"],r["search_complete"]
            old = engine.parent.decide(args[0],d,args[1],r["encodable"])
            parent = engine.parent.decide(args[0],new,args[1],can)
            cal[fam].append((old["accepted"],label(r["correct"],r["source_label_resolved"]),
                parent["risk_score"],gate_features(new),label(good,r["source_label_resolved"]),r["source_alignment"]=="EXACT_WORD"))
        else:
            raise ValueError("CALIB belge ayrımı")
    families = {}
    details = {}
    for fam,rows in fit.items():
        x,z,y = map(np.array,zip(*rows))
        def loss(w):
            values = z+x@w
            return np.sum(np.logaddexp(0.,values)-y*values)+.5*(w@w),x.T@(expit(values)-y)+w
        model = minimize(loss,np.zeros(3),jac=True,method="L-BFGS-B")
        if not model.success:
            raise ValueError("İşlev A2 eğitimi başarısız")
        budget,ranked = Counter(),[]
        def add(count,k,exact):
            count["unit_"+k] += 1
            count["source_"+k] += exact
        for accepted,k,p,fs,k2,exact in cal[fam]:
            if accepted:
                add(budget,k,exact)
            if p is not None:
                ranked.append((float(expit(clipped_logit(p)+fs@model.x)),k2,exact))
        best,c = None,Counter()
        for p,group in groupby(sorted(ranked,reverse=True),key=lambda r:r[0]):
            for _,k,exact in group:
                add(c,k,exact)
            if any(c[l+"_"+k]>budget[l+"_"+k] for l in ("source","unit") for k in ("wrong","unknown")):
                break
            if c["source_correct"]>=budget["source_correct"] and c["unit_correct"]>=budget["unit_correct"]:
                order = (-c["source_wrong"],-c["unit_wrong"],c["source_correct"])
                if best is None or order>best[0]:
                    best = order,p,dict(c)
        if best and (best[2].get("source_wrong",0)<budget["source_wrong"] or best[2]["source_correct"]>budget["source_correct"]):
            families[fam] = dict(fit=model.x.tolist(),cut=best[1])
        details[fam] = dict(fit=len(rows),calib_count=len(cal[fam]),P180=budget,qualified=fam in families,
                            candidate=best[2] if best else None)
    return dict(families=families,calibration=details)


def tokenizer():
    model = read(OUT/"gate.json")
    scorer = FunctionalScorer(P21Scorer(),model["families"])
    if scorer.model_id!=model["scorer_id"] or scorer.a1_contract_id!=model["a1_contract_id"] or digest(P180/"model.json")!=model["parent"]:
        raise ValueError("A2/A3 kimliği uyuşmuyor")
    gate = FunctionalGate(ParentGate(BaseGate(),read(P180/"model.json")),scorer,model)
    return Tokenizer(scorer,BoundGate(gate,scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,
                                      model_id="P181C:"+digest(OUT/"gate.json")))


def main():
    plan = read(P25/"document-plan.json")
    if any(plan["overlap_signatures"].values()):
        raise ValueError("Belge bölümleri örtüşüyor")
    engine = FunctionalReplay(("isaret","dik"))
    model = train_gate(engine,plan)
    engine.scorer = FunctionalScorer(engine.old.scorer,model["families"])
    engine.ranker = checked_ranker(engine.scorer)
    model.update(scorer_id=engine.scorer.model_id,a1_contract_id=engine.scorer.a1_contract_id,parent=digest(P180/"model.json"))
    save(OUT/"gate.json",model)
    frozen = digest(OUT/"gate.json")
    evaluate(engine,model,plan,OUT,FunctionalGate(engine.parent,engine.scorer,model))
    if frozen!=digest(OUT/"gate.json"):
        raise ValueError("DEV sırasında kapı değişmiş")
    print((OUT/"sonuc.json").read_text(encoding="utf8"))


if __name__=="__main__":
    main()
