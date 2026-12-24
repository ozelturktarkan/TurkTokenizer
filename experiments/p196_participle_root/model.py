"""Contextual selection of a nominalized plural participle at a P185 soft rejection."""
from copy import copy
from functools import lru_cache
from pathlib import Path

from a23.runtime import BoundGate, Scores, checked_ranker
from candidates_p21 import encodable, encode_path
from experiments.p185_plural_owner import model as p185
from experiments.p195_chain_selector.model import parse, physical_paths, proper, scope
from experiments.p180_bulk_admission.run import read
from r5.lexicon import lower
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p196_participle_root"
PL = ("NUMBER_PL","-")
CHAINS = {
    (("PART_AN","ADJ"),("ZERO_NOUN","NOUN"),PL): "adj_zero_plural",
    (("PART_AN","NOUN"),PL): "noun_plural",
}
FRAMES = ("dative","dated_locative")
PAUSES = {"önce","sonra","hemen","henüz","yeniden","tekrar","daha","iyice"}
YEARS = {"yılında","yıllarında","senesinde","senelerinde"}


def plural_word(raw):
    return raw.isalpha() and raw.islower() and raw.endswith(("anlar","enler"))


def noun_plural(key):
    _, pos, events, end = parse(key)
    return pos == end == "NOUN" and events == (PL,)


class Scorer:
    def __init__(self, parent):
        self.base, self.provider, self.codec = parent.scorer, parent.analyzer, parent.codec
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = "P196-A3:"+digest(BASE/"model.py")+":"+self.base.model_id

    @lru_cache(maxsize=1024)
    def inventory(self, raw):
        native = self.provider.candidates(raw)
        if not native["search_complete"] or not scope(raw,native["paths"]):
            return {}
        return physical_paths(raw,native["paths"],self.codec)

    def frame(self, words, i):
        j = i-1
        if j >= 0 and lower(words[j]) in PAUSES:
            j -= 1
        if j < 0 or not words[j].isalpha():
            return None
        argument = words[j]
        cases = {e[-1][0] for k in self.inventory(argument) if (e := parse(k)[2])}
        if lower(argument) in YEARS:
            if "CASE_LOC" not in cases:
                return None
            # A four-digit year must occur in this phrase; punctuation ends the search.
            for word in reversed(words[max(0,j-8):j]):
                if len(word)==4 and word.isascii() and word.isdigit():
                    return "dated_locative",j
                if not (word.isalpha() or word.isdecimal() or "'" in word or "’" in word):
                    break
            return None
        if "CASE_DAT" in cases:
            return "dative",j
        return None

    @lru_cache(maxsize=1)
    def competition(self, words, i, keys):
        if not plural_word(words[i]):
            return None
        physical = self.inventory(words[i])
        participles = {k:parse(k) for k in keys if k in physical and
                       any(e=="PART_AN" for e,_ in parse(k)[2])}
        roots = {p[:2] for p in participles.values()}
        if len(roots)!=1 or next(iter(roots))[1]!="VERB":
            return None
        options = tuple(sorted(k for k,p in participles.items() if p[3]=="NOUN" and p[2] in CHAINS))
        if not options:
            return None
        frame = self.frame(words,i)
        if frame is None:
            return None
        return options,frame

    @lru_cache(maxsize=1)
    def scoring(self, words, i, keys):
        base = self.base.score(words,i,keys)
        contest = self.competition(words,i,keys)
        if not keys or contest is None:
            return base,None
        options,(frame,j) = contest
        by_key = dict(zip(keys,base.total,strict=True))
        anchor = min(keys,key=lambda k:(-by_key[k],k))
        physical = self.inventory(words[i])
        if not noun_plural(anchor) or anchor not in physical:
            return base,None
        ranked = sorted(options,key=lambda k:(-by_key[k],k))
        winner = ranked[0]
        if any(physical[k][0]==physical[anchor][0] for k in options):
            return base,None
        # Only the nominated paths move. Their unboosted differences, including
        # exact ties, supply the evidence for the choice of the full chain.
        delta = by_key[anchor] - by_key[winner] + 1.
        bump = tuple(delta if k in options else 0. for k in keys)
        scores = Scores(tuple(v+b for v,b in zip(base.total,bump)),base.local,
                        tuple(v+b for v,b in zip(base.context,bump)))
        margin = by_key[winner]-by_key[ranked[1]] if len(ranked)>1 else None
        proof = dict(a3=self.model_id,old_key=anchor,key=winner,frame=frame,argument=words[j],
                     root=parse(winner)[0],chain=CHAINS[parse(winner)[2]],
                     options=[dict(key=k,score=by_key[k],ids=physical[k]) for k in ranked],
                     margin=margin, old_ids=physical[anchor], ids=physical[winner])
        return scores,proof

    def score(self, words, index, keys):
        return self.scoring(tuple(words),index,tuple(keys))[0]


class Ranker:
    def __init__(self, parent, scorer):
        self.parent, self.scorer = parent,scorer
        self.layer = checked_ranker(scorer)

    def update(self, words, i, paths, codec, old, verdict, done):
        if not done or not old or verdict["accepted"] or verdict["reason"]!="P180_BPE":
            return old
        raw = words[i]
        if not plural_word(raw) or not scope(raw,paths) or not noun_plural(old["path"]["key"]):
            return old
        keys = tuple(sorted({p["key"] for p in paths}))
        if self.scorer.competition(tuple(words),i,keys) is None:
            return old
        _,w = self.scorer.scoring(tuple(words),i,keys)
        if w is None or w["old_key"]!=old["path"]["key"] or not encodable(old["path"],codec):
            return old
        if tuple(encode_path(old["path"],codec,raw))!=w["old_ids"]:
            return old
        d = self.layer.choose(words,i,paths,codec)
        if d["path"]["key"]!=w["key"] or tuple(encode_path(d["path"],codec,raw))!=w["ids"]:
            raise ValueError("P196 A3 kanonik veya fiziksel yol uyuşmazlığı")
        return dict(d,**{MARK:w})

    def pair(self, words, i, paths, codec):
        old = self.parent.ranker.choose(words,i,paths,codec)
        if not old or not plural_word(words[i]) or not noun_plural(old["path"]["key"]):
            return old,old
        done = self.parent.analyzer.candidates(words[i])["search_complete"]
        verdict = self.parent.gate.decide(words[i],old,done,encodable(old["path"],codec))
        return old,self.update(words,i,paths,codec,old,verdict,done)

    def choose(self, words, i, paths, codec):
        return self.pair(words,i,paths,codec)[1]


def bucket(w):
    mode = "single" if len(w["options"])==1 else "competing"
    return "/".join((w["frame"],w["chain"],mode))


def strength(w):
    # A singleton has no within-root margin. Its own CALIB bucket uses a
    # constant score; it never borrows evidence from a two-path decision.
    return 1. if w["margin"] is None else w["margin"]


def identity(parent,scorer):
    return dict(a1=parent.a1_contract_id,a3=scorer.model_id,base_a2=parent.gate.model_id,
                calibration_code=digest(BASE/"learn.py"))


class Gate:
    def __init__(self,parent,cfg):
        self.parent,self.cfg = parent,cfg

    def decide(self,raw,d,done,can):
        w = d.get(MARK) if d else None
        if not w:
            return self.parent.decide(raw,d,done,can)
        if (w["a3"],w["key"])!=(self.cfg["a3"],d["path"]["key"]):
            raise ValueError("P196 A2 ve A3 yolu uyuşmuyor")
        rule = self.cfg["rules"][bucket(w)]
        cut = rule["cut"]
        ok = bool(done and can and cut is not None and strength(w)>=cut)
        reason = "ACCEPT" if ok else rule["state"] if cut is None else "below_cut"
        return dict(accepted=ok,reason="P196_"+reason,risk_score=None,calibrated_probability=None)


def bind(parent,scorer,directory):
    file = Path(directory)/"gate.json"
    cfg = read(file)
    if any(cfg[k]!=v for k,v in identity(parent,scorer).items()):
        raise ValueError("P196 A1/A2/A3 kimliği uyuşmuyor")
    child = copy(parent)
    child.scorer,child.ranker = scorer,Ranker(parent,scorer)
    child.gate = BoundGate(Gate(parent.gate,cfg),a1_contract_id=parent.a1_contract_id,
                           scorer_id=scorer.model_id,model_id="P196-A2:"+digest(file))
    return child


def tokenizer(directory):
    directory = Path(directory)
    if digest(directory/"gate.json")!=read(directory/"receipt.json")["outputs"]["gate.json"]:
        raise ValueError("P196 kapı makbuzu uyuşmuyor")
    parent=p185.tokenizer()
    return bind(parent,Scorer(parent),directory)
