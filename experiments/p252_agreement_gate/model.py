"""One-sided A2 on exact P185/P249 agreement. No reference fields in inference."""
import math
from pathlib import Path

from a23.runtime import BoundGate, Tokenizer
from candidates_p21 import encode_path
from context_p21 import prepare_text
from experiments.p180_bulk_admission.model import inputs
from experiments.p184_compound_gate.model import SOFT
from experiments.p198_input_lm.data import read
from experiments.p251_scoped_pairs.model import PairGate
from pipeline_p21 import emit
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
TABLES = ROOT / "experiments/p180_bulk_admission/results/model.json"
MARK = "p252_agreement"
EVIDENCE = ("ev_local_margin", "ev_context_margin", "ev_has_role_competition",
            "ev_has_other_root", "ev_path_entropy", "ev_derivation_competition")
PRIOR = ("probability_logit", "margin", "log_paths", "initial_upper", *EVIDENCE)
FEATURES = ("prior", "base_risk_logit", "peer_risk_logit", "path_veto",
            "form_support", "root_support", "chain_support", "ambiguity_support")


def logit(p):
    p = min(1.-1e-6, max(1e-6, p))
    return math.log(p/(1.-p))


def prior_features(raw, d):
    ev = d["context_evidence"]["features"]
    return [logit(d["model_probability"]), 15. if d["margin"] is None else min(15., d["margin"]),
            math.log1p(d["candidate_paths"]), float(raw[:1].isupper()),
            *(max(-15., min(15., ev[k])) for k in EVIDENCE)]


def linear(model, values):
    score = model["bias"] + math.fsum((x-m)/s*w for x,m,s,w in
                                      zip(values, model["mean"], model["scale"], model["weights"], strict=True))
    if not math.isfinite(score):
        raise ValueError("P252 sonlu olmayan puan")
    return score


def probability(model, values):
    return 1./(1.+math.exp(-max(-50., min(50., linear(model, values)))))


def allowed(p, q, a, b):
    if a["route"] != "BPE" or a["reason"] not in SOFT or b["route"] != "MORPH":
        return False
    for proposal, span in ((p,a), (q,b)):
        d = proposal["decision"]
        if (not proposal["search_complete"] or not proposal["encodable"] or not proposal["boundary"]["allowed"]
                or not d or not d.get("context_evidence") or not d.get("known_name_ambiguity")
                or d["known_name_ambiguity"].get("veto") or span["admission"]["risk_score"] is None):
            return False
    return p["decision"]["path"]["key"] == q["decision"]["path"]["key"]


def inspect(rt, text, prior, tables, *, trials_only=False):
    ctx = prepare_text(text)
    base, rows, owners, blocked = rt.prepare(ctx)
    old_ids, before = rt.emit_selected(ctx, base, rows, owners)
    if rt.decode(old_ids) != text:
        raise ValueError("P252 taban geri çözümü farklı")
    # CALIB only needs trial positions. A second model cannot create a soft rejection in P185.
    if trials_only and not any(i not in owners and i not in blocked and before[i]["reason"] in SOFT
                               for i in base):
        return ctx, {}, owners, before, None, {}
    if rows is None:
        _, rows, _ = rt.specialist.prepare(ctx)
    if rows.keys() != base.keys():
        raise ValueError("P252 farklı konumlar")
    peer_ids, peer = emit(ctx, rows, rt.specialist.gate, rt.codec)
    if rt.decode(peer_ids) != text:
        raise ValueError("P252 özgün metin uyuşmuyor")
    combined, trials = {}, {}
    for i,p in base.items():
        q = rows[i]
        combined[i] = q if i in owners else p
        if p["candidate_keys"] != q["candidate_keys"] or p["search_complete"] != q["search_complete"]:
            raise ValueError("P252 A1 aday farkı")
        a,b = before[i], peer[i]
        if i in owners or i in blocked or not allowed(p,q,a,b):
            continue
        d, raw = p["decision"], a["raw"]
        key = d["path"]["key"]
        if key not in p["candidate_keys"] or encode_path(d["path"], rt.codec, raw) != b["input_ids"]:
            continue
        values = [linear(prior, prior_features(raw,d)), logit(a["admission"]["risk_score"]),
                  logit(b["admission"]["risk_score"]), float(a["reason"] == "P181_PATH_VETO"),
                  *inputs(raw, d, tables)]
        trials[i] = dict(unit=i, raw=raw, start=a["start"], end=a["end"], key=key, ids=b["input_ids"],
                         reason=a["reason"], values=values)
    return ctx, combined, owners, before, peer, trials


class AgreementGate:
    def __init__(self, parent, gate):
        self.parent = parent
        self.model = gate["conditional"]
        self.threshold = gate["threshold"]

    def decide(self, raw, decision, done, can):
        features = decision.pop(MARK, None)
        old = self.parent.decide(raw, decision, done, can)
        if (features is None or old["accepted"] or old["reason"] not in SOFT
                or self.threshold is None or self.model is None):
            return old
        score = probability(self.model, features)
        if score < self.threshold:
            return old
        return dict(accepted=True, reason="P252_AGREEMENT", risk_score=score,
                    calibrated_probability=None, threshold=self.threshold)


class AgreementTokenizer(Tokenizer):
    def __init__(self, router, path):
        config = read(path)
        if (config["layers"] != router.layers or config["code"] != digest(Path(__file__))
                or config["tables"] != digest(TABLES) or config["features"] != list(FEATURES)
                or config["prior_features"] != list(PRIOR)):
            raise ValueError("P252 kimliği uyumsuz")
        self.router, self.config = router, config
        self.tables = read(TABLES)["tables"]
        self.a1_contract_id, self.codec = router.a1_contract_id, router.codec
        self.scorer = router.default.scorer
        self.gate = BoundGate(AgreementGate(router.default.gate, config),
                              scorer_id=self.scorer.model_id, a1_contract_id=self.a1_contract_id,
                              model_id="P252-A2:" + digest(path))
        self.layers = dict(router.layers, P252=dict(a3=self.scorer.model_id, a2=self.gate.model_id))

    def evaluate(self, text):
        ctx, combined, owners, before, peer, trials = inspect(self.router, text, self.config["prior"], self.tables)
        for i, row in trials.items():
            p = combined[i]
            combined[i] = dict(p, decision=dict(p["decision"], **{MARK:row["values"]}))
        dispatch = PairGate(self.gate, self.router.specialist.gate, combined, owners)
        ids, after = emit(ctx, combined, dispatch, self.codec)
        if self.decode(ids) != text:
            raise ValueError("P252 geri çözüm uyuşmuyor")
        for i, (a,b) in enumerate(zip(before, after, strict=True)):
            if i in trials:
                b["proposal"].pop(MARK)
                model = self.config["conditional"]
                score = probability(model, trials[i]["values"]) if model is not None else None
                t = self.config["threshold"]
                trials[i].update(score=score, opened=t is not None and score is not None and score >= t)
            if any(a[k] != b[k] for k in ("raw","start","end","boundary","proposal")):
                raise ValueError("P252 özgün yol veya sınır değişti")
            if i in trials and trials[i]["opened"]:
                if (a["route"] != "BPE" or b["route"] != "MORPH" or b["reason"] != "P252_AGREEMENT"
                        or b["accepted_path"] != a["proposal"]["path"] or b["input_ids"] != peer[i]["input_ids"]):
                    raise ValueError("P252 ortak yolu doğrulayamadı")
            elif any(a[k] != b[k] for k in ("route","input_ids","admission","reason","accepted_path")):
                raise ValueError("P252 kapsam dışı karar")
        return ids, after, before, peer, trials

    def analyze_sentence(self, text):
        ids, spans, _, _, _ = self.evaluate(text)
        return dict(raw=text, input_ids=ids, spans=spans, layers=self.layers, production_selected=False,
                    release_channel="experiment", tokenizer_version="A23-EXPERIMENT-1", lossless=True)


def load_tokenizer(directory):
    from experiments.p251_scoped_pairs.compare import load_router
    from experiments.p198_input_lm.run import verified
    from .material import FIT_FILES
    out = Path(directory)
    verified(out / "fit-receipt.json", digest(BASE / "preparation.json"), FIT_FILES)
    return AgreementTokenizer(load_router(), out / "gate.json")
