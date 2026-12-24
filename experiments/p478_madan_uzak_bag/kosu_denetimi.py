"""Tamamlanan P478 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p478_madan_uzak_bag.hazirla import (
    A1, HERE, ROOT, RUN, BANK, documents, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P478" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","acik.tsv","ek_oneriler.tsv",
                "aday_eksikleri.tsv","result.json","kontroller.json","karsilastirma.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    docs = list(lines(out/"birimler.jsonl"))
    data = {v["address"]:v for x in docs for v in x["units"]}
    require(len(docs)==37 and len(data)==653 and docs==documents(),"Metinler")
    traces = list(lines(out/"izler.jsonl"))
    bank = {v["position"]:v for v in traces}
    prior = {v["position"]:v for v in lines(BANK[470]/"izler.jsonl") if v.get("control_469")}
    require(len(bank)==len(traces)==totals["traces"]==653 and bank.keys()==data.keys()
            and ctrl["excluded"]==goal["excluded"] and len(ctrl["excluded"])==55
            and not data.keys()&set(ctrl["excluded"]),"Kapsam")
    for k,t in bank.items():
        require(t["raw"]==data[k]["raw"] and t["probe"]==(k not in prior),k)
        if k in prior:
            require(t["old"]==prior[k],k)
        else:
            require(not t["old"]["branch"],k)
        for m in ("local","full"):
            v = t[m]
            require(not v["applied"] and v["position"]==k and v["kept"]==data[k]["keys"]
                    and set(v["supported"])<=set(v["kept"]),k)
            if v!=t["old"]:
                h = v["anchor"]
                require(not t["old"]["branch"] and v["branch"]=="K13.3" and h==v["event"]
                        and h in data and v["supported"] and v["anchor_keys"]==v["event_keys"]
                        and v["anchor_keys"] and set(v["anchor_keys"])<=set(data[h]["keys"]),k)
                require(h.split("/")[0]==k.split("/")[0] and data[k]["group"]==data[h]["group"]
                        and 0<v["distance"]==int(h.split("/")[1])-int(k.split("/")[1])<=48
                        and data[h]["word"] and data[h]["complete"],k)
    rs,cs = result["rows"],result["controls"]
    require(len(rs)==22 and len(cs)==2 and cs==ctrl["rows"]
            and {r["position"]for r in rs+cs}==set(goal["items"]),"Hedefler")
    for r in rs+cs:
        k = r["position"]
        require(all(r[f]==x for f,x in goal["items"][k].items()),k)
        for m in ("old","local","full"):
            v,s = bank[k][m],r[m]
            hit = r["branch"]==v["branch"] and r["anchor"]==v["anchor"] and v["event"] in r["events"]
            require(hit==s["match"] and s["reason"]==v["reason"] and s["head"]==v["anchor"]
                    and s["event"]==v["event"] and s["found"]==v["branch"] and s["paths"]==v["supported"]
                    and s["unique"]==(hit and len(v["supported"])==1)
                    and s["preferred"]==(hit and r["preferred"] in v["supported"])
                    and s["source_pair"]==(hit and r["source"] in v["supported"])
                    and s["conflict"]==bool(v["branch"] and not hit) and s["deferred"]==(not v["branch"]),k)
    for name,group,n in (("main",rs,22),("other",cs,2),("k13",[r for r in rs if r["branch"]=="K13.3"],8)):
        require(len(group)==n,name)
        for m in ("old","local","full"):
            cnt = totals[name][m]
            require(cnt["total"]==n==cnt["match"]+cnt["deferred"]+cnt["conflict"]
                    and all(cnt[f]==sum(v[m][f] for v in group) for f in
                            ("match","conflict","deferred","preferred","source_pair","unique"))
                    and cnt["won"]==[v["position"]for v in group if v[m]["match"] and not v["old_match"]]
                    and cnt["lost"]==[v["position"]for v in group if v["old_match"] and not v[m]["match"]],name)
    require(totals["main"]["old"]["match"]==21 and totals["other"]["old"]["match"]==2,"P470")
    extra = {k for k,t in bank.items() if k not in goal["items"] and t["raw"].lower().endswith(("madan","meden"))}
    require(extra=={r["position"]for r in cmp["extra"]} and len(extra)==totals["extra"]==len(cmp["extra"])
            and totals["probes"]==sum(bank[k]["probe"] for k in extra)==13
            and totals["changed"]==sum(bank[k]["old"]!=bank[k]["full"] for k in extra if k in prior)
            and totals["probe_links"]==sum(bool(bank[k]["full"]["branch"]) for k in extra if k not in prior),"Ek biçimler")
    gaps = cmp["gaps"]
    require(len(gaps)==len(goal["gaps"])==6,"Aday denetimi")
    for g,spec in zip(gaps,goal["gaps"]):
        u = next(u for x in lines(BANK[g["package"]]/"birimler.jsonl") for u in x["units"] if u["address"]==g["address"])
        missing = not u["keys"] if g["kind"]=="baş" else g["preferred"] not in u["keys"]
        require(all(g[f]==x for f,x in spec.items()) and g["keys"]==u["keys"] and g["token"]==u["raw"]
                and u["complete"] and len(u["keys"])==g["candidates"] and g["missing"]==missing,g["position"])
    require(totals["missing_heads"]==sum(g["missing"] for g in gaps if g["kind"]=="baş")
            and totals["missing_paths"]==sum(g["missing"] for g in gaps if g["kind"]=="çatı"),"Eksik adaylar")
    for f,n in (("inceleme.tsv",22),("kontroller.tsv",2),("acik.tsv",22-totals["main"]["full"]["match"]),
                ("ek_oneriler.tsv",len(extra)),("aday_eksikleri.tsv",6)):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P478 makbuzu, 22 ana bağ, iki kontrol, 13 ek biçim ve altı aday kaydı doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
