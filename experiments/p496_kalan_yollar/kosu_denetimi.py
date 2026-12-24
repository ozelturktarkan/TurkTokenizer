"""Tamamlanan P496 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p496_kalan_yollar.hazirla import (
    A1, HERE, ROOT, RUN, QUESTIONS, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P496" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"taniklar.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","taniklar.json","inceleme.tsv","kayiplar.tsv","koruma.tsv","coklu.tsv","sorular.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    modes=("base","context","conv","lexical","derived")
    def key(v):
        return v["package"],v["position"]
    old={key(v):v for v in lines(RUN/"izler.jsonl")}
    records=list(lines(out/"izler.jsonl"))
    tr={key(r):r for r in records}
    require(len(records)==len(tr)==6887 and tr.keys()==old.keys(),"İzler")
    goals=goal["targets"]
    require(len(goals)==12 and sum(map(len,goals.values()))==13 and not cmp["applied"]
            and not ctrl["applied"] and ctrl["excluded"]==goal["excluded"] and len(set(goal["excluded"]))==55,"Hedef")
    addresses={}
    for k,r in tr.items():
        pos=r["position"]
        first=addresses.setdefault(pos,r)
        base=old[k]["modes"]["adj"]
        require(first["modes"]==r["modes"] and r["raw"]==old[k]["raw"] and not r["applied"]
                and r["modes"]["base"]==base and set(r["modes"])==set(modes)
                and (len(base)>1)==(k[0] in goals.get(pos,[])),k)
        for m,paths in r["modes"].items():
            require(bool(paths)==bool(base) and len(set(paths))==len(paths) and set(paths)<=set(base),k)
            if pos not in goals:
                require(paths==base,k)
        require(set(r["modes"]["conv"])<=set(r["modes"]["context"]),k)
    require(len(addresses)==5966 and not set(addresses)&set(goal["excluded"]),"Adresler")
    old_panel=read(RUN/"result.json")["rows"]
    held=ctrl["rows"]
    require(result["controls"]==held and len(held)==totals["unchanged"]==60 and
            all(v["unchanged"] and v["position"]==w["position"] and v["paths"]==w["modes"]["adj"]
                and all(addresses[v["position"]]["modes"][m]==v["paths"] for m in modes)
                for v,w in zip(held,old_panel)),"60 kontrol")
    prior=read(QUESTIONS/"result.json")["rows"]
    tasks=ctrl["tasks"]
    require(len(tasks)==len(prior)==389 and len(set(goals)&{v["position"] for v in tasks})==11,"Soru kapsamı")
    for v,w in zip(tasks,prior):
        require(key(v)==key(w) and all(v[m]==(tr[key(v)]["modes"][m]!=w["modes"]["verb"]) for m in modes),key(v))
    rows=result["rows"]
    require(len(rows)==12 and set(goals)=={v["position"] for v in rows} and
            totals["groups"]==Counter(r["group"] for r in rows) and
            totals["p15_differences"]==sum(r["source"]!=r["p15"] for r in rows),"12 adres")
    references={r["position"]:r for r in prior}
    losses=[]
    def stem(k):
        if not k:
            return None
        root,pos,path,_=json.loads(k)
        cut=0
        for tag,_ in path:
            if not tag.startswith("VOICE_") and tag not in ("ACQUIRE","MAKE","A_ACQUIRE","A_MAKE","ZERO_NOUN"):
                break
            cut+=1
        return root,pos,path[:cut]
    for r in rows:
        pos=r["position"]
        question=references.get(pos)
        require(r["modes"]==addresses[pos]["modes"] and r["packages"]==goals[pos]
                and r["baseline"]==(question["baseline"] if question else [])
                and r["source"]==(question["source"] if question else r["p15"]),pos)
        for m in modes:
            paths=set(r["modes"][m])
            scores=r["scores"][m]
            require(scores==dict(source=r["source"] in paths,prior=bool(paths.intersection(r["baseline"])),
                    exact=paths==set(r["baseline"]),stem=any(stem(k)==stem(r["source"]) for k in paths)),pos)
            lost=[f for f in ("source","prior","stem") if r["scores"]["base"][f] and not scores[f]]
            if lost:
                losses.append(dict(position=pos,raw=r["raw"],mode=m,lost=lost,before=r["modes"]["base"],after=r["modes"][m]))
    require(losses==cmp["losses"],"Kaybedilen destekler")
    for m in modes:
        for name,group in (("main",rows),("addresses",list(addresses.values())),("traces",records)):
            stat=totals[m][name]
            sizes=[len(r["modes"][m]) for r in group]
            require(stat["n"]==len(group) and stat["one"]==sizes.count(1)
                    and stat["multi"]==sum(n>1 for n in sizes) and stat["proposed"]==len(group)-sizes.count(0)
                    and stat["changed"]==sum(r["modes"]["base"]!=r["modes"][m] for r in group),name)
        require(totals[m]["addresses"]["proposed"]==293 and totals[m]["traces"]["proposed"]==346
                and totals[m]["questions_changed"]==sum(v[m] for v in tasks),m)
        for f in ("source","prior","stem","exact"):
            require(totals[m]["main"][f]==sum(r["scores"][m][f] for r in rows)
                and totals[m]["main"][f+"_lost"]==sum(r["scores"]["base"][f] and not r["scores"][m][f] for r in rows),f)
    for f,n in (("inceleme.tsv",12),("koruma.tsv",60),("kayiplar.tsv",len(losses)),
                ("sorular.tsv",389),("coklu.tsv",totals["context"]["main"]["multi"])):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P496 makbuzu, 6.887 iz, 12 adres, 389 soru ve 60 kontrol doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
