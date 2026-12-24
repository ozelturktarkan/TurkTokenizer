"""P465 dosya ve sayım denetimi. Karar işlevini ve yapay sınamaları çağırmaz."""
import csv
from pathlib import Path
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.p465_eylem_adi_tamlama.hazirla import (
    HERE, ROOT, RUN, A1, SPLIT, REF, BASE, read, lines, require, digest,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    tag = digest(HERE/"preparation.json")
    rc, marker = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    controls = read(out/"kontroller.json")
    compare = read(out/"karsilastirma.json")
    goal = read(HERE/"hedefler.json")
    require(rc["phase"]==prep["phase"]==result["phase"]=="P465" and
            rc["split"]==prep["split"]==SPLIT and rc["a1_contract_id"]==prep["a1_contract_id"]==A1 and
            rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name and
            result["control_run"]==REF.name and rc["checkpoint"]==digest(out/"tarama.json") and
            tag==rc["preparation"]==marker["preparation"]==read(out/"run.json")["preparation"] and
            marker["trace_sha256"]==digest(out/"izler.jsonl") and
            marker["control_sha256"]==digest(out/"p451_izler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for n,h in prep[group].items():
            f = (ROOT/n).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,n)
    names = {"izler.jsonl","inceleme.tsv","karsilastirma.tsv","koruma.tsv","p451_izler.jsonl",
             "karsilastirma.json","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==names and all(digest(out/n)==h for n,h in rc["outputs"].items()), "Çıktılar")
    require(not any(v[f] for v in (prep,rc,result) for f in
            ("production_changed","applied","training_applied","calibration_applied","sealed_test_used"))
            and not result["relation_gold"] and not result["independent_evaluation"], "Kapsam")
    tests = result["checks"]
    totals = result["totals"]
    require(tests==controls["checks"]==marker["checks"] and
            len(tests)==len(set(tests))==rc["checks"]==prep["inventory"]["checks"] and
            totals==compare["totals"]==rc["split_counts"] and compare==result["comparison"], "Sayaçlar")
    prev = {r["position"]:r for r in lines(RUN/"izler.jsonl")}
    units = {u["address"]:u for r in lines(BASE) for u in r["units"]}
    seq = list(lines(out/"izler.jsonl"))
    bank = {v["position"]:v for v in seq}
    require(len(seq)==len(bank)==len(prev)==totals["traces"]==1220 and prev.keys()==bank.keys(), "İzler")
    for k,v in bank.items():
        require({f:v[f] for f in prev[k]}==prev[k] and not v["applied"] and v["kept"]==units[k]["keys"],k)
        modes = v["compound"]
        require(bool(modes)==bool(v["action_name"]),k)
        if not modes:
            continue
        q = v["action_name"]["ortak"]
        require(modes["p464"]["supported"]==q["supported"] and modes["p464"]["role"]==q["role"]
                and set(modes)=={"p464","yalin","ek_fiil","ortak"},k)
        for x in modes.values():
            require(not x["applied"] and set(x["supported"])<=set(v["kept"]), k)
            if x["anchor"]:
                require(set(x["heads"])<=set(units[x["anchor"]]["keys"]), k)
            for path in x["alternatives"]:
                require(path["anchor"]==x["anchor"] and path["keys"] and path["heads"]
                        and set(path["keys"])<=set(units[path["position"]]["keys"])
                        and set(path["heads"])<=set(x["heads"]), k)
            if x["peer"]:
                peer = x["peer"]
                require(x["scope_open"] and set(peer["outer_keys"])<=set(units[peer["outer"]]["keys"]),k)
    require(len(goal["items"])==totals["targets"]==5 and len(goal["comparison"])==totals["comparison"]==36
            and not set(goal["items"]).intersection(goal["comparison"]), "5 + 36")
    for field, targets, section in (("rows","items","stages"),("side","comparison","controls")):
        rows = result[field]
        require([r["position"] for r in rows]==list(goal[targets]),field)
        for r in rows:
            k = r["position"]
            require(r["analyses"]==bank[k]["compound"] and all(r[f]==z for f,z in goal[targets][k].items()),k)
            require((r["source"] in bank[k]["kept"])==r["source_available"]==(k not in goal["source_unavailable"]),k)
            for m,v in r["analyses"].items():
                s = r["scores"][m]
                valid = v["role"] in ("K08.1","K08.2") and v["anchor"]==r["anchor"] and bool(v["supported"]) and not s["imperative"]
                require(s["match"]==valid and s["count"]==len(v["supported"]) and s["head_count"]==len(v["heads"])
                        and s["head"]==(valid and r["anchor_source"] in v["heads"]),k)
                if r["source_available"]:
                    paths = v["alternatives"]
                    pair = any(p["position"]==k and r["source"] in p["keys"] and
                               r["anchor_source"] in p["heads"] for p in paths) if paths else (
                               r["source"] in v["supported"] and r["anchor_source"] in v["heads"])
                    require(s["joint"]==(valid and pair) and s["source"]==(r["source"] in v["supported"]), k)
                else:
                    require(s["source"] is None and s["joint"] is None, k)
        for mode,v in totals[section].items():
            scores = [r["scores"][mode] for r in rows]
            require(v["total"]==len(scores)==v["deferred"]+v["proposed"] and
                    v["eligible"]==sum(s["source"] is not None for s in scores) and
                    v["eligible"]==(5 if field=="rows" else 34),mode)
            for f in set(v)-{"total","deferred","eligible"}:
                require(v[f]==sum(s[f] is True for s in scores), (mode,f))
    require(compare["lost"]==[r["position"] for r in result["side"] if not r["scores"]["ortak"]["preserved"]]
            and totals["extra"]==len(controls["extra"]) and totals["special"]==controls["special"], "Farklar")
    for f,n in (("local",5),("negative",6),("shared",7),("about",4)):
        require(len(controls[f])==n and totals["retained"][f]==sum(controls[f].values()),f)
    old451 = {r["code"]:r["traces"] for r in lines(RUN/"p451_izler.jsonl")}
    new451 = {r["code"]:r["traces"] for r in lines(out/"p451_izler.jsonl")}
    require(old451.keys()==new451.keys() and len(new451)==59 and len(controls["p451"])==49,"P451")
    for code,entry in controls["p451"].items():
        v = next((t["modes"] for t in new451[code] if t["start"]==entry["start"]),None)
        require(entry["role"]==(v["ortak"]["role"] if v else "outside") and
                entry["exact"]==(not v or v["ortak"]==v["p464"]),code)
    ref = list(controls["p451"].values())
    require(totals["natural"]==sum(v["match"] for v in ref if not v["design"]) and
            totals["designs"]==sum(v["match"] for v in ref if v["design"]) and
            totals["commands"]==sum(v["match"] for v in ref if not v["design"] and v["expected"]=="K08.3")
            and totals["unchanged"]==sum(v["exact"] for v in ref), "P451 sayımları")
    for name,size in (("inceleme.tsv",5),("karsilastirma.tsv",36),("koruma.tsv",72)):
        with (out/name).open(encoding="utf-8-sig",newline="") as f:
            table = list(csv.reader(f,delimiter="\t"))
        require(len(table)==size+1 and all(len(v)==len(table[0]) for v in table),name)
    print("P465 makbuzu, 5 hedef, 36 karşılaştırma, 1.220 iz ve P451 kontrolleri doğrulandı.")


if __name__=="__main__":
    dest = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(dest.parent==HERE/"runs","Koşu yolu")
    audit(dest)
