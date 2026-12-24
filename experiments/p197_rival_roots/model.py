"""P185 physical vocabulary with a context-supported challenge from another root."""
from copy import copy
from functools import lru_cache
from pathlib import Path

from a23.runtime import BoundGate, Scores, checked_ranker
from candidates_p21 import encodable, encode_path
from experiments.p181_path_support.contexts import contexts
from experiments.p181_path_support.support import BASE as VOTES, neighbours
from experiments.p185_plural_owner import model as p185
from experiments.p195_chain_selector.model import parse, physical_paths, proper, read
from experiments.p196_participle_root import model as participle
from r5.lexicon import lower
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p197_rival_roots"
SOURCES = ("train_context","participle","both")
TABLES = (VOTES/"train-support.json", VOTES/"context-support.json")


def has_name(paths):
    return any(proper(p["key"]) or p.get("name_reading_provenance") for p in paths)


class Scorer:
    def __init__(self,parent):
        self.base = parent.scorer
        self.provider,self.codec = parent.analyzer,parent.codec
        self.participle = participle.Scorer(parent)
        self.lex = read(TABLES[0])["votes"]
        coarse = read(TABLES[1])
        self.types,self.consensus = coarse["types"],coarse["unanimous"]
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = ":".join(("P197",self.participle.model_id,digest(BASE/"model.py"),
                                  *(digest(p) for p in TABLES)))

    @lru_cache(maxsize=16384)
    def name(self,raw):
        stem = raw.replace("’","'").split("'",1)[0]
        if stem[:1].isupper() and lower(stem) in {"tarkan","hakan"}:
            return True
        if has_name(self.provider.candidates(raw)["paths"]):
            return True
        # A proper-name stem may be recognized even when the apostrophized
        # surface itself has no usable analysis.
        return bool(stem and stem!=raw and has_name(self.provider.candidates(stem)["paths"]))

    @lru_cache(maxsize=4096)
    def inventory(self,raw):
        native=self.provider.candidates(raw)
        if not native["search_complete"] or self.name(raw):
            return {}
        return physical_paths(raw,native["paths"],self.codec)

    def train_votes(self,words,i):
        roots=set()
        support=0.
        slots=[]
        for slot in neighbours(words,i):
            row=self.lex.get(slot)
            if row:
                roots.update(parse(k)[:2] for k in row)
                support=max(support,sum(row.values()))
                slots.append(slot)
        for slot in contexts(words,i,self.types):
            vote=self.consensus.get(slot)
            if vote:
                key,docs=vote
                roots.add(parse(key)[:2])
                support=max(support,docs)
                slots.append(slot)
        return roots,support,slots

    @lru_cache(maxsize=1)
    def witness(self,words,i,keys):
        raw=words[i]
        physical=self.inventory(raw)
        if len({parse(k)[:2] for k in physical})<2:
            return None
        roots,support,slots=self.train_votes(words,i)
        if len(roots)>1:
            return None
        structure=self.participle.competition(words,i,keys)
        train_root=next(iter(roots),None)
        if structure:
            options,(frame,j)=structure
            root=parse(options[0])[:2]
            if train_root and train_root!=root:
                return None
            source="both" if support>=3 else "participle"
            detail=dict(frame=frame,argument=words[j])
        elif train_root and support>=3:
            root=train_root
            options=tuple(k for k in keys if k in physical and parse(k)[:2]==root)
            source,detail="train_context",{}
        else:
            return None
        if not options:
            return None
        return options,dict(source=source,slots=slots,votes=support,**detail)

    @lru_cache(maxsize=1)
    def scoring(self,words,i,keys):
        s=self.base.score(words,i,keys)
        nomination=self.witness(words,i,keys) if keys else None
        if not nomination:
            return s,None
        options,evidence=nomination
        totals=dict(zip(keys,s.total,strict=True))
        order=lambda k:(-totals[k],k)
        anchor=min(keys,key=order)
        ranked=sorted(options,key=order)
        key=ranked[0]
        ids=self.inventory(words[i])
        if (anchor not in ids or parse(anchor)[:2]==parse(key)[:2] or ids[anchor][0]==ids[key][0]
                or ("frame" in evidence and not participle.noun_plural(anchor))):
            return s,None
        deficit=totals[anchor]-totals[key]
        boost=tuple(deficit+1. if k in options else 0. for k in keys)
        scores=Scores(tuple(v+b for v,b in zip(s.total,boost)),s.local,
                      tuple(v+b for v,b in zip(s.context,boost)))
        alternatives=[dict(key=k,score=totals[k],ids=ids[k]) for k in ranked]
        proof=dict(evidence,a3=self.model_id,key=key,old_key=anchor,ids=ids[key],old_ids=ids[anchor],
                   deficit=deficit,options=alternatives,physical_choices=len({ids[k] for k in ranked}))
        return scores,proof

    def score(self,words,index,keys):
        return self.scoring(tuple(words),index,tuple(keys))[0]


class Ranker:
    def __init__(self,parent,scorer):
        self.parent,self.scorer=parent,scorer
        self.layer=checked_ranker(scorer)

    def pair(self,words,i,paths,codec):
        old=self.parent.ranker.choose(words,i,paths,codec)
        raw=words[i]
        if not old or self.scorer.name(raw) or not encodable(old["path"],codec):
            return old,old
        done=self.parent.analyzer.candidates(raw)["search_complete"]
        if not done:
            return old,old
        verdict=self.parent.gate.decide(raw,old,done,True)
        if verdict["accepted"] or verdict["reason"]!="P180_BPE":
            return old,old
        keys=tuple(sorted({p["key"] for p in paths}))
        words=tuple(words)
        if not self.scorer.witness(words,i,keys):
            return old,old
        _,w=self.scorer.scoring(words,i,keys)
        if not w or w["old_key"]!=old["path"]["key"] or tuple(encode_path(old["path"],codec,raw))!=w["old_ids"]:
            return old,old
        new=self.layer.choose(words,i,paths,codec)
        if new["path"]["key"]!=w["key"] or tuple(encode_path(new["path"],codec,raw))!=w["ids"]:
            raise ValueError("P197 seçili kanonik veya fiziksel yol uyuşmuyor")
        return old,dict(new,**{MARK:w})

    def choose(self,words,i,paths,codec):
        return self.pair(words,i,paths,codec)[1]


def bucket(w):
    return w["source"]+("/one_id_path" if w["physical_choices"]==1 else "/many_id_paths")


def identity(parent,scorer):
    return dict(a1=parent.a1_contract_id,a3=scorer.model_id,base_a2=parent.gate.model_id,
                calibration_code=digest(BASE/"learn.py"))


class Gate:
    def __init__(self,parent,cfg):
        self.parent,self.cfg=parent,cfg

    def decide(self,raw,d,done,can):
        w=d.get(MARK) if d else None
        if not w:
            return self.parent.decide(raw,d,done,can)
        if (w["a3"],w["key"])!=(self.cfg["a3"],d["path"]["key"]):
            raise ValueError("A2 model veya seçili yol kimliği farklı")
        rule=self.cfg["rules"][bucket(w)]
        cut=rule["max_deficit"]
        ok=bool(done and can and cut is not None and w["deficit"]<=cut)
        reason="ACCEPT" if ok else rule["state"] if cut is None else "above_limit"
        return dict(accepted=ok,reason="P197_"+reason,risk_score=None,calibrated_probability=None)


def bind(parent,scorer,directory):
    file=Path(directory)/"gate.json"
    cfg=read(file)
    if any(cfg[k]!=v for k,v in identity(parent,scorer).items()):
        raise ValueError("P197 A1/A2/A3 sözleşmesi farklı")
    child=copy(parent)
    child.scorer,child.ranker=scorer,Ranker(parent,scorer)
    child.gate=BoundGate(Gate(parent.gate,cfg),a1_contract_id=parent.a1_contract_id,
                         scorer_id=scorer.model_id,model_id="P197-A2:"+digest(file))
    return child


def tokenizer(directory):
    directory=Path(directory)
    if digest(directory/"gate.json")!=read(directory/"receipt.json")["outputs"]["gate.json"]:
        raise ValueError("P197 kapı makbuzu farklı")
    parent=p185.tokenizer()
    return bind(parent,Scorer(parent),directory)
