"""Tamamlanmış P425 kayıtlarının çapraz denetimi. Deney kodu çağrılmaz."""
from collections import Counter
from hashlib import file_digest
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = HERE / "runs/20261217T234057424292Z"
PIN = "502ed79785cae5b28f5b1bcbeb8fa386589895463be77d9d50fed25f7d279edc"
PREV = HERE.parent / "p424_train_kapsam"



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
    check(receipt["checks"] == len(set(result["checks"])) == len(result["checks"]) == 65,
          "Kaydedilmiş sınamalar")
    check(receipt["split_counts"] == result["totals"], "Veri kapsamı")
    return prep, result


def stats(group):
    return dict(n=len(group), unique=len({(r["signature"], *r["slot"]) for r in group}),
                sentences=len({r["sid"] for r in group}), contents=len({r["signature"] for r in group}),
                documents=len({r["document"] for r in group}),
                roots=len({k for r in group for k in r["gen"]+r["heads"]}))


def text_cell(value):
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def audit():
    prep, s = verify()
    rows = list(records(RUN / "baglar.jsonl"))
    controls = read(RUN / "kontroller.json")
    plans = read(HERE / "adresler.json")
    targets = {tuple(pair) for r in plans for pair in r["targets"]}
    guards = {tuple(pair) for r in plans for pair in r["controls"]}
    check(len(targets) == len(rows) == 1845 and len(guards) == len(controls) == 24
          and not targets & guards and {tuple(r["addresses"]) for r in rows} == targets
          and {tuple(r["addresses"]) for r in controls} == guards, "Hedef ve kontrol adresleri")
    previous = PREV / "runs" / prep["source_run"]
    old, eligible = {}, set()
    for ref in records(previous / "tarama.jsonl"):
        for e in ref["edges"]:
            address = tuple(f"{ref['sid']}/{e[k]}" for k in ("i", "j"))
            if e["remaining"] == ["coordination"]:
                eligible.add(address)
            if address in targets or address in guards:
                old[address] = e, ref["signature"], ref["document"]
    check(eligible == targets, "P424 tek engel")
    for row in rows+controls:
        addr = tuple(row["addresses"])
        source, sig, doc = old[addr]
        check(row["applied"] is False and row["old"] == source and row["signature"] == sig
              and row["document"] == doc and all(row[k] == source[k] for k in
              ("slot", "i", "j", "gen", "heads")), addr)
        if addr in guards:
            check(all(row["trial"][k] == source[k] for k in ("tk", "zed", "ek")), addr)
            continue
        check(row["candidate"] == (not row["excluded"]) and
              (not row["unanimous"] or row["candidate"]), addr)
        for m in row["margins"]:
            check(row["words"][m["index"]] == m["raw"] and
                  (m["index"] < row["i"] if m["side"] == "left" else m["index"] > row["j"]), addr)
    check(Counter(r["old"]["ek"] for r in controls) == s["guards"] == {"hypothesis": 23, "defer": 1},
          "Kontroller")
    groups = {"totals": rows, "loose": [r for r in rows if r["trial"]["ek"] == "hypothesis"],
              "candidates": [r for r in rows if r["candidate"]], "unanimous": [r for r in rows if r["unanimous"]],
              "earlier_rivals": [r for r in rows if r["rivals"]], "local": [r for r in rows if r["local"]]}
    for key, group in groups.items():
        check(stats(group) == s[key], key)
    for label, counts in s["classes"].items():
        check(stats([r for r in rows if r["category"] == label]) == counts, label)
    check(sum(v["n"] for v in s["classes"].values()) == len(rows), "Sınıflar")
    check(Counter(r["direction"] for r in rows) == s["sides"] and
          Counter(m["form"] for r in rows for m in r["margins"]) == s["forms"] and
          Counter(m["certainty"] for r in rows for m in r["margins"]) == s["marker_types"] and
          Counter(x for r in rows for x in r["excluded"]) == s["exclusions"], "Sınırlar")
    for k, counts in s["trial"].items():
        check(Counter(r["trial"][k] for r in rows) == counts, k)
    with (RUN / "inceleme.tsv").open(encoding="utf-8-sig", newline="") as f:
        table = csv.reader(f, delimiter="\t")
        check(len(next(table)) == 13, "TSV başlığı")
        for cell, row in zip(table, rows, strict=True):
            check(len(cell) == 13 and cell[:2] == row["addresses"] and cell[2] == text_cell(row["phrase"])
                  and cell[3] == text_cell(" / ".join(m["raw"] for m in row["margins"]))
                  and cell[6:9] == [row["trial"][k] for k in ("tk","zed","ek")]
                  and cell[9:11] == ["evet" if row[k] else "hayır" for k in ("candidate","unanimous")]
                  and cell[11] == " ".join(row["excluded"]) and cell[12] == text_cell(" ".join(row["words"])),
                  row["addresses"])
    local = groups["local"]
    check(len(local) == 21 and not any(r["candidate"] for r in local), "Yerel adaylar")
    delta = [r for r in rows if r["trial"]["zed"] != r["trial"]["ek"]]
    check(len(delta) == 1 and s["anchor"]["addresses"] == delta[0]["addresses"]
          == ["2.1.3367/0","2.1.3367/1"] and delta[0]["trial"] == s["anchor"]["trial"], "Dizin hizmeti")
    candidates = groups["candidates"]
    details = [dict(addresses=r["addresses"], text=" ".join(r["words"]), phrase=r["phrase"],
                    conjunction=r["margins"][0]["index"], evidence=r["margins"][0]["evidence"],
                    pairs=r["pairs"], weak=r["weak"]) for r in candidates]
    focus = [r for r in rows if r["words"][r["i"]] == "için"]
    paired = [dict(addresses=r["addresses"], phrase=r["phrase"], excluded=r["excluded"],
                   trial=r["trial"]["ek"]) for r in rows if r["category"] == "parallel"]
    write("kosu_incelemesi.json", dict(phase="P425", run=RUN.name, rerun=False, agent_draft=True,
          independent_evaluation=False, applied=False, sources=len(prep["sources"]),
          package=len(prep["package"]), checks=len(s["checks"]), totals=s["totals"],
          classes=s["classes"], trial=s["trial"], guards=s["guards"], local=s["local"],
          local_states=Counter(r["trial"]["ek"] for r in local), anchor=s["anchor"],
          loose=s["loose"], candidates=details, unanimous=s["unanimous"], parallel=paired,
          icin=dict(counts=stats(focus), categories=Counter(r["category"] for r in focus),
              trial=Counter(r["trial"]["ek"] for r in focus),
              addresses=[r["addresses"] for r in focus])))
    write("kosu_inceleme_makbuzu.json", dict(phase="P425", run=RUN.name, receipt_sha256=PIN,
          preparation_sha256=digest(HERE / "preparation.json"), rerun=False,
          outputs={p: digest(HERE / p) for p in ("KOSU-INCELEMESI.md", "kosu_incelemesi.json", "kosu_denetimi.py")}))
    print("P425 kayıt denetimi", stats(rows), s["guards"], stats(candidates), stats(focus))


if __name__ == "__main__":
    audit()
