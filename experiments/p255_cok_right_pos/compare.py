"""Regress only after freezing. Read previous outcomes solely for replay and comparison."""
from experiments.p198_input_lm.data import records
from experiments.p249_vocal_noun import model as vocal
from experiments.p250_regression.compare import classify, replay
from experiments.p250_regression.material import decisions
from experiments.p251_scoped_pairs.compare import check_archive
from .material import P254


def panel():
    full = {c["sid"]:c["input_ids_p244"] for c in decisions("P244")}
    items, seen = [], set()
    for r in records(P254/"paired.jsonl.gz"):
        if r["text"] in seen:
            raise ValueError("P255 arşiv metni yinelendi")
        seen.add(r["text"])
        if any(t["opened"] for t in r["trials"]):
            for check in r["checks"]:
                if check["family"] == "P244":
                    check["sentence_ids"] = full[check["sid"]]
        items.append(r)
    if len(items) != 2479:
        raise ValueError("P255 arşiv kapsamı eksik")
    return items


def compare(rt,item):
    text = item["text"]
    if not any(t["opened"] for t in item["trials"]):
        # Closed P254 trials cannot be opened. Retain their original metadata.
        return dict(text=text,cached=True,checks=item["checks"],
                    trials=[dict(t,p254_opened=False,vetoed=False) for t in item["trials"]],
                    dev=[dict(w,P255=w["P254"]) for w in item["dev"]])
    ids, after, before, peer, trials = rt.evaluate(text)
    for old,t in zip(item["trials"],trials.values(),strict=True):
        if (any(t[k] != v for k,v in old.items() if k not in ("opened","p253_opened","p253_threshold"))
                or t["p254_opened"] != old["opened"] or (t["opened"] and not old["opened"])):
            raise ValueError("P255 ve P254 öneri, puan veya kapsam farkı")
        t.update(p253_opened=old["p253_opened"],p253_threshold=old["p253_threshold"])
    dev = []
    for w in item["dev"]:
        check_archive(w, "P251", before)
        check_archive(w, "P249", peer)
        dev.append(dict(w, P255=classify(w, after), tested=any(i in trials for i in w["overlapping_units"])))
    by_start = {s["start"]:i for i,s in enumerate(after)}
    heads = [s["start"] for s in after if vocal.MARK in (s["proposal"] or {})]
    accepted = [s for s in heads if after[by_start[s]]["route"] == "MORPH"]
    checks = []
    for saved in item["checks"]:
        fields = ("family","sid","group","slots","sentence_ids","head_start","source_pos",
                  "source_head","expected_change","expected_geri","label","doc","pair")
        expected = {k:saved[k] for k in fields if k in saved}
        check = replay(expected, after, by_start, ids, heads, accepted)
        check.update(p251_match=saved["p251_match"], p251_observed=saved["p251_observed"],
                     p254_match=saved["matched"], p254_observed=saved["observed"])
        if saved["family"] == "P246":
            check["prior_unexpected"] = saved["prior_unexpected"]
        checks.append(check)
    return dict(text=text, cached=False, dev=dev, checks=checks, trials=list(trials.values()))
