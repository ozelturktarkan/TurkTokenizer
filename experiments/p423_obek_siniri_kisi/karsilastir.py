"""Önce bağlam gözlemlerini yaz. Eski grup adlarını yalnız karşılaştırmada kullan."""
from collections import Counter
import json

from experiments.p422_belirtisiz_tamlama.baglam import Unit, local, inspect, Missing
from .hazirla import HERE, P418, PREV, RUN, read, require
from .sinir import observe


def lines(path):
    return list(map(json.loads, path.read_text(encoding="utf8").splitlines()))


def cache_for_cases(lock, tick):
    cache = {r["raw"]: r for r in read(P418 / "onbellek.json")}
    a, = [r for r in lines(HERE.parent / "p421_yanlis_askiya_alma/runs/20261217T205731343689Z/baglar.jsonl")
          if r["case"] == "A"]
    cache.update({r["raw"]: r for r in a["units"]})
    cache.update(read(PREV / "onbellek.json"))
    cache.update(read(HERE / "onbellek.json"))
    missing = read(HERE / "preparation.json")["inventory"]["native_needed"]
    if missing:
        from typed_candidates_p21 import Analyzer
        tick("Önbellekte olmayan yazımlar için sabit P21 · " + ", ".join(missing))
        engine = Analyzer()
        require(engine.manifest() == lock["native_manifest"], "P21 sağlayıcısı")
        for w in missing:
            result = engine.candidates(w)
            require(result["raw"] == w and type(result["search_complete"]) is bool, w)
            cache[w] = dict(raw=w, search_complete=result["search_complete"], origin="P21_NATIVE",
                            candidate_keys=sorted({p["key"] for p in result["paths"]}))
    return cache


def sequence(words, cache, aligned=None, reserved=()):
    seq = []
    for i, w in enumerate(words):
        slot = cache.get(w, {})
        ready = slot.get("search_complete") is True
        gap = ""
        if aligned is not None:
            position = f"{aligned['sid']}/{i}"
            ready = ready and position in aligned["aligned"] and position not in reserved
            gap = aligned["gaps"].get(position, "")
        seq.append(Unit(w, tuple(slot.get("candidate_keys", [])), ready, gap))
    return seq


def predict(path, lock, tick):
    cache = cache_for_cases(lock, tick)
    prior = lines(RUN / "baglar.jsonl")
    align = {r["sid"]: r for r in lines(P418 / "runs/20261217T190407922926Z/baglar.jsonl")}
    controls = read(HERE.parent / "p417_baglam_isaretleri_archive/summary.json")["controls"]
    reserved = set(controls["spelling"] + controls["no_native_path"])
    require(len(reserved) == 55, "P417 ayrı kontroller")
    data = []
    tick("P422 kayıtlı bağları ve beş eski kesit")
    for r in prior:
        is_link = r["modes"] is not None
        row = dict(source=r["source"], sid=r["sid"], words=r["words"], applied=False,
                   kind="edge" if is_link else "probe", observation=None)
        if is_link:
            require(not reserved.intersection((r["owner"], r["head"])), "Kontrol kapsamı")
            row.update(owner=r["owner"], head=r["head"], phrase=r["phrase"],
                       baseline=r["modes"], shadow=r["modes"]["ZED"])
        if r["info"] is not None:
            seq = sequence(r["words"], cache, align[r["sid"]] if r["source"] == "P420" else None, reserved)
            start = int(r["owner"].split("/")[-1]) if is_link else 0
            row["observation"] = observe(seq, start, start+1, r["local_witness"], r["info"])
            if is_link and r["reasons"] == ["bare_compound"] and row["observation"]["EK"] == "split_weaker":
                row["shadow"] = "defer"
        data.append(row)
    tick("TRAIN kesitini genişletme ve beş kurma kontrol")
    for label, case in read(HERE / "kesitler.json").items():
        words = case["words"]
        seq = sequence(words, cache)
        try:
            witness = local(seq, 0)
        except Missing:
            witness = []
        info = inspect(seq, 1)
        row = dict(source=case["source"], sid=label, words=words, kind="probe",
                   applied=False, context=info, observation=observe(seq, 0, 1, witness, info),
                   units=[cache[w] for w in words])
        data.append(row)
    with path.open("w", encoding="utf8", newline="\n") as f:
        for row in data:
            f.write(json.dumps(row, ensure_ascii=False)+"\n")


def pair(r):
    return r["owner"], r["head"]


def compare(path):
    data = lines(path)
    edges = [r for r in data if r["kind"] == "edge"]
    probes = [r for r in data if r["kind"] == "probe"]
    frozen = {pair(r): r for r in lines(RUN / "baglar.jsonl") if r["modes"]}
    labels = {pair(r): r["group"] for r in read(RUN / "hedefler.json")["tracked"]}
    require(len(edges) == len(frozen) == 201 and set(map(pair, edges)) == frozen.keys(), "201 bağ")
    require(len(probes) == len({r["sid"] for r in probes}) == 11 and len(data) == 212, "11 kesit")
    require(all(not r["applied"] for r in data), "Gözlem kapsamı")
    for r in edges:
        old = frozen[pair(r)]
        require(old["modes"] == r["baseline"] and old["phrase"] == r["phrase"], "Eski kayıt")
        r["group"] = labels.get(pair(r), "blocked")
        if r["shadow"] != r["baseline"]["ZED"]:
            require(old["reasons"] == ["bare_compound"] and r["shadow"] == "defer"
                    and r["observation"]["EK"] == "split_weaker", "Kapsam dışı değişiklik")
    require(Counter(r["group"] for r in edges) == dict(target=22, plausible=6, misleading=3,
            unresolved=1, blocked=164, positive=4, negative=1), "P422 grupları")
    return dict(tracked=[r for r in edges if r["group"] != "blocked"], probes=probes), edges


def summarize(rows, edges, checks):
    observations = {r["sid"]: r for r in rows["tracked"] + rows["probes"] if r["observation"]}
    require(len(observations) == 13, "Gözlem kapsamı")
    signals = {}
    for label, r in observations.items():
        o = r["observation"]
        signals[label] = dict(E=o["E"], K=o["K"], EK=o["EK"], person=o["predicate"]["person"],
                              reason=o["predicate"]["reason"], route=o["predicate"]["route"])
    require(observations["T+"]["words"][:-1] == observations["2.1.3367"]["words"], "TRAIN öneki")
    require(observations["T+"]["words"][:-1] == observations["T3"]["words"][:-1], "Kişi karşılaştırması")
    pairs = [("2.1.3367", "T+"), ("T+", "W"), ("T+", "T3"), ("F3", "F2"), ("F2", "TEK"), ("A", "X")]
    diffs = [dict(first=a, second=b, differences=[k for k in signals[a] if signals[a][k] != signals[b][k]])
             for a, b in pairs]
    groups = {}
    for label in sorted({r["group"] for r in edges}):
        group = [r for r in edges if r["group"] == label]
        groups[label] = dict(ZED=Counter(r["baseline"]["ZED"] for r in group),
                             shadow=Counter(r["shadow"] for r in group))
    changed = [list(pair(r)) for r in edges if r["shadow"] != r["baseline"]["ZED"]]
    return dict(phase="P423", source_edges=len(edges), probes=len(rows["probes"]), groups=groups,
                changed=changed, checks=checks, observations=signals, comparisons=diffs,
                modes={"E": "parallel_accusative", "K": "subject_agreement", "EK": "joint"},
                applied=False, agent_draft=True, production_changed=False, sealed_test_used=False)
