"""Tamamlanmış P464 kayıtlarının denetimi. Kural ve sınamalar çalıştırılmaz."""
import csv
from pathlib import Path
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.p464_eylem_adi_yerel_bag.hazirla import (
    HERE, ROOT, RUN, A1, SPLIT, BASE, REF, P416, read, lines, require, digest, exclusions,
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
    require(receipt["phase"] == prep["phase"] == result["phase"] == "P464" and
            receipt["split"] == prep["split"] == SPLIT and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1
            and receipt["source_run"] == prep["source_run"] == result["source_run"] == RUN.name
            and tag == receipt["preparation"] == mark["preparation"] == read(out / "run.json")["preparation"]
            and receipt["checkpoint"] == digest(out / "tarama.json") and mark["trace_sha256"] == digest(out / "izler.jsonl"),
            "Koşu kimliği")
    for group in ("sources", "package"):
        for n, h in prep[group].items():
            f = (ROOT / n).resolve()
            require(f.is_relative_to(ROOT) and digest(f) == h, n)
    require(set(receipt["outputs"]) == {"izler.jsonl","SONUC.md","inceleme.tsv","eksik_aday.tsv","p451_izler.jsonl","koruma.tsv","result.json","kontroller.json",
                                        "karsilastirma.json"}, "Çıktı envanteri")
    for name, h in receipt["outputs"].items():
        require(digest(out / name) == h, name)
    require(not any(v[f] for v in (receipt, prep, result) for f in
                    ("applied","training_applied","calibration_applied","production_changed","sealed_test_used"))
            and not result["independent_evaluation"] and not result["relation_gold"] and result["control_run"]==REF.name,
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
    require(mark["control_sha256"]==digest(out/"p451_izler.jsonl"),"P451 iz özeti")
    modes = ("yerel","esgudum","ortak")
    for k,t in traces.items():
        require({f:t[f] for f in old[k]}==old[k] and t["kept"]==units[k]["keys"] and not t["applied"],k)
        if t["action_name"]:
            require(k not in blocked and set(t["action_name"])==set(modes),k)
            for v in t["action_name"].values():
                require(not v["applied"] and set(v["supported"]+v["kept"])<=set(t["kept"]),k)
                if v["role"]!="defer":
                    paths(k,v["supported"])
                    require(len(v["links"])==1,k)
                    for f in ("anchor","evidence"):
                        ref = v["links"][0].get(f)
                        if ref:
                            paths(ref["code"]+"/"+str(ref["index"]),ref["keys"])
                    for z in v["links"][0].get("parallels",[]):
                        paths(z["position"],z["keys"])
                        paths(k,z["keys"])
                        require(z["code"]!=k.split("/")[0],k)
        if t["local_review"]:
            q = old[k]["local"]
            require(q["branch"]=="K18.1" and set(t["local_review"])==set(modes),k)
            for v in t["local_review"].values():
                require(not v["applied"] and v["modifier"]==k and v["head"]==q["head"] and v["peer"]==q["peer"],k)
                if v["kind"]=="ertele":
                    require(not v["head_keys"] and not v["peer_keys"],k)
                else:
                    paths(q["head"],v["head_keys"])
                    paths(q["peer"],v["peer_keys"])
    require(len(result["rows"])==totals["targets"]==8 and [r["position"] for r in result["rows"]]==list(goal["items"]),
            "Ana örnekler")
    for r in result["rows"]:
        k = r["position"]
        require(all(r[f]==val for f,val in goal["items"][k].items()) and r["analyses"]==traces[k]["action_name"]
                and (r["source"] in traces[k]["kept"])==r["source_available"]==r["score_exact_source"]
                and not r["applied"],k)
        anchor_source = next(z["source"] for z in r["positions"] if z["position"]==r["anchor"])
        for m,s in r["scores"].items():
            v = (r["analyses"] or {}).get(m,dict(role="outside",supported=[],links=[]))
            active = v["role"] not in ("outside","defer")
            a = v["links"][0]["anchor"] if active else None
            addr = a["code"]+"/"+str(a["index"]) if a else None
            supported = set(v["supported"])
            correct = bool(supported & set(r["nominal"])) and not (supported & set(r["imperative"])) and addr==r["anchor"]
            require(s["anchor"]==addr and s["proposed"]==active and s["role"]==v["role"]
                    and s["match"]==correct and s["conflict"]==(active and not correct)
                    and s["anchor_source"]==bool(correct and anchor_source in a["keys"]), k)
            if r["source_available"]:
                require(s["source"]==(r["source"] in supported) and s["joint"]==(s["source"] and s["anchor_source"]),k)
            else:
                require(s["source"] is None and s["joint"] is None and r["raw"]=="kapatma"
                        and len(r["nominal"])==len(r["imperative"])==2,k)
    require(result["comparison"]==compare and compare["special"]==controls["special"],"Karşılaştırma")
    require(totals["eligible"]==6 and totals["unavailable"]==2 and totals["missing_roles"]==
            sum(r["scores"]["ortak"]["match"] for r in result["rows"] if not r["source_available"]),"Eksik grup")
    for m in modes:
        for n,group,summary in ((8,result["rows"],totals["stages"][m]),
                (6,[r for r in result["rows"] if r["source_available"]],compare["available"][m]),
                (2,[r for r in result["rows"] if not r["source_available"]],compare["missing"][m])):
            require(summary["total"]==len(group)==n==summary["proposed"]+summary["deferred"]
                    and summary["match"]+summary["conflict"]==summary["proposed"]
                    and all(summary[f]==sum(r["scores"][m][f] is True for r in group)
                            for f in ("name","match","imperative","proposed","conflict","source","anchor_source","joint","unique")),m)
        extra = goal["extra_local"]
        z = traces[extra["modifier"]]["local_review"][m]
        require(all(controls["special"][m][f]==v for f,v in z.items()),m)
        if controls["special"][m]["resolved"]:
            require(z["kind"]=="eylem_adi" and z["anchor"]==extra["nominal_anchor"] and
                    all(set(z[f+"_keys"])<=set(goal["items"][z[f]]["nominal"]) for f in ("head","peer")),m)
    require(controls["previous"]==read(RUN/"kontroller.json") and not controls["applied"]
            and not compare["applied"],"P463")
    for field,items in (("local",goal["keep_local"]),("shared",goal["keep_shared"]),("negative",goal["prior_negative_items"])):
        require(set(controls[field])==set(items) and totals["retained"][field]==sum(controls[field].values()),field)
    for k,q in goal["keep_local"].items():
        z = traces[k]["local_review"]["ortak"]
        require(controls["local"][k]==(z["kind"]=="cekimli" and z["head_keys"]==q["finite_keys"]+q["participle_keys"]
                                       and z["peer_keys"]==q["peer_keys"]),k)
    require(all(traces[k]["shared"]==v for k,v in goal["keep_shared"].items()) and
            all(r["source"] in traces[k]["polarity"]["after"] and r["source"] not in traces[k]["polarity"]["before"]
                for k,r in goal["prior_negative_items"].items()),"Ortak başlar ve olumsuz çekimler")
    ref = read(REF/"result.json")
    orig = {r["code"]:r for r in lines(REF/"izler.jsonl")}
    bank = {r["code"]:r for r in lines(out/"p451_izler.jsonl")}
    require(len(orig)==len(bank)==59 and set(orig)==set(bank) and len(controls["p451"])==49,"P451")
    for c,entry in bank.items():
        for record in entry["traces"]:
            u = orig[c]["units"][record["index"]]
            require(record["start"]==u["start"] and all(set(v["supported"]+v["kept"])<=set(u["keys"])
                    and not v["applied"] for v in record["modes"].values()),c)
    for r in ref["rows"]+ref["controls"]:
        code, q = r["code"],r["question"]
        v = controls["p451"][code]
        choice = next((z["modes"]["ortak"] for z in bank[code]["traces"] if z["start"]==q["start"]),None)
        previous = next((z["modes"]["joint"] for z in orig[code]["traces"] if z["start"]==q["start"]),None)
        expected = q["role"]
        role = choice["role"] if choice else "outside"
        success = expected==role and ("preferred" not in q or bool(choice and q["preferred"] in choice["supported"]))
        require(v["match"]==success and v["role"]==role and v["exact"]==(choice==previous),code)
    refrows = list(controls["p451"].values())
    require(totals["natural"]==sum(r["match"] for r in refrows if not r["design"])
            and totals["commands"]==sum(r["match"] for r in refrows if not r["design"] and r["expected"]=="K08.3")
            and totals["designs"]==sum(r["match"] for r in refrows if r["design"])
            and totals["unchanged"]==sum(r["exact"] for r in refrows),"P451 sayımları")
    for name,size in (("inceleme.tsv",8),("eksik_aday.tsv",2),("koruma.tsv",67)):
        with (out/name).open(encoding="utf-8-sig",newline="") as f:
            table = list(csv.reader(f,delimiter="\t"))
        require(len(table)==size+1 and all(len(r)==len(table[0]) for r in table),name)
    print("P464 makbuzu, sekiz konum, iki eksik kaynak, 1.220 iz ve P451 kontrolleri doğrulandı.")


if __name__ == "__main__":
    out = (HERE / "runs" / (HERE / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent == HERE / "runs", "Koşu yolu")
    audit(out)
