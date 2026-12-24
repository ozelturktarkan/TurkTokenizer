"""Tamamlanan P469 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p469_madan_zaman_kosul.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P469" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","dallar.tsv","p468.tsv",
                "result.json","kontroller.json","karsilastirma.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    docs = list(lines(out/"birimler.jsonl"))
    text = read(HERE/"girdiler.json")
    units = {u["address"]:u for x in docs for u in x["units"]}
    traces = list(lines(out/"izler.jsonl"))
    prior,bank = {},{}
    for v in traces:
        (prior if v.pop("control_468",False) else bank)[v["position"]] = v
    old = {v["position"]:v for v in lines(RUN/"izler.jsonl") if not v.get("control_467")}
    require(len(docs)==len(text)==24 and {x["code"]:[u["raw"] for u in x["units"]] for x in docs}==text
            and len(bank)==totals["traces"]==len(traces)-2768 and set(bank)==set(units)
            and prior.keys()==old.keys() and len(old)==2768,"Metinler")
    for k,v in bank.items():
        require(v["kept"]==units[k]["keys"] and v["raw"]==units[k]["raw"] and not v["applied"]
                and set(v["supported"])<=set(v["kept"]),k)
        if v["branch"]:
            anchor = v["anchor"]
            require(v["branch"] in goal["branches"]+["K13.5"] and anchor.split("/")[0]==k.split("/")[0]
                    and v["event"].split("/")[0]==k.split("/")[0] and v["event_keys"]
                    and set(v["event_keys"])<=set(units[v["event"]]["keys"])
                    and v["anchor_keys"] and set(v["anchor_keys"])<=set(units[anchor]["keys"]),k)
    for k,v in prior.items():
        require(not v["applied"] and v["kept"]==old[k]["kept"] and set(v["supported"])<=set(v["kept"])
                and (v==old[k] or (old[k]["branch"] in (None,"K12.1") and v["branch"]=="K12.1")),k)
    main,others = result["rows"],result["controls"]
    require(len(main)==totals["targets"]==22 and len(others)==2 and others==ctrl["rows"]
            and set(goal["items"])=={r["position"] for r in main+others}
            and not set(ctrl["excluded"]).intersection(bank),"Gruplar")
    distinct = {}
    for r in main+others:
        k = r["position"]
        v = bank[k]
        require(all(r[f]==val for f,val in goal["items"][k].items()) and r["found"]==v["branch"]
                and r["paths"]==v["supported"] and r["found_anchor"]==v["anchor"],k)
        role = bool(r["branch"] and r["branch"]==v["branch"])
        local = role and r["anchor"]==v["anchor"]
        hit = local and v["event"] in r["events"]
        exists = r["preferred"] in v["kept"]
        require(r["found_event"]==v["event"] and r["local"]==local and r["match"]==hit and r["role"]==role and r["eligible"]==exists and r["preferred_pair"]==
                ((hit and r["preferred"] in v["supported"]) if exists else None),k)
        if r["group"]=="ana":
            distinct.setdefault((tuple(text[r["code"]]),r["index"]),r)
    def verify_count(arr, counts):
        require(counts["total"]==len(arr)==counts["deferred"]+counts["proposed"],"Payda")
        for f in set(counts)-{"total","deferred"}:
            require(counts[f]==sum(r[f] is True for r in arr),f)
    verify_count(main,totals["main"])
    verify_count(list(distinct.values()),totals["distinct"])
    require(len(distinct)==22 and len(totals["branches"])==4 and totals["extra"]==len(cmp["extra"]),"Tekrarlar")
    for b in goal["branches"]:
        verify_count([r for r in main if r["branch"]==b],totals["branches"][b])
    verify_count(others,totals["control"])
    require(cmp["extra"]=={k:v for k,v in bank.items() if k not in goal["items"] and v["branch"]},"Ek öneriler")
    prior_results = read(RUN/"result.json")
    refs = {v["position"]:v for v in prior_results["rows"]+prior_results["controls"]}
    rows = {v["position"]:v for v in cmp["previous"]["rows"]}
    require(len(rows)==153 and rows.keys()==refs.keys(),"P468 kayıtları")
    previous_units = {u["address"]:u for x in lines(RUN/"birimler.jsonl") for u in x["units"]}
    for k,z in prior.items():
        if old[k]!=z:
            a = z["anchor"]
            require(z["anchor_keys"] and set(z["anchor_keys"])<=set(previous_units[a]["keys"]) and
                    a.split("/")[0]==k.split("/")[0] and z["supported"],k)
    for k,v in rows.items():
        r,z = refs[k],prior[k]
        hit = bool(r["branch"] and r["branch"]==z["branch"] and r["anchor"]==z["anchor"])
        require(v["match"]==hit and v["same"]==(z==old[k]) and v["after"]==z["anchor"]
                and v["before"]==old[k]["anchor"] and v["supported"]==(hit and bool(z["supported"]))
                and v["preferred_pair"]==(hit and r["preferred"] in z["supported"]),k)
    pr = totals["previous"]
    keep = goal["preserve_468"]
    check = goal["recheck_468"]
    require(pr==cmp["previous"]["counts"] and pr["kept"]==sum(rows[k]["match"] for k in keep)
            and pr["unchanged"]==sum(rows[k]["same"] for k in keep)
            and pr["fixed"]==sum(rows[k]["match"] for k in check if refs[k]["conflict"])
            and pr["resolved"]==sum(rows[k]["match"] for k in check if not refs[k]["proposed"])
            and pr["matched"]==pr["kept"]+pr["fixed"]+pr["resolved"]
            and pr["controls_same"]==int(rows[goal["prior_control"]]["same"])
            and set(pr["regressions"])=={k for k in keep if not rows[k]["match"]}
            and set(pr["extra_changed"])=={k for k in prior if k not in refs and prior[k]!=old[k]},"P468 sayımları")
    for name,n in (("inceleme.tsv",22),("kontroller.tsv",2),("dallar.tsv",4),("p468.tsv",153)):
        with (out/name).open(encoding="utf-8-sig",newline="") as f:
            table = list(csv.reader(f,delimiter="\t"))
        require(len(table)==n+1 and all(len(v)==len(table[0]) for v in table),name)
    print("P469 makbuzu, 22 hedef, iki kalıp ve P468 kayıtları doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
