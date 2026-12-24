"""Tamamlanmış P462 kayıtlarının denetimi. Kural ve sınamalar çalıştırılmaz."""
import csv
from pathlib import Path
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.p462_ettirgen_ilgec.hazirla import (
    HERE, ROOT, RUN, A1, SPLIT, BASE, P416, read, lines, require, digest, exclusions,
)


def audit(out):
    prep = read(HERE / "preparation.json")
    tag = digest(HERE / "preparation.json")
    receipt = read(out / "receipt.json")
    mark = read(out / "tarama.json")
    result = read(out / "result.json")
    controls = read(out / "kontroller.json")
    compare = read(out / "karsilastirma.json")
    goal = read(HERE / "hedefler.json")
    require(receipt["phase"] == prep["phase"] == result["phase"] == "P462" and
            receipt["split"] == prep["split"] == SPLIT and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1
            and receipt["source_run"] == prep["source_run"] == result["source_run"] == RUN.name
            and tag == receipt["preparation"] == mark["preparation"] == read(out / "run.json")["preparation"]
            and receipt["checkpoint"] == digest(out / "tarama.json") and mark["trace_sha256"] == digest(out / "izler.jsonl"),
            "Koşu kimliği")
    for group in ("sources", "package"):
        for n, h in prep[group].items():
            f = (ROOT / n).resolve()
            require(f.is_relative_to(ROOT) and digest(f) == h, n)
    require(set(receipt["outputs"]) == {"izler.jsonl","SONUC.md","inceleme.tsv","result.json","kontroller.json",
                                        "karsilastirma.json"}, "Çıktı envanteri")
    for name, h in receipt["outputs"].items():
        require(digest(out / name) == h, name)
    require(not any(v[f] for v in (receipt, prep, result) for f in
                    ("applied","training_applied","calibration_applied","production_changed","sealed_test_used"))
            and not result["independent_evaluation"] and not result["relation_gold"] and result["role_only"],
            "Deney sınırı")
    checks = mark["checks"]
    require(checks == result["checks"] == controls["checks"] and len(checks) == len(set(checks))
            == prep["inventory"]["checks"] == receipt["checks"], "Sınamalar")
    totals = receipt["split_counts"]
    require(totals == result["totals"] == compare["totals"], "Özet")
    old = {v["position"]: v for v in lines(RUN / "izler.jsonl")}
    units = {v["address"]: v for r in lines(BASE) for v in r["units"]}
    rows = list(lines(out / "izler.jsonl"))
    traces = {v["position"]: v for v in rows}
    require(len(rows) == len(traces) == len(old) == totals["traces"] == 1220 and traces.keys() == old.keys(),
            "İz kapsamı")
    blocked = exclusions() | {v["position"] for t in ("yazim","aday_eksigi")
                               for v in read(P416 / ("kontrol_" + t + ".json"))["rows"]}
    def paths(k, keys):
        require(k not in blocked and keys and set(keys) <= set(units[k]["keys"]), "Aday yolu " + k)
    for k,t in traces.items():
        require({f: t[f] for f in old[k]} == old[k] and t["kept"] == units[k]["keys"] and not t["applied"], k)
        if not t["relation"]:
            require(not t["extension"] and not t["shared"], k)
            continue
        q, ext, s = t["relation"], t["extension"], t["shared"]
        if q["branch"]:
            require(s and s["mechanism"] == "p461" and s["head"] == q["action"]["position"]
                    and s["head_keys"] == q["action"]["keys"]
                    and all(s[f] == q[f] for f in ("left","right","case","role","left_keys","right_keys"))
                    and s["detail"] == dict(prefix=q["prefix"], gap=q["action"]["gap"], echo=q["echo"]), k)
        else:
            options = [v for v in (ext["ettirgen"],ext["ilgec"]) if v]
            require(s == (options[0] if len(options) == 1 else None), k)
        for link in (s, ext["ettirgen"], ext["ilgec"]):
            if not link:
                continue
            require(k not in blocked and link["position"] == k and link["branch"] == "K18.2"
                    and link["signals"] == ["esgudum_siniri","ortak_bas_kaniti"] and not link["applied"], k)
            for field in ("left","right","head"):
                paths(link[field],link[field+"_keys"])
            info = link["detail"]
            scope = info.get("list_scope")
            if scope:
                paths(scope["owner"], scope["owner_keys"])
                require(units[scope["comma"]]["raw"] == "," and len(scope["members"]) == 3 and not scope["applied"], k)
                for address, keys in scope["members"].items():
                    paths(address, keys)
            for address, keys in info.get("paths", {}).items():
                paths(address, keys)
    links = {k for k,v in traces.items() if v["relation"]}
    require(len(links) == totals["conjunctions"] == 38 and links == set(goal["items"]) | set(goal["keep"])
            | {goal["negative"]} | set(goal["other_conjunctions"]), "Bağlaçlar")
    require(controls["previous"] == read(RUN / "kontroller.json") and not controls["applied"]
            and len(controls["previous_main"]) == 11 and len(controls["previous_comparison"]) == 8, "Eski kayıtlar")
    extra = {k: traces[k]["shared"] for k in goal["other_conjunctions"] if traces[k]["shared"]}
    require(extra == controls["unscored"] and list(extra) == compare["proposed_other"] == result["unscored"]
            and len(extra) == totals["extra"] and len(controls["remaining"]) == 30, "Diğer bağlaçlar")
    require(len(result["rows"]) == 7 and [r["conjunction"] for r in result["rows"]] ==
            list(goal["items"]) + list(goal["keep"]), "Tablo sırası")
    for r in result["rows"]:
        k, exp = r["conjunction"], r["expected"]
        s = traces[k]["shared"]
        v = r["scores"]["ortak"]
        require(r["shared"] == s and not r["applied"] and v["proposed"] == bool(s)
                and v["match"] == bool(s and all(s[f] == value for f,value in exp.items())), k)
        dims = []
        for f in ("left","right","head"):
            require(v[f] == bool(s and s[f] == exp[f] and r["sources"][exp[f]] in s[f+"_keys"]), k)
            if s:
                dims.append(len(s[f+"_keys"]))
        require(v["triple"] == (v["match"] and v["left"] and v["right"] and v["head"])
                and v["dimensions"] == dims and v["unique"] == (dims == [1,1,1]), k)
    for field, group, size in (("stages","ana",2), ("previous","koruma",5)):
        subset = [r for r in result["rows"] if r["group"] == group]
        require(len(subset) == size, group)
        for mode in ("p461","ettirgen","ilgec","ortak"):
            scores = [r["scores"][mode] for r in subset]
            sums = totals[field][mode]
            require(sums["total"] == size == sums["proposed"] + sums["deferred"]
                    and sums["proposed"] == sums["match"] + sums["conflict"]
                    and all(sums[f] == sum(v[f] for v in scores) for f in
                            ("match","proposed","conflict","triple","unique","left","right","head")), mode)
    require(sorted(controls["retained"]) == sorted(goal["keep_matches"]) and totals["retained"] == 5
            and sorted(controls["echo_317"]) == sorted(goal["keep_317"]) and totals["echo_317"] == 2
            and sorted(controls["triples"]) == sorted(goal["prior_triples"]) and totals["prior_triples"] == 3,
            "Beş bağlantı ve önceki kaynak yolları")
    require(totals["negative_clear"] == (not traces[goal["negative"]]["shared"])
            and totals["counted"] and traces[goal["counted"]]["context"]["kind"] == "sayilan_ad",
            "Ayrı eylem ve sayılan ad")
    with (out / "inceleme.tsv").open(encoding="utf-8-sig", newline="") as f:
        table = list(csv.reader(f, delimiter="\t"))
    require(len(table) == 8 and [r[1] for r in table[1:]] == [r["conjunction"] for r in result["rows"]]
            and all(len(r) == len(table[0]) for r in table), "TSV")
    print("P462 makbuzu, iki hedef, beş eski bağlantı, 38 bağlaç ve 1.220 iz doğrulandı.")


if __name__ == "__main__":
    out = (HERE / "runs" / (HERE / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent == HERE / "runs", "Koşu yolu")
    audit(out)
