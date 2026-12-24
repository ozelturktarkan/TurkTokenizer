"""Withhold only P187's local promotion when a competing object construction is licensed."""
from copy import copy
from functools import lru_cache
import json
from pathlib import Path

from a23.runtime import BoundGate
from candidates_p21 import encodable
from experiments.p171_nonfinite_object.rule import object_frames
from experiments.p180_bulk_admission.run import read
from experiments.p187_direct_owner import model as prior
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
PARENT = prior.BASE/"runs/20261202T011424975324Z"
AUDIT = prior.BASE/"TEKIL-SAHIP-42-INCELEMESI.json"
FRAMES = ROOT/"upstream/base/registry/valency-frames-v0.1.json"
MARK = "p188_withheld_direct_owner"
GOVERNORS = {"sağla", "iste", "bekle", "engelle", "önle", "öner", "kolaylaştır"}
PL, POSS, ACC = prior.p185.PL, prior.p185.PLUR, ("CASE_ACC", "-")


def parent_tokenizer():
    parent = prior.p185.tokenizer()
    return prior.bind(parent, prior.Scorer(parent), PARENT/"gate.json")


def candidate_window(words, i):
    return (prior.owner_position(words, i) == (i-1, "adjacent") and
            any(prior.form(w).endswith(("malarını", "melerini")) for w in words[i+1:i+22]))


class Construction:
    def __init__(self, analyzer, codec):
        self.analyzer, self.codec = analyzer, codec
        self.verbs = object_frames(read(FRAMES)) | {"depola"}

    @lru_cache(maxsize=4096)
    def paths(self, raw):
        native = self.analyzer.candidates(raw)
        if not native["search_complete"]:
            return ()
        return tuple(sorted({prior.p185.parse(p["key"]) for p in native["paths"] if encodable(p, self.codec)}))

    def noun(self, raw, ending=None):
        return any(end == "NOUN" and (ending is None or (events and events[-1][0] == ending))
                   for _, _, events, end in self.paths(raw))

    def object_roots(self, raw):
        return {root for root, pos, events, end in self.paths(raw)
                if pos == end == "NOUN" and events == (PL, ACC)}

    def nominal_group(self, words, genitive):
        # A noun or a short noun compound within the explicitly closed yanı sıra adjunct.
        return (1 <= len(words) <= 2 and all(w.isalpha() for w in words)
                and all(self.noun(w) for w in words[:-1])
                and self.noun(words[-1], "CASE_GEN" if genitive else None))

    def adjuncts(self, middle):
        words = tuple(map(prior.form, middle))
        if words[:1] == (",",):
            markers = [i for i in range(1,len(words)-1) if words[i:i+2] == ("yanı", "sıra")]
            if len(markers) != 1:
                return False
            stop = markers[0]
            parts = [i for i in range(1,stop) if words[i] in {"ve", "veya"}]
            if len(parts) > 1:
                return False
            left = 1
            if parts:
                if not self.nominal_group(middle[left:parts[0]], False):
                    return False
                left = parts[0]+1
            if not self.nominal_group(middle[left:stop], True):
                return False
            middle = middle[stop+2:]
        if not middle:
            return True
        if len(middle) == 1:
            return self.noun(middle[0], "CASE_LOC")
        return (2 <= len(middle) <= 4 and all(w.isalpha() and w[:1].isupper() for w in middle[:-1])
                and prior.form(middle[-1]) in ("altında", "içinde", "üzerinde")
                and self.noun(middle[-1], "CASE_LOC"))

    def objects(self, middle):
        if not middle or prior.form(middle[0]) != "ve":
            return [] if self.adjuncts(middle) else None
        j = 1
        if j < len(middle) and any(pos == end == "ADJ" and not events for _,pos,events,end in self.paths(middle[j])):
            j += 1
        if j >= len(middle) or not self.object_roots(middle[j]) or not self.adjuncts(middle[j+1:]):
            return None
        return [middle[j]]

    @lru_cache(maxsize=512)
    def predicate(self, raw):
        # Reconcile lexical "depola" and denominal "depo + la" only when
        # their actual verbal stems up to the nominalizer coincide.
        native = self.analyzer.candidates(raw)
        if not native["search_complete"]:
            return None
        roots, stems = set(), set()
        for path in native["paths"]:
            root, pos, events, end = prior.p185.parse(path["key"])
            if end != "NOUN" or not encodable(path,self.codec):
                continue
            ids = [item for item,_ in events]
            if "VN_MA" not in ids:
                continue
            k = ids.index("VN_MA")
            if ids[k+1:] not in (["POSS_3_PLUR","CASE_ACC"], ["NUMBER_PL","POSS_3_PLUR","CASE_ACC"]):
                continue
            if ids[:k] not in ([], ["MAKE"], ["A_MAKE"]):
                return None
            parts = path["parts"]
            prefix = next((j for j,part in enumerate(parts) if part.get("morpheme_id") == "VN_MA"), None)
            if prefix is None:
                return None
            stems.add(prior.form("".join(p["surface"] for p in parts[:prefix])))
            if pos == "VERB" and not k:
                roots.add(root)
        if len(roots) == 1 and roots == stems and roots <= self.verbs:
            return next(iter(roots))
        return None

    @lru_cache(maxsize=2048)
    def match(self, words, i, singular_key):
        if not candidate_window(words, i):
            return None
        root, pos, events, end = prior.p185.parse(singular_key)
        if (pos != "NOUN" or end != pos or events != (PL,prior.p185.SING)
                or root not in self.object_roots(words[i])):
            return None
        for j in range(i+1, min(len(words)-1, i+22)):
            if words[j] in (".", "!", "?", ";", ":"):
                break
            if not prior.form(words[j]).endswith(("malarını", "melerini")):
                continue
            if j+2 < len(words) and words[j+2] not in (".", "!", "?", ";"):
                continue
            governor = {r for r,p,e,f in self.paths(words[j+1]) if p == f == "VERB" and r in GOVERNORS
                        and any(x.startswith("TAM_") for x,_ in e)}
            if len(governor) != 1:
                continue
            predicate = self.predicate(words[j])
            if predicate:
                coord = self.objects(words[i+1:j])
                if coord is not None:
                    return dict(owner=words[i-1], owner_index=i-1, target=words[i], object_index=i,
                                coordinated=coord, predicate=predicate, predicate_word=words[j], predicate_index=j,
                                governor=next(iter(governor)), governor_index=j+1,
                                object_key=json.dumps([root,pos,[PL,ACC],pos], ensure_ascii=False,separators=(",",":")))
        return None


class Scorer:
    def __init__(self, parent):
        self.parent = parent.scorer
        self.rule = Construction(parent.analyzer, parent.codec)
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = "P188:"+digest(BASE/"model.py")+":"+digest(FRAMES)+":"+parent.scorer.model_id

    def score(self, words, i, keys):
        if keys and candidate_window(words,i):
            base = self.parent.parent.score(words,i,keys)
            top = min(range(len(keys)), key=lambda j:(-base.total[j],keys[j]))
            key = keys[top]
            w = self.parent.witness(tuple(words),i,key)
            if w and w["rival"] in keys and self.rule.match(tuple(words),i,key):
                return base
        return self.parent.score(words,i,keys)


class Ranker:
    def __init__(self, parent, scorer):
        self.parent, self.scorer = parent, scorer

    def choose(self, words, i, paths, codec):
        old = self.parent.choose(words,i,paths,codec)
        w = old.get(prior.MARK) if old else None
        if not w:
            return old
        proof = self.scorer.rule.match(tuple(words),i,w["key"])
        if not proof:
            return old
        # Restore the actual pre-bonus proposal, including original score and
        # context evidence. Never promote the object merely because it is encodable.
        restored = self.parent.parent.choose(words,i,paths,codec)
        if (restored["path"]["key"] != w["key"] or old["path"]["key"] != w["rival"]
                or prior.p185.target_id(restored["path"],codec,words[i]) != w["singular_id"]):
            raise ValueError("P187 öncesindeki fiziksel yol uyuşmuyor")
        return dict(restored, **{MARK:dict(proof, original=w["rival"], restored=w["key"])})


class Gate:
    def __init__(self, parent, enabled):
        self.parent, self.enabled = parent, enabled

    def decide(self, raw, decision, done, can):
        proof = decision.get(MARK) if decision else None
        if not proof:
            return self.parent.decide(raw, decision, done, can)
        accepted = self.enabled and proof["restored"] == decision["path"]["key"]
        return dict(accepted=accepted, reason="P188_CALIB_ACCEPT" if accepted else "P188_CALIB_ABSTAIN",
                    risk_score=None, calibrated_probability=None)


def identity(parent, scorer):
    return dict(a1=scorer.a1_contract_id, a3=scorer.model_id, parent_a2=parent.gate.model_id,
                calibration=digest(BASE/"calibration.py"))


def bind(parent, scorer, path):
    cfg = read(path)
    if (cfg["identity"] != identity(parent,scorer) or type(cfg["enabled"]) is not bool
            or cfg["evidence"] != digest(path.with_name("calib-evidence.json"))):
        raise ValueError("P188 kalibrasyon veya A1/A3 kimliği uyuşmuyor")
    child = copy(parent)
    child.scorer, child.ranker = scorer, Ranker(parent.ranker,scorer)
    child.gate = BoundGate(Gate(parent.gate.delegate,cfg["enabled"]), scorer_id=scorer.model_id,
                           a1_contract_id=scorer.a1_contract_id,model_id="P188-A2:"+digest(path))
    return child
