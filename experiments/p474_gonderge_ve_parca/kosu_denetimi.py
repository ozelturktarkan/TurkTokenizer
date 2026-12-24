"""Tamamlanan P474 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p474_gonderge_ve_parca.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P474" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","dallar.tsv","p473.tsv",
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
        dest = prior if v.pop("control_473",False) else bank
        require(v["position"] not in dest,v["position"])
        dest[v["position"]] = v
    text = read(HERE/"girdiler.json")
    docs = list(lines(out/"birimler.jsonl"))
    require(len(docs)==len(text)==51 and {x["code"]:[u["raw"] for u in x["units"]] for x in docs}==text
            and len(set(map(tuple,text.values())))==51 and len(bank)==totals["traces"],"Metinler")
    old = {v["position"]:v for v in lines(RUN/"izler.jsonl") if not v.get("control_472")}
    require(len(prior)==469 and old.keys()==prior.keys() and len(bank)==748,"Birim sayıları")
    for group,folder in ((bank,out),(prior,RUN)):
        data = units(folder)
        require(group.keys()==data.keys() and not set(ctrl["excluded"])&data.keys(),"Birimler")
        for k,v in group.items():
            require(v["kept"]==data[k]["keys"] and v["raw"]==data[k]["raw"] and not v["applied"]
                    and set(v["supported"])<=set(v["kept"]),k)
            if group is prior:
                require({f:z for f,z in v.items() if f!="context_hint"}==old[k],k)
                h = v.get("context_hint")
                if h:
                    require(not h["applied"] and not h["supported"] and h["branch"] in ("K17.1","K17.3")
                            and (not h["anchor"] or (h["anchor"] in data and
                            h["anchor"].split("/")[0]==k.split("/")[0])),k)
                continue
            sid = k.split("/")[0]
            doc,n = sid.rsplit(".",1)
            for link in (v,v["local"]):
                require((link["branch"] in goal["branches"] and link["anchor"]) or
                        (link["branch"] is None and not any(link[f] for f in ("anchor","bridge","supported"))),k)
                require(set(link["supported"])<=set(v["kept"]),k)
                missing = []
                for address in (link["anchor"],link["bridge"]):
                    if not address:
                        continue
                    other = address.split("/")[0]
                    origin,j = other.rsplit(".",1)
                    require(address in data and origin==doc and 0<=int(n)-int(j)<=4 and
                            all(doc+"."+str(i) in text for i in range(int(j),int(n)+1))
                            and (link is v or other==sid),address)
                    item = data[address]
                    if not (item["keys"] and item["word"] and item["complete"] and item["group"] is not None):
                        missing.append(address)
                if link is v:
                    require(missing==v["missing_links"],k)
    main,others = result["rows"],result["controls"]
    require(len(main)==totals["targets"]==36 and len(others)==10 and others==ctrl["rows"]
            and set(goal["items"])=={r["position"] for r in main+others}
            and len(ctrl["excluded"])==55 and ctrl["excluded"]==goal["excluded"],"Gruplar")
    for r in main+others:
        k = r["position"]
        v = bank[k]
        require(all(r[f]==val for f,val in goal["items"][k].items()) and r["found"]==v["branch"]
                and r["paths"]==v["supported"] and r["missing_links"]==v["missing_links"]
                and all(r["found_"+f]==v[f] for f in ("anchor","bridge","kind")),k)
        role = bool(r["branch"] and r["branch"]==v["branch"])
        linked = role and r["anchor"]==v["anchor"]
        hit = linked and r["bridge"]==v["bridge"] and r["kind"]==v["kind"]
        exists = r["preferred"] in v["kept"]
        local = bool(r["branch"] and all(r[f]==v["local"][f] for f in ("branch","kind","anchor","bridge")))
        cross = any(a and a.split("/")[0]!=r["code"] for a in (r["anchor"],r["bridge"]))
        require(r["match"]==hit and r["role"]==role and r["linked"]==linked and r["eligible"]==exists
                and r["preferred_pair"]==((hit and r["preferred"] in v["supported"]) if exists else None)
                and r["source_pair"]==(hit and r["source"] in v["supported"]) and r["local"]==local
                and r["cross"]==cross and r["gain"]==(hit and not local) and r["loss"]==(local and not hit)
                and r["links_available"]==(hit and not v["missing_links"]) and r["proposed"]==bool(v["branch"])
                and r["unique"]==(hit and len(v["supported"])==1) and r["supported"]==(hit and bool(v["supported"])),k)
    def verify_count(arr,counts):
        require(counts["total"]==len(arr)==counts["deferred"]+counts["proposed"],"Payda")
        for f in set(counts)-{"total","deferred"}:
            require(counts[f]==sum(r[f] is True for r in arr),f)
    verify_count(main,totals["main"])
    for b in goal["branches"]:
        verify_count([r for r in main if r["branch"]==b],totals["branches"][b])
    verify_count([r for r in main if r["cross"]],totals["cross"])
    verify_count([r for r in others if r["group"]=="açık tamlayan"],totals["direct"])
    require(totals["cross"]["total"]==7 and totals["direct"]["total"]==2
            and totals["false_positives"]==sum(r["proposed"] for r in others if r["group"]=="karşı")
            and cmp["extra"]=={k:v for k,v in bank.items() if k not in goal["items"] and v["branch"]}
            and totals["extra"]==len(cmp["extra"]),"Kapsam")
    past = read(RUN/"result.json")
    refs = {v["position"]:v for v in past["rows"]+past["controls"]}
    rows = {v["position"]:v for v in cmp["previous"]["rows"]}
    require(refs.keys()==rows.keys() and len(rows)==40,"P473 konumları")
    for k,z in rows.items():
        r,v = refs[k],prior[k]
        h = v.get("context_hint",{})
        compatible = bool(h and all(h[f]==r[f] for f in ("branch","anchor","person")))
        require(z["match"]==z["prior"]==r["match"] and z["found"]==v["branch"] and z["group"]==r["group"]
                and z["hint"]==h.get("branch") and z["compatible"]==compatible
                and z["preferred_pair"]==r["preferred_pair"] and z["past"]==r["past_found"],k)
    stats = totals["previous"]
    require(stats==cmp["previous"]["counts"] and stats["kept"]==sum(z["match"] for z in rows.values())==26
            and stats["preferred"]==sum(z["preferred_pair"] is True for z in rows.values())==25
            and stats["missing"]==sum(z["missing_tag"] for z in rows.values())==5
            and stats["partial"]==sum(rows[k]["compatible"] for k in goal["recheck_473"])
            and stats["negative_hints"]==sum(bool(rows[k]["hint"]) for k in goal["prior_controls"])
            and set(stats["extra_hints"])=={k for k,v in prior.items() if k not in refs and v.get("context_hint")},"P473")
    for name,n in (("inceleme.tsv",36),("kontroller.tsv",10),("dallar.tsv",4),("p473.tsv",40)):
        with (out/name).open(encoding="utf-8-sig",newline="") as f:
            table = list(csv.reader(f,delimiter="\t"))
        require(len(table)==n+1 and all(len(v)==len(table[0]) for v in table),name)
    print("P474 makbuzu, 36 ana konum, on kontrol ve P473 kayıtları doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
