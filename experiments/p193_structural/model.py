"""Compare a structural admission gate and a context-dependent path ranker over P185."""
from copy import copy
from functools import lru_cache
import json
from math import log1p
from pathlib import Path

from a23.runtime import BoundGate, Scores, checked_ranker
from candidates_p21 import encodable
from experiments.p176_poss_acc_refit.model import parse
from experiments.p180_bulk_admission.run import read
from experiments.p185_plural_owner import model as p185
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
ARMS = ("A2", "A3_A2")
MARK = "p193_structural"
TAGS = ("NOUN","VERB","ADJ","ADV","PRON","ADP","CONJ","DET","NUM","INTJ")
CATEGORIES = ("BARE","POSS","CASE","AGR","NUMBER","VN","PART","CONV","OTHER")


def proper(key):
    if not key:
        return False
    _,pos,events,end = parse(key)
    return "PROPN" in (pos,end) or any("PROPN" in event for event in events)


def scope(raw, paths):
    return bool(raw.isalpha() and raw.islower() and paths and
                not any(proper(p["key"]) or p.get("name_reading_provenance") for p in paths))


@lru_cache(maxsize=65536)
def shape(key):
    _,pos,events,end = parse(key)
    return json.dumps([pos,events,end],ensure_ascii=False,separators=(",",":"))


def family(key):
    _,pos,events,_ = parse(key)
    return events[-1][0].split("_")[0] if events else "BARE/"+pos


class Inventory:
    def __init__(self, provider):
        self.provider = provider

    @lru_cache(maxsize=65536)
    def tags(self, raw):
        if not raw.isalpha():
            return "BREAK"
        if not raw.islower():
            return "MASK"
        native = self.provider.candidates(raw)
        if not native["search_complete"] or not native["paths"]:
            return "UNKNOWN"
        tags = {p["final_pos"] for p in native["paths"]}
        if "PROPN" in tags or any(proper(p["key"]) for p in native["paths"]):
            return "MASK"
        return "+".join(sorted(tags)) if len(tags)<=3 else "AMB"

    def context(self, words, i):
        left = self.tags(words[i-1]) if i else "BREAK"
        right = self.tags(words[i+1]) if i+1<len(words) else "BREAK"
        return ("L:"+left,"R:"+right,"LR:"+left+"/"+right)


class Scorer:
    def __init__(self, parent, inv, file):
        self.parent, self.inv = parent.scorer, inv
        self.table = read(file)["weights"]
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = "P193-A3:"+digest(BASE/"model.py")+":"+digest(file)+":"+parent.scorer.model_id

    def adjustments(self, words, index, keys):
        if len(keys)<2 or not words[index].isalpha() or not words[index].islower() or any(map(proper,keys)):
            return (0.,)*len(keys)
        groups = self.inv.context(words,index)
        def bonus(key):
            form = shape(key)
            left,right,both = (self.table.get(g,{}).get(form) for g in groups)
            if both is not None:
                return both
            singles = [v for v in (left,right) if v is not None]
            return sum(singles)/len(singles) if singles else 0.
        return tuple(map(bonus,keys))

    def score(self, words, index, keys):
        base = self.parent.score(words,index,keys)
        bonuses = self.adjustments(words,index,keys)
        return Scores(tuple(x+b for x,b in zip(base.total,bonuses)),base.local,
                      tuple(x+b for x,b in zip(base.context,bonuses)))


def features(d, old, changed):
    key = d["path"]["key"]
    _,pos,events,end = parse(key)
    category = family(key).split("/")[0]
    if category not in CATEGORIES:
        category = "OTHER"
    ev = d["context_evidence"]["features"]
    return [1., float(changed),float(old["risk_score"] or 0.),float(d["model_probability"]),
            min(12.,float(d["margin"] or 0.))/4,log1p(d["candidate_paths"]),log1p(len(events)),
            float(pos!=end),float(ev["ev_local_context_agree"]), float(ev["ev_selected_root_mass"]),
            min(5.,float(ev["ev_path_entropy"])),
            *[float(end==tag) for tag in TAGS], *[float(category==cat) for cat in CATEGORIES]]


class Ranker:
    def __init__(self, parent, scorer, arm):
        self.parent, self.arm = parent,arm
        self.scorer = scorer
        self.structural = checked_ranker(scorer) if arm=="A3_A2" else None

    def update(self, words, i, paths, codec, old, verdict, done):
        raw = words[i]
        if (not done or not old or verdict["accepted"] or verdict["reason"]!="P180_BPE"
                or not scope(raw,paths) or not encodable(old["path"],codec)):
            return old
        proposal = old
        if (self.structural and old["candidate_paths"]>1 and
                len(set(self.scorer.adjustments(words,i,tuple(p["key"] for p in paths))))>1):
            alternative = self.structural.choose(words,i,paths,codec)
            if alternative and encodable(alternative["path"],codec):
                proposal = alternative
        changed = proposal["path"]["key"]!=old["path"]["key"]
        return dict(proposal, **{MARK:dict(arm=self.arm, key=proposal["path"]["key"],
                    old_key=old["path"]["key"], x=features(proposal,verdict,changed))})

    def choose(self,words,i,paths,codec):
        old = self.parent.ranker.choose(words,i,paths,codec)
        if not old or not scope(words[i],paths):
            return old
        done = self.parent.analyzer.candidates(words[i])["search_complete"]
        verdict = self.parent.gate.decide(words[i],old,done,encodable(old["path"],codec))
        return self.update(words,i,paths,codec,old,verdict,done)


def logit(x,weights):
    return sum(a*b for a,b in zip(x,weights,strict=True))


class Gate:
    def __init__(self,parent,cfg,arm):
        self.parent,self.cfg,self.arm = parent,cfg,arm

    def decide(self,raw,d,done,can):
        w = d.get(MARK) if d else None
        if not w:
            return self.parent.decide(raw,d,done,can)
        if w["arm"]!=self.arm or w["key"]!=d["path"]["key"]:
            raise ValueError("P193 A2 ve seçili yol uyuşmuyor")
        cut = self.cfg["cut"]
        ok = done and can and cut is not None and logit(w["x"],self.cfg["weights"]) >= cut
        return dict(accepted=ok, reason="P193_"+self.arm+("_ACCEPT" if ok else "_BPE"),
                    risk_score=None,calibrated_probability=None)


def bind(parent,scorer,arm,directory):
    file = directory/"gates.json"
    cfg = read(file)[arm]
    if (cfg["arm"],cfg["a1"],cfg["a3"],cfg["parent"],cfg["code"],cfg["fit_code"]) != (
            arm,parent.a1_contract_id,scorer.model_id,parent.gate.model_id,digest(BASE/"model.py"),digest(BASE/"learn.py")):
        raise ValueError("P193 kalibrasyon sözleşmesi uyuşmuyor")
    child = copy(parent)
    child.scorer,child.ranker = scorer,Ranker(parent,scorer,arm)
    child.gate = BoundGate(Gate(parent.gate,cfg,arm),a1_contract_id=parent.a1_contract_id,
                           scorer_id=scorer.model_id,model_id="P193-"+arm+":"+digest(file))
    return child


def tokenizer(directory,arm):
    if arm not in ARMS:
        raise ValueError("Bilinmeyen P193 kolu")
    directory = Path(directory)
    receipt = read(directory/"receipt.json")
    for name in ("gates.json","structure.json"):
        if digest(directory/name)!=receipt["outputs"][name]:
            raise ValueError("P193 model makbuzu değişti "+name)
    parent = p185.tokenizer()
    scorer = parent.scorer if arm=="A2" else Scorer(parent,Inventory(parent.analyzer),directory/"structure.json")
    return bind(parent,scorer,arm,directory)
