"""Tamamlanan P471 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p471_derece_kapsam.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P471" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","dallar.tsv","p470.tsv",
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
        dest = prior if v.pop("control_470",False) else bank
        require(v["position"] not in dest,v["position"])
        dest[v["position"]] = v
    text = read(HERE/"girdiler.json")
    docs = list(lines(out/"birimler.jsonl"))
    require(len(docs)==len(text)==34 and {x["code"]:[u["raw"] for u in x["units"]] for x in docs}==text
            and len(set(map(tuple,text.values())))==34 and len(bank)==totals["traces"],"Metinler")
    old = {v["position"]:v for v in lines(RUN/"izler.jsonl")
           if not v.get("control_468") and not v.get("control_469")}
    require(len(prior)==717 and old.keys()==prior.keys(),"P470 birimleri")
    for group,folder in ((bank,out),(prior,RUN)):
        data = units(folder)
        require(group.keys()==data.keys() and not set(ctrl["excluded"])&data.keys(),"Birimler")
        for k,v in group.items():
            require(v["kept"]==data[k]["keys"] and v["raw"]==data[k]["raw"] and not v["applied"]
                    and set(v["supported"])<=set(v["kept"]),k)
            if not v["branch"]:
                require(not v["supported"],k)
                continue
            if group is bank:
                b = v["branch"]
                require(b in goal["branches"] and len(v["anchors"])==len(v["anchor_keys"])>0,k)
                require(bool(v["supported"])==(b in ("K01.2","K15.4")),k)
                pairs = list(zip(v["anchors"],v["anchor_keys"]))
            else:
                pairs = [(v["anchor"],v["anchor_keys"])]
                if v["secondary"]:
                    pairs.append((v["secondary"],v["secondary_keys"]))
            for a,keys in pairs:
                require(a.split("/")[0]==k.split("/")[0] and keys and set(keys)<=set(data[a]["keys"]),k)
    main,others = result["rows"],result["controls"]
    require(len(main)==totals["targets"]==27 and len(others)==7 and others==ctrl["rows"]
            and set(goal["items"])=={r["position"] for r in main+others}
            and len(ctrl["excluded"])==55 and ctrl["excluded"]==goal["excluded"],"Gruplar")
    for r in main+others:
        k = r["position"]
        v = bank[k]
        require(all(r[f]==val for f,val in goal["items"][k].items()) and r["found"]==v["branch"]
                and r["paths"]==v["supported"] and r["found_anchors"]==v["anchors"]
                and r["found_kind"]==v["kind"],k)
        role = bool(r["branch"] and r["branch"]==v["branch"])
        linked = role and r["anchors"]==v["anchors"]
        hit = linked and r["kind"]==v["kind"]
        exists = r["preferred"] in v["kept"]
        sources = r["anchor_sources"]
        same = (hit and all(x in keys for x,keys in zip(sources,v["anchor_keys"]))) if sources and all(sources) else None
        require(r["match"]==hit and r["role"]==role and r["linked"]==linked and r["eligible"]==exists
                and r["preferred_pair"]==((hit and r["preferred"] in v["supported"]) if exists else None)
                and r["anchor_source_pair"]==same,k)
    def verify_count(arr,counts):
        require(counts["total"]==len(arr)==counts["deferred"]+counts["proposed"],"Payda")
        for f in set(counts)-{"total","deferred"}:
            require(counts[f]==sum(r[f] is True for r in arr),f)
    verify_count(main,totals["main"])
    for b in goal["branches"]:
        verify_count([r for r in main if r["branch"]==b],totals["branches"][b])
    calib = [v for v in others if v["group"]=="CALIB"]
    verify_count(calib,totals["calib"])
    require(len(calib)==2 and all(v["group"]=="ana" and v["train_role"]!="CALIB" for v in main)
            and totals["main"]["physical"]==19 and totals["false_positives"]==sum(
                r["proposed"] for r in others if r["group"]=="karşı")
            and cmp["extra"]=={k:v for k,v in bank.items() if k not in goal["items"] and v["branch"]}
            and totals["extra"]==len(cmp["extra"]),"Kapsam")
    past = read(RUN/"result.json")
    refs = {v["position"]:v for v in past["rows"]+past["controls"]}
    rows = {v["position"]:v for v in cmp["previous"]["rows"]}
    require(refs.keys()==rows.keys() and len(rows)==50,"P470 konumları")
    for k,z in rows.items():
        r,v = refs[k],prior[k]
        hit = bool(r["branch"] and r["branch"]==v["branch"] and r["anchor"]==v["anchor"]
                   and r["person"]==v["person"] and r["secondary"]==v["secondary"]
                   and (r["branch"]=="K13.5" or r["kind"]==v["kind"]))
        require(z["match"]==hit and z["same"]==(v==old[k]) and z["prior"]==r["match"]
                and z["found"]==v["branch"] and z["group"]==r["group"],k)
    for k,src in goal["extra_sources"].items():
        v = cmp["previous"]["extra"][k]
        require(v["source"]==src and v["before"]==old[k] and v["after"]==prior[k],k)
    stats = totals["previous"]
    keep,retry = goal["preserve_470"],goal["recheck_470"]
    require(stats==cmp["previous"]["counts"] and stats["kept"]==sum(rows[k]["match"] for k in keep)
            and stats["fixed"]==sum(rows[k]["match"] for k in retry)
            and stats["matched"]==stats["kept"]+stats["fixed"]
            and set(stats["lost"])=={k for k in keep if not rows[k]["match"]}
            and stats["controls_same"]==sum(rows[k]["same"] for k in goal["prior_controls"])
            and stats["controls_proposed"]==sum(bool(rows[k]["found"]) for k in goal["prior_controls"])
            and set(stats["extra_changed"])=={k for k in prior if k not in refs and prior[k]!=old[k]},"P470")
    for name,n in (("inceleme.tsv",27),("kontroller.tsv",7),("dallar.tsv",4),("p470.tsv",50)):
        with (out/name).open(encoding="utf-8-sig",newline="") as f:
            table = list(csv.reader(f,delimiter="\t"))
        require(len(table)==n+1 and all(len(v)==len(table[0]) for v in table),name)
    print("P471 makbuzu, 27 ana, yedi ayrı kontrol ve P470 kayıtları doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
