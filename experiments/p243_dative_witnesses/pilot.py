"""Learn one logit offset from external TRAIN, applied only to unchanged P242 proposals."""
import math

from a23.runtime import BoundGate
from context_p21 import prepare_text
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read
from experiments.p241_right_aorist.pilot import fit_weight, snapshot
from experiments.p242_dative_aorist.model import DATIVES, FINITE, MARK, P241_RUN, VERB_IDS, DativeTokenizer, p241
from experiments.p242_dative_aorist.pilot import physical
from pipeline_p21 import emit
from stable_p21 import digest

from .material import AUDIT, BASE, P242, load_material, previous, verify_inputs

OUTPUTS = ("run.json", "witnesses.json", "gate.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    previous.verify()
    return verify_inputs()


def linked(decision):
    proof = decision.get(MARK) if decision else None
    return bool(proof and decision["path"]["key"] == FINITE and proof["dative_key"] in DATIVES
                and p241.matching_paths(FINITE, proof["right_key"]))


class WitnessGate:
    def __init__(self, parent, cfg):
        if (parent.a1_contract_id, parent.scorer_id, parent.model_id) != (cfg["a1"], cfg["a3"], cfg["parent_a2"]):
            raise ValueError("P243 kapısı donmuş P242 bileşenlerine ait olmalı")
        self.parent = parent
        self.weight = cfg["weight"]
        self.threshold = cfg["threshold"]

    def decide(self, raw, decision, done, can):
        prior = self.parent.decide(raw, decision, done, can)
        if raw != "gelir" or not linked(decision) or prior["risk_score"] is None:
            return prior
        if prior["threshold"] != self.threshold:
            raise ValueError("P242 eşiği değişti")
        score = p241.shift(prior["risk_score"], self.weight)
        accepted = score >= self.threshold
        return dict(prior, accepted=accepted, risk_score=score,
                    reason="P243_WITNESS_ACCEPT" if accepted else "P243_WITNESS_BELOW_THRESHOLD")


def train(rt, sources, out):
    witnesses = []
    for r in sources:
        ctx = prepare_text(r["sentence"])
        _, proposals = rt.prepare(ctx)
        _, spans = emit(ctx, proposals, rt.gate, rt.codec)
        left, = (s for s in spans if s["start"] == r["left_start"] and s["raw"] == "gelir")
        old = snapshot(left, rt.codec)
        if (not linked(left["proposal"]) or old["ids"] != VERB_IDS or old["key"] != FINITE
                or (old["route"], old["emitted"]) != (r["final_route"], r["final_ids"])
                or not math.isclose(old["score"], r["a2_score"], rel_tol=0, abs_tol=1e-10)):
            raise ValueError("Arşivdeki TRAIN önerisi yeniden üretilemedi " + r["source_newdoc_title"])
        witnesses.append(dict(document=r["source_document"], title=r["source_newdoc_title"],
                              sentence=r["sentence"], start=r["left_start"], reference_key=FINITE,
                              reference_ids=VERB_IDS, source=r["source"], line=r["uncompressed_text_line"],
                              source_triplet=r["source_triplet"], raw_article=r["matched_same_title_raw_train"],
                              correct=True, score=old["score"]))
    frozen = read(P242 / "gate.json")
    cfg = dict(a1=rt.a1_contract_id, a3=rt.scorer.model_id, parent_a2=rt.gate.model_id,
               weight=fit_weight(witnesses, frozen["l2"]), l2=frozen["l2"], threshold=frozen["threshold"],
               training_documents=[r["document"] for r in witnesses], source_digest=digest(AUDIT),
               parent_receipt=digest(P242 / "receipt.json"), preparation=digest(BASE / "preparation.json"),
               fit_method="P241 regularized logit offset on three external TRAIN positives, one vote per document",
               threshold_documents=frozen["threshold_documents"], parent_calib_support=frozen["support"])
    atomic_json(out / "witnesses.json", witnesses)
    path = out / "gate.json"
    atomic_json(path, cfg)
    return BoundGate(WitnessGate(rt.gate, read(path)), scorer_id=cfg["a3"], a1_contract_id=cfg["a1"],
                     model_id="P243-A2:"+digest(path)), cfg


def measure(rt, gate, r):
    ctx = prepare_text(r["text"])
    _, proposals = rt.prepare(ctx)
    _, before = emit(ctx, proposals, rt.gate, rt.codec)
    _, after = emit(ctx, proposals, gate, rt.codec)
    i, = (j for j,s in enumerate(before) if s["start"] == r["start"] and s["raw"] == r["surface"])
    old, new = (snapshot(spans[i], rt.codec) for spans in (before, after))
    if (old != r["P242"] or old["key"] != new["key"] or old["ids"] != new["ids"]
            or bool(r["evidence"]) != linked(before[i]["proposal"])):
        raise ValueError("P242 arşiv kararı veya A3 yolu uyuşmadı " + r["sid"])
    changed = [j for j,(a,b) in enumerate(zip(before, after, strict=True)) if physical(a) != physical(b)]
    return dict(sid=r["sid"], document=r["document"], group=r["group"], text=r["text"], start=r["start"],
                cue=r["prev"], source_label=r["source_label"], linked=linked(after[i]["proposal"]),
                p242=old, p243=new, changed_positions=[before[j]["start"] for j in changed],
                sentence_preserved=not changed, other_spans_preserved=all(j == i for j in changed),
                exact_proposal=new["key"] == FINITE and new["ids"] == VERB_IDS,
                exact_accept=new["key"] == FINITE and new["route"] == "MORPH" and new["emitted"] == VERB_IDS)


def execute(out, tick):
    sources, panel = load_material()
    tick("Donmuş P242 A3 ve A2 yükleniyor")
    rt = DativeTokenizer(p241.PairTokenizer(p241.load_parent(), P241_RUN / "gate.json"))
    rt.bind(P242 / "gate.json")
    tick("Üç ayrı TRAIN belgesiyle A2 bağ katsayısı öğreniliyor")
    gate, cfg = train(rt, sources, out)
    tick("Dört hedef ve on dört kontrol aynı P242 A3 önerileriyle karşılaştırılıyor")
    rows = [measure(rt, gate, r) for r in panel]
    atomic_json(out / "decisions.json", rows)
    targets = [r for r in rows if r["group"] == "target"]
    controls = {}
    for group in ("income", "manner", "unlinked"):
        subset = [r for r in rows if r["group"] == group]
        controls[group] = dict(total=len(subset), kept=sum(r["sentence_preserved"] for r in subset),
                               linked=sum(r["linked"] for r in subset))
    return dict(a1=cfg["a1"], a3=cfg["a3"], a2=gate.model_id, parent_a2=cfg["parent_a2"],
                weight=cfg["weight"], l2=cfg["l2"], threshold=cfg["threshold"],
                train_documents=len(sources), targets=len(targets), selected=sum(r["exact_proposal"] for r in targets),
                accepted=sum(r["exact_accept"] for r in targets),
                opened=sum(r["p242"]["route"] == "BPE" and r["exact_accept"] for r in targets),
                neighbors_kept=sum(r["other_spans_preserved"] for r in targets), controls=controls)
