"""Tamamlanan P484 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p484_alti_cift.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P484" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","coklu.tsv","yan_etkiler.tsv","rakipler.tsv","kaynak.tsv","taniklar.tsv",
                "acik.tsv","result.json","kontroller.json","karsilastirma.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    require(digest(out/"birimler.jsonl")==digest(RUN/"birimler.jsonl"),"P483 birimleri")
    prior = {(r["package"],r["position"]):r for r in lines(RUN/"izler.jsonl")}
    data = {(v["package"],v["position"]):v for r in lines(out/"birimler.jsonl") for v in r["entries"]}
    traces = list(lines(out/"izler.jsonl"))
    bank = {(r["package"],r["position"]):r for r in traces}
    require(len(traces)==len(bank)==len(data)==totals["traces"]==6834 and bank.keys()==data.keys()
            and prior.keys()==data.keys() and len({k for n,k in prior})==totals["units"]==5913 and ctrl["excluded"]==goal["excluded"]
            and len(ctrl["excluded"])==55 and not {k for n,k in prior}&set(ctrl["excluded"]),"Kapsam")
    witness_count = 0
    for (n,k),v in bank.items():
        u = data[n,k]
        paths = prior[n,k]["full"]
        p=prior[n,k]
        require(v["old"]==paths and v["raw"]==u["raw"] and v["branch"]==u["branch"] and not v["applied"]
                and set(v["full"])<=set(paths)<=set(u["keys"]) and bool(paths)==bool(v["full"]),k)
        require(all(v[f]==p[f] for f in ("case","proposal","hint")),k)
        if not v["kind"]:
            require(paths==v["full"] and not v["groups"] and not v["local"] and not v["choice"],k)
            continue
        g=v["groups"]
        require(set(g)=={"left","right","both"} and len(paths)==2 and set(paths)=={v["left"],v["right"]},k)
        require(v["local"]==(v["hint"] or v["proposal"]) and set(v["local"])<=set(paths),k)
        for tag,rows in g.items():
            witness_count+=len(rows)
            for z in rows:
                require((bool(z["left"]),bool(z["right"]))=={"left":(True,False),"right":(False,True),"both":(True,True)}[tag]
                        and z["sid"]!=k.split("/")[0] and z["position"].startswith(z["sid"]+"/"),k)
        if v["side"]:
            side=v["side"]
            other="left" if side=="right" else "right"
            require(v["choice"]==[v[side]] and not g[other] and len({z["document"] for z in g[side]})>=2
                    and len({z["raw"] for z in g[side]})>=2,k)
        else:
            require(not v["choice"],k)
        if paths!=v["full"]:
            require(v["full"]==v["choice"] and v["branch"]!="K10.2" and
                    (v["local"]==v["choice"] if v["branch"]=="K09.2" else not g["both"]),k)
    rows=result["rows"]
    require(len(rows)==len(goal["questions"])==totals["questions"]==389 and
            len({q["position"] for q in rows})==totals["addresses"]==365,"389 soru")
    modes=("old","local_only","full")
    grouped={}
    for r,q in zip(rows,goal["questions"]):
        key=q["package"],q["position"]
        v=bank[key]
        grouped.setdefault(key[1],[]).append(r)
        require(all(r[f]==x for f,x in q.items()) and all(r["old"][f]==x for f,x in q["baseline"].items())
                and all(v[f]==r[f] for f in ("raw","kind","local","choice","side","left","right","note"))
                and r["witnesses"]=={k:len(z) for k,z in v["groups"].items()},key)
        for m in modes:
            values=(v["local"] or v["old"]) if m=="local_only" else v[m]
            ok=r["status"]=="uyum" and r["size"] is not None
            root=bool(ok and r["source"] and any(json.loads(t)[:2]==json.loads(r["source"])[:2] for t in values))
            require(r[m]==dict(paths=values,count=len(values),one=ok and len(values)==1,multi=ok and len(values)>1,
                preferred=ok and bool(set(values)&set(r["preferred"])),source=ok and r["source"] in values,
                root_support=root),key)
    main=[q for q in rows if q["group"]=="çoklu"]
    controls=[q for q in rows if q["group"]=="korunan"]
    require(len(main)==len({r["position"]for r in main})==6 and all(q["kind"] for q in main) and
            len(controls)==351 and ctrl["rows"]==result["controls"]==controls and
            all(q["old"]==q["full"]==q["local_only"]for q in controls),"Ana sorular")
    require(ctrl["unresolved"]==[r for r in rows if r["status"]!="uyum"] and
            len(ctrl["unresolved"])==totals["unresolved"]==6 and ctrl["active"]==goal["active"]
            and ctrl["controls"]==goal["controls"] and totals["witnesses"]==witness_count,"Kontroller")
    for name,rs in (("all_rows",rows),("main",main),("controls",controls)):
        for m in modes:
            t=totals[name][m]
            require(all(t[f]==sum(r[m][f] for r in rs) for f in ("one","multi","preferred","source"))
                    and t["changed"]==sum(r[m]["paths"]!=r["old"]["paths"] for r in rs),name)
            for field in ("one","preferred","source","root_support"):
                require(t[field+"_loss"]==[f"P{r['package']} · {r['position']}" for r in rs
                    if r["old"][field] and not r[m][field]],name)
    pairs=cmp["paired"]
    require(len(pairs)==totals["paired"]==24 and {x["position"] for x in pairs}==
            {k for k,g in grouped.items() if len(g)==2} and totals["divergent"]==sum(not r["same"] for r in pairs),"Çiftler")
    for p in pairs:
        x,y=grouped[p["position"]]
        require(p["same"]==all(set(x[m]["paths"])==set(y[m]["paths"]) for m in modes),p["position"])
    targets={(r["package"],r["position"]) for r in rows}
    require(cmp["extra"]==[v for k,v in bank.items() if k not in targets and v["old"]!=v["full"]]
            and len(cmp["extra"])==totals["extra_changed"],"Yan değişim")
    rivals=cmp["rivals"]
    require(len(rivals)==7 and sum(bool(v["hint"]) for v in rivals)==1 and sum(bool(v["proposal"]) for v in rivals)==6
            and all(all(v[f]==bank[v["package"],v["position"]][f]for f in v) for v in rivals),"Öneriler")
    sources=cmp["sources"]
    require(len(sources)==357 and len({q["position"] for q in sources})==333 and
            Counter(q["before"] for q in sources)==totals["source_before"]==goal["source_counts"]
            and Counter(q["after"] for q in sources)==totals["source_after"]
            and Counter(q["difference"] for q in sources if q["difference"])==totals["differences"],"Kaynaklar")
    for q,r in zip(sources,[r for r in rows if r["old"]["one"] or r["old"]["multi"]]):
        require(all(q[f]==r[f] for f in ("package","position","raw","branch","source"))
                and q["previous"]==r["old"]["paths"] and q["paths"]==r["full"]["paths"]
                and (q["before"]=="kaynak destekli")==r["old"]["source"]
                and (q["after"]=="kaynak destekli")==r["full"]["source"],q["position"])
    for f,n in (("taniklar.tsv",witness_count),("kaynak.tsv",357),("rakipler.tsv",7),("inceleme.tsv",389),
                ("kontroller.tsv",351),("acik.tsv",6),("coklu.tsv",6),("yan_etkiler.tsv",len(cmp["extra"]))):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P484 makbuzu, altı çift, 351 tek yol ve 389 soru doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
