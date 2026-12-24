"""Tamamlanan P495 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p495_var_kok_turu.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P495" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"fizik.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","fizik.json","varlik.tsv","koruma.tsv","diger_train.tsv","kayiplar.tsv","gorevler.tsv","kalan_coklu.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    prior=read(RUN/"result.json")
    modes=("base","adj","noun")
    def key(v):
        return v["package"],v["position"]
    old={key(r):r for r in lines(RUN/"izler.jsonl")}
    records=list(lines(out/"izler.jsonl"))
    traces={key(r):r for r in records}
    require(len(traces)==len(records)==6887 and old.keys()==traces.keys(),"İzler")
    goals={r["position"]:r for r in goal["targets"]}
    focus={k for k,v in goals.items() if v["kind"]=="varlık"}
    require(len(goals)==60 and len(focus)==53 and len(set(goal["excluded"]))==55
            and goal["excluded"]==ctrl["excluded"] and not cmp["applied"] and not ctrl["applied"],"Gruplar")
    cache=read(out/"fizik.json")
    addresses={}
    for k,r in traces.items():
        pos=r["position"]
        before=old[k]["modes"]["verb"]
        first=addresses.setdefault(pos,r)
        require(r["modes"]==first["modes"] and r["proof"]==first["proof"] and not r["applied"]
                and r["raw"]==old[k]["raw"] and set(r["modes"])==set(modes)
                and r["modes"]["base"]==before and bool(r["pair"])==(pos in focus),k)
        if pos in focus:
            x,y=map(json.loads,before)
            require(x[0]==y[0]=="var" and {x[1],y[1]}=={"ADJ","NOUN"} and x[2:]==y[2:]
                    and x[2][0][0] in ("COP_PAST","COP_COND") and x[2][1]==["AGR_3_SING","-"],k)
        if r["proof"]:
            c=cache[r["raw"]]
            require(pos in focus and c["complete"] and all(c["paths"][z] for z in before),k)
            ids=r["proof"]["lexemes"]
            require(ids["ADJ"] and ids["NOUN"] and set(ids["ADJ"]).isdisjoint(ids["NOUN"]),k)
        for m in modes[1:]:
            expected_keys=[z for z in before if json.loads(z)[1]==m.upper()] if r["proof"] else before
            require(r["modes"][m]==expected_keys and bool(before)==bool(expected_keys),k)
    require(len(addresses)==5966 and not set(addresses)&set(goal["excluded"]),"Adresler")
    rows=result["rows"]
    main=[r for r in rows if r["position"] in focus]
    held=[r for r in rows if r["position"] not in focus]
    require(len(rows)==60 and {r["position"] for r in rows}==goals.keys() and
            ctrl["rows"]==result["controls"]==held and Counter(r["kind"] for r in held)=={"ertele":5,"hareket":2}
            and Counter(r["form"] for r in main)=={"vardı":32,"varsa":21},"Panel")
    losses=[]
    for r in rows:
        pos=r["position"]
        require(r["modes"]==addresses[pos]["modes"] and r["proof"]==addresses[pos]["proof"]
                and goals[pos]["paths"]==r["modes"]["base"] and r["kind"]==goals[pos]["kind"]
                and r["raw"]==goals[pos]["raw"] and r["scores"]=={m:r["source"] in r["modes"][m] for m in modes},pos)
        for m in modes[1:]:
            if r["scores"]["base"] and not r["scores"][m]:
                losses.append(dict(position=pos,raw=r["raw"],mode=m,source=r["source"],kept=r["modes"][m]))
    require(losses==cmp["losses"] and totals["verified"]==sum(bool(r["proof"]) for r in main)
            and totals["equal_records"]==sum(bool(r["proof"] and r["proof"]["equal_records"]) for r in main),"Fizik ve kayıp")
    others=[r for pos,r in addresses.items() if pos not in goals and len(r["modes"]["base"])>1]
    require(len(others)==12 and len(ctrl["tasks"])==totals["unchanged_tasks"]==389 and
            all(all(v[m] for m in modes) for v in ctrl["tasks"]) and
            {key(v) for v in ctrl["tasks"]}=={key(v) for v in prior["rows"]},"Eski görevler")
    for r in prior["rows"]:
        require(all(traces[key(r)]["modes"][m]==r["modes"]["verb"] for m in modes),key(r))
    for m in modes:
        for name,group in (("traces",records),("addresses",list(addresses.values())),("other",others),
                           ("main",main),("controls",held),("past",[r for r in main if r["form"]=="vardı"]),
                           ("cond",[r for r in main if r["form"]=="varsa"])):
            stat=totals[m][name]
            sizes=[len(r["modes"][m]) for r in group]
            require(stat["n"]==len(group) and stat["one"]==sizes.count(1)
                    and stat["multi"]==sum(n>1 for n in sizes) and stat["proposed"]==len(group)-sizes.count(0)
                    and stat["changed"]==sum(r["modes"]["base"]!=r["modes"][m] for r in group),name)
            if "scores" in group[0]:
                require(stat["source"]==sum(r["scores"][m] for r in group)
                        and stat["lost"]==sum(r["scores"]["base"] and not r["scores"][m] for r in group),name)
        require(totals[m]["addresses"]["proposed"]==293 and totals[m]["traces"]["proposed"]==346
                and totals[m]["controls"]["changed"]==totals[m]["other"]["changed"]==0,m)
    other=cmp["other"]
    require(len(other)==totals["other_count"]==len({r["position"] for r in other})
            and len(other)+60+sum(totals["excluded"].values())==321 and
            not set(goals)&{r["position"] for r in other},"Diğer TRAIN")
    for rs,field in ((main,"source_types"),(other,"other_types")):
        for form,counts in totals[field].items():
            require(counts==Counter(r["type"] for r in rs if r["form"]==form),field)
    for f,n in (("varlik.tsv",53),("koruma.tsv",7),("diger_train.tsv",len(other)),("kayiplar.tsv",len(losses)),
                ("gorevler.tsv",389),("kalan_coklu.tsv",12)):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P495 makbuzu, 6.887 iz, 60 adres, 389 soru ve diğer TRAIN kayıtları doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
