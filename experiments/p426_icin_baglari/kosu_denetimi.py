"""Tamamlanmış P426 kayıtlarının çapraz denetimi. Deney kodu çağrılmaz."""
from collections import Counter
from hashlib import file_digest
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = HERE / "runs/20261217T235255293585Z"
PIN = "cd9b994642fd0ca265eb7b01ff886c345ce19c89b9c17bc097693faf8837622c"
PREV = HERE.parent / "p425_baglac_kapsami"



def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def records(path):
    with path.open(encoding="utf8") as f:
        for line in f:
            yield json.loads(line)


def write(name, data):
    (HERE / name).write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())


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
    check(receipt["checks"] == len(set(result["checks"])) == len(result["checks"]) == 23,
          "Kaydedilmiş sınamalar")
    check(receipt["split_counts"] == result["totals"], "Veri kapsamı")
    return prep, result


def stats(rows):
    return dict(n=len(rows), unique=len({(r["signature"], *r["slot"]) for r in rows}),
                sentences=len({r["sid"] for r in rows}), contents=len({r["signature"] for r in rows}),
                documents=len({r["document"] for r in rows}))


def addr(r):
    return tuple(r["addresses"])


def audit():
    prep, result = verify()
    old = {addr(r): r for r in records(PREV/"runs"/prep["source_run"]/"baglar.jsonl")}
    traces = list(records(RUN/"baglar.jsonl"))
    observed = {addr(r): r for r in traces}
    detail = read(RUN/"karsilastirma.json")
    rows, keep = detail["targets"], detail["retained"]
    specs = read(HERE/"adresler.json")
    targets = {tuple(k) for k in specs["targets"]}
    guards = {tuple(k) for k in specs["controls"]}
    check(len(rows) == len(targets) == 143 and {addr(r) for r in rows} == targets ==
          {p for p, v in old.items() if v["words"][v["i"]] == "için"}, "P425 hedefleri")
    check(len(keep) == len(guards) == 2 and {addr(r) for r in keep} == guards and
          len(traces) == 145 and observed.keys() == targets | guards, "Denetim kümesi")
    check(stats(rows) == result["totals"], "Tekil sayılar")
    cache = read(HERE/"onbellek.json")
    for r in rows+keep:
        k = addr(r)
        source, info = old[k], r["info"]
        check(source["old"]["ek"] == "blocked" and source["trial"]["ek"] == r["states"]["EK"] and
              r["previous_reasons"] == source["trial"]["reasons"] and
              r["old_candidate"] == source["candidate"] and
              all(r[f] == source[f] for f in ("words","sid","signature","slot","i","j","document","phrase")), k)
        check(observed[k]["info"] == info and not observed[k]["applied"] and not info["selected"], k)
        words, i = r["words"], r["i"]
        check(all(p in cache[words[i]]["candidate_keys"] for v in info["roles"].values() for p in v), k)
        check(all(g in info["roles"]["genitive"] and h in cache[words[r["j"]]]["candidate_keys"]
                  for g,h in source["pairs"]), k)
        if k in targets:
            paths = info["competing"] + [p for group in info["witnesses"].values() for p in group]
            check(info["roles"]["adposition"] and not info["boundary"] and i > 0 and
                  len(paths) == info["left_count"] and sorted(paths) == cache[words[i-1]]["candidate_keys"], k)
            for family in info["common"]:
                check(family in info["witnesses"] and all(family in [v[0] for v in json.loads(p)[2]]
                      for p in paths), k)
        else:
            check(r["old_candidate"] and set(r["states"].values()) == {"hypothesis"}, k)
    check(Counter(r["info"]["reason"] for r in rows) == result["reasons"], "Tanıklar")
    for code, tab in result["families"].items():
        subset = [r for r in rows if code in r["info"]["witnesses"]]
        check(tab == dict(total=len(subset), open=sum(r["states"]["EK"] == "hypothesis" for r in subset)), code)
    baseline = {addr(r) for r in rows if r["states"]["EK"] == "defer"}
    check(len(baseline) == 15, "Önceki askılar")
    sets, summary = {}, {}
    for mode, entry in result["modes"].items():
        held = {addr(r) for r in rows if r["states"][mode] == "defer"}
        delta = [r for r in rows if addr(r) in held-baseline]
        check(baseline <= held and [r["addresses"] for r in delta] == entry["addresses"] and
              stats(delta) == entry["added"] and Counter(r["states"][mode] for r in rows) == entry["states"]
              and sum(r["i"]+1 == r["j"] for r in delta) == entry["immediate"], mode)
        sets[mode] = held
        summary[mode] = dict(added=entry["added"], states=entry["states"], immediate=entry["immediate"])
    check(sets["MAK"] <= sets["ALL"] <= sets["COMMON"] <= sets["ANY"], "Yöntem farkları")
    with (RUN/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table = csv.reader(f, delimiter="\t")
        header = next(table)
        check(len(header) == 16 and header[9:14] == list(summary), "TSV başlık")
        for row, r in zip(table, rows, strict=True):
            check(len(row) == 16 and row[:2] == r["addresses"] and row[2] == r["words"][r["i"]-1]
                  and row[3] == r["phrase"] and row[9:14] ==
                  ["askıda" if r["states"][m] == "defer" else "açık" for m in summary]
                  and row[15] == " ".join(r["words"]), addr(r))
    examples = []
    for e in result["examples"]:
        item, = [r for r in rows if addr(r) == addr(e)]
        info = item["info"]
        check(item["states"] == e["states"] and info["reason"] == e["reason"] and
              e["left"] == item["words"][item["i"]-1], addr(e))
        examples.append(dict(e, paths=info["left_count"], matching=info["left_count"]-len(info["competing"])))
    check(len(examples) == 4 and [e["addresses"][0] for e in examples if e["old_candidate"]] == ["1.8.386/7"],
          "Ana örnekler")
    cases = {q["tag"]: q for q in read(HERE/"ornekler.json")}
    probes = read(RUN/"kontroller.json")
    check(len(probes) == len(cases) == len(detail["constructed"]) == 5, "Kurma kesitler")
    for p, v in zip(probes, detail["constructed"], strict=True):
        q = cases[p["tag"]]
        check(q["words"] == p["words"] and p["info"]["roles"][q["expected"]] and
              not p["info"]["selected"] and v == dict(p, expected=q["expected"], present=True), p["tag"])
    remaining = [r for r in rows if addr(r) not in sets["COMMON"]]
    queue = []
    for r in remaining:
        w = r["words"][r["i"]-1]
        other = [json.loads(k) for k in r["info"]["competing"]]
        if addr(r) in sets["ANY"]:
            group = "nominal_or_negative_aorist"
            check("VN_MA" in r["info"]["witnesses"] and all(
                [e[0] for e in path[2]][-3:] == ["POLARITY_NEG","TAM_AOR","AGR_1_SING"] for path in other), w)
        elif any([e[0] for e in path[2]][-1:] == ["VN_MA"] for path in other):
            group = "bare_verbal_noun"
        elif w == "Bunu":
            group = "source_review"
        else:
            group = "other_context"
        queue.append(dict(addresses=r["addresses"], left=w, phrase=r["phrase"],
                          signature=r["signature"], group=group, document=r["document"]))
    write("kosu_incelemesi.json", dict(phase="P426", run=RUN.name, rerun=False, agent_draft=True,
          independent_evaluation=False, applied=False, totals=stats(rows), sources=len(prep["sources"]),
          package=len(prep["package"]), checks=len(result["checks"]), methods=summary, examples=examples,
          common_extra_over_all=sorted(sets["COMMON"]-sets["ALL"]),
          any_extra_over_common=sorted(sets["ANY"]-sets["COMMON"]),
          remaining=stats(remaining), queue=queue, queue_counts=Counter(r["group"] for r in queue),
          controls=[r["addresses"] for r in keep], constructed=result["constructed"]))
    write("kosu_inceleme_makbuzu.json", dict(phase="P426", run=RUN.name, receipt_sha256=PIN,
          preparation_sha256=digest(HERE / "preparation.json"), rerun=False,
          outputs={p: digest(HERE / p) for p in ("KOSU-INCELEMESI.md","kosu_incelemesi.json","kosu_denetimi.py")}))
    print("P426 kayıt denetimi", stats(rows), stats(remaining), Counter(r["group"] for r in queue))


if __name__ == "__main__":
    audit()
