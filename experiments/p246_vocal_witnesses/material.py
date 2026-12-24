"""Document-disjoint TRAIN witnesses and frozen evaluation records."""
from collections import Counter, defaultdict
from pathlib import Path

from context_p21 import prepare_text, signature
from experiments.p177_document_train.prepare import external_role
from experiments.p177_document_train.sources import sentence_key
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p245_geri_nominal import pilot as previous
from experiments.p245_geri_nominal.material import ADJ_IDS, ADV_IDS, PLAN
from experiments.p245_geri_nominal.model import ADJ
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
P245 = previous.BASE / "runs/20261212T114431798137Z"
AUDIT = ROOT / "research/p245-geri-adj-dis-train-taniklari.json"
TARGETS = {"tr-wikipedia-000.conllu.xz/6192929": "Muse",
           "tr-wikipedia-000.conllu.xz/6513803": "Sandra",
           "tr-wikipedia-000.conllu.xz/9925344": "Deep Purple"}


def verify_inputs():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P246 girdisi değişti " + name)
    verified(P245 / "receipt.json", digest(previous.BASE / "preparation.json"), previous.OUTPUTS)
    return digest(prep)


def panel(audit):
    cases = []
    for r in read(P245 / "decisions.json"):
        group = r["group"]
        if r["sid"] in TARGETS:
            group = "target"
            assert r["doc"] == "wiki:" + sentence_key(TARGETS[r["sid"]])
            assert r["head_match"] and r["p245"]["ids"] == ADJ_IDS and r["p245"]["route"] == "BPE"
        cases.append(dict(sid=r["sid"], doc=r["doc"], text=r["text"], start=r["start"], group=group,
                          label=TARGETS.get(r["sid"], r["sid"]), before=r["p245"], link=r["note"]["link"]))
    c = audit["heldout_counterexample"]
    g = read(P245 / "gate.json")
    hit, = g["hits"]
    assert (c["sid"], c["start"], c["note"]["link"], c["gold"]) == (
        hit["sid"], hit["start"], hit["link"], hit["gold"])
    assert c["sid"] == "3.168.11" and c["fold"] == "threshold" and c["doc"] in g["threshold_documents"]
    assert c["decision"]["route"] == "BPE" and c["decision"]["emitted"] == [1466] and c["gold_ids"] == ADV_IDS
    cases.append(dict(sid=c["sid"], doc=c["doc"], text=c["text"], start=c["start"], group="remaining",
                      label="geri kalanın", before=c["decision"], link=c["note"]["link"]))
    if (Counter(r["group"] for r in cases) != dict(target=3, noun=6, adverb=14, motion=1, remaining=1)
            or len({(r["sid"],r["start"]) for r in cases}) != len(cases)):
        raise ValueError("P246 hedef veya kontrol listesi uyuşmuyor")
    return cases


def material():
    audit = read(AUDIT)
    if (audit["gate_sha256"], audit["receipt_sha256"]) != (digest(P245/"gate.json"), digest(P245/"receipt.json")):
        raise ValueError("Dış tanıklar farklı P245 koşusundan")
    cases = panel(audit)
    plan = read(PLAN)
    blocked_docs = set(plan["fit_documents"] + plan["threshold_documents"] + plan["dev_documents"])
    blocked_docs.update(r["doc"] for r in cases if r["doc"])
    blocked = set(plan["context_by_id"].values()) | {signature(prepare_text(r["text"])) for r in cases}
    by_doc = defaultdict(list)
    for r in audit["rows"]:
        h, t = r["source_head"], r["source_geri"]
        if not r["scorable_changed_exact_link"] or h[2:4] != ["vokal","NOUN"]:
            continue
        doc, text = r["doc"], r["text"]
        sig = signature(prepare_text(text))
        link = r["attachment"]["link"]
        src = r["raw_edition"]
        if (doc != "wiki:" + sentence_key(r["title"]) or external_role(doc) != 1 or doc in blocked_docs
                or sig in blocked or src["kind"] != "full_sentence" or src["article_title"] != r["title"]
                or t[1:4] != ["geri","geri","ADJ"] or t[6:8] != [h[0],"amod"]
                or not r["head_and_lemma_match"] or not r["exact_scorer_id_path"]
                or link["head_key"][0:2] != ["vokal","NOUN"] or link["head_surface"] != h[1]
                or text[r["start"]:link["head_start"]].strip() != "geri"
                or not text.startswith(h[1], link["head_start"])
                or r["p245"]["key"] != ADJ or r["p245"]["ids"] != ADJ_IDS
                or r["p245"]["route"] != "BPE" or not 0 < r["p245"]["score"] < 1):
            raise ValueError("Tanığın belge, kaynak, bağ veya ID kanıtı uyuşmuyor " + r["sid"])
        blocked.add(sig)
        by_doc[doc].append(r)
    # Choose independently of the gate score. Multiple credits in one article get one vote.
    votes = []
    for doc, rows in sorted(by_doc.items()):
        ordered = sorted(rows, key=lambda r:(r["source"],r["source_text_line"],r["start"]))
        row = ordered[0]
        votes.append(dict(document=doc, title=row["title"], source=row["source"], sid=row["sid"],
                          start=row["start"], text=row["text"], source_geri=row["source_geri"],
                          source_head=row["source_head"], raw_edition=row["raw_edition"], link=row["attachment"]["link"],
                          correct=True, score=row["p245"]["score"], key=ADJ, ids=ADJ_IDS,
                          other_same_document=[r["sid"] for r in ordered[1:]]))
    if (len(votes) != 12 or sum(map(len,by_doc.values())) != 17
            or len({v["raw_edition"]["article_id"] for v in votes}) != 12):
        raise ValueError("17 geçişten 12 ayrı belge tanığı doğrulanamadı")
    return votes, cases
