"""Kayıtlı TRAIN bağlantıları. Ön gruplar yalnız dökümde birleştirilir."""
from collections import Counter
import csv
import json

from context_p21 import source_view, signature
from experiments.p425_baglac_kapsami.incele import clean
from .hazirla import HERE, RUN, PREV, CONTROLS, P425, read, lines, require
from .baglam import MODES, OPEN, HOLD, decisions, observe, window


def addr(r):
    return tuple(r["addresses"])


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+"\n", encoding="utf8")


def scan(out, tick):
    index = read(HERE/"adresler.json")
    previous = read(RUN/"karsilastirma.json")
    wanted = set(map(tuple, index["targets"]+index["controls"]))
    source = set(map(tuple,index["source"]))
    links = {addr(r):r for r in lines(P425) if addr(r) in wanted}
    cache = read(HERE/"onbellek.json")
    groups = read(CONTROLS)["controls"]
    reserved = set(groups["spelling"] + groups["no_native_path"])
    require(len(reserved) == 55 and len(groups["spelling"]) == 3 and len(wanted) == 32, "Kontroller")

    def inspect(row, pairs):
        words, i = row["words"], row["i"]
        j, sid = row.get("j",i+1), row.get("sid","probe")
        plan, _, mapping = source_view([dict(raw=w) for w in words])
        if "signature" in row:
            require(signature(plan) == row["signature"], sid)
        paths, stops = window(plan,mapping,words,sid,i,j,cache,reserved)
        info = observe(paths,i,j,pairs)
        require(info["roles"] == row["info"]["roles"] and not info["selected"], sid+" merkez")
        info.update(stops=stops, indices=sorted(paths))
        return info

    seen = set()
    with (out/"baglar.jsonl").open("w", encoding="utf8", newline="\n") as f:
        for row in previous["targets"]+previous["retained"]:
            p = addr(row)
            if p not in wanted:
                continue
            require(p not in seen and not reserved.intersection(p) and
                    row["states"]["COMMON"] == OPEN and links[p]["old"]["ek"] == "blocked", p)
            info = inspect(row, links[p]["pairs"])
            # Kaynak denetimi puanlamanın dışında. Önceki açık varsayımı ayrı olarak taşı.
            states = dict.fromkeys(MODES,OPEN) if p in source else decisions(info, OPEN)
            item = dict(addresses=p, info=info, states=states, source_review=p in source,
                        pairs=links[p]["pairs"], applied=False)
            f.write(json.dumps(item,ensure_ascii=False)+"\n")
            seen.add(p)
            if len(seen) in (10,20,30):
                tick(f"COMMON sonrasındaki bağlar · {len(seen)}/30")
    require(seen == wanted, "Eksik adres")
    probes = []
    for case in previous["constructed"]:
        info = inspect(case, [])
        require(case["present"] and info["roles"][case["expected"]] and
                set(decisions(info, OPEN).values()) == {OPEN}, case["tag"])
        probes.append(dict(tag=case["tag"], words=case["words"], expected=case["expected"],
                           present=True, info=info))
    require(len(probes) == 5, "Kurma örnekleri")
    write(out/"kontroller.json",dict(constructed=probes, reserved=groups, source=index["source"]))


def stats(rows):
    return dict(n=len(rows), unique=len({(r["signature"], *r["slot"]) for r in rows}),
                contents=len({r["signature"] for r in rows}), documents=len({r["document"] for r in rows}))


def summarize(out, checks):
    prev = read(RUN/"karsilastirma.json")
    queue = {addr(r):r["group"] for r in read(PREV/"kosu_incelemesi.json")["queue"]}
    data = list(lines(out/"baglar.jsonl"))
    trace = {addr(r):r for r in data}
    require(len(trace) == len(data) == 32 and set(trace) == set(queue) | set(map(addr,prev["retained"])),
            "İz kapsamı")
    targets, retained, history = [], [], []
    for old in prev["targets"]+prev["retained"]:
        p = addr(old)
        if old["states"]["COMMON"] == HOLD:
            require(p not in trace, p)
            history.append(dict(addresses=p, baseline=old["states"]["EK"], states=dict.fromkeys(MODES,HOLD)))
            continue
        item = trace[p]
        require(not item["applied"] and item["states"]["COMMON"] == old["states"]["COMMON"], p)
        row = {k:old[k] for k in ("sid","signature","slot","document","words","addresses","i","j","phrase")}
        row.update(item, previous=old["states"], group=queue.get(p,"control"))
        if p not in queue:
            require(set(item["states"].values()) == {OPEN} and not item["info"]["roles"]["adposition"], p)
            retained.append(row)
        else:
            require((queue[p] == "source_review") == item["source_review"], p)
            if item["source_review"]:
                require(set(item["states"].values()) == {OPEN}, p)
            targets.append(row)
    prior = Counter(row["baseline"] for row in history)
    require(len(history) == 113 and prior == {OPEN:98,HOLD:15} and len(retained) == 2, "Önceki askılar")
    anchors = {"1.2.775/4","1.3.142/13","1.4.428/4","1.8.386/7"}
    fixed = [r for r in history if r["addresses"][0] in anchors]
    require({r["addresses"][0] for r in fixed} == anchors and len(fixed) == 4, "Dört örnek")
    eligible = [r for r in targets if not r["source_review"]]
    totals = stats(targets)
    require(totals["n"] == 30 and totals["contents"] == 29 and totals["documents"] == 9 and
            len(eligible) == 29 and Counter(queue.values()) == read(HERE/"preparation.json")["inventory"]["groups"],
            "Kapsam")
    by_method = {}
    for mode in MODES:
        new = [r for r in eligible if r["states"][mode] == HOLD]
        rest = [r for r in eligible if r["states"][mode] == OPEN]
        require(len(new)+len(rest) == 29, mode)
        by_method[mode] = dict(new=stats(new), remaining=stats(rest), total_hold=113+len(new),
                               open_with_source=1+len(rest), addresses=[r["addresses"] for r in new])
    for a,b in (("SOL","IKI_YAN"),("IKI_YAN","BIRLIKTE")):
        require(set(map(tuple,by_method[b]["addresses"])) <= set(map(tuple,by_method[a]["addresses"])), b)
    for group in {(r["signature"],*r["slot"]) for r in targets}:
        variants = {tuple(r["states"][m] for m in MODES) for r in targets if (r["signature"],*r["slot"]) == group}
        require(len(variants) == 1, "Yinelenen içerik")
    def counts(rows):
        return dict(size=len(rows), **{m:sum(r["states"][m] == HOLD for r in rows) for m in MODES})
    by_group = {k:counts([r for r in targets if r["group"] == k]) for k in sorted(set(queue.values()))}
    by_doc = {k:counts([r for r in eligible if r["document"] == k]) for k in sorted({r["document"] for r in eligible})}
    probes = read(out/"kontroller.json")["constructed"]
    write(out/"karsilastirma.json", dict(targets=targets, retained=retained, constructed=probes,
                                        carried=history, anchors=fixed))
    with (out/"inceleme.tsv").open("w", encoding="utf-8-sig", newline="") as f:
        table = csv.writer(f, delimiter="\t")
        table.writerow(["sol","baş","belge","imza","grup","bağlam","kişi_çifti","yalın_ma","emir_çifti",
                        "sol_destek","sağ_destek","yüklem_adayları","durma","kaynak",*MODES])
        for r in targets:
            info, i, j, words = r["info"], r["i"], r["j"], r["words"]
            values = [*r["addresses"],r["document"],r["signature"],r["group"],
                      " ".join(words[max(0,i-3):j+6]),len(info["personal"]),len(info["bare"]),
                      len(info["imperatives"]),",".join(info["support"]),",".join(info["right"]),
                      ", ".join(words[x["index"]] for x in info["predicates"]),
                      info["reason"],r["source_review"],*(r["states"][m] for m in MODES)]
            table.writerow(list(map(clean,values)))
    return dict(phase="P427", totals=totals, eligible=stats(eligible), checks=checks, methods=by_method,
                by_group=by_group, by_document=by_doc, prior=dict(prior), anchors=fixed, retained=len(retained),
                constructed=len(probes), cases=targets, reasons=dict(Counter(r["info"]["reason"] for r in eligible)),
                applied=False, agent_draft=True, sealed_test_used=False, training_applied=False)
