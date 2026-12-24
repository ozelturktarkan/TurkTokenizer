"""P254 keeps the P253 candidate, features and final TRAIN weights. Only thresholds can tighten."""
from pathlib import Path

from a23.runtime import BoundGate, Tokenizer
from candidates_p21 import encode_path
from context_p21 import prepare_text
from experiments.p198_input_lm.data import read
from experiments.p251_scoped_pairs.model import PairGate
from experiments.p252_agreement_gate.model import SOFT, allowed
from experiments.p253_cok_context.model import ADV, Context, FEATURES, assess, target
from pipeline_p21 import emit
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p254_neighbours"


def validate_limits(old, new):
    if old.keys() != new.keys():
        raise ValueError("P254 bağlam grupları farklı")
    for k,t in new.items():
        if t is not None and (old[k] is None or not old[k] <= t <= 1.):
            raise ValueError("P254 daha önce kapalı bir alanı açamaz")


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
        return dict(accepted=True, reason="P254_COK_ADV", risk_score=vote["score"],
                    threshold=vote["threshold"], calibrated_probability=None)


class ContextTokenizer(Tokenizer):
    def __init__(self, router, path):
        from .material import P253
        config = read(path)
        old = read(P253/"gate.json")
        validate_limits(old["thresholds"],config["thresholds"])
        if (config["p253_gate"] != digest(P253/"gate.json") or config["model"] != old["model"]
                or config["layers"] != old["layers"]):
            raise ValueError("P254 taban modeli farklı")
        if (config["layers"] != router.layers or config["code"] != digest(Path(__file__))
                or config["features"] != list(FEATURES) or config["key"] != ADV):
            raise ValueError("P254 kapı kimliği uyuşmuyor")
        self.router, self.config = router, config
        self.context = Context(router.analyzer)
        self.a1_contract_id, self.codec = router.a1_contract_id, router.codec
        self.scorer = router.default.scorer
        self.gate = BoundGate(ContextGate(router.default.gate,config),
                              scorer_id=self.scorer.model_id, a1_contract_id=self.a1_contract_id,
                              model_id="P254-A2:"+digest(path))
        self.layers = dict(router.layers, P254=dict(a3=self.scorer.model_id, a2=self.gate.model_id))

    def evaluate(self, text):
        rt = self.router
        ctx = prepare_text(text)
        base, rows, owners, blocked = rt.prepare(ctx)
        old_ids, before = rt.emit_selected(ctx,base,rows,owners)
        if rows is None:
            _, rows, _ = rt.specialist.prepare(ctx)
        peer_ids, peer = emit(ctx,rows,rt.specialist.gate,rt.codec)
        if base.keys() != rows.keys() or self.decode(old_ids) != text or self.decode(peer_ids) != text:
            raise ValueError("P254 taban kolu veya sınırlar farklı")
        combined = {i:rows[i] if i in owners else p for i,p in base.items()}
        trials = {}
        for i,p in base.items():
            q, a, b = rows[i], before[i], peer[i]
            if i in owners or i in blocked or not allowed(p,q,a,b) or not target(a["raw"],p["decision"]["path"]["key"]):
                continue
            if p["candidate_keys"] != q["candidate_keys"] or ADV not in p["candidate_keys"]:
                raise ValueError("P254 aday kümesi uyuşmuyor")
            if encode_path(p["decision"]["path"],self.codec,a["raw"]) != b["input_ids"]:
                continue
            obs = self.context.observe(ctx,i)
            combined[i] = dict(p,decision=dict(p["decision"], **{MARK:obs}))
            trials[i] = dict(unit=i, raw=a["raw"], start=a["start"], end=a["end"], ids=b["input_ids"],
                             key=ADV, reason=a["reason"], **obs, **assess(self.config,obs))
        dispatch = PairGate(self.gate,rt.specialist.gate,combined,owners)
        ids, after = emit(ctx,combined,dispatch,self.codec)
        if self.decode(ids) != text:
            raise ValueError("P254 geri çözümü farklı")
        for i,(a,b) in enumerate(zip(before,after,strict=True)):
            if i in trials:
                b["proposal"].pop(MARK)
            if any(a[k] != b[k] for k in ("raw","start","end","boundary","proposal")):
                raise ValueError("P254 öneri veya sınır değişti")
            if i in trials and trials[i]["opened"]:
                if (a["route"] != "BPE" or b["route"] != "MORPH" or b["reason"] != "P254_COK_ADV"
                        or b["accepted_path"] != a["proposal"]["path"] or b["input_ids"] != peer[i]["input_ids"]):
                    raise ValueError("P254 ortak fiziksel yol farklı")
            elif any(a[k] != b[k] for k in ("route","reason","input_ids","admission","accepted_path")):
                raise ValueError("P254 kapsam dışı karar")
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
