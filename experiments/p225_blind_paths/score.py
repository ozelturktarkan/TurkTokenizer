"""Compare the same source word and offsets in both arms."""
from collections import Counter
from random import Random


def prediction(spans, unit):
    lo, hi = unit["start"], unit["end"]
    covered = [s for s in spans if s["start"] < hi and s["end"] > lo]
    if not covered:
        raise ValueError("Çıktıda kaynak aralığı yok")
    accepted = [s for s in covered if s["route"] == "MORPH"]
    if not accepted:
        return {"route":"BPE"}
    if len(covered) == 1 and (covered[0]["start"], covered[0]["end"]) == (lo,hi):
        return dict(route="MORPH", ids=accepted[0]["ids"], key=accepted[0]["key"])
    return dict(route="PARTIAL", spans=accepted)


def outcome(p, unit, level):
    gold = unit["root_id" if level == "root" else "full_ids"]
    if p["route"] == "BPE":
        return "bpe"
    if gold is None:
        return "unresolved"
    if p["route"] == "PARTIAL":
        return "wrong"
    if level == "root":
        matched = p["ids"][0] == gold and p["key"][:2] == unit["root_key"]
    else:
        matched = p["ids"] == gold and p["key"] == unit["key"]
    return "correct" if matched else "wrong"


def compare(documents, reference, left, right):
    details, by_doc = [], []
    totals = {level:Counter() for level in ("root","full")}
    for d in documents:
        sid = d["sentence"]
        changes = Counter()
        for unit in reference[sid]:
            p, q = (prediction(arm[sid], unit) for arm in (left,right))
            row = dict(document=d["document"], sentence=sid, **unit, P21=p, P185=q)
            for level in totals:
                a, b = (outcome(item, unit, level) for item in (p,q))
                row[level + "_pair"] = [a,b]
                c = totals[level]
                judged = unit["root_id" if level == "root" else "full_ids"] is not None
                c["all"] += 1
                c["judged"] += int(judged)
                for arm, status in (("P21",a),("P185",b)):
                    c[arm+"_"+status] += 1
                    if not judged and status == "bpe":
                        c[arm+"_unmapped_bpe"] += 1
                for status in ("correct","wrong"):
                    c[status+"_gained"] += int(a != status and b == status)
                    c[status+"_lost"] += int(a == status and b != status)
                    delta = int(b == status) - int(a == status)
                    changes[level+"_"+status] += delta
                # Unjudged but identical decisions cancel in a paired comparison.
                if not judged and p != q:
                    c["uncertain_extra_wrong"] += int(q["route"] != "BPE")
                    c["uncertain_fewer_wrong"] += int(p["route"] != "BPE")
            details.append(row)
        by_doc.append(changes)
    if not details:
        raise ValueError("Boş karşılaştırma")
    for level,c in totals.items():
        if not c["judged"]:
            raise ValueError("Değerlendirilebilir referans yok: "+level)
        for status in ("correct","wrong"):
            name = level+"_"+status
            c["net_"+status] = c[status+"_gained"] - c[status+"_lost"]
            values = [d[name] for d in by_doc]
            rng = Random(225)
            samples = sorted(sum(rng.choices(values,k=len(values))) for _ in range(2000))
            c["interval_"+status] = [samples[49],samples[1949]]
        c["wrong_bounds_all"] = [c["net_wrong"]-c["uncertain_fewer_wrong"],
                                 c["net_wrong"]+c["uncertain_extra_wrong"]]
    return {k:dict(v) for k,v in totals.items()}, details
