"""One scorer-bound A2 adjustment for P245's observed geri/ADJ -> vokal/NOUN attachment."""
import math

from a23.runtime import BoundGate
from context_p21 import prepare_text
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read
from experiments.p241_right_aorist.model import shift
from experiments.p241_right_aorist.pilot import fit_weight, snapshot
from experiments.p242_dative_aorist.pilot import physical
from experiments.p244_comma_boundary.pilot import load_frozen
from experiments.p245_geri_nominal.model import ADJ, MARK, NominalTokenizer
from pipeline_p21 import emit
from stable_p21 import digest
from .material import ADJ_IDS, ADV_IDS, AUDIT, BASE, P245, material, previous, verify_inputs

OUTPUTS = ("run.json", "witnesses.json", "gate.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    previous.verify()
    return verify_inputs()


def applies(raw, decision):
    if raw != "geri" or not decision or decision["path"]["key"] != ADJ:
        return False
    link = decision.get(MARK)
    if not link or not link["cues"]:
        return False
    root, pos, _, final = link["head_key"]
    return (root, pos, final) == ("vokal", "NOUN", "NOUN")


class VocalGate:
    def __init__(self, parent, config):
        if (parent.a1_contract_id, parent.scorer_id, parent.model_id) != (
                config["a1"], config["a3"], config["parent_a2"]):
            raise ValueError("P246 kapısı donmuş P245 ile eşleşmiyor")
        self.parent = parent
        self.weight = config["weight"]
        self.threshold = config["threshold"]

    def decide(self, raw, decision, done, can):
        prior = self.parent.decide(raw, decision, done, can)
        if not applies(raw, decision) or prior["risk_score"] is None:
            return prior
        if prior["threshold"] != self.threshold:
            raise ValueError("P245 eşiği değişti")
        score = shift(prior["risk_score"], self.weight)
        accepted = score >= self.threshold
        return dict(prior, accepted=accepted, risk_score=score,
                    reason="P246_VOCAL_ACCEPT" if accepted else "P246_VOCAL_BELOW_THRESHOLD")


def bind(parent, path):
    config = read(path)
    return BoundGate(VocalGate(parent,config), scorer_id=config["a3"], a1_contract_id=config["a1"],
                     model_id="P246-A2:" + digest(path))


def train(rt, votes, out):
    prior = read(P245 / "gate.json")
    atomic_json(out / "witnesses.json", votes)
    cfg = dict(a1=rt.a1_contract_id, a3=rt.scorer.model_id, parent_a2=rt.gate.model_id,
               weight=fit_weight(votes, prior["l2"]), threshold=prior["threshold"], l2=prior["l2"],
               training_documents=[v["document"] for v in votes], witness_sha256=digest(out / "witnesses.json"),
               threshold_documents=prior["threshold_documents"], source_sha256=digest(AUDIT),
               parent_receipt=digest(P245 / "receipt.json"), preparation=digest(BASE / "preparation.json"),
               method="P241 regularized logit offset; one archived P245 probability per external TRAIN document")
    atomic_json(out / "gate.json", cfg)
    return bind(rt.gate, out / "gate.json"), cfg


def measure(rt, new_gate, case):
    ctx = prepare_text(case["text"])
    _, proposals, _ = rt.prepare(ctx)
    old_ids, before = emit(ctx, proposals, rt.gate, rt.codec)
    new_ids, after = emit(ctx, proposals, new_gate, rt.codec)
    if rt.decode(old_ids) != ctx.text or rt.decode(new_ids) != ctx.text:
        raise ValueError("P246 metni birebir geri çözemedi")
    i, = (j for j,s in enumerate(before) if s["start"] == case["start"] and s["raw"] == "geri")
    a, b = (snapshot(spans[i], rt.codec) for spans in (before,after))
    old = case["before"]
    if (any(a[k] != old[k] for k in ("key","ids","route","emitted","reason"))
            or not math.isclose(a["score"],old["score"],rel_tol=0.,abs_tol=1e-10)
            or (before[i]["proposal"] or {}).get(MARK) != case["link"]):
        raise ValueError("Arşivdeki P245 kararı uyuşmuyor " + case["sid"])
    changed = [x["start"] for x,y in zip(before,after,strict=True) if physical(x) != physical(y)]
    for x,y in zip(before,after,strict=True):
        if (not applies(x["raw"],x["proposal"]) and x["admission"] != y["admission"]
                or x["proposal"] != y["proposal"]):
            raise ValueError("A3 veya kapsam dışı A2 kararı değişti " + case["sid"])
    return dict(sid=case["sid"], doc=case["doc"], group=case["group"], label=case["label"],
                text=case["text"], start=case["start"], link=case["link"], p245=a, p246=b,
                active=applies(before[i]["raw"],before[i]["proposal"]),
                same_ids=old_ids == new_ids and not changed,
                exact_accept=b["key"] == ADJ and b["ids"] == ADJ_IDS and b["route"] == "MORPH" and b["emitted"] == ADJ_IDS,
                other_changes=[pos for pos in changed if pos != case["start"]])


def execute(out, tick):
    votes, cases = material()
    tick("Donmuş P245 A3 ve A2 yükleniyor")
    rt = NominalTokenizer(*load_frozen())
    rt.bind(P245 / "gate.json")
    baseline = read(P245 / "result.json")
    if (rt.a1_contract_id,rt.scorer.model_id,rt.gate.model_id) != (baseline["a1"],baseline["a3"],baseline["a2"]):
        raise ValueError("P245 model kimlikleri değişti")
    tick("12 dış TRAIN belgesinin kayıtlı puanlarıyla tek A2 katsayısı öğreniliyor")
    gate, cfg = train(rt,votes,out)
    tick("Üç vokal hedefi, geri kalanın ve P245 kontrollerinde fiziksel ID karşılaştırması")
    rows = [measure(rt,gate,c) for c in cases]
    atomic_json(out / "decisions.json",rows)
    targets = [r for r in rows if r["group"] == "target"]
    adverbs = [r for r in rows if r["group"] in {"adverb","motion"}]
    nouns = [r for r in rows if r["group"] == "noun"]
    remaining, = (r for r in rows if r["group"] == "remaining")
    return dict(a1=rt.a1_contract_id, a3=rt.scorer.model_id, a2=gate.model_id, parent_a2=rt.gate.model_id,
                baseline="P185", parent="P245", votes=len(votes), weight=cfg["weight"], threshold=cfg["threshold"],
                targets=len(targets), active=sum(r["active"] for r in targets),
                accepted=sum(r["exact_accept"] for r in targets),
                remaining_bpe=remaining["same_ids"] and remaining["p246"]["route"] == "BPE"
                and remaining["p246"]["emitted"] == [1466],
                adverb_ids_kept=sum(r["same_ids"] and r["p246"]["route"] == "MORPH"
                                    and r["p246"]["emitted"] == ADV_IDS for r in adverbs),
                other_noun_sentences_kept=sum(r["same_ids"] for r in nouns),
                other_span_changes=sum(len(r["other_changes"]) for r in rows))
