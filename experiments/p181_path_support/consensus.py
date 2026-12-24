"""Require corroboration for a path switch, a new admission, or a veto."""
from collections import Counter
from functools import lru_cache
from itertools import groupby
import math

from a23.runtime import BoundGate, P21Scorer, Scores, Tokenizer, checked_ranker
from experiments.p181_path_support.audit import BASE, P180
from experiments.p181_path_support.contexts import contexts
from experiments.p181_path_support.model import Scorer, features
from experiments.p181_path_support.run import P21, P25, BaseGate, ParentGate, Replay, evaluate, fit, label, probability, read, records, save
from stable_p21 import digest

OUT = BASE/"belgeli"


class ContextScorer(Scorer):
    def __init__(self,base,table):
        super().__init__(base,table)
        ctx = read(BASE/"context-support.json")
        self.types,self.votes = ctx["types"],ctx["unanimous"]
        self.model_id += ":" + ":".join(digest(BASE/k) for k in ("context-support.json","contexts.py","consensus.py"))

    @lru_cache(maxsize=8192)
    def support(self,words,i):
        votes = [self.votes[k] for k in contexts(words,i,self.types) if k in self.votes]
        if not votes or len({p for p,_ in votes})!=1:
            return None,0
        return votes[0][0],max(n for _,n in votes)

    def score(self,words,index,keys):
        scores = self.base.score(words,index,keys)
        key,n = self.support(tuple(words),index)
        if key not in keys:
            return scores
        j = keys.index(key)
        top = min(range(len(keys)),key=lambda k:(-scores.total[k],keys[k]))
        if j==top:
            return scores
        # The context overrides the ranking with finite document-supported odds.
        delta = scores.total[top]-scores.total[j]+math.log1p(n)
        total,ctx = list(scores.total),list(scores.context)
        total[j] += delta
        ctx[j] += delta
        return Scores(tuple(total),scores.local,tuple(ctx))


class ConsensusGate:
    def __init__(self,parent,table,model):
        self.parent,self.table,self.model = parent,table,model

    def evidence(self,raw,d,done,can):
        base = self.parent.decide(raw,d,done,can)
        row = self.table.get(raw)
        if not row or base["risk_score"] is None:
            return base,None,None
        key = d["path"]["key"]
        yes = row.get(key,0.)
        no = sum(v for k,v in row.items() if k!=key)
        action = None
        if base["accepted"] and no >= 2 and no > yes:
            action = "veto"
        if not base["accepted"] and yes >= 3 and no==0:
            action = "admit"
        p = probability(base["risk_score"],features(self.table,raw,key),self.model["weights"])
        return base,action,p

    def decide(self,raw,d,done,can):
        base,action,p = self.evidence(raw,d,done,can)
        cut = self.model["switches"].get(action)
        if cut is None or (action=="admit" and p<cut) or (action=="veto" and p>cut):
            return base
        return dict(accepted=action=="admit",reason="P181_"+action.upper(),risk_score=p,
                    calibrated_probability=None,threshold=cut)


def cuts(engine,m,plan):
    gate = ConsensusGate(engine.parent,engine.table,m)
    groups = {"veto":[],"admit":[]}
    for r in records(P21/"calib-aligned-units.jsonl.gz"):
        if r["document"] not in plan["threshold_documents"] or not r["boundary"]["allowed"]:
            continue
        d,can = engine.decisions(r)
        _,action,p = gate.evidence(r["raw"],d,r["search_complete"],can)
        if action:
            k = label(d["path"]["key"]==r["gold_key"],r["source_label_resolved"])
            groups[action].append((p,k,r["source_alignment"]=="EXACT_WORD"))
    result,counts = {},{}
    for action,rows in groups.items():
        count = Counter()
        frozen = Counter()
        target = "correct" if action=="admit" else "wrong"
        for p,ties in groupby(sorted(rows,reverse=action=="admit"),key=lambda x:x[0]):
            group = list(ties)
            if any(k!=target for _,k,_ in group):
                break
            count.update({"unit":len(group),"source":sum(exact for _,_,exact in group)})
            if count["source"]>frozen["source"]:
                result[action],frozen = p,count.copy()
        counts[action] = dict(frozen)
    return result,counts


def tokenizer():
    table = read(BASE/"train-support.json")["votes"]
    model = read(OUT/"gate.json")
    scorer = ContextScorer(P21Scorer(),table)
    if (model["scorer_id"]!=scorer.model_id or model["a1_contract_id"]!=scorer.a1_contract_id
            or model["parent"]!=digest(P180/"model.json")):
        raise ValueError("Deney kimliği uyuşmuyor")
    parent = ParentGate(BaseGate(),read(P180/"model.json"))
    gate = BoundGate(ConsensusGate(parent,table,model),scorer_id=scorer.model_id,
                     a1_contract_id=scorer.a1_contract_id,model_id="P181B:"+digest(OUT/"gate.json"))
    return Tokenizer(scorer,gate)


def main():
    OUT.mkdir(exist_ok=True)
    plan = read(P25/"document-plan.json")
    if any(plan["overlap_signatures"].values()):
        raise ValueError("Belge bölümleri örtüşüyor")
    engine = Replay()
    engine.scorer = ContextScorer(engine.old.scorer,engine.table)
    engine.ranker = checked_ranker(engine.scorer)
    m = fit(engine,plan,OUT)
    m["provisional_global_fit"] = dict(threshold=m.pop("threshold"),calibration=m.pop("calibration"))
    m["switches"],m["calibration_switches"] = cuts(engine,m,plan)
    save(OUT/"gate.json",m)
    frozen = digest(OUT/"gate.json")
    gate = ConsensusGate(engine.parent,engine.table,m)
    evaluate(engine,m,plan,OUT,gate)
    if frozen!=digest(OUT/"gate.json"):
        raise ValueError("DEV sırasında kapı değişmiş")
    print((OUT/"sonuc.json").read_text(encoding="utf8"))


if __name__=="__main__":
    main()
