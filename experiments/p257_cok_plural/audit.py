"""Inspect both canonical paths. Never use a surface ending or source tag to form a proposal."""
from collections import Counter, defaultdict
import json

from morphology_p21 import source_path
from .material import check_observation

BANDS = {"pass":"Eşiği geçti", "below":"Eşiğin altında", "no_threshold":"Eşik tanımsız"}
KINDS = {"direct":"Doğrudan ad + çoğul", "derived":"Türetim sonrası çoğul",
         "other_final":"Diğer son çoğul", "extended":"Çoğul sonrası başka ek",
         "other_pos":"Çoğul var, son tür NOUN dışında", "none":"Çoğul yok",
         "conflict":"İki öneri farklı", "missing":"Öneri eksik"}
FINAL = ("direct", "derived", "other_final")


def classify(key):
    if not key:
        return "missing"
    _, pos, events, final = json.loads(key)
    if not any(tag == "NUMBER_PL" for tag,_ in events):
        return "none"
    if final != "NOUN":
        return "other_pos"
    if events[-1][0] != "NUMBER_PL":
        return "extended"
    if pos == "NOUN" and len(events) == 1:
        return "direct"
    if any(dest != "-" for tag,dest in events[:-1]):
        return "derived"
    return "other_final"


def paths(n):
    a,b = n["p185_key"], n["p249_key"]
    if a is None or b is None:
        if n["state"] != "missing" or n["pos"] is not None:
            raise ValueError("Eksik öneriye ortak tür yazılmış")
        return None,"missing"
    p,q = json.loads(a)[-1],json.loads(b)[-1]
    if n["state"] != ("agree" if p == q else "disagree") or n["pos"] != (p if p == q else None):
        raise ValueError("P255 türleri ve komşu yolları uyuşmuyor")
    return (a,classify(a)) if a == b else (None,"conflict")


def annotate(r, obs):
    check_observation(r, obs)
    n = obs["neighbor"]
    key,kind = paths(n)
    source = source_path(r["right_source"]) if r["right_source"] else None
    ref = source["key"] if source else None
    comparison = ("unaligned" if not r["right_aligned"] else "unresolved" if not ref
                  else "no_consensus" if not key else "match" if key == ref else "different")
    kinds = [classify(k) for k in (n["p185_key"], n["p249_key"], ref)]
    return dict(r, **obs, target_pos=json.loads(r["gold_key"])[-1], right_key=key,
                right_kind=kind, p185_kind=kinds[0], p249_kind=kinds[1], right_gold_key=ref,
                right_gold_kind=kinds[2], right_comparison=comparison,
                review_plural=any(k not in ("none","missing") for k in kinds))


def count(rows):
    wrong = [r for r in rows if r["status"] == "wrong"]
    return dict(rows=len(rows), docs=len({r["document"] for r in rows}),
                signatures=len({r["signature"] for r in rows}), folds=sorted({r["fold"] for r in rows}),
                locations=len({(r["text"],r["unit"]) for r in rows}),
                target_pos=dict(Counter(r["target_pos"] for r in rows)), non_adv=len(wrong),
                non_adv_docs=len({r["document"] for r in wrong}),
                non_adv_signatures=len({r["signature"] for r in wrong}),
                non_adv_folds=sorted({r["fold"] for r in wrong}),
                right_comparison=dict(Counter(r["right_comparison"] for r in rows)))


def split(rows):
    return {name:count([r for r in rows if r["shared_pair"] == value])
            for name,value in (("shared",True),("other",False))}


def summarize(rows):
    bands = {}
    for name in BANDS:
        segment = [r for r in rows if r["band"] == name]
        details = {k:split([r for r in segment if r["right_kind"] == k]) for k in KINDS}
        bands[name] = dict(total=split(segment), kinds=details)
    roots = defaultdict(list)
    for r in rows:
        if r["right_kind"] in FINAL:
            roots[json.loads(r["right_key"])[0]].append(r)
    return dict(all=count(rows), bands=bands, by_kind={k:count([r for r in rows if r["right_kind"] == k])
                for k in KINDS}, by_root={k:split(v) for k,v in sorted(roots.items())},
                by_family={f:split([r for r in rows if r["family"] == f]) for f in sorted({r["family"] for r in rows})},
                review_rows=sum(r["review_plural"] for r in rows))


def check_totals(rows, summary):
    passed = [r for r in rows if r["band"] == "pass"]
    group = [r for r in passed if r["family"] == "other_nominal" and r["neighbor"]["pos"] == "NOUN"]
    plural = [r for r in group if r["right_kind"] in FINAL]
    if (len(rows) != 1385 or len({(r["id"],r["unit"]) for r in rows}) != 1385
            or len(passed) != 674 or sum(r["shared_pair"] for r in passed) != 470
            or any(r["shared_pair"] and r["status"] != "correct" for r in passed)
            or len(group) != 58 or len(plural) != 6
            or sum(r["right_kind"] == "direct" for r in plural) != 3
            or any(r["shared_pair"] or r["target_pos"] != "DET" for r in plural)):
        raise ValueError("P254, P255 veya P256 arşiv kapsamı farklı")
    total = sum(c["rows"] for b in summary["bands"].values() for g in b["kinds"].values() for c in g.values())
    if total != len(rows) or any(r["band"] not in BANDS or r["right_kind"] not in KINDS for r in rows):
        raise ValueError("P257 sınıflandırması eksik")
