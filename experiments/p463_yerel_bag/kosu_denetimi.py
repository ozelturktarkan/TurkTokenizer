"""Tamamlanmış P463 kayıtlarının denetimi. Kural ve sınamalar çalıştırılmaz."""
import csv
from pathlib import Path
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.p463_yerel_bag.hazirla import (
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
    require(receipt["phase"] == prep["phase"] == result["phase"] == "P463" and
            receipt["split"] == prep["split"] == SPLIT and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1
            and receipt["source_run"] == prep["source_run"] == result["source_run"] == RUN.name
            and tag == receipt["preparation"] == mark["preparation"] == read(out / "run.json")["preparation"]
            and receipt["checkpoint"] == digest(out / "tarama.json") and mark["trace_sha256"] == digest(out / "izler.jsonl"),
            "Koşu kimliği")
    for group in ("sources", "package"):
        for n, h in prep[group].items():
            f = (ROOT / n).resolve()
            require(f.is_relative_to(ROOT) and digest(f) == h, n)
    require(set(receipt["outputs"]) == {"izler.jsonl","SONUC.md","inceleme.tsv","olumsuzluk.tsv","koruma.tsv","result.json","kontroller.json",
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
    linked = {}
    changes = {}
    for k,t in traces.items():
        require(all(t[f] == v for f,v in old[k].items() if f not in ("shared","extension"))
                and t["kept"] == units[k]["keys"] and not t["applied"], k)
        v = t["polarity"]
        if v:
            require(k not in blocked and set(v["before"] + v["after"]) <= set(t["kept"]), k)
            added = sorted(set(v["after"])-set(v["before"]))
            lost = sorted(set(v["before"])-set(v["after"]))
            if v["before"] != v["after"]:
                changes[k] = dict(added=added,lost=lost)
                require(not lost and all("POLARITY_NEG" in x and "VOICE_CAUS" in x for x in added), k)
        q = t["local"]
        if q:
            require(q["position"] == k and not q["applied"], k)
            paths(k,q["adverb_keys"])
            if q["first"]:
                paths(q["first"]["position"],q["first"]["keys"])
            if q["branch"]:
                linked[k] = q
                require(q["branch"] == "K18.1" and q["signals"] == ["yan_cumle_siniri","yerel_bas_tek"]
                        and q["heads"] == [q["head"]] and q["conjunction"] not in blocked
                        and q["peer"] != q["head"] and q["side"] in ("sol","sağ"), k)
                paths(q["head"],q["finite_keys"])
                paths(q["peer"],q["peer_keys"])
                if q["participle_keys"]:
                    paths(q["head"],q["participle_keys"])
                    require(q["side"] == "sol" and all("PART_MIS" in x for x in q["participle_keys"]),k)
                sid = k.split("/")[0]
                loc = [k,q["head"],q["conjunction"],q["peer"]]
                require(all(x.split("/")[0]==sid for x in loc),k)
                a,h,j,p = (int(x.split("/")[1]) for x in loc)
                require((p<j<a<h if q["side"]=="sağ" else a<h<j<p), k)
        s = t["shared"]
        if s:
            require(s["position"]==k and s["branch"]=="K18.2" and not s["applied"] and k not in blocked, k)
            for f in ("left","right","head"):
                paths(s[f],s[f+"_keys"])
    require(len(result["rows"])==totals["targets"]==5 and totals["patterns"]==3
            and [r["modifier"] for r in result["rows"]]==list(goal["items"]), "Yerel envanter")
    require(compare==result["comparison"] and changes==compare["changes"] and len(changes)==totals["changed"]
            and not compare["lost"] and not totals["lost"], "Olumsuzluk karşılaştırması")
    for r in result["rows"]:
        k = r["modifier"]
        q = traces[k]["local"]
        require(q==r["relation"] and all(r[f]==v for f,v in goal["items"][k].items()), k)
        source = {v["position"]:v["source"] for v in r["positions"]}
        for m in ("ilk","yerel","ortak"):
            v = r["scores"][m]
            first = (q or {}).get("first")
            head = (first or {}).get("position") if m=="ilk" else (q or {}).get("head")
            keys = []
            same = head == r["local_head"]
            if head:
                keys = first["keys"] if m=="ilk" else q["finite_keys"]
                if m=="ortak":
                    keys = keys + q["participle_keys"]
                if m!="ilk":
                    same = same and q["conjunction"]==r["conjunction"] and q["side"]==r["side"] and q["peer"]==r["peer"]
            require(v["proposed"]==bool(head) and v["found"]==head and v["match"]==same
                    and v["conflict"]==(bool(head) and not same) and v["count"]==len(keys)
                    and v["pair"]==(same and source[k] in q["adverb_keys"] and source[head] in keys), k)
    for mode in ("ilk","yerel","ortak"):
        def verify_sums(group, sums):
            require(sums["total"]==len(group)==sums["deferred"]+sums["proposed"]
                    and sums["proposed"]==sums["match"]+sums["conflict"] and
                    all(sums[f]==sum(r["scores"][mode][f] for r in group) for f in
                        ("proposed","match","conflict","adverb","head","pair","unique")), mode)
        verify_sums(result["rows"],totals["stages"][mode])
        for raw,n in goal["patterns"].items():
            group = [r for r in result["rows"] if r["raw"]==raw]
            require(len(group)==n,raw)
            verify_sums(group,compare["patterns"][raw][mode])
        require(totals["matched_patterns"][mode] == sum(v[mode]["match"]==v[mode]["total"]
                for v in compare["patterns"].values()),mode)
    require(set(compare["negatives"])==set(goal["negative_items"]) and len(compare["negatives"])==6
            and len(compare["negative_pairs"])==3, "Olumsuz fiiller")
    for k,r in compare["negatives"].items():
        require(r["source"]==goal["negative_items"][k]["source"] and r["paths"]==traces[k]["polarity"]
                and all(r[m]==(r["source"] in r["paths"][m]) for m in ("before","after")), k)
    for m in ("before","after"):
        require(totals[m]==sum(r[m] for r in compare["negatives"].values()),m)
    for k,r in compare["negative_pairs"].items():
        require(r["both"]==all(compare["negatives"][x]["after"] for x in r["heads"])
                and r["false_shared"]==bool(traces[k]["shared"]),k)
    require(totals["negative_pairs"]==sum(v["both"] for v in compare["negative_pairs"].values())
            and totals["false_shared"]==sum(v["false_shared"] for v in compare["negative_pairs"].values()),"Çiftler")
    require(totals["conjunctions"]==sum(bool(t["relation"]) for t in rows)==38 and
            controls["previous"]==read(RUN/"kontroller.json") and not controls["applied"], "Kontroller")
    require(len(controls["retained"])==7 and totals["retained"]==7 and totals["preserved"] and
            all(traces[k]["shared"]==s==old[k]["shared"] and controls["retained"][k]["same"]
                for k,s in goal["keep_shared"].items()),"Yedi ortak baş")
    require(set(controls["triples"])==set(goal["prior_triples"]) and totals["prior_triples"]==5
            and set(controls["echo_317"])==set(goal["keep_317"]) and totals["echo_317"]==2
            and not traces[goal["negative"]]["shared"] and traces[goal["counted"]]["context"]["kind"]=="sayilan_ad",
            "Kaynak yolları ve ayrı kontroller")
    require(totals["other_repeats"]==len(controls["other_repeats"])==11 and totals["other_linked"]==
            len(set(linked)&set(goal["other_repeats"])) and sorted(set(linked)-set(goal["items"]))==
            controls["extra_local"]==result["extra_local"], "Diğer zarf önerileri")
    require({k for k,t in traces.items() if t["shared"] and k not in goal["keep_shared"]}==
            set(controls["extra_shared"])==set(result["extra_shared"]), "Ek ortak başlar")
    for name, ids in (("inceleme.tsv",goal["items"]),("olumsuzluk.tsv",goal["negative_items"]),
                      ("koruma.tsv",goal["keep_shared"])):
        with (out/name).open(encoding="utf-8-sig",newline="") as f:
            table = list(csv.reader(f,delimiter="\t"))
        require([r[0] for r in table[1:]]==list(ids) and all(len(r)==len(table[0]) for r in table),name)
    print("P463 makbuzu, beş yerel bağ kaydı, altı olumsuz fiil, yedi ortak baş ve 1.220 iz doğrulandı.")


if __name__ == "__main__":
    out = (HERE / "runs" / (HERE / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent == HERE / "runs", "Koşu yolu")
    audit(out)
