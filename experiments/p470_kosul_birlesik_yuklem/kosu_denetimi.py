"""Tamamlanan P470 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p470_kosul_birlesik_yuklem.hazirla import (
    A1, HERE, ROOT, RUN, EARLIER, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P470" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","dallar.tsv","p469.tsv",
                "result.json","kontroller.json","karsilastirma.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    def units(folder):
        return {v["address"]:v for doc in lines(folder/"birimler.jsonl") for v in doc["units"]}
    def collect(folder):
        groups = {470:{},469:{},468:{}}
        for v in lines(folder/"izler.jsonl"):
            n = (469 if v.pop("control_469",False) else 468 if v.pop("control_468",False)
                 else 470 if folder==out else 469)
            k = v["position"]
            require(k not in groups[n],k)
            groups[n][k] = v
        return groups
    bank = collect(out)
    prior = collect(RUN)
    text = read(HERE/"girdiler.json")
    docs = list(lines(out/"birimler.jsonl"))
    require(len(docs)==len(text)==50 and {x["code"]:[u["raw"] for u in x["units"]] for x in docs}==text
            and len(set(map(tuple,text.values())))==50 and len(bank[470])==totals["traces"],"Metinler")
    for n,folder,count in ((470,out,totals["traces"]),(469,RUN,399),(468,EARLIER,2768)):
        data = units(folder)
        require(len(bank[n])==count and bank[n].keys()==data.keys() and not set(ctrl["excluded"])&data.keys(),n)
        if n!=470:
            require(prior[n].keys()==data.keys(),n)
        for k,v in bank[n].items():
            require(v["kept"]==data[k]["keys"] and v["raw"]==data[k]["raw"] and not v["applied"]
                    and set(v["supported"])<=set(v["kept"]),k)
            if v["branch"]:
                require(v["anchor"] and v["anchor_keys"],k)
                for name in ("anchor","event","secondary"):
                    a = v.get(name)
                    if a:
                        require(a.split("/")[0]==k.split("/")[0] and v[name+"_keys"] and
                                set(v[name+"_keys"])<=set(data[a]["keys"]),a)
                if n==470:
                    require(v["branch"] in goal["branches"] and
                            (not v["supported"] if v["branch"]=="K10.1" else bool(v["supported"])),k)
    main,others = result["rows"],result["controls"]
    require(len(main)==totals["targets"]==44 and len(others)==6 and others==ctrl["rows"]
            and set(goal["items"])=={r["position"] for r in main+others}
            and len(ctrl["excluded"])==55 and ctrl["excluded"]==goal["excluded"],"Gruplar")
    for r in main+others:
        k = r["position"]
        v = bank[470][k]
        require(all(r[f]==val for f,val in goal["items"][k].items()) and r["found"]==v["branch"]
                and r["paths"]==v["supported"] and r["found_anchor"]==v["anchor"]
                and r["found_secondary"]==v["secondary"] and r["found_person"]==v["person"],k)
        role = bool(r["branch"] and r["branch"]==v["branch"])
        linked = role and r["anchor"]==v["anchor"]
        hit = (linked and r["person"]==v["person"] and r["secondary"]==v["secondary"] and
               (r["branch"]=="K13.5" or r["kind"]==v["kind"]))
        exists = r["preferred"] in v["kept"]
        require(r["match"]==hit and r["role"]==role and r["linked"]==linked and r["eligible"]==exists
                and r["preferred_pair"]==((hit and r["preferred"] in v["supported"]) if exists else None)
                and r["anchor_source_pair"]==(hit and r["anchor_source"] in v["anchor_keys"]),k)
    def verify_count(arr,counts):
        require(counts["total"]==len(arr)==counts["deferred"]+counts["proposed"],"Payda")
        for f in set(counts)-{"total","deferred"}:
            require(counts[f]==sum(r[f] is True for r in arr),f)
    verify_count(main,totals["main"])
    for b in goal["branches"]:
        verify_count([r for r in main if r["branch"]==b],totals["branches"][b])
    require(totals["main"]["physical"]==34 and totals["false_positives"]==sum(r["proposed"] for r in others)
            and cmp["extra"]=={k:v for k,v in bank[470].items() if k not in goal["items"] and v["branch"]}
            and totals["extra"]==len(cmp["extra"]),"Kapsam")
    require(totals["previous"]==cmp["previous"]["counts"],"Geçmiş sayımları")
    prev = read(RUN/"result.json")
    base = {v["position"]:v["match"] for v in prev["comparison"]["previous"]["rows"]}
    for n,history,start in ((469,prev,20),(468,read(EARLIER/"result.json"),79)):
        refs = {v["position"]:v for v in history["rows"]+history["controls"]}
        rows = {v["position"]:v for v in cmp["previous"]["rows"] if v["phase"]==n}
        require(refs.keys()==rows.keys(),n)
        for k,r in refs.items():
            z = rows[k]
            v = bank[n][k]
            a = prior[n][k]
            hit = bool(r["branch"] and v["branch"]==r["branch"] and r["anchor"]==v["anchor"])
            if n==469:
                hit = hit and v["event"] in r["events"]
                source = hit and goal["event_sources"][k][v["event"]] in v["event_keys"]
            else:
                src = goal["regression_sources"].get(k)
                source = (hit and src in v["anchor_keys"]) if src else None
            require(z["match"]==hit and z["source_pair"]==source and z["same"]==(v==a)
                    and z["prior"]==(r["match"] if n==469 else base[k]) and z["main"]==(r["group"]=="ana"),k)
        group = [v for v in rows.values() if v["main"]]
        stats = totals["previous"][str(n)]
        require(stats["prior"]==start==sum(v["prior"] for v in group) and stats["total"]==len(group)
                and stats["matched"]==sum(v["match"] for v in group)==stats["kept"]+stats["fixed"]
                and set(stats["lost"])=={v["position"] for v in group if v["prior"] and not v["match"]}
                and stats["source_pair"]==sum(v["source_pair"] is True for v in group)
                and stats["source_total"]==(22 if n==469 else 2)
                and stats["controls_same"]==sum(v["same"] for v in rows.values() if not v["main"])
                and set(stats["extra_changed"])=={k for k in bank[n] if k not in refs and prior[n][k]!=bank[n][k]},n)
    for name,n in (("inceleme.tsv",44),("kontroller.tsv",6),("dallar.tsv",4),("p469.tsv",177)):
        with (out/name).open(encoding="utf-8-sig",newline="") as f:
            table = list(csv.reader(f,delimiter="\t"))
        require(len(table)==n+1 and all(len(v)==len(table[0]) for v in table),name)
    print("P470 makbuzu, 44 hedef, altı kontrol ve P468–P469 kayıtları doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
