"""Tamamlanmış P423 kayıtlarının çapraz denetimi. Deney kodu çağrılmaz."""
from collections import Counter
from hashlib import file_digest
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = HERE / "runs/20261217T224659687726Z"
PIN = "de694e421ed4bea24f7921b660cfa1a919c2b0ba1527699e6240bc723934e092"
PREV = HERE.parent / "p422_belirtisiz_tamlama"
P421 = HERE.parent / "p421_yanlis_askiya_alma"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def records(directory):
    return list(map(json.loads, (directory / "baglar.jsonl").read_text(encoding="utf8").splitlines()))


def write(name, data):
    (HERE / name).write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())


def pair(edge):
    return edge["owner"], edge["head"]


def verify():
    check(digest(RUN / "receipt.json") == PIN, "Koşu kimliği")
    receipt = read(RUN / "receipt.json")
    prep = read(HERE / "preparation.json")
    state = read(RUN / "status.json")
    check(state["state"] == "COMPLETE" and state["run"] == "runs/" + RUN.name and
          state == read(HERE / "status.json") and
          (HERE / "LATEST_COMPLETE.txt").read_text().strip() == RUN.name, "Tamamlanma")
    check(receipt["preparation"] == digest(HERE / "preparation.json") == state["preparation"]
          == read(RUN / "run.json")["preparation"], "Hazırlık")
    for base, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, receipt["outputs"])]:
        for path, value in table.items():
            check(digest(base / path) == value, path)
    check(receipt["a1_contract_id"] == prep["a1_contract_id"] ==
          read(ROOT / "releases/p21-stable/lock.json")["a1_contract_id"], "P21")
    check(not any(receipt[k] for k in ("sealed_test_used", "applied", "production_changed",
                                       "training_applied")), "Kapsam")
    result = read(RUN / "result.json")
    check(receipt["checks"] == len(set(result["checks"])) == len(result["checks"]) == 21,
          "Kaydedilmiş sınamalar")
    check(receipt["modes"] == list(result["modes"]) == ["E", "K", "EK"], "Kipler")
    return prep, result


def audit():
    prep, result = verify()
    previous = PREV / "runs" / prep["source_run"]
    old = records(previous)
    prior = {pair(r): r for r in old if r["modes"]}
    groups = {pair(r): r["group"] for r in read(previous / "hedefler.json")["tracked"]}
    frozen = {r["sid"]: r for r in old if r["info"]}
    rows = records(RUN)
    edges = [r for r in rows if r["kind"] == "edge"]
    probes = [r for r in rows if r["kind"] == "probe"]
    check(len(rows) == 212 and all(r["applied"] is False for r in rows), "Kayıt sınırı")
    check(len(edges) == result["source_edges"] == 201 and set(map(pair, edges)) == prior.keys(), "Bağlar")
    check(len(probes) == result["probes"] == 11, "Kesitler")
    tracked, changed, inspected = [], [], []
    for r in edges:
        k = pair(r)
        before = prior[k]
        check(r["baseline"] == before["modes"] and all(r[f] == before[f] for f in
              ("source", "sid", "words", "phrase")), k)
        if r["shadow"] != before["modes"]["ZED"]:
            changed.append(list(k))
        if k in groups:
            tracked.append(dict(r, group=groups[k]))
        if r["observation"]:
            inspected.append(list(k))
            check(before["reasons"] == ["bare_compound"], k)
    check(changed == result["changed"] == [] and len(inspected) == 2, "Değişiklikler")
    check(read(RUN / "hedefler.json") == dict(tracked=tracked, probes=probes) and len(tracked) == 37,
          "İzlenen kesitler")
    for name, counts in result["groups"].items():
        items = [r for r in edges if groups.get(pair(r), "blocked") == name]
        check(Counter(r["baseline"]["ZED"] for r in items) == counts["ZED"] and
              Counter(r["shadow"] for r in items) == counts["shadow"], name)
    check(sum(sum(c["shadow"].values()) for c in result["groups"].values()) == 201, "Grup toplamı")
    cases = {r["sid"]: r for r in rows if r["observation"]}
    extra = read(HERE / "kesitler.json")
    check(len(cases) == 13 and cases.keys() == frozen.keys() | extra.keys()
          == result["observations"].keys(), "Gözlemler")
    cache = read(PREV / "onbellek.json")
    cache.update(read(HERE / "onbellek.json"))
    a, = [r for r in records(P421 / "runs/20261217T205731343689Z") if r["case"] == "A"]
    cache.update({u["raw"]: u for u in a["units"]})
    native = {}
    signatures = {}
    for label, row in cases.items():
        source = extra[label] if label in extra else frozen[label]
        words = row["words"]
        check(words == source["words"] and row["source"] == source["source"], label)
        if label in extra:
            check(words == [u["raw"] for u in row["units"]], label)
            for unit in row["units"]:
                if unit["origin"] == "P21_NATIVE":
                    native[unit["raw"]] = unit
                else:
                    check(unit["candidate_keys"] == cache[unit["raw"]]["candidate_keys"], unit["raw"])
        o = row["observation"]
        p = o["predicate"]
        spans = o["spans"]
        end = spans.get("second", spans.get("continuation", spans["initial"]))[1]
        check(o["witness"] and not o["selected"] and end == p["start"], label)
        for index, part in enumerate(p["paths"], end):
            w = words[index]
            entry = native.get(w) or cache[w]
            check(index == part["index"] and w == part["raw"] and entry["search_complete"]
                  and part["keys"] == entry["candidate_keys"], label)
        if p["person"]:
            candidates = list(map(json.loads, p["paths"][-1]["keys"]))
            check(candidates and all(t[3] == "VERB" and t[2][-1][0] == p["person"]
                                     for t in candidates), label)
        sig = {k: o[k] for k in ("E", "K", "EK")}
        sig.update({k: p[k] for k in ("person", "reason", "route")})
        check(sig == result["observations"][label], label)
        signatures[label] = sig
    check(list(native) == prep["inventory"]["native_needed"] == ["denetliyor"], "P21 yeni yazım")
    for c in result["comparisons"]:
        first, second = signatures[c["first"]], signatures[c["second"]]
        check([k for k in first if first[k] != second[k]] == c["differences"], c["first"])
    check(cases["T+"]["words"][:-1] == cases["T3"]["words"][:-1] == cases["2.1.3367"]["words"],
          "Aynı TRAIN öneki")
    check(cases["F2"]["words"][-1] == cases["TEK"]["words"][-1] == "denetleyin", "F2 ve TEK")
    long = cases["2.1.2004"]
    check(long["words"][long["observation"]["predicate"]["start"]] == "(" and
          signatures["2.1.2004"]["reason"] == "boundary", "Parantez")
    desc = {g: [k for k, v in signatures.items() if v["EK"] == g]
            for g in ("split_weaker", "split_possible", "unknown")}
    write("kosu_incelemesi.json", dict(phase="P423", run=RUN.name, agent_draft=True, rerun=False,
          independent_evaluation=False, applied=False, sources=len(prep["sources"]),
          package=len(prep["package"]), checks=len(result["checks"]), source_edges=len(edges),
          inspected=inspected, carried=len(edges)-len(inspected), changed=changed,
          probe_count=len(probes), signals=signatures, by_joint=desc,
          counts=result["groups"], native=native, comparisons=result["comparisons"]))
    write("kosu_inceleme_makbuzu.json", dict(phase="P423", run=RUN.name, receipt_sha256=PIN,
          preparation_sha256=digest(HERE / "preparation.json"), rerun=False,
          outputs={p: digest(HERE / p) for p in ("KOSU-INCELEMESI.md", "kosu_incelemesi.json", "kosu_denetimi.py")}))
    print("P423 kayıt denetimi", len(prep["sources"]), len(prep["package"]), inspected, changed, desc)


if __name__ == "__main__":
    audit()
