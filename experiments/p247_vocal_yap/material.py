from collections import Counter

from context_p21 import prepare_text, signature
from experiments.p177_document_train.prepare import external_role
from experiments.p177_document_train.sources import sentence_key
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p245_geri_nominal.material import ADJ_IDS, ADV_IDS, CALIB, PLAN, partitions
from experiments.p245_geri_nominal.model import ADJ, ADV
from experiments.p246_vocal_witnesses import pilot as parent
from stable_p21 import ROOT, digest
from .model import BASE

P246 = parent.BASE / "runs/20261212T123027928662Z"
AUDIT = ROOT / "research/p246-geri-vokal-yap-bagi.json"
ARCHIVE = ROOT / "research/p246-geri-vokal-dis-belge-kararlari.json"


def verify_inputs():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P247 girdisi değişti " + name)
    verified(P246 / "receipt.json", digest(parent.BASE / "preparation.json"), parent.OUTPUTS)
    return digest(prep)


def panel():
    audit, archive = read(AUDIT), read(ARCHIVE)
    if (ROOT / audit["source"] != ARCHIVE or audit["source_sha256"] != digest(ARCHIVE)
            or ROOT / archive["frozen_run"] != P246 or archive["receipt_sha256"] != digest(P246 / "receipt.json")
            or archive["gate_sha256"] != digest(P246 / "gate.json")):
        raise ValueError("P246 arşivi farklı")
    by_position = {(r["sid"], r["start"]): r for r in archive["rows"]}
    cases = []
    for r in audit["rows"]:
        src = by_position[r["sid"], r["start"]]
        if (any(r[k] != src[k] for k in ("doc", "title", "text", "head"))
                or r["doc"] != "wiki:" + sentence_key(r["title"]) or external_role(r["doc"]) != 1
                or (src["status"], src["ids"], src["a3_key"]) != ("MORPH", ADV_IDS, ADV)
                or src["a3_note"] != r["p245_attachment_reason"]):
            raise ValueError("Arşiv konumu doğrulanamadı " + r["sid"])
        group = r["group"]
        if group == "adjacent":
            group = "target" if src["a3_note"] == "noun_without_independent_cue" else "no_head"
            if not r["text"].startswith("geri " + r["head"] + " " + r["verb"], r["start"]):
                raise ValueError("Hedef sözcük konumu doğrulanamadı " + r["sid"])
        old = dict(key=src["a3_key"], ids=ADV_IDS, route=src["status"], emitted=src["ids"],
                   score=src["score"], reason=src["reason"])
        cases.append(dict(group=group, sid=r["sid"], start=r["start"], doc=r["doc"], label=r["title"],
                          text=r["text"], head_start=src["head_start"], verb=r["verb"],
                          source_geri=r["source_geri"], source_head=r["source_head"], before=old))
    external = list(cases)
    for r in read(P246 / "decisions.json"):
        group = "gain" if r["group"] == "target" else r["group"]
        cases.append(dict(group=group, **{k:r[k] for k in ("doc","text","sid","start","label")}, before=r["p246"]))
    expected = dict(target=10, no_head=6, separated_clear=2, coordination_shared_possible=1,
                    different_object=1, gain=3, motion=1, adverb=14, noun=6, remaining=1)
    if (Counter(r["group"] for r in cases) != expected or len({(r["sid"], r["start"]) for r in cases}) != 45
            or len({r["doc"] for r in external if r["group"] == "target"}) != 10):
        raise ValueError("P247 panel dağılımı uyuşmuyor")
    votes = read(P246 / "witnesses.json")
    witness_docs = {v["document"] for v in votes}
    case_sigs = {signature(prepare_text(r["text"])) for r in cases}
    if (len(votes) != len(witness_docs) or len(votes) != 12 or witness_docs & {r["doc"] for r in cases}
            or any(signature(prepare_text(v["text"])) in case_sigs for v in votes)):
        raise ValueError("Tanık ve ölçüm belgeleri örtüşüyor")
    partitions(external + [dict(doc=v["document"], text=v["text"]) for v in votes])
    for r in cases:
        old = r["before"]
        if r["group"] == "gain" and (old["key"], old["route"], old["emitted"]) != (ADJ, "MORPH", ADJ_IDS):
            raise ValueError("P246 kazanımı arşivde bulunamadı")
        if r["group"] in {"motion","adverb"} and (old["key"],old["route"],old["emitted"]) != (ADV,"MORPH",ADV_IDS):
            raise ValueError("P246 zarf kontrolü arşivde bulunamadı")
    return cases, votes
