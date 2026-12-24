"""Tamamlanan P472 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p472_yuklem_niteleme.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P472" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","dallar.tsv","p471.tsv",
                "result.json","kontroller.json","karsilastirma.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    def units(folder):
        return {v["address"]:v for doc in lines(folder/"birimler.jsonl") for v in doc["units"]}
    prior,bank = {},{}
    for v in lines(out/"izler.jsonl"):
        dest = prior if v.pop("control_471",False) else bank
        require(v["position"] not in dest,v["position"])
        dest[v["position"]] = v
    text = read(HERE/"girdiler.json")
    docs = list(lines(out/"birimler.jsonl"))
    require(len(docs)==len(text)==45 and {x["code"]:[u["raw"] for u in x["units"]] for x in docs}==text
            and len(set(map(tuple,text.values())))==45 and len(bank)==totals["traces"],"Metinler")
    old = {v["position"]:v for v in lines(RUN/"izler.jsonl") if not v.get("control_470")}
    require(len(prior)==525 and old.keys()==prior.keys(),"P471 birimleri")
    for group,folder in ((bank,out),(prior,RUN)):
        data = units(folder)
        require(group.keys()==data.keys() and not set(ctrl["excluded"])&data.keys(),"Birimler")
        for k,v in group.items():
            require(v["kept"]==data[k]["keys"] and v["raw"]==data[k]["raw"] and not v["applied"]
                    and set(v["supported"])<=set(v["kept"]),k)
            if group is prior:
                if v!=old[k]:
                    h = v["missing_head"]
                    require(not v["branch"] and not v["supported"] and not data[h]["keys"]
                            and data[h]["complete"] and v["partial_anchors"][-1]==h
                            and all(j in data and j.split("/")[0]==k.split("/")[0] for j in v["partial_anchors"]),k)
                continue
            if not v["branch"]:
                require(not v["supported"] and not v["anchor"],k)
                continue
            require(v["branch"] in goal["branches"]+["K16.2"] and v["anchor"] and v["supported"]
                    and bool(v["owner"])==(v["branch"]=="K16.3"),k)
            for name in ("anchor","owner"):
                a = v[name]
                if a:
                    require(a.split("/")[0]==k.split("/")[0] and v[name+"_keys"]
                            and set(v[name+"_keys"])<=set(data[a]["keys"]),a)
    main,others = result["rows"],result["controls"]
    require(len(main)==totals["targets"]==34 and len(others)==15 and others==ctrl["rows"]
            and set(goal["items"])=={r["position"] for r in main+others}
            and len(ctrl["excluded"])==55 and ctrl["excluded"]==goal["excluded"],"Gruplar")
    for r in main+others:
        k = r["position"]
        v = bank[k]
        require(all(r[f]==val for f,val in goal["items"][k].items()) and r["found"]==v["branch"]
                and r["paths"]==v["supported"] and r["found_anchor"]==v["anchor"]
                and r["found_owner"]==v["owner"] and r["found_kind"]==v["kind"],k)
        role = bool(r["branch"] and r["branch"]==v["branch"])
        linked = role and r["anchor"]==v["anchor"]
        hit = linked and r["kind"]==v["kind"] and r["owner"]==v["owner"]
        exists = r["preferred"] in v["kept"]
        same = hit and r["anchor_source"] in v["anchor_keys"] and (
            not r["owner"] or r["owner_source"] in v["owner_keys"])
        require(r["match"]==hit and r["role"]==role and r["linked"]==linked and r["eligible"]==exists
                and r["preferred_pair"]==((hit and r["preferred"] in v["supported"]) if exists else None)
                and r["anchor_source_pair"]==same and r["source_pair"]==(hit and r["source"] in v["supported"]),k)
    def verify_count(arr,counts):
        require(counts["total"]==len(arr)==counts["deferred"]+counts["proposed"],"Payda")
        for f in set(counts)-{"total","deferred"}:
            require(counts[f]==sum(r[f] is True for r in arr),f)
    verify_count(main,totals["main"])
    for b in goal["branches"]:
        verify_count([r for r in main if r["branch"]==b],totals["branches"][b])
    future = [v for v in others if v["group"]=="K16.2"]
    verify_count(future,totals["k162"])
    verify_count([r for r in future if r["p445"]],totals["p445"])
    require(len(future)==9 and totals["p445"]["total"]==4 and totals["false_positives"]==sum(
                r["proposed"] for r in others if r["group"]=="karşı")
            and cmp["extra"]=={k:v for k,v in bank.items() if k not in goal["items"] and v["branch"]}
            and totals["extra"]==len(cmp["extra"]),"Kapsam")
    past = read(RUN/"result.json")
    refs = {v["position"]:v for v in past["rows"]+past["controls"]}
    rows = {v["position"]:v for v in cmp["previous"]["rows"]}
    require(refs.keys()==rows.keys() and len(rows)==34,"P471 konumları")
    for k,z in rows.items():
        r,v = refs[k],prior[k]
        hit = bool(r["branch"] and all(r[f]==v[f] for f in ("branch","kind","anchors")))
        require(z["match"]==hit and z["same"]==(v==old[k]) and z["prior"]==r["match"]
                and z["found"]==v["branch"] and z["group"]==r["group"]
                and z["partial"]==(bool(r["anchors"]) and v.get("partial_anchors")==r["anchors"]),k)
    stats = totals["previous"]
    keep,retry = goal["preserve_471"],goal["recheck_471"]
    require(stats==cmp["previous"]["counts"] and stats["kept"]==sum(rows[k]["match"] for k in keep)
            and stats["fixed"]==sum(rows[k]["match"] for k in retry)
            and stats["matched"]==stats["kept"]+stats["fixed"]
            and stats["partial"]==sum(rows[k]["partial"] for k in keep+retry)
            and set(stats["lost"])=={k for k in keep if not rows[k]["match"]}
            and stats["controls_same"]==sum(rows[k]["same"] for k in goal["prior_controls"])
            and set(stats["extra_changed"])=={k for k in prior if k not in refs and prior[k]!=old[k]},"P471")
    for name,n in (("inceleme.tsv",34),("kontroller.tsv",15),("dallar.tsv",4),("p471.tsv",34)):
        with (out/name).open(encoding="utf-8-sig",newline="") as f:
            table = list(csv.reader(f,delimiter="\t"))
        require(len(table)==n+1 and all(len(v)==len(table[0]) for v in table),name)
    print("P472 makbuzu, 34 ana, 15 ayrı kontrol ve P471 kayıtları doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
