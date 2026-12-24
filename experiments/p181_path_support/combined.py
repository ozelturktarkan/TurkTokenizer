"""Use calibrated specialists asymmetrically, without letting A2 replace the emitted path."""
from collections import Counter

from a23.runtime import BoundGate,Tokenizer,checked_ranker
from candidates_p21 import encodable
from experiments.p181_path_support.audit import BASE,P180
from experiments.p181_path_support.functional import OUT as FUNCTIONAL, FunctionalGate,FunctionalReplay
from experiments.p181_path_support.model import Gate as WitnessGate,Scorer
from experiments.p181_path_support.run import P21,P25,Replay,evaluate,label,read,records,save,sig
from stable_p21 import digest

OUT = BASE/"birlesik"
FIELD = "p181_support_decisions"


def attach(selected,original,original_can,witness,witness_can):
    if selected is None:
        return None
    return dict(selected,**{FIELD:(original,original_can,witness,witness_can)})


class CombinedGate:
    def __init__(self,parent,witness,functional):
        self.parent,self.witness,self.functional = parent,witness,functional

    def decide(self,raw,d,done,can):
        if not d:
            return self.parent.decide(raw,d,done,can)
        original,old_can,witness,witness_can = d[FIELD]
        base = self.parent.decide(raw,original,done,old_can)
        if not base["accepted"]:
            return self.functional.decide(raw,d,done,can)
        key = d["path"]["key"]
        guard = self.witness.decide(raw,witness,done,witness_can)
        if can and guard["accepted"] and key==original["path"]["key"]==witness["path"]["key"]:
            return dict(base,reason="P181_PAIRED_ACCEPT")
        return dict(accepted=False,reason="P181_PATH_VETO",risk_score=guard["risk_score"],calibrated_probability=None)


class CombinedReplay:
    def __init__(self):
        wc,fc = read(BASE/"gate.json"),read(FUNCTIONAL/"gate.json")
        self.main = FunctionalReplay(fc["families"])
        self.scorer,self.parent = self.main.scorer,self.main.parent
        self.witness = Replay()
        if (wc["scorer_id"]!=self.witness.scorer.model_id or fc["scorer_id"]!=self.scorer.model_id or
                any(m["parent"]!=digest(P180/"model.json") or m["a1_contract_id"]!=self.scorer.a1_contract_id for m in (wc,fc))):
            raise ValueError("Bileşenlerin A3/A2 eşleşmesi değişmiş")
        self.gate = CombinedGate(self.parent,WitnessGate(self.parent,self.witness.table,wc),
                                 FunctionalGate(self.parent,self.scorer,fc))

    def decisions(self,r):
        selected,can = self.main.decisions(r)
        witness,wcan = self.witness.decisions(r)
        return attach(selected,r["decision"],r["encodable"],witness,wcan),can


class WitnessRanker:
    def __init__(self,engine):
        self.engine = engine

    def choose(self,words,i,paths,codec):
        e = self.engine
        old = e.main.old.ranker.choose(words,i,paths,codec)
        if not old:
            return None
        raw,key = words[i],old["path"]["key"]
        lookup = {p["key"] for p in paths}
        selected = witness = old
        target,_ = e.scorer.proposal(words,i,key)
        if target in lookup:
            selected = e.main.ranker.choose(words,i,paths,codec)
        if len(lookup)>1 and raw in e.witness.table:
            target,_ = e.witness.scorer.support(tuple(words),i)
            if target in lookup and target!=key:
                witness = e.witness.ranker.choose(words,i,paths,codec)
        return attach(selected,old,encodable(old["path"],codec),witness,encodable(witness["path"],codec))


def identity(engine):
    return dict(a1=engine.scorer.a1_contract_id,scorer=engine.scorer.model_id,
                witness_scorer=engine.witness.scorer.model_id,
                gates=[digest(p) for p in (P180/"model.json",BASE/"gate.json",FUNCTIONAL/"gate.json")],
                implementation=digest(BASE/"combined.py"))


def tokenizer():
    engine = CombinedReplay()
    if read(OUT/"gate.json")!=identity(engine):
        raise ValueError("Birleşik A2 kimliği farklı")
    gate = BoundGate(engine.gate,scorer_id=engine.scorer.model_id,a1_contract_id=engine.scorer.a1_contract_id,
                     model_id="P181D:"+digest(OUT/"gate.json"))
    model = Tokenizer(engine.scorer,gate)
    model.ranker = WitnessRanker(engine)
    return model


def main():
    OUT.mkdir(exist_ok=True)
    plan = read(P25/"document-plan.json")
    if any(plan["overlap_signatures"].values()):
        raise ValueError("Belge bölümleri örtüşüyor")
    engine = CombinedReplay()
    save(OUT/"gate.json",identity(engine))
    frozen = digest(OUT/"gate.json")
    counts = {k:Counter() for k in ("P180","P181D")}
    for r in records(P21/"calib-aligned-units.jsonl.gz"):
        if r["document"] not in plan["threshold_documents"] or not r["boundary"]["allowed"] or r["source_alignment"]!="EXACT_WORD":
            continue
        if sig(r["text"])!=plan["context_by_id"][r["id"]]:
            raise ValueError("CALIB bağlamı değişmiş")
        d,can = engine.decisions(r)
        old = engine.parent.decide(r["raw"],r["decision"],r["search_complete"],r["encodable"])
        new = engine.gate.decide(r["raw"],d,r["search_complete"],can)
        for arm,accepted,ok in (("P180",old["accepted"],r["correct"]),
                                ("P181D",new["accepted"],bool(d and d["path"]["key"]==r["gold_key"]))):
            if accepted:
                counts[arm][label(ok,r["source_label_resolved"])]+=1
    save(OUT/"calib.json",counts)
    evaluate(engine,None,plan,OUT,engine.gate)
    if frozen!=digest(OUT/"gate.json"):
        raise ValueError("DEV sırasında kapı değişmiş")
    print((OUT/"sonuc.json").read_text(encoding="utf8"))


if __name__=="__main__":
    main()
