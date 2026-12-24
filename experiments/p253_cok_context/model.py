"""Bound A2 for çok. All context features come from raw units and frozen A1."""
import json
import math
from functools import lru_cache
from pathlib import Path

from a23.runtime import BoundGate, Tokenizer
from candidates_p21 import encode_path
from context_p21 import MORPH_KINDS, prepare_text
from experiments.p198_input_lm.data import read
from experiments.p251_scoped_pairs.model import PairGate
from experiments.p252_agreement_gate.model import SOFT, allowed
from path_ranker_p21 import lower
from pipeline_p21 import emit
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
ADV = '["çok","ADV",[],"ADV"]'
MARK = "p253_neighbours"
TYPES = ("NOUN","PROPN","ADJ","ADV","DET","VERB","PRON","ADP","CONJ","NUM")
FLAGS = (*TYPES, "edge","upper","ambiguous","case","poss","participle","finite")
FEATURES = ("en", "initial_upper", *(side+"_"+k for side in ("left","right") for k in FLAGS))


def target(raw, key):
    return lower(raw) == "çok" and key == ADV


class Context:
    def __init__(self, analyzer):
        self.analyzer = analyzer

    @lru_cache(maxsize=4096)
    def describe(self, raw):
        result = self.analyzer.candidates(raw)
        if not result["search_complete"] or not result["paths"]:
            return None
        keys = {p["key"] for p in result["paths"]}
        analyses = [json.loads(k) for k in keys]
        flags = {k[-1] for k in analyses}
        tags = {tag for k in analyses for tag,_ in k[2]}
        for name, prefix in (("case","CASE_"),("poss","POSS_"),("participle","PART_"),("finite","TAM_")):
            if any(t.startswith(prefix) for t in tags):
                flags.add(name)
        if raw[:1].isupper():
            flags.add("upper")
        if len(keys) > 1:
            flags.add("ambiguous")
        return frozenset(flags)

    def side(self, ctx, i, step):
        j = i+step
        if 0 <= j < len(ctx.units) and ctx.units[j].kind == "LAYOUT":
            j += step
        if 0 <= j < len(ctx.units):
            u = ctx.units[j]
            if u.group == ctx.units[i].group and u.kind in MORPH_KINDS:
                word = ctx.text[u.start:u.end]
                return word, self.describe(word)
        return "", frozenset({"edge"})

    def observe(self, ctx, i):
        u = ctx.units[i]
        raw = ctx.text[u.start:u.end]
        if u.kind not in MORPH_KINDS or lower(raw) != "çok":
            raise ValueError("P253 hedef konumu farklı")
        left, a = self.side(ctx, i, -1)
        right, b = self.side(ctx, i, 1)
        en = lower(left) == "en"
        values = None
        family = "incomplete"
        if a is not None and b is not None and "edge" not in b:
            # A nominal alternative matters even when A3 prefers a different POS.
            family = ("en" if en else "other") + ("_nominal" if {"NOUN","PROPN"} & b else "_non_nominal")
            values = [int(en), int(raw[0].isupper()), *(int(k in flags) for flags in (a,b) for k in FLAGS)]
        return dict(left=left, right=right, left_types=sorted(a or ()), right_types=sorted(b or ()),
                    family=family, values=values)


def probability(model, obs):
    if model is None or obs["values"] is None:
        return None
    z = model["bias"] + math.fsum(w*x for w,x in zip(model["weights"], obs["values"], strict=True))
    if not math.isfinite(z):
        raise ValueError("P253 geçersiz güven puanı")
    return 1./(1.+math.exp(-max(-50.,min(50.,z))))


def assess(config, obs):
    score = probability(config["model"], obs)
    threshold = config["thresholds"].get(obs["family"])
    return dict(score=score, threshold=threshold,
                opened=score is not None and threshold is not None and score >= threshold)


class ContextGate:
    def __init__(self, parent, config):
        self.parent, self.config = parent, config

    def decide(self, raw, d, done, can):
        obs = d.pop(MARK, None)
        old = self.parent.decide(raw,d,done,can)
        if (not obs or old["accepted"] or old["reason"] not in SOFT
                or not target(raw,d["path"]["key"])):
            return old
        vote = assess(self.config,obs)
        if not vote["opened"]:
            return old
        return dict(accepted=True, reason="P253_COK_ADV", risk_score=vote["score"],
                    threshold=vote["threshold"], calibrated_probability=None)


class ContextTokenizer(Tokenizer):
    def __init__(self, router, path):
        config = read(path)
        if (config["layers"] != router.layers or config["code"] != digest(Path(__file__))
                or config["features"] != list(FEATURES) or config["key"] != ADV):
            raise ValueError("P253 kapı kimliği uyuşmuyor")
        self.router, self.config = router, config
        self.context = Context(router.analyzer)
        self.a1_contract_id, self.codec = router.a1_contract_id, router.codec
        self.scorer = router.default.scorer
        self.gate = BoundGate(ContextGate(router.default.gate,config),
                              scorer_id=self.scorer.model_id, a1_contract_id=self.a1_contract_id,
                              model_id="P253-A2:"+digest(path))
        self.layers = dict(router.layers, P253=dict(a3=self.scorer.model_id, a2=self.gate.model_id))

    def evaluate(self, text):
        rt = self.router
        ctx = prepare_text(text)
        base, rows, owners, blocked = rt.prepare(ctx)
        old_ids, before = rt.emit_selected(ctx,base,rows,owners)
        if rows is None:
            _, rows, _ = rt.specialist.prepare(ctx)
        peer_ids, peer = emit(ctx,rows,rt.specialist.gate,rt.codec)
        if base.keys() != rows.keys() or self.decode(old_ids) != text or self.decode(peer_ids) != text:
            raise ValueError("P253 taban kolu veya sınırlar farklı")
        combined = {i:rows[i] if i in owners else p for i,p in base.items()}
        trials = {}
        for i,p in base.items():
            q, a, b = rows[i], before[i], peer[i]
            if i in owners or i in blocked or not allowed(p,q,a,b) or not target(a["raw"],p["decision"]["path"]["key"]):
                continue
            if p["candidate_keys"] != q["candidate_keys"] or ADV not in p["candidate_keys"]:
                raise ValueError("P253 aday kümesi uyuşmuyor")
            if encode_path(p["decision"]["path"],self.codec,a["raw"]) != b["input_ids"]:
                continue
            obs = self.context.observe(ctx,i)
            combined[i] = dict(p,decision=dict(p["decision"], **{MARK:obs}))
            trials[i] = dict(unit=i, raw=a["raw"], start=a["start"], end=a["end"], ids=b["input_ids"],
                             key=ADV, reason=a["reason"], **obs, **assess(self.config,obs))
        dispatch = PairGate(self.gate,rt.specialist.gate,combined,owners)
        ids, after = emit(ctx,combined,dispatch,self.codec)
        if self.decode(ids) != text:
            raise ValueError("P253 geri çözümü farklı")
        for i,(a,b) in enumerate(zip(before,after,strict=True)):
            if i in trials:
                b["proposal"].pop(MARK)
            if any(a[k] != b[k] for k in ("raw","start","end","boundary","proposal")):
                raise ValueError("P253 öneri veya sınır değişti")
            if i in trials and trials[i]["opened"]:
                if (a["route"] != "BPE" or b["route"] != "MORPH" or b["reason"] != "P253_COK_ADV"
                        or b["accepted_path"] != a["proposal"]["path"] or b["input_ids"] != peer[i]["input_ids"]):
                    raise ValueError("P253 ortak fiziksel yol farklı")
            elif any(a[k] != b[k] for k in ("route","reason","input_ids","admission","accepted_path")):
                raise ValueError("P253 kapsam dışı karar")
        return ids, after, before, peer, trials

    def analyze_sentence(self, text):
        ids, spans, _, _, _ = self.evaluate(text)
        return dict(raw=text, input_ids=ids, spans=spans, layers=self.layers, production_selected=False,
                    release_channel="experiment", tokenizer_version="A23-EXPERIMENT-1", lossless=True)


def load_tokenizer(directory):
    from experiments.p251_scoped_pairs.compare import load_router
    from experiments.p198_input_lm.run import verified
    from .material import FIT_FILES, verify_inputs
    out = Path(directory)
    verified(out / "fit-receipt.json", verify_inputs(), FIT_FILES)
    return ContextTokenizer(load_router(),out/"gate.json")
