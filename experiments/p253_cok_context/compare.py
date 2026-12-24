"""Only the old pre-gate opportunities can possibly change P251."""
from experiments.p198_input_lm.data import read
from experiments.p249_vocal_noun import model as vocal
from experiments.p250_regression.compare import classify, replay
from experiments.p251_scoped_pairs.compare import check_archive
from experiments.p252_agreement_gate.compare import panel as original_panel
from .material import P252
from .model import target


def panel():
    # No score, label or P252 admission is used to shortlist the live replays.
    expected = {}
    for group in read(P252/"decisions.json")["trials"]:
        positions = [t for t in group["trials"] if target(t["raw"],t["key"])]
        if positions:
            expected[group["text"]] = positions
    items = original_panel()
    for item in items:
        item["expected"] = expected.pop(item["text"],[])
    if expected:
        raise ValueError("P253 eşleşmeyen arşiv metni")
    return items


def cached_check(check):
    fields = {k:v for k,v in check.items() if k not in ("p250_match","p250_observed","sentence_ids")}
    if check["family"] == "P246":
        fields["prior_unexpected"] = check["unexpected_change"]
    return dict(fields,p251_match=check["matched"],p251_observed=check["observed"])


def compare(rt,item):
    text = item["text"]
    if not item["expected"]:
        return dict(text=text, cached=True, trials=[], checks=[cached_check(c) for c in item["checks"]],
                    dev=[dict(w,P253=w["P251"],tested=False) for w in item["dev"]])
    ids, after, before, peer, trials = rt.evaluate(text)
    def compact(t):
        return tuple(t[k] for k in ("unit","raw","start","end","reason","key","ids"))
    if [compact(t) for t in trials.values()] != [compact(t) for t in item["expected"]]:
        raise ValueError("P253 ortak adaylar P252 arşivinden farklı")
    dev = []
    for w in item["dev"]:
        check_archive(w, "P251", before)
        check_archive(w, "P249", peer)
        dev.append(dict(w, P253=classify(w, after), tested=any(i in trials for i in w["overlapping_units"])))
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
