"""Count A1 reachability and conditional A3 selection separately."""
from collections import Counter, defaultdict
import math

from .material import path_parts, unsupported

KINDS = {
    "absent":"A1’de kaynak yolu yok",
    "single":"Tek aday ve uyum",
    "multi_ok":"Çok aday ve uyum",
    "multi_error":"Çok aday ve uyuşmazlık",
}
SUPPORT = {
    "same_path":"Aynı kaynak yolu görülmüş",
    "recombined":"Kök ve desen ayrı ayrı görülmüş",
    "new_pattern":"Kök görülmüş, desen yok",
    "new_root":"Desen görülmüş, aynı türde kök yok",
    "both_new":"Kök ve desen yok",
}
EXCLUSIONS = {
    "unaligned":"Birim eşleşmiyor", "boundary":"Sınır uygun değil",
    "unresolved":"Kaynak yolu belirsiz", "unsupported":"Desteklenmeyen kaynak etiketi",
    "incomplete":"Arama eksik","authored_overlap":"Yazılmış eğitim cümlesiyle aynı bağlam"
}


def reason(row):
    if row["source_alignment"] == "UNALIGNED_UNIT":
        return "unaligned"
    if not row["boundary"]["allowed"]:
        return "boundary"
    if not row["source_label_resolved"] or not row["gold_key"]:
        return "unresolved"
    if unsupported(row["gold_key"]):
        return "unsupported"
    if not row["search_complete"]:
        return "incomplete"
    return None


def same_end_competitor(ref,other):
    return ref[0] == other[0] and ref[1] != other[1] and ref[3] == other[3]


def classify(row,exposure,meta):
    key = row["gold_key"]
    d = row["decision"]
    chosen = d["path"]["key"] if d else None
    size = d["candidate_paths"] if d else 0
    good = bool(key and key == chosen)
    reachable = row["reachable"]
    if (good != row["correct"] or (good and not reachable) or (reachable and size < 1)
            or (reachable and size == 1 and not good)):
        raise ValueError("Aday ve karar uyuşmuyor " + row["id"])
    skipped = reason(row)
    result = skipped or ("absent" if not reachable else "single" if size==1
                         else "multi_ok" if good else "multi_error")
    info = exposure.lookup(row["raw"],key)
    competitor = None
    if meta is not None:
        keys = meta["keys"]
        if (any(row[k] != meta[k] for k in ("id","document","token","unit","raw","gold_key"))
                or len(keys) != len(set(keys)) or len(keys) != size or key not in keys
                or chosen not in keys or not reachable):
            raise ValueError("Kanonik aday arşivi farklı " + row["id"])
        ref = path_parts(key)
        competitor = any(same_end_competitor(ref,path_parts(k)) for k in keys)
    error = None
    if result == "multi_error":
        ref,other = path_parts(key),path_parts(chosen)
        if same_end_competitor(ref,other):
            error = "root_pos_same_end"
        elif ref[0] != other[0]:
            error = "lemma"
        elif ref[1] != other[1]:
            error = "root_pos_different_end"
        elif ref[3] != other[3]:
            error = "final_pos"
        else:
            error = "chain"
    if error == "root_pos_same_end" and competitor is False:
        raise ValueError("Kök türü rekabeti arşivde bulunamadı")
    return dict(info, selected_key=chosen, candidate_count=size, outcome=result,
                competition=competitor, difference=error, eligible=not skipped)


def rate(hits,n):
    return hits/n if n else None


def summary(rows):
    counts = Counter(r["outcome"] for r in rows)
    n = len(rows)
    if set(counts)-set(KINDS):
        raise ValueError("Paydada kapsam dışı satır")
    a1 = n-counts["absent"]
    multi = counts["multi_ok"]+counts["multi_error"]
    correct = counts["multi_ok"]+counts["single"]
    return dict(rows=n, forms=len({r["form"] for r in rows}), docs=len({r["document"] for r in rows}),
                contexts=len({r["signature"] for r in rows}), roots=len({(r["root"],r["root_pos"]) for r in rows}),
                absent=counts["absent"], empty_candidates=sum(r["candidate_count"]==0 for r in rows),
                single=counts["single"], multi=multi,multi_ok=counts["multi_ok"],multi_error=counts["multi_error"],
                correct=correct,reachable=a1,coverage=rate(a1,n), A3_multi=rate(counts["multi_ok"],multi),
                exact=rate(correct,n),selected_unencodable=sum(bool(r["selected_key"]) and not r["encodable"] for r in rows),
                mean_candidates=rate(sum(r["candidate_count"] for r in rows),n))


def grouped(rows,key):
    groups = defaultdict(list)
    for r in rows:
        groups[r[key]].append(r)
    return {name:summary(group) for name,group in sorted(groups.items())}


def macro(rows,key):
    groups = grouped(rows,key)
    out = {}
    for metric in ("coverage","A3_multi","exact"):
        values = [v[metric] for v in groups.values() if v[metric] is not None]
        out[metric] = dict(groups=len(values),mean=rate(math.fsum(values),len(values)))
    return out


def distribution(rows):
    distinct = {}
    for r in rows:
        # Only literal sentence and target offsets are deduplicated.
        k = (r["text"],r["start"],r["end"])
        distinct.setdefault(k,[]).append(r)
    conflicting = [g for g in distinct.values() if len({r["gold_key"] for r in g})>1]
    unique = [g[0] for g in distinct.values() if len({r["gold_key"] for r in g})==1]
    return dict(main=summary(rows),by_form=macro(rows,"form"),by_document=macro(rows,"document"),
                by_root=macro(rows,"typed_root"),duplicates=len(rows)-len(distinct),
                distinct_locations=len(distinct),conflicting_locations=len(conflicting),
                distinct_consistent=summary(unique),by_support=grouped(rows,"support"),
                by_root_pos=grouped(rows,"root_pos"),by_role=grouped(rows,"role"),
                by_doc=grouped(rows,"document"))


def analyze(rows):
    eligible = [r for r in rows if r["eligible"]]
    primary = [r for r in eligible if r["source_alignment"]=="EXACT_WORD"]
    projected = [r for r in eligible if r["source_alignment"]=="PROJECTED_WORD"]
    fresh = [r for r in primary if not r["seen"]]
    seen = [r for r in primary if r["seen"]]
    multi = [r for r in fresh if r["outcome"].startswith("multi")]
    rival = [r for r in multi if r["competition"]]
    shifts = [r for r in multi if r["difference"]=="root_pos_same_end"]
    def transition(r):
        return r["root_pos"]+" → "+path_parts(r["selected_key"])[1]+" / "+r["final_pos"]
    excluded = dict(Counter(r["outcome"] for r in rows if not r["eligible"]))
    if len(eligible)+sum(excluded.values())!=len(rows) or len(primary)+len(projected)!=len(eligible):
        raise ValueError("Birim kapsamı eksik")
    return dict(total_units=len(rows),alignment=dict(Counter(r["source_alignment"] for r in rows)),
                excluded=excluded,primary=summary(primary),new=distribution(fresh),seen=distribution(seen),
                projected_new=summary([r for r in projected if not r["seen"]]),
                projected_seen=summary([r for r in projected if r["seen"]]),
                competition=summary(rival),unknown_inventory=sum(r["competition"] is None for r in multi),
                same_final_root_change=summary(shifts),root_changes=dict(Counter(map(transition,shifts))),
                differences=dict(Counter(r["difference"] for r in multi if r["difference"])),
                new_root_known_spelling=sum(r["root_count"]==0 and r["lemma_seen"] for r in fresh),
                new_lemma_unseen=sum(not r["lemma_seen"] for r in fresh),
                new_fit_path_seen=sum(r["fit_path_count"]>0 for r in fresh),
                new_authored_path_seen=sum(r["authored_path_count"]>0 for r in fresh))
