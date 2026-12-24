"""Tamamlanan P477 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p477_ken_yargi_siniri.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P477" and rc["split"]==prep["split"]==SPLIT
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
                "result.json","kontroller.json","karsilastirma.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    docs = list(lines(out/"birimler.jsonl"))
    data = {v["address"]:v for x in docs for v in x["units"]}
    require(len(docs)==182 and len(data)==3099 and docs==list(lines(RUN/"birimler.jsonl")),"Metinler")
    traces = list(lines(out/"izler.jsonl"))
    bank = {v["position"]:v for v in traces}
    prior = {v["position"]:v["full"] for v in lines(RUN/"izler.jsonl")}
    require(len(bank)==len(traces)==totals["traces"]==2768 and bank.keys()==prior.keys()
            and ctrl["excluded"]==goal["excluded"] and len(ctrl["excluded"])==55
            and not data.keys()&set(ctrl["excluded"]),"Kapsam")
    for k,t in bank.items():
        require(t["old"]==prior[k] and t["raw"]==data[k]["raw"],k)
        for m in ("local","full"):
            v = t[m]
            require(not v["applied"] and v["position"]==k and v["kept"]==data[k]["keys"]
                    and set(v["supported"])<=set(v["kept"]),k)
            if v!=t["old"]:
                require(t["old"]["branch"] in (None,"K12.1") and v["branch"]=="K12.1"
                        and v["anchor"] in data and v["supported"] and v["anchor_keys"]
                        and set(v["anchor_keys"])<=set(data[v["anchor"]]["keys"]),k)
                require(v["anchor"].split("/")[0]==k.split("/")[0]
                        and data[k]["group"] is not None and data[v["anchor"]]["group"]==data[k]["group"]
                        and data[v["anchor"]]["word"] and data[v["anchor"]]["complete"],k)
    rs,cs = result["rows"],result["controls"]
    require(len(rs)==138 and len(cs)==15 and cs==ctrl["rows"]
            and {r["position"]for r in rs+cs}==set(goal["items"]),"Hedefler")
    for r in rs+cs:
        k = r["position"]
        require(all(r[f]==x for f,x in goal["items"][k].items()),k)
        for m in ("old","local","full"):
            v,s = bank[k][m],r[m]
            hit = bool(r["branch"] and r["branch"]==v["branch"] and r["anchor"]==v["anchor"])
            require(hit==s["match"] and s["reason"]==v["reason"] and s["head"]==v["anchor"] and s["found"]==v["branch"]
                    and s["paths"]==v["supported"] and s["unique"]==(hit and len(v["supported"])==1)
                    and s["preferred"]==(hit and r["preferred"] in v["supported"])
                    and s["conflict"]==bool(v["branch"] and not hit) and s["deferred"]==(not v["branch"]),k)
    for name,group,n in (("main",rs,138),("other",[r for r in cs if r["group"]=="diğer"],14),
                         ("regression",[r for r in rs if r["group"]=="kayıp"],5),
                         ("remaining",[r for r in rs if r["group"]=="açık"],18),
                         ("cross",[r for r in rs if r["kind"]=="next_record"],3)):
        require(len(group)==n,name)
        for m in ("old","local","full"):
            cnt = totals[name][m]
            require(cnt["total"]==n==cnt["match"]+cnt["deferred"]+cnt["conflict"]
                    and all(cnt[f]==sum(v[m][f] for v in group) for f in ("match","conflict","deferred","preferred","unique"))
                    and cnt["won"]==[v["position"]for v in group if v[m]["match"] and not v["old_match"]]
                    and cnt["lost"]==[v["position"]for v in group if v["old_match"] and not v[m]["match"]],name)
    require(totals["main"]["old"]["match"]==115 and totals["other"]["old"]["match"]==14
            and totals["control_proposed"]==any(v["full"]["found"] for v in cs if v["group"]=="karşı"),"P476")
    for m in ("old","local","full"):
        require(set(totals["main"][m]["won"]) ==
                set(totals["regression"][m]["won"]) | set(totals["remaining"][m]["won"]),m)
    for r in cs+[v for v in rs if v["kind"]=="next_record"]:
        t = bank[r["position"]]
        require(t["old"]==t["local"]==t["full"],r["position"])
    extra = {k for k,t in bank.items() if k not in goal["items"] and any(t[m]["branch"] for m in ("old","local","full"))}
    require(extra=={r["position"]for r in cmp["extra"]} and len(extra)==totals["extra"]
            and totals["changed"]==sum(bank[k]["old"]!=bank[k]["full"] for k in extra),"Ek öneri")
    for f,n in (("inceleme.tsv",138),("kontroller.tsv",15),("acik.tsv",138-totals["main"]["full"]["match"]),
                ("ek_oneriler.tsv",len(extra))):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P477 makbuzu, 138 zaman bağı ve 15 kontrol kaydı doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
