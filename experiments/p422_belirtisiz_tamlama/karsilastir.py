"""Kararlar önce yazılır. Eski inceleme notları yalnız sonradan sayımda kullanılır."""
import json
from collections import Counter

from .hazirla import HERE, RUN, PREV, OLD, P418, P420, read, require
from .baglam import Unit, MODES, local, inspect, decide


def lines(path):
    with path.open(encoding="utf8") as f:
        for line in f:
            yield json.loads(line)


def unit(raw, row, aligned=True, gap=""):
    return Unit(raw, tuple(row.get("candidate_keys", ())),
                bool(aligned and row.get("search_complete") is True), gap)


def trace(source, sid, seq, edge):
    owner, head = edge["owner"], edge["head"]
    tk = edge["modes"]["TK"]
    info = None
    warning = "bare_compound" in tk["reasons"]
    if warning:
        left, right = (int(p.rsplit("/", 1)[1]) for p in (owner, head))
        require(right == left+1 and edge["pos"]["compound"], "P420 yerel tanık")
        for a, g, h in edge["pos"]["compound"]:
            require(a in seq[left].keys and g in seq[left].keys and h in seq[right].keys
                    and [g, h] in edge["local_pairs"], "Kaynak aday çifti")
        info = inspect(seq, right)
    return dict(source=source, sid=sid, owner=owner, head=head, phrase=edge["phrase"],
                reasons=tk["reasons"], modes=decide(tk, info), applied=False, info=info,
                local_witness=edge["pos"]["compound"] if warning else [],
                words=[w.raw for w in seq] if warning else [],
                ambiguous=warning)


def probe(sid, seq, start, source):
    witness = local(seq, 0)
    info = inspect(seq, 1) if witness else None
    return dict(source=source, sid=sid, words=[w.raw for w in seq], start=start,
                local_witness=witness, info=info, applied=False, modes=None)


def predict(dest, tick):
    controls = read(HERE.parent / "p417_baglam_isaretleri_archive/summary.json")["controls"]
    reserved = set(controls["spelling"] + controls["no_native_path"])
    require(len(reserved) == 55, "Ayrı kontroller")
    texts = {r["sid"]: r["words"] for r in read(P418 / "metinler.json")}
    cache = {r["raw"]: r for r in read(P418 / "onbellek.json")}
    aligned = {r["sid"]: r for r in lines(P418 / "runs/20261217T190407922926Z/baglar.jsonl")}
    with dest.open("w", encoding="utf8", newline="\n") as f:
        def put(row):
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

        for record in lines(OLD / "baglar.jsonl"):
            sid = record["sid"]
            saved = aligned[sid]
            seq = []
            for i, w in enumerate(texts[sid]):
                p = f"{sid}/{i}"
                seq.append(unit(w, cache.get(w, {}), p in saved["aligned"] and p not in reserved,
                                saved["gaps"].get(p, "")))
            for edge in record["edges"]:
                require(not reserved.intersection((edge["owner"], edge["head"])), sid)
                put(trace("P420", sid, seq, edge))
        tick("P420 kayıtları işlendi. Dört P421 metni")
        for record in lines(RUN / "baglar.jsonl"):
            seq = [unit(w["raw"], w, record["aligned"], record["gaps"].get(w["position"], ""))
                   for w in record["units"]]
            for edge in record["edges"]:
                put(trace("P421", record["case"], seq, edge["p420"]))
            if record["case"] == "A":
                house, verb = seq[:2], seq[-1]
        tick("İki TRAIN kesiti ve üç kurma karşı örnek")
        extra = read(HERE / "onbellek.json")
        for sid, span in read(HERE / "kesitler.json").items():
            seq = [unit(w, extra[w]) for w in span["words"]]
            put(probe(sid, seq, span["start"], "TRAIN"))
        crossed = [unit(w, extra[w]) for w in ("Dizin", "hizmeti")] + [verb]
        put(probe("X", crossed, 0, "kurma"))
        for label, tail in (("Y", "bahçe duvarına bakıyor"),
                            ("W", "girişini veya otopark girişini engelliyor")):
            seq = house + [unit(w, extra[w]) for w in tail.split()]
            put(probe(label, seq, 0, "kurma"))


def pair(r):
    return r["owner"], r["head"]


def compare(path):
    data = list(lines(path))
    edges = [v for v in data if v["modes"] is not None]
    prior = {pair(v): v["prior_note"] for v in read(P420 / "kosu_incelemesi.json")["traces"]}
    expected = {(f"P421-{v['case']}/{v['owner']}", f"P421-{v['case']}/{v['head']}"):
                "positive" if v["positive"] else "negative" for v in read(PREV / "beklentiler.json")}
    require(Counter(v["source"] for v in data) == {"P420": 196, "P421": 5, "TRAIN": 2, "kurma": 3},
            "Kaynak sayıları")
    require(len(set(map(pair, edges))) == len(edges) == 201, "Bağ kimliği")
    require({pair(v) for v in edges if v["source"] == "P420" and v["modes"]["TK"] != "blocked"}
            == prior.keys(), "P420 açık ve askıdaki bağlar")
    require({pair(v) for v in edges if v["source"] == "P421"} == expected.keys(), "P421 kapsamı")
    for v in edges:
        v["group"] = expected[pair(v)] if v["source"] == "P421" else prior.get(pair(v), "blocked")
        if v["reasons"] != ["bare_compound"]:
            require(len(set(v["modes"].values())) == 1, "Kapsam dışı değişim")
    rows = [v for v in edges if v["group"] != "blocked"]
    return dict(tracked=rows, probes=[v for v in data if v["modes"] is None]), edges


def summarize(rows, edges, checks):
    def counts(group, mode):
        c = Counter(v["modes"][mode] for v in group)
        return {s: c[s] for s in ("hypothesis", "defer", "blocked")}

    groups = ("target", "plausible", "misleading", "unresolved", "blocked", "positive", "negative")
    require(Counter(v["group"] for v in edges) == dict(zip(groups, [22, 6, 3, 1, 164, 4, 1])),
            "Önceki gruplar")
    modes = {}
    for mode in MODES:
        modes[mode] = dict(groups={g: counts([v for v in edges if v["group"] == g], mode) for g in groups},
                           changed=[list(pair(v)) for v in edges if v["modes"][mode] != v["modes"]["TK"]])
    return dict(phase="P422", checks=checks, modes=modes, tracked=len(rows["tracked"]),
                separate_probes=len(rows["probes"]), agent_draft=True, applied=False,
                source_edges=len(edges), sealed_test_used=False, production_changed=False)
