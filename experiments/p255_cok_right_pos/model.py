"""P255 may withdraw a P254 extra acceptance. Both adjacent A3 decisions precede this gate."""
import json
from pathlib import Path

from a23.runtime import BoundGate, Tokenizer
from candidates_p21 import encode_path
from context_p21 import MORPH_KINDS, prepare_text
from experiments.p198_input_lm.data import read
from experiments.p251_scoped_pairs.model import PairGate
from experiments.p252_agreement_gate.model import SOFT, allowed
from experiments.p253_cok_context.model import ADV, Context, FEATURES, assess as original_vote, target
from pipeline_p21 import emit
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p255_right_pos"


def witness(ctx, i, base, peer):
    """No reference, neighbor acceptance, or source tag enters this function."""
    j = i+1
    if j < len(ctx.units) and ctx.units[j].kind == "LAYOUT":
        j += 1
    out = dict(right_unit=None, right_start=None, p185_key=None, p249_key=None, pos=None, state="boundary")
    if j >= len(ctx.units):
        return out
    u = ctx.units[j]
    if u.group != ctx.units[i].group or u.kind not in MORPH_KINDS:
        return out
    out.update(right_unit=j,right_start=u.start)
    for name,arm in (("p185_key",base),("p249_key",peer)):
        row = arm.get(j)
        if not row or not row["search_complete"] or not row["decision"]:
            return dict(out,state="missing")
        key = row["decision"]["path"]["key"]
        if key not in row["candidate_keys"]:
            raise ValueError("P255 komşu A1 adayı bulunamadı")
        out[name] = key
    if base[j]["candidate_keys"] != peer[j]["candidate_keys"]:
        raise ValueError("P255 komşu aday kümeleri farklı")
    a,b = (json.loads(out[k])[-1] for k in ("p185_key","p249_key"))
    if a != b:
        return dict(out,state="disagree")
    return dict(out,pos=a,state="agree")


def vote(config,obs):
    original = original_vote(config,obs)
    pos = obs.get("neighbor",{}).get("pos")
    veto = bool(original["opened"] and pos and pos in config["veto"].get(obs["family"],[]))
    return dict(original,p254_opened=original["opened"],vetoed=veto,opened=original["opened"] and not veto)


def prepare(rt,text):
    ctx = prepare_text(text)
    base,rows,owners,blocked = rt.prepare(ctx)
    old_ids,before = rt.emit_selected(ctx,base,rows,owners)
    if rows is None:
        _,rows,_ = rt.specialist.prepare(ctx)
    peer_ids,peer = emit(ctx,rows,rt.specialist.gate,rt.codec)
    if base.keys() != rows.keys() or rt.decode(old_ids) != text or rt.decode(peer_ids) != text:
        raise ValueError("P255 metin veya sınırlar farklı")
    return ctx,base,rows,owners,blocked,before,peer


def shared(rt,i,base,rows,owners,blocked,before,peer):
    p,q,a,b = base[i],rows[i],before[i],peer[i]
    if i in owners or i in blocked or not allowed(p,q,a,b) or not target(a["raw"],p["decision"]["path"]["key"]):
        return False
    if p["candidate_keys"] != q["candidate_keys"] or ADV not in p["candidate_keys"]:
        raise ValueError("P255 aday kümesi uyuşmuyor")
    return encode_path(p["decision"]["path"],rt.codec,a["raw"]) == b["input_ids"]


class ContextGate:
    def __init__(self, parent, config):
        self.parent, self.config = parent, config

    def decide(self, raw, d, done, can):
        obs = d.pop(MARK, None)
        old = self.parent.decide(raw,d,done,can)
        if (not obs or old["accepted"] or old["reason"] not in SOFT
                or not target(raw,d["path"]["key"])):
            return old
        decision = vote(self.config,obs)
        if not decision["opened"]:
            return old
        return dict(accepted=True, reason="P255_COK_ADV", risk_score=decision["score"],
                    threshold=decision["threshold"], calibrated_probability=None)


class ContextTokenizer(Tokenizer):
    def __init__(self, router, path):
        from .material import P254
        config = read(path)
        old = read(P254/"gate.json")
        if (config["p254_gate"] != digest(P254/"gate.json")
                or any(config[k] != old[k] for k in ("thresholds","model","layers","key","features"))
                or config["layers"] != router.layers or config["code"] != digest(Path(__file__))
                or config["features"] != list(FEATURES) or config["key"] != ADV):
            raise ValueError("P255 kapı veya P254 taban kimliği farklı")
        self.router, self.config = router, config
        self.context = Context(router.analyzer)
        self.a1_contract_id, self.codec = router.a1_contract_id, router.codec
        self.scorer = router.default.scorer
        self.gate = BoundGate(ContextGate(router.default.gate,config),
                              scorer_id=self.scorer.model_id, a1_contract_id=self.a1_contract_id,
                              model_id="P255-A2:"+digest(path))
        self.layers = dict(router.layers, P255=dict(a3=self.scorer.model_id, a2=self.gate.model_id))

    def evaluate(self, text):
        rt = self.router
        ctx,base,rows,owners,blocked,before,peer = prepare(rt,text)
        combined = {i:rows[i] if i in owners else p for i,p in base.items()}
        trials = {}
        for i,p in base.items():
            if not shared(rt,i,base,rows,owners,blocked,before,peer):
                continue
            a,b = before[i],peer[i]
            obs = self.context.observe(ctx,i)
            if original_vote(self.config,obs)["opened"]:
                obs["neighbor"] = witness(ctx,i,base,rows)
            combined[i] = dict(p,decision=dict(p["decision"], **{MARK:obs}))
            trials[i] = dict(unit=i, raw=a["raw"], start=a["start"], end=a["end"], ids=b["input_ids"],
                             key=ADV, reason=a["reason"], **obs, **vote(self.config,obs))
        dispatch = PairGate(self.gate,rt.specialist.gate,combined,owners)
        ids, after = emit(ctx,combined,dispatch,self.codec)
        if self.decode(ids) != text:
            raise ValueError("P255 geri çözümü farklı")
        for i,(a,b) in enumerate(zip(before,after,strict=True)):
            if i in trials:
                b["proposal"].pop(MARK)
            if any(a[k] != b[k] for k in ("raw","start","end","boundary","proposal")):
                raise ValueError("P255 öneri veya sınır değişti")
            if i in trials and trials[i]["opened"]:
                if (a["route"] != "BPE" or b["route"] != "MORPH" or b["reason"] != "P255_COK_ADV"
                        or b["accepted_path"] != a["proposal"]["path"] or b["input_ids"] != peer[i]["input_ids"]):
                    raise ValueError("P255 ortak fiziksel yol farklı")
            elif any(a[k] != b[k] for k in ("route","reason","input_ids","admission","accepted_path")):
                raise ValueError("P255 kapsam dışı karar")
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
