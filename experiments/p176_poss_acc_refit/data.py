from collections import Counter
from functools import lru_cache
import gzip
import json

from context_p21 import prepare_text, signature, source_view
from morphology_p21 import source_path
from stable_p21 import ROOT
from experiments.p166_pair_local.run import SPLIT, read
from experiments.p172_talep.inputs import META, SOURCE
from experiments.p175_bound_genitive.pilot import REVIEW
from experiments.p176_poss_acc_refit.model import BASE, ENDINGS, parse, reference_id, scope, surface

DATA = ROOT/"results_architecture_p21"


def records(file):
    with gzip.open(file,"rt",encoding="utf8") as stream:
        yield from map(json.loads,stream)


@lru_cache(maxsize=512)
def context(text):
    plan = prepare_text(text)
    return plan, signature(plan)


def partitions():
    split = read(SPLIT)
    roles = {r:set(split["documents"][r]) for r in ("train","fit","threshold","assessment")}
    if sum(map(len,roles.values())) != len(set.union(*roles.values())):
        raise ValueError("Belge rolleri örtüşüyor")
    plan = read(DATA/"document-plan.json")
    blocked = (set(split["blocked_contexts"]) | set(plan["excluded_cross_inner_context_signatures"])
               | set(plan["excluded_external_context_signatures"]) | {r["signature"] for r in read(REVIEW)["rows"]})
    return roles, blocked


def training(provider, codec, roles, blocked):
    review = read(BASE/"train-review.json")
    requested = {(r["id"],r["unit"]):r for r in review}
    identities = {(r["signature"],r["unit"]) for r in review}
    if len(requested) != len(review) or len(identities) != len(review):
        raise ValueError("Yinelenen TRAIN hedefi")
    meta, alternatives = {}, {}
    for m in records(META):
        if (m["context_signature"],m["unit"]) in identities:
            alternatives.setdefault((m["context_signature"],m["unit"]),set()).add(m["gold_key"])
        if (m["id"],m["unit"]) in requested:
            meta[m["id"],m["unit"]] = m
    ids = {r["id"] for r in review}
    sents = {s["id"]:s for s in records(SOURCE) if s["id"] in ids}
    rows, skipped = [], []
    for uid, r in requested.items():
        m, sent = meta[uid], sents[r["id"]]
        plan,bounds,_ = source_view(sent["tokens"])
        sig, u = signature(plan), plan.units[r["unit"]]
        token = sent["tokens"][r["token"]]
        words = plan.words(u)
        gold = r["gold_key"]
        if not (sig == r["signature"] == m["context_signature"] and sig not in blocked and
                sent["document"] == r["document"] == m["document"] and r["document"] in roles["train"] and
                m["inner_group"] == 0 and m["label_origin"] == "EXACT_WORD" and
                m["token"] == r["token"] and bounds[r["token"]][2] == r["unit"] and m["context_index"] == u.index and
                token["quality_status"] == "ORIGINAL" and token["original_gold"] == token["gold"] and
                source_path(token["gold"])["key"] == m["gold_key"] == gold and
                token["raw"] == r["word"] == m["raw"] == words[u.index] and plan.text == r["text"] and
                r["side"] == parse(gold)[2][-1][0] and r["root"] == parse(gold)[0]):
            raise ValueError(f"Özgün TRAIN kaydı değişmiş {uid}")
        native = provider.candidates(r["word"])
        keys = sorted({p["key"] for p in native["paths"]})
        if not (surface(r["word"]) and native["search_complete"] and scope(keys)
                and keys == sorted(m["keys"]) and gold in keys):
            raise ValueError(f"Donmuş A1 TRAIN yolları uyuşmuyor {uid}")
        physical = reference_id(native,gold,codec,r["word"])
        if len(alternatives[sig,r["unit"]]) != 1 or physical is None:
            skipped.append(dict(id=r["id"],unit=r["unit"],reason="conflicting_reference_or_nonunique_suffix_id"))
            continue
        rows.append(dict(r,words=words,index=u.index,keys=keys,reference_suffix_id=physical))
    if {r["side"] for r in rows} != ENDINGS:
        raise ValueError("İki eğitim sınıfı gerekli")
    return rows, dict(classes=dict(Counter(r["side"] for r in rows)),
                      documents=len({r["document"] for r in rows}),skipped=skipped)


def evaluation(split, roles, blocked, train_sigs):
    allowed = roles["assessment"] if split == "dev" else roles["fit"] | roles["threshold"]
    rows, signatures = [], set()
    for row in records(DATA/(split+"-aligned-units.jsonl.gz")):
        _,sig = context(row["text"])
        if sig in blocked:
            continue
        if row["document"] not in allowed or sig in train_sigs:
            raise ValueError("TRAIN ile değerlendirme örtüşüyor veya belge rolü yanlış")
        rows.append(row)
        signatures.add(sig)
    if {r["document"] for r in rows} != allowed:
        raise ValueError("Eksik değerlendirme belgesi")
    return rows,signatures
