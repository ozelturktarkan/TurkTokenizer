"""Use only the existing TRAIN archive and the receipted P248 panel."""
from collections import Counter, defaultdict
import re

from context_p21 import prepare_text, signature
from experiments.p177_document_train.prepare import external_role
from experiments.p177_document_train.sources import sentence_key
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p248_vocal_candidate import pilot as parent
from experiments.p248_vocal_candidate.material import ARCHIVE, PLAN, calibration_inventory, pos
from stable_p21 import ROOT, digest
from .model import ADJECTIVE, BASE, NOUN, window

P248 = parent.BASE / "runs/20261214T160902332461Z"
NOMINAL = ["vokal", "NOUN", "Noun", "Case=Nom|Number=Sing|Person=3"]
DIRECT = {"target", "no_head"}


def verify_inputs():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P249 girdi özeti değişti " + name)
    verified(P248 / "receipt.json", digest(parent.BASE / "preparation.json"), parent.OUTPUTS)
    return digest(prep)


def original_panel():
    cases = read(P248 / "decisions.json")
    direct = [c for c in cases if c["group"] in DIRECT]
    if (len(cases) != 45 or len({pos(c) for c in cases}) != 45
            or len({c["doc"] for c in direct}) != 16
            or Counter(c["head"]["selected"] for c in direct) != {NOUN: 10, ADJECTIVE: 6}
            or Counter(c["source_head"][3] for c in direct) != {"NOUN": 14, "ADJ": 1, "VERB": 1}):
        raise ValueError("P248 paneli uyuşmuyor")
    for c in direct:
        h = c["head"]
        ctx = prepare_text(c["text"])
        i, = (i for i, u in enumerate(ctx.units) if u.start == c["start"])
        j, k = window(ctx, i)
        if (h["start"] != ctx.units[j].start or c["right"]["start"] != ctx.units[k].start
                or NOUN not in h["candidates"] or h["reason"] != "P21_LOW_PATH_CONFIDENCE"
                or (h["route"], h["emitted"]) != ("BPE", [126, 119, 491])
                or (c["p248"]["route"], c["p248"]["emitted"]) != ("MORPH", [217299])
                or c["right"]["route"] != "MORPH"):
            raise ValueError("P248 üçlü kararı doğrulanamadı " + c["sid"])
    return cases


def panel():
    cases = original_panel()
    old_votes = read(P248 / "witnesses.json")
    plan = read(PLAN)
    blocked = {c["doc"] for c in cases} | {v["document"] for v in old_votes}
    blocked.update(plan["dev_documents"] + plan["fit_documents"] + plan["threshold_documents"])
    reserved = set(plan["context_by_id"].values())
    reserved.update(signature(prepare_text(r["text"])) for r in cases + old_votes)
    rows = read(ARCHIVE)["rows"]
    by_doc, other, unresolved = defaultdict(list), [], []
    for r in rows:
        if r["doc"] in blocked or r["head"] != "vokal":
            continue
        tail = r["text"][r["start"]:]
        g, h = r["g"], r["h"]
        if (re.match(r"geri vokal(?:$|[),]| \()", tail) and g and h
                and g[1:4] == ["geri", "geri", "ADJ"] and g[6:8] == [h[0], "amod"]):
            if h[2:6] == NOMINAL:
                by_doc[r["doc"]].append(r)
            else:
                unresolved.append(r)
        elif re.match(r"geri vokal [^\W\d_]", tail):
            other.append(r)

    # Pick one occurrence per document before scoring, in source line order.
    votes = []
    for doc, items in sorted(by_doc.items()):
        items.sort(key=lambda r: (int(r["sid"].rsplit("/", 1)[1]), r["start"]))
        first = items[0]
        votes.append(dict(document=doc, title=first["title"], sid=first["sid"], text=first["text"],
                          start=first["head_start"], source_head=first["h"], source_geri=first["g"],
                          article_id=first["article_id"], raw_file=first["raw_file"], raw_group=first["raw_group"],
                          other_positions=[pos(r) for r in items[1:]]))
    extra = [r for r in other if r["doc"] not in by_doc]
    if (len(votes), sum(map(len, by_doc.values())), len(extra), len(unresolved)) != (14, 20, 12, 2):
        raise ValueError("TRAIN tanık veya kontrol sayısı farklı")
    blocked_articles = {v["raw_edition"]["article_id"] for v in old_votes}
    blocked_articles.update(r["article_id"] for r in rows if r["doc"] in blocked)
    training_articles = {v["article_id"] for v in votes}
    if len(training_articles) != len(votes) or training_articles & blocked_articles:
        raise ValueError("Ham makale kimlikleri örtüşüyor")
    for r in [x for group in by_doc.values() for x in group] + extra + unresolved:
        ctx = prepare_text(r["text"])
        sig = signature(ctx)
        if (r["doc"] != "wiki:" + sentence_key(r["title"]) or external_role(r["doc"]) != 1
                or sig in reserved or r["head_start"] != r["start"] + 5
                or not r["text"].startswith("geri vokal", r["start"])
                or not any(u.start == r["head_start"] and u.kind == "WORD"
                           and ctx.text[u.start:u.end] == "vokal" for u in ctx.units)
                or any(window(ctx, i) for i in range(len(ctx.units)))):
            raise ValueError("TRAIN belge, bağlam veya konum ayrımı bozuldu " + r["sid"])
        reserved.add(sig)
    for group, controls in (("other_context", extra), ("unresolved_source", unresolved)):
        for r in controls:
            if r["doc"] in by_doc or r["article_id"] in training_articles:
                raise ValueError("Kontrol tanık makalesinde")
            cases.append(dict(group=group, label=r["title"], doc=r["doc"], sid=r["sid"], text=r["text"],
                              start=r["start"], head_start=r["head_start"], source_geri=r["g"], source_head=r["h"]))
    return cases, votes


def inventory(votes):
    result = calibration_inventory(votes)
    if result != read(P248 / "gate.json")["calibration"]:
        raise ValueError("P248 kalibrasyon kapsamı farklı")
    return result
