"""Tamamlanmış P424 kayıtlarının çapraz denetimi. Deney kodu çağrılmaz."""
from collections import Counter
from hashlib import file_digest
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = HERE / "runs/20261217T231946693232Z"
PIN = "fdaa65168d27d7adebc66cac7dcfab63a0152371444905c314a33133091ee88f"
PREV = HERE.parent / "p423_obek_siniri_kisi"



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
    check(receipt["checks"] == len(set(result["checks"])) == len(result["checks"]) == 50,
          "Kaydedilmiş sınamalar")
    check(receipt["split_counts"] == result["totals"], "Veri kapsamı")
    return prep, result


def audit():
    prep, result = verify()
    trace = list(records(RUN/"tarama.jsonl"))
    local = list(records(RUN/"adaylar.jsonl"))
    roots = read(RUN/"kokler.json")
    totals = result["totals"]
    by_sid = {r["sid"]: r for r in trace}
    signatures = Counter(r["signature"] for r in trace)
    check(len(trace) == len(by_sid) == totals["sentences"] == prep["inventory"]["sentences"], "Kayıt")
    check(len(signatures) == totals["unique_contents"] and len(trace)-len(signatures) == totals["duplicate_rows"]
          and sum(n > 1 for n in signatures.values()) == totals["repeated_contents"]
          and len({r["document"] for r in trace}) == totals["documents"], "Tekrar ve belge")
    positions = Counter()
    edges, nearby = {}, {}
    for r in trace:
        check(not r["applied"] and sum(r["counts"].values()) == r["tokens"], r["sid"])
        positions.update(r["counts"])
        for group, data in (("edges", edges), ("local", nearby)):
            for x in r[group]:
                address = tuple(f"{r['sid']}/{x[k]}" for k in ("i", "j"))
                check(address not in data, address)
                data[address] = (r, x)
    check(positions == result["inventory"]["positions"] and sum(positions.values()) ==
          totals["tokens"] == prep["inventory"]["tokens"], "Kaynak konumları")
    check(len(local) == len(nearby) == len({tuple(r["addresses"]) for r in local}), "Yerel izler")
    for r in local:
        pair = tuple(r["addresses"])
        check(not r["applied"] and r["local"] == nearby[pair][1] and r["edge"] == edges[pair][1]
              and r["signature"] == by_sid[r["sid"]]["signature"], pair)
    old = {(r["owner"], r["head"]): r for r in records(PREV/"runs"/prep["source_run"]/"baglar.jsonl")
           if r["kind"] == "edge" and r["source"] == "P420"}
    check(result["regression"]["exact"] and len(old) == 196, "Pilot")
    for pair, r in old.items():
        now = edges[pair][1]
        check((now["tk"], now["zed"], now["ek"]) ==
              (r["baseline"]["TK"], r["baseline"]["ZED"], r["shadow"]), pair)

    def describe(items):
        counts = {k: Counter(x for _, a in items for x in set(a.get(k, [])))
                  for k in ("gen", "heads", "bare")}
        slots = {(r["signature"], tuple(a["slot"]) if isinstance(a["slot"], list) else a["slot"])
                 for r, a in items}
        stats = dict(n=len(items), unique=len(slots), sentences=len({r["sid"] for r, _ in items}),
                     contents=len({r["signature"] for r, _ in items}),
                     documents=len({r["document"] for r, _ in items}),
                     **{k: len(v) for k, v in counts.items()})
        return stats, counts

    general = {"p418": list(edges.values()), "dual": [(r, a) for r in trace for a in r["dual"]]}
    for field, states in result["states"].items():
        check(Counter(e[field] for _, e in edges.values()) == states, field)
        if field != "p418":
            general[field+"_open"] = [(r, a) for r, a in edges.values() if a[field] in ("supported", "hypothesis")]
    filters = {
        "signal": lambda r: r["local"]["observation"]["EK"] == "split_weaker",
        "signal_blocked": lambda r: filters["signal"](r) and r["stop"] in ("blocked", "no_link"),
        "signal_held": lambda r: filters["signal"](r) and r["stop"] not in ("blocked", "no_link", "changed"),
        "without_prior": lambda r: not r["history"]["prior_content"],
        "without_cards": lambda r: filters["without_prior"](r) and not
                         (r["history"]["owner_card"] or r["history"]["head_card"]),
        "new_changed": lambda r: filters["without_prior"](r) and r["stop"] == "changed",
        "new_change_no_card": lambda r: filters["without_cards"](r) and r["stop"] == "changed"}
    distinct = {}
    for key, counts in result["counts"].items():
        if key in general:
            items = general[key]
        else:
            choose = filters.get(key, lambda r: key in r["stages"])
            items = [(r, r["local"]) for r in local if choose(r)]
        numbers, names = describe(items)
        check(numbers == counts and names == roots[key], key)
        distinct[key] = dict(union=len(names["gen"].keys() | names["heads"].keys()),
                             overlap=len(names["gen"].keys() & names["heads"].keys()))
    check(Counter(r["stop"] for r in local) == result["stops"] and
          Counter(r["local"]["observation"]["EK"] for r in local) == result["signals"], "Durma nedenleri")
    for tag, anchor in result["anchors"].items():
        r, = [q for q in local if q["sid"] == anchor["sid"] and q["local"]["i"] == anchor["i"]]
        check(anchor["matches"] and anchor["stop"] == r["stop"] and
              all(r["local"]["observation"][k] == v for k, v in anchor["previous"].items()), tag)
    changed = [pair for pair, (_, e) in edges.items() if e["zed"] != e["ek"]]
    opened = {pair for pair, (_, e) in edges.items() if e["tk"] != e["zed"]}
    check(not changed and opened == {tuple(r["addresses"]) for r in local if "open" in r["stages"]}, "Farklar")
    reasons = Counter(reason for _, e in edges.values() for reason in e["remaining"])
    sole = Counter(e["remaining"][0] for _, e in edges.values() if len(e["remaining"]) == 1)
    coord = [(r, e) for r, e in edges.values() if e["remaining"] == ["coordination"]]
    stats, names = describe(coord)
    stats["union"] = len(names["gen"].keys() | names["heads"].keys())
    stats["local"] = sum(r["edge"]["remaining"] == ["coordination"] for r in local)
    shortlist = [dict(address=r["addresses"], text=" ".join(r["local"]["phrase"]),
                 stop=r["stop"], history=r["history"], gen=r["local"]["gen"], bare=r["local"]["bare"])
                 for r in local if tuple(r["addresses"]) in opened]
    check(all(not r["local"]["observation"]["witness"] and r["local"]["info"]["parallel"] is None
              for r in local if r["stop"] == "unavailable"), "Dokuz kapsam dışı baş")
    write("kosu_incelemesi.json", dict(phase="P424", run=RUN.name, rerun=False, agent_draft=True,
          independent_evaluation=False, applied=False, totals=totals, sources=len(prep["sources"]),
          package=len(prep["package"]), checks=len(result["checks"]), previous=len(old),
          distinct_endpoint_roots=distinct, states=result["states"], stops=result["stops"],
          anchors=result["anchors"], reasons=reasons, sole_reason=sole, coordination_only=stats,
          reopened=shortlist, outside_history=sum(not any(r["history"].values()) for r in shortlist),
          changed=changed))
    write("kosu_inceleme_makbuzu.json", dict(phase="P424", run=RUN.name, receipt_sha256=PIN,
          preparation_sha256=digest(HERE / "preparation.json"), rerun=False,
          outputs={p: digest(HERE / p) for p in ("KOSU-INCELEMESI.md", "kosu_incelemesi.json", "kosu_denetimi.py")}))
    print("P424 kayıt denetimi", totals, distinct["ek_open"], stats, len(opened), len(changed))


if __name__ == "__main__":
    audit()
