"""Tamamlanan P473 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p473_gecmis_ve_cati.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P473" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","dallar.tsv","p472.tsv",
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
        dest = prior if v.pop("control_472",False) else bank
        require(v["position"] not in dest,v["position"])
        dest[v["position"]] = v
    text = read(HERE/"girdiler.json")
    docs = list(lines(out/"birimler.jsonl"))
    require(len(docs)==len(text)==40 and {x["code"]:[u["raw"] for u in x["units"]] for x in docs}==text
            and len(set(map(tuple,text.values())))==40 and len(bank)==totals["traces"],"Metinler")
    old = {v["position"]:v for v in lines(RUN/"izler.jsonl") if not v.get("control_471")}
    require(len(prior)==723 and old.keys()==prior.keys(),"P472 birimleri")
    for group,folder in ((bank,out),(prior,RUN)):
        data = units(folder)
        require(group.keys()==data.keys() and not set(ctrl["excluded"])&data.keys(),"Birimler")
        for k,v in group.items():
            require(v["kept"]==data[k]["keys"] and v["raw"]==data[k]["raw"] and not v["applied"]
                    and set(v["supported"])<=set(v["kept"]),k)
            if group is prior:
                if v.get("partial_owner"):
                    h = v["partial_owner"]
                    require(not v["branch"] and not v["supported"] and not data[h]["keys"]
                            and data[h]["complete"] and v["partial_anchor"] in data
                            and v["partial_anchor"].split("/")[0]==k.split("/")[0]==h.split("/")[0],k)
                if v["branch"]:
                    require(v["anchor"] and v["supported"],k)
                    for name in ("anchor","owner"):
                        a = v[name]
                        if a:
                            require(a.split("/")[0]==k.split("/")[0] and v[name+"_keys"]
                                    and set(v[name+"_keys"])<=set(data[a]["keys"]),a)
                else:
                    require(not v["supported"],k)
                continue
            require(set(v["past_keys"])<=set(v["kept"]) and (v["past"] or not v["past_keys"]),k)
            require(v["branch"] in goal["branches"] or
                    (v["branch"] is None and not v["supported"] and not v["anchor"] and not v["actor"]),k)
            missing = []
            for a in (v["anchor"],v["actor"]):
                if a:
                    require(a in data and a.split("/")[0]==k.split("/")[0] and data[k]["group"]==data[a]["group"],a)
                    if not (data[a]["keys"] and data[a]["word"] and data[a]["complete"] and data[a]["group"] is not None):
                        missing.append(a)
            require(missing==v["missing_links"],k)
    main,others = result["rows"],result["controls"]
    require(len(main)==totals["targets"]==30 and len(others)==10 and others==ctrl["rows"]
            and set(goal["items"])=={r["position"] for r in main+others}
            and len(ctrl["excluded"])==55 and ctrl["excluded"]==goal["excluded"],"Gruplar")
    for r in main+others:
        k = r["position"]
        v = bank[k]
        require(all(r[f]==val for f,val in goal["items"][k].items()) and r["found"]==v["branch"]
                and r["paths"]==v["supported"] and r["missing_links"]==v["missing_links"]
                and all(r["found_"+f]==v[f] for f in ("anchor","actor","person","kind")),k)
        role = bool(r["branch"] and r["branch"]==v["branch"])
        linked = role and r["anchor"]==v["anchor"]
        hit = linked and all(r[f]==v[f] for f in ("actor","person","kind"))
        exists = r["preferred"] in v["kept"]
        pair = r["past"] and r["preferred"] in v["past_keys"]
        require(r["match"]==hit and r["role"]==role and r["linked"]==linked and r["eligible"]==exists
                and r["preferred_pair"]==((hit and r["preferred"] in v["supported"]) if exists else None)
                and r["source_pair"]==(hit and r["source"] in v["supported"]) and r["past_found"]==v["past"]
                and r["joint"]==(hit and pair and r["preferred"] in v["supported"]) and r["past_pair"]==pair
                and r["links_available"]==(hit and not v["missing_links"]) and r["proposed"]==bool(v["branch"])
                and r["unique"]==(hit and len(v["supported"])==1) and r["supported"]==(hit and bool(v["supported"])),k)
    def verify_count(arr,counts):
        require(counts["total"]==len(arr)==counts["deferred"]+counts["proposed"],"Payda")
        for f in set(counts)-{"total","deferred"}:
            require(counts[f]==sum(r[f] is True for r in arr),f)
    verify_count(main,totals["main"])
    for b in goal["branches"]:
        verify_count([r for r in main if r["branch"]==b],totals["branches"][b])
    verify_count([r for r in main if r["past"]],totals["past"])
    verify_count([r for r in main if r["past"] and r["branch"]!="K09.4"],totals["overlap"])
    require(totals["past"]["total"]==21 and totals["overlap"]["total"]==15
            and totals["false_positives"]==sum(r["proposed"] or r["past_found"] for r in others)
            and totals["unexpected_past"]==sum(r["past_found"] and not r["past"] for r in main)
            and cmp["extra"]=={k:v for k,v in bank.items() if k not in goal["items"] and (v["branch"] or v["past"])}
            and totals["extra"]==len(cmp["extra"]),"Kapsam")
    past = read(RUN/"result.json")
    refs = {v["position"]:v for v in past["rows"]+past["controls"]}
    rows = {v["position"]:v for v in cmp["previous"]["rows"]}
    require(refs.keys()==rows.keys() and len(rows)==49,"P472 konumları")
    for k,z in rows.items():
        r,v = refs[k],prior[k]
        hit = bool(r["branch"] and all(r[f]==v[f] for f in ("branch","kind","anchor","owner")))
        partial = bool(r["owner"] and r["owner"]==v.get("partial_owner") and r["anchor"]==v.get("partial_anchor"))
        require(z["match"]==hit and z["same"]==(v==old[k]) and z["prior"]==r["match"]
                and z["found"]==v["branch"] and z["group"]==r["group"] and z["partial"]==partial,k)
    stats = totals["previous"]
    keep,retry = goal["preserve_472"],goal["recheck_472"]
    future = [r for r in rows.values() if r["group"]=="K16.2"]
    require(stats==cmp["previous"]["counts"] and stats["kept"]==sum(rows[k]["match"] for k in keep)
            and stats["fixed"]==sum(rows[k]["match"] for k in retry) and len(future)==9
            and stats["matched"]==stats["kept"]+stats["fixed"]
            and stats["partial"]==sum(rows[k]["partial"] for k in keep+retry)
            and set(stats["lost"])=={k for k in keep if not rows[k]["match"]}
            and stats["future"]==sum(r["match"] for r in future)
            and stats["future_kept"]==sum(r["match"] and r["prior"] for r in future)
            and stats["negative_proposed"]==sum(bool(r["found"]) for r in rows.values() if r["group"]=="karşı")
            and stats["extra_after"]==sum(bool(v["branch"]) for k,v in prior.items() if k not in refs)
            and set(stats["extra_changed"])=={k for k in prior if k not in refs and prior[k]!=old[k]},"P472")
    for name,n in (("inceleme.tsv",30),("kontroller.tsv",10),("dallar.tsv",4),("p472.tsv",49)):
        with (out/name).open(encoding="utf-8-sig",newline="") as f:
            table = list(csv.reader(f,delimiter="\t"))
        require(len(table)==n+1 and all(len(v)==len(table[0]) for v in table),name)
    print("P473 makbuzu, 30 ana konum, on karşı örnek ve P472 kayıtları doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
