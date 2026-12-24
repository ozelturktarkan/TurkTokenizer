"""P420'deki kayıtlı sonuçları denetler. Deney kodunu çağırmaz."""
from collections import Counter
from hashlib import file_digest
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = HERE / "runs/20261217T192836605452Z"
PREV = HERE.parent / "p419_bas_ve_fiilimsi"
OLD = HERE.parent / "p418_tamlayan_tamlanan"
PIN = "6371793591996f28ac101c9372aeebb011e0a3092d7bccb9c97ddee50faa687b"


def check(ok, name):
    if not ok:
        raise ValueError(name)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(name, obj):
    (HERE / name).write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode())


def links(folder):
    with (folder / "baglar.jsonl").open(encoding="utf8") as stream:
        sentences = list(map(json.loads, stream))
    table = {(e["owner"], e["head"]): e for s in sentences for e in s["edges"]}
    check(len({s["sid"] for s in sentences}) == len(sentences) == 97 and
          len(table) == sum(len(s["edges"]) for s in sentences) == 196, folder.name)
    return table


def audit():
    check(digest(RUN / "receipt.json") == PIN, "P420 makbuzu")
    receipt = read(RUN / "receipt.json")
    prep = read(HERE / "preparation.json")
    status = read(RUN / "status.json")
    check(receipt["preparation"] == digest(HERE / "preparation.json") == status["preparation"]
          == read(RUN / "run.json")["preparation"] and status["state"] == "COMPLETE", "Hazırlık")
    for root, items in [(ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, receipt["outputs"])]:
        for name, expected in items.items():
            check(digest(root / name) == expected, name)
    result = read(RUN / "result.json")
    check(receipt["checks"] == len(result["checks"]) == 30, "Sınamalar")
    before = PREV / "runs" / receipt["source_run"]
    original = links(OLD / "runs" / read(before / "receipt.json")["source_run"])
    prior, current = links(before), links(RUN)
    check(original.keys() == prior.keys() == current.keys(), "Çift adresleri")
    previous = read(PREV / "kosu_incelemesi.json")
    goals = {(e["owner"], e["head"]) for e in previous["target_hypotheses"]}
    outside = {(e["owner"], e["head"]): e["agent_draft"] for e in previous["outside_hypotheses"]}
    live = {p for p, e in prior.items() if e["modes"]["RF"]["state"] == "hypothesis"}
    check(len(goals) == 22 and len(outside) == 10 and len(live) == 32 and live == goals.union(outside),
          "Başlangıç")
    refs = read(OLD / "karsilastirma.json")
    rows = read(RUN / "hedefler.json")
    check(len(rows) == 101 and {r["position"] for r in rows} == refs.keys()
          and len({(r["text"], r["token"]) for r in rows}) == 98, "Hedefler")
    for p, e in current.items():
        check(not e["applied"] and not e["evidence"] and
              e["modes"]["P419"]["state"] == prior[p]["modes"]["RF"]["state"], p)
        if p not in live:
            check(all(v["state"] == "blocked" for v in e["modes"].values()), p)
            continue
        check(e["local_pairs"] == (prior[p]["joint_nonfinite_free"] or original[p]["support_pairs"]), p)
        for v in e["person"]:
            far = p[0], e["next_head"]
            check(v["local"] in e["local_pairs"] and v["alternative"] in original[far]["support_pairs"]
                  and current[far]["modes"]["TK"]["state"] == "blocked", p)
    modes = {}
    for name in receipt["modes"]:
        kept = {p for p, e in current.items() if e["modes"][name]["state"] == "hypothesis"}
        held = {p for p, e in current.items() if e["modes"][name]["state"] == "defer"}
        check(live == kept | held and goals <= kept, name)
        summary = result["modes"][name]
        notes = Counter(note for p, note in outside.items() if p in kept)
        check(len(kept) == summary["all_hypotheses"] and notes == Counter(summary["outside_kept"]), name)
        for row in rows:
            pos = row["position"]
            record = row["modes"][name]
            owners = sorted(o for o, h in kept if h == pos)
            check(record["owners"] == owners, pos)
            if owners:
                check(owners == sorted(refs[pos]["genitives"]) and record["exact"] and record["key_retained"]
                      and prior[owners[0], pos]["if_link"]["head"]["joint_compatible"]
                      == [refs[pos]["preferred_key"]], pos)
        check(summary["targets"]["exact"] == summary["unique"]["exact"] == len(goals), name)
        modes[name] = dict(kept=len(kept), prior_retained=len(kept & goals), held=sorted(held),
                           reasons={p[1]: current[p]["modes"][name]["reasons"] for p in sorted(held)})
    expected = {p for p, note in outside.items() if note != "plausible"}
    check(set(map(tuple, modes["TK"]["held"])) == expected, "TK izleme grubu")
    traces = [dict(prior_note=outside.get(p, "target"), **current[p]) for p in sorted(live)]
    write("kosu_incelemesi.json", dict(phase="P420", run=RUN.name, agent_draft=True, applied=False,
          independent_evaluation=False, modes=modes, traces=traces, prior_blocked=196-len(live)))
    write("kosu_inceleme_makbuzu.json", dict(phase="P420", run=RUN.name, rerun=False, receipt_sha256=PIN,
          preparation_sha256=receipt["preparation"], outputs={k: digest(HERE / k) for k in
          ("kosu_denetimi.py", "kosu_incelemesi.json", "KOSU-INCELEMESI.md")}))
    print("P420 kayıtları doğrulandı", [(k, v["kept"], len(v["held"])) for k, v in modes.items()])


if __name__ == "__main__":
    audit()
