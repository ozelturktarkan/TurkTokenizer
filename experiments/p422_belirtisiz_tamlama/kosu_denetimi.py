"""Tamamlanmış P422 kayıtlarının çapraz denetimi. Deney kodu çağrılmaz."""
from collections import Counter
from hashlib import file_digest
import gzip
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = HERE / "runs/20261217T212415857061Z"
PIN = "7fe0b666c92045ae317f1b08553a7fdca860b2ceec63431fe0a85906a7789976"
P420 = HERE.parent / "p420_tamlayan_turu_kisi"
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
    check(receipt["checks"] == len(set(result["checks"])) == len(result["checks"]) == 20,
          "Kaydedilmiş sınamalar")
    check(receipt["modes"] == list(result["modes"]) == ["TK", "U", "Z", "ZE", "ZED"], "Kipler")
    return prep, result


def links(prep, result, rows):
    prev = read(P421 / "kosu_incelemesi.json")
    notes = {pair(t): t["prior_note"] for t in read(P420 / "kosu_incelemesi.json")["traces"]}
    original = {pair(e): e for s in records(P420 / "runs/20261217T192836605452Z") for e in s["edges"]}
    check(len(original) == 196 and set(notes) == {k for k, e in original.items()
          if e["modes"]["TK"]["state"] != "blocked"}, "P420")
    groups = {k: notes.get(k, "blocked") for k in original}
    for r in records(P421 / "runs" / prep["source_run"]):
        for edge in r["edges"]:
            e = edge["p420"]
            original[pair(e)] = e
    for case in prev["cases"].values():
        groups[tuple(case["address"])] = "positive" if case["positive"] else "negative"
    data = {pair(r): r for r in rows}
    check(len(rows) == len(data) == result["source_edges"] == 201 and
          data.keys() == original.keys() == groups.keys(), "Bağ kimlikleri")
    check(Counter(groups.values()) == dict(target=22, plausible=6, misleading=3, unresolved=1,
                                           blocked=164, positive=4, negative=1), "Gruplar")
    for key, r in data.items():
        old = original[key]
        tk = old["modes"]["TK"]
        check(r["modes"]["TK"] == tk["state"] and r["reasons"] == tk["reasons"]
              and r["phrase"] == old["phrase"] and r["modes"].keys() == result["modes"].keys(), key)
        if r["info"]:
            check(r["local_witness"] == old["pos"]["compound"] and r["reasons"] == ["bare_compound"], key)
    tracked = [dict(r, group=groups[pair(r)]) for r in rows if groups[pair(r)] != "blocked"]
    check(tracked == read(RUN / "hedefler.json")["tracked"] and len(tracked) == result["tracked"] == 37,
          "İzlenenler")
    summary = {}
    for mode, saved in result["modes"].items():
        counts = {grp: Counter(data[k]["modes"][mode] for k, g in groups.items() if g == grp)
                  for grp in set(groups.values())}
        check(counts.keys() == saved["groups"].keys() and
              all(c == Counter(saved["groups"][g]) for g, c in counts.items()), mode)
        changed = [list(k) for k, r in data.items() if r["modes"][mode] != r["modes"]["TK"]]
        check(changed == saved["changed"], mode + " değişiklikler")
        cases = {tag: data[tuple(v["address"])]["modes"][mode] for tag, v in prev["cases"].items()}
        summary[mode] = dict(changed=changed, groups=counts, cases=cases,
                             eligible_deferred=[k for k in prev["eligible"] if cases[k] == "defer"],
                             eligible_open=[k for k in prev["eligible"] if cases[k] == "hypothesis"])
    return summary


def witnesses(rows):
    # Yalnız kaydedilmiş tanıkların dayandığı adayları ve kesit sınırını denetle.
    cache = {w["raw"]: w for w in read(HERE.parent / "p418_tamlayan_tamlanan/onbellek.json")}
    cache.update(read(HERE / "onbellek.json"))
    a, = [r for r in records(P421 / "runs/20261217T205731343689Z") if r["case"] == "A"]
    cache.update({u["raw"]: u for u in a["units"]})
    signals = {}
    for r in rows:
        v = r["info"]
        if v is None:
            continue
        sid, words = r["sid"], r["words"]
        check(not v["unknown_at"] and r["local_witness"], sid)

        def confirm(i, key):
            slot = cache[words[i]]
            check(slot["search_complete"] and key in slot["candidate_keys"], (sid, i))

        start = int(r["owner"].split("/")[-1]) if r["modes"] else 0
        for bare, gen, head in r["local_witness"]:
            confirm(start, bare)
            confirm(start, gen)
            confirm(start+1, head)
        for item in v["chain"] or []:
            for key in item["candidates"]:
                confirm(item["index"], key)
        parallel = v["parallel"]
        if parallel:
            confirm(parallel["join"], parallel["conjunction"])
            confirm(parallel["bare_position"], parallel["bare_key"])
            for p in parallel["pairs"]:
                confirm(p["left"], p["left_key"])
                confirm(p["right"], p["right_key"])
        signals[sid] = dict(signal=v["signal"], chain=bool(v["chain"]), parallel=bool(parallel),
                            shift=bool(parallel and parallel["shift"]))
    check(len(signals) == 7 and signals["2.1.3367"] == signals["W"] and
          signals["A"] == signals["X"] and signals["2.1.2004"]["shift"], "Karşılaştırma")
    return signals


def audit():
    prep, result = verify()
    lines = records(RUN)
    check(all(r["applied"] is False for r in lines), "Uygulama yapılmadı")
    summary = links(prep, result, [r for r in lines if r["modes"] is not None])
    probes = [r for r in lines if r["modes"] is None]
    check(len(probes) == result["separate_probes"] == 5 and probes == read(RUN / "hedefler.json")["probes"]
          and Counter(r["source"] for r in probes) == {"TRAIN": 2, "kurma": 3}, "Ek kesitler")
    signals = witnesses(lines)
    source = "results_architecture_p15/repaired-train.jsonl.gz"
    check(source in prep["sources"], source)
    short, = [r for r in probes if r["sid"] == "2.1.3367"]
    with gzip.open(ROOT / source, "rb") as f:
        full = next(json.loads(line) for line in f if b'2.1.3367' in line
                    and json.loads(line)["id"] == short["sid"])
    words = [t["raw"] for t in full["tokens"]]
    n = len(short["words"])
    check(short["start"] == 0 and words[:n] == short["words"] and words[n] == "isterseniz",
          "TRAIN kesitinin bitimi")
    write("kosu_incelemesi.json", dict(phase="P422", run=RUN.name, agent_draft=True, rerun=False,
          independent_evaluation=False, applied=False, source_edges=201, separate_probes=5,
          sources=len(prep["sources"]), package=len(prep["package"]), checks=len(result["checks"]),
          modes=summary, observations=signals, train_excerpt=dict(sid=short["sid"], end_exclusive=n,
          next_word_outside_run=words[n]), previous_conditional_path=read(P421 / "kosu_incelemesi.json")["cases"]["C"]["p416_pair"]))
    write("kosu_inceleme_makbuzu.json", dict(phase="P422", run=RUN.name, receipt_sha256=PIN,
          preparation_sha256=digest(HERE / "preparation.json"), rerun=False,
          outputs={p: digest(HERE / p) for p in ("KOSU-INCELEMESI.md", "kosu_incelemesi.json", "kosu_denetimi.py")}))
    print("P422 kayıt denetimi", len(prep["sources"]), len(prep["package"]), len(lines), signals)
    print({m: item["changed"] for m, item in summary.items()})


if __name__ == "__main__":
    audit()
