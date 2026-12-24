"""Read the receipted DEV archive after fitting. Reuse only provably unchanged texts."""
from collections import Counter

from context_p21 import MORPH_KINDS, prepare_text
from experiments.p198_input_lm.data import records
from experiments.p249_vocal_noun import model as vocal
from experiments.p250_regression.compare import classify, replay
from experiments.p250_regression.material import decisions
from experiments.p251_scoped_pairs.compare import check_archive
from .material import P251, partitions
from .model import SOFT


def panel():
    docs, _ = partitions()
    full = {c["sid"]:c["input_ids_p244"] for c in decisions("P244")}
    locations, texts, items, groups = set(), set(), [], Counter()
    for r in records(P251 / "paired.jsonl.gz"):
        text = r["text"]
        if text in texts:
            raise ValueError("P252 yinelenen arşiv metni")
        texts.add(text)
        for w in r["dev"]:
            key = w["id"], w["token"]
            if key in locations or w["document"] not in docs["dev"] or text[w["start"]:w["end"]] != w["raw"]:
                raise ValueError("P252 DEV konum hatası")
            locations.add(key)
        for c in r["checks"]:
            groups[c["family"]] += 1
            if c["family"] == "P244":
                c["sentence_ids"] = full[c["sid"]]
        items.append(dict(text=text, dev=r["dev"], checks=r["checks"]))
    if (len(locations) != 23478 or len(items) != 2479 or
            groups != dict(P185=4, P241=44, P243=18, P244=16, P246=378, P249=59, draft=20)):
        raise ValueError("P252 DEV veya kontrol kayıtları eksik")
    return items


def unchanged(item):
    if item["checks"] or not item["dev"]:
        return False
    covered = set()
    for w in item["dev"]:
        if w["runtime_status"] != "EXACT_MORPH":
            return False
        a,b = w["P251"], w["P249"]
        if (w["owner"] == "P185" and a["route"] == "BPE" and a["reason"] in SOFT
                and b["route"] == "MORPH" and a["key"] == b["key"]):
            return False
        covered.add(w["unit"])
    return covered == {i for i,u in enumerate(prepare_text(item["text"]).units) if u.kind in MORPH_KINDS}


def compare(rt, item):
    text = item["text"]
    if unchanged(item):
        return dict(text=text, cached=True, checks=[], trials=[],
                    dev=[dict(w, P252=w["P251"], tested=False) for w in item["dev"]])
    ids, after, before, peer, trials = rt.evaluate(text)
    dev = []
    for w in item["dev"]:
        check_archive(w, "P251", before)
        check_archive(w, "P249", peer)
        dev.append(dict(w, P252=classify(w, after), tested=any(i in trials for i in w["overlapping_units"])))
    by_start = {s["start"]:i for i,s in enumerate(after)}
    heads = [s["start"] for s in after if vocal.MARK in (s["proposal"] or {})]
    accepted = [s for s in heads if after[by_start[s]]["route"] == "MORPH"]
    checks = []
    for saved in item["checks"]:
        fields = ("family","sid","group","slots","sentence_ids","head_start","source_pos",
                  "source_head","expected_change","expected_geri","label","doc","pair")
        expected = {k:saved[k] for k in fields if k in saved}
        check = replay(expected, after, by_start, ids, heads, accepted)
        check.update(p251_match=saved["matched"], p251_observed=saved["observed"])
        if saved["family"] == "P246":
            check["prior_unexpected"] = saved["unexpected_change"]
        checks.append(check)
    return dict(text=text, cached=False, dev=dev, checks=checks, trials=list(trials.values()))
