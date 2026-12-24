"""P418 tamamlanmış kayıtlarını karşılaştırır. Bağ üretimi veya puanlama yapmaz."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = HERE / "runs/20261217T190407922926Z"
PIN = "8b11f684e255aa04e9639df98123933b741def477892016e1d34d1d0e1e8f3ed"


def check(ok, name):
    if not ok:
        raise ValueError(name)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(name, data):
    (HERE / name).write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())


def verify():
    check(digest(RUN / "receipt.json") == PIN, "P418 koşu makbuzu")
    receipt, prep = read(RUN / "receipt.json"), read(HERE / "preparation.json")
    status = read(RUN / "status.json")
    check(status["state"] == "COMPLETE" and receipt["preparation"] == status["preparation"]
          == read(RUN / "run.json")["preparation"] == digest(HERE / "preparation.json"), "P418 hazırlığı")
    for root, files in [(ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, receipt["outputs"])]:
        for name, expected in files.items():
            check(digest(root / name) == expected, name)
    check(receipt["checks"] == len(read(RUN / "result.json")["checks"]) == 24, "Sınama kaydı")


def audit():
    verify()
    rows = read(RUN / "hedefler.json")
    refs = read(HERE / "karsilastirma.json")
    cache = {r["raw"]: r["candidate_keys"] for r in read(HERE / "onbellek.json")}
    with (RUN / "baglar.jsonl").open(encoding="utf8") as f:
        sentences = {v["sid"]: v for v in map(json.loads, f)}
    words = {f"{s['sid']}/{i}": w for s in read(HERE / "metinler.json")
             for i, w in enumerate(s["words"])}
    edges = [e for s in sentences.values() for e in s["edges"]]
    check(len(sentences) == 97 and len(edges) == 196, "Cümleler")
    check(len(rows) == 101 and {r["position"] for r in rows} == refs.keys(), "Hedef kapsamı")
    check(len({(r["text"], r["token"]) for r in rows}) == 98, "Tekrarlar")
    expected = {(g, p) for p, r in refs.items() for g in r["genitives"]}
    pairs, misses, hypotheses = [], [], []
    for row in rows:
        p = row["position"]
        sid, index = p.split("/")
        sentence = sentences[sid]
        candidates = [e for e in sentence["edges"] if e["head"] == p]
        check(sorted(e["owner"] for e in candidates) == row["candidates"], p)
        check(refs[p]["genitives"] == row["prior"] and words[p] == row["raw"], p)
        for owner in set(row["prior"]) - set(row["candidates"]):
            interval = [f"{sid}/{i}" for i in range(int(owner.split("/")[1])+1, int(index))]
            misses.append(dict(owner=owner, head=p, state=row["state"],
                               intervening=[words[q] for q in interval],
                               unaligned=[q for q in interval if q not in sentence["aligned"]],
                               gaps={q: sentence["gaps"][q] for q in interval if q in sentence["gaps"]}))
        for e in candidates:
            g = e["owner"]
            hit = (g, p) in expected
            phrase = " ".join(words[q] for q in [g, *e["between"], p])
            alternatives = sorted({pair[1] for pair in e["support_pairs"]})
            check(alternatives and set(alternatives) <= set(cache[words[p]]), p)
            check(not e["evidence"] and e["state"] != "supported", p)
            item = dict(owner=g, head=p, phrase=phrase, recorded=hit, state=e["state"],
                        scope=e["scope"], weak=e["weak"], joint_head_keys=alternatives,
                        previous_key_present=refs[p]["preferred_key"] in alternatives)
            if "multiple_heads" in e["scope"]:
                item["rivals"] = [{"head": other["head"], "raw": other["head_raw"], "scope": other["scope"]}
                                  for other in sentence["edges"] if other["owner"] == g and other["head"] != p]
            if "clause" in e["scope"]:
                # Kayıtlı uyarının hangi sözcükte kaç aday yolunda görüldüğünü say.
                trace = []
                for q in [g, *e["between"], p]:
                    paths = cache[words[q]]
                    count = sum(any(ev.startswith(("VN_", "CONV_", "PART_")) or ev == "INF_MAK"
                                    for ev, _ in json.loads(key)[2]) for key in paths)
                    if count:
                        trace.append(dict(position=q, raw=words[q], marked=count, total=len(paths)))
                check(trace, p)
                item["clause_trace"] = trace
            if e["state"] == "hypothesis":
                check(row["exact"] and row["prior_key_retained"] and row["joint_count"] == 1
                      and e["if_link"]["head"]["status"] == "abstain", p)
                hypotheses.append(p)
            pairs.append(item)
    found = {(e["owner"], e["head"]) for e in pairs}
    good = [e for e in pairs if e["recorded"]]
    bad = [e for e in pairs if not e["recorded"]]
    check(len(expected) == 56 and len(found) == len(pairs) == 63 and len(good) == 51, "Çiftler")
    check(len(misses) == 5 and len(hypotheses) == 5 and all(e["state"] == "blocked" for e in bad), "Durumlar")
    check(all(len(e["joint_head_keys"]) == 1 for e in pairs)
          and all(e["previous_key_present"] for e in good), "Baş yolları")
    single_clause = [e for e in good if e["scope"] == ["clause"]]
    single_multi = [e for e in good if e["scope"] == ["multiple_heads"]]
    check(len(single_multi) == 7 and all(e["rivals"] and all(
        "opaque_gap" in a["scope"] and "inner_role" in a["scope"] for a in e["rivals"])
        for e in single_multi), "Rakipler")
    partial = [e["head"] for e in single_clause if
               all(a["marked"] < a["total"] for a in e["clause_trace"])]
    check(len(single_clause) == 13 and len(partial) == 9, "Fiilimsi uyarıları")
    summary = dict(phase="P418", split="Ana TRAIN", agent_draft=True, applied=False,
                   new_experiment=False, independent_evaluation=False, production_changed=False,
                   run=RUN.name, sentence_pairs=dict(Counter(e["state"] for e in edges)),
                   targets=dict(Counter(r["state"] for r in rows)),
                   explicit_targets=sum(bool(r["prior"]) for r in rows),
                   complete_targets=sum(r["prior_in_pairs"] for r in rows),
                   prior_pairs=len(expected), matching_pairs=len(good), extra_pairs=len(bad),
                   unmatched_prior=misses, hypotheses=hypotheses,
                   single_blocker_multi_head=[e["head"] for e in single_multi],
                   single_blocker_clause_mixed=partial, pairs=pairs)
    check(summary["complete_targets"] == 50 and summary["explicit_targets"] == 55, "Kapsam")
    write("inceleme.json", summary)
    write("inceleme_makbuzu.json", dict(phase="P418", run=RUN.name, receipt_sha256=PIN,
          preparation_sha256=digest(HERE / "preparation.json"), rerun=False,
          outputs={name: digest(HERE / name) for name in ("INCELEME.md", "inceleme.py", "inceleme.json")}))
    print("P418 arşiv denetimi", summary["targets"], len(good), len(bad), len(misses))


if __name__ == "__main__":
    audit()
