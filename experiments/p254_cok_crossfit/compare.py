"""The 82 contexts only probe the fixed score rule. They cannot reopen a path."""
from collections import Counter, defaultdict

from context_p21 import prepare_text
from experiments.p198_input_lm.data import read, records
from experiments.p249_vocal_noun import model as vocal
from experiments.p250_regression.compare import classify, replay
from experiments.p250_regression.material import decisions
from experiments.p251_scoped_pairs.compare import check_archive
from experiments.p253_cok_context.model import assess
from .material import P253, contrast_refs


def contrast(rt):
    old = read(P253/"gate.json")
    rows = contrast_refs()
    roles = defaultdict(Counter)
    families = defaultdict(Counter)
    for r in rows:
        ctx = prepare_text(r.pop("text"))
        obs = rt.context.observe(ctx,r["unit"])
        a,b = assess(old,obs),assess(rt.config,obs)
        if a["score"] != b["score"] or (b["opened"] and not a["opened"]):
            raise ValueError("P254 karşılaştırma puanı veya kapsamı farklı")
        r.update(obs,score=a["score"],p253_pass=a["opened"],p254_pass=b["opened"])
        for c in (roles[r["role"]],families[r["family"]+"/"+r["status"]]):
            c["total"] += 1
            c["scored"] += a["score"] is not None
            c["p253"] += a["opened"]
            c["p254"] += b["opened"]
    return dict(diagnostic_only=True,rows=rows,roles=dict(roles),families=dict(families),
                documents=len({r["document"] for r in rows}))


def panel():
    full = {c["sid"]:c["input_ids_p244"] for c in decisions("P244")}
    items, seen = [], set()
    for r in records(P253/"paired.jsonl.gz"):
        if r["text"] in seen:
            raise ValueError("P254 arşiv metni yinelendi")
        seen.add(r["text"])
        if r["trials"]:
            for check in r["checks"]:
                if check["family"] == "P244":
                    check["sentence_ids"] = full[check["sid"]]
        items.append(r)
    if len(items) != 2479:
        raise ValueError("P254 arşiv kapsamı eksik")
    return items


def compare(rt,item):
    text = item["text"]
    if not item["trials"]:
        return dict(text=text, cached=True, trials=[], checks=item["checks"],
                    dev=[dict(w,P254=w["P251"],tested=False) for w in item["dev"]])
    ids, after, before, peer, trials = rt.evaluate(text)
    for old,t in zip(item["trials"],trials.values(),strict=True):
        if (any(t[k] != v for k,v in old.items() if k not in ("opened","threshold"))
                or (t["opened"] and not old["opened"])):
            raise ValueError("P254 ve P253 öneri, puan veya kapsam farkı")
        t.update(p253_opened=old["opened"],p253_threshold=old["threshold"])
    dev = []
    for w in item["dev"]:
        check_archive(w, "P251", before)
        check_archive(w, "P249", peer)
        dev.append(dict(w, P254=classify(w, after), tested=any(i in trials for i in w["overlapping_units"])))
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
                     p253_match=saved["matched"], p253_observed=saved["observed"])
        if saved["family"] == "P246":
            check["prior_unexpected"] = saved["prior_unexpected"]
        checks.append(check)
    return dict(text=text, cached=False, dev=dev, checks=checks, trials=list(trials.values()))
