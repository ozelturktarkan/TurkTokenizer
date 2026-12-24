"""Tamamlanan P494 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p494_ken_son_etiket.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P494" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"fizik.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","fizik.json","inceleme.tsv","ken.tsv","aday_ciftleri.tsv","adresler.tsv","kaynak_kontrol.tsv","kaynak_kaybi.tsv","coklu.tsv","ciftler.tsv","ek_train.tsv","ek_train.json","karsilastirma.json","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    prior=read(RUN/"result.json")
    modes=("base","verb","reverse","both")
    conv,cop="CONV_KEN","COP_WHILE"
    def key(r):
        return r["package"],r["position"]
    def index(records,n):
        records=list(records)
        table={key(r):r for r in records}
        require(len(records)==len(table)==n,"Tekil paket izleri")
        return table
    original=index(lines(RUN/"izler.jsonl"),6887)
    bank=index(lines(out/"izler.jsonl"),6887)
    cache=read(out/"fizik.json")
    require(original.keys()==bank.keys() and not cmp["applied"] and not ctrl["applied"],"İz kapsamı")
    addresses={}
    for k,r in bank.items():
        before=original[k]
        view=r["modes"]
        base=view["base"]
        require(not r["applied"] and r["raw"]==before["raw"] and set(view)==set(modes)
                and base==before["probe"]["decision"]["paths"] and len(base)==len(set(base)),k)
        first=addresses.setdefault(r["position"],r)
        require(first["modes"]==view and first["pairs"]==r["pairs"] and first["raw"]==r["raw"],k)
        drop={m:set() for m in modes}
        covered=set()
        for p in r["pairs"]:
            twins=p["keys"]
            require(twins and set(twins)<={conv,cop} and p["kind"] in ("fiil","durum")
                    and p["complete"]==(len(twins)==2) and not covered.intersection(twins.values()),k)
            for tag,choice in twins.items():
                require(choice in base and json.loads(choice)==[p["root"],p["pos"],p["prefix"]+[[tag,"ADV"]],"ADV"],k)
                covered.add(choice)
            if not p["verified"]:
                continue
            c=cache[r["raw"]]
            require(p["complete"] and c["complete"] and all(c["paths"].get(t) for t in twins.values()),k)
            if p["kind"]=="fiil":
                require(p["pos"]=="VERB" and p["prefix"][-1][0]=="TAM_AOR",k)
                drop["verb"].add(twins[cop])
                drop["both"].add(twins[cop])
                drop["reverse"].add(twins[conv])
            else:
                require(p["pos"] in ("NOUN","ADJ","PROPN"),k)
                drop["both"].add(twins[conv])
        for m in modes:
            require(view[m]==[x for x in base if x not in drop[m]] and bool(view[m])==bool(base),k)
    unique=list(addresses.values())
    ken=[r for r in unique if r["pairs"]]
    require((len(unique),len(ken),sum(len(r["modes"]["base"])>1 for r in unique))==(5966,152,211),"Adresler")
    require(totals["pairs"]==len(cmp["pairs"])==sum(len(r["pairs"]) for r in ken)
            and totals["complete"]==sum(x["complete"] for x in cmp["pairs"])
            and totals["verified"]==sum(x["verified"] for x in cmp["pairs"])
            and totals["same_record"]==sum(x["verified"] and x["common"] for x in cmp["pairs"])
            and totals["raw_forms"]==len({r["raw"] for r in ken}),"Çiftler")
    require(totals["var_unchanged"]==len(prior["comparison"]["targets"])==60 and all(
            len({tuple(v) for v in addresses[q["position"]]["modes"].values()})==1
            for q in prior["comparison"]["targets"]),"Varlık adresleri")
    old=index(prior["rows"],389)
    questions=index(result["rows"],389)
    require(old.keys()==questions.keys() and ctrl["excluded"]==goal["excluded"]
            and len(set(ctrl["excluded"]))==55 and not (set(ctrl["excluded"])&set(addresses)),"Kontroller")
    losses=[]
    for k,r in questions.items():
        q=old[k]
        require(r["modes"]==bank[k]["modes"] and r["baseline"]==q["full"]["paths"]
                and all(r[f]==q[f] for f in ("raw","branch","cohort","source")),k)
        for m in modes:
            paths=set(r["modes"][m])
            require(r["scores"][m]==dict(source=q["source"] in paths,preferred=bool(paths.intersection(q["preferred"])),
                    support=bool(paths.intersection(r["baseline"])),exact=bool(paths) and paths==set(r["baseline"])),k)
            lost=[s for s in ("source","preferred","support") if r["scores"]["base"][s] and not r["scores"][m][s]]
            if lost:
                losses.append((k,m,lost))
    require(losses==[(key(r),r["mode"],r["losses"]) for r in cmp["losses"]],"Kayıplar")
    rows=result["rows"]
    focus=[r for r in rows if r["cohort"] in ("ana","diğer fark")]
    control=[r for r in rows if r["cohort"]=="kaynakla uyum"]
    state=[r for r in rows if r["branch"]=="K12.2"]
    verbs=[r for r in focus if old[key(r)]["shape"]=="yalnız son etiket"]
    require(control==result["controls"]==ctrl["rows"] and
            (len(control),len(focus),len(state),len(verbs))==(122,218,5,156),"Soru kapsamı")
    paired={pos for pos,n in Counter(r["position"] for r in rows).items() if n==2}
    require(len(paired)==len(cmp["paired"])==24 and paired=={r["position"] for r in cmp["paired"]}
            and all(r[m] for r in cmp["paired"] for m in modes),"Görev çiftleri")
    for m in modes:
        for name,rs in (("all",rows),("focus",focus),("controls",control),("state",state),("verbs",verbs),
                        ("addresses",unique),("traces",list(bank.values())),("ken",ken)):
            stat=totals[m][name]
            sizes=[len(r["modes"][m]) for r in rs]
            require(stat["n"]==len(rs) and stat["one"]==sizes.count(1) and stat["multi"]==sum(n>1 for n in sizes)
                    and stat["proposed"]==len(rs)-sizes.count(0)
                    and stat["narrowed"]==sum(len(r["modes"][m])<len(r["modes"]["base"]) for r in rs),name)
            if "scores" in rs[0]:
                for f in ("source","preferred","support","exact"):
                    require(stat[f]==sum(r["scores"][m][f] for r in rs) and stat[f+"_lost"]==sum(
                            r["scores"]["base"][f] and not r["scores"][m][f] for r in rs),name)
        require(totals[m]["addresses"]["proposed"]==293 and totals[m]["traces"]["proposed"]==346,m)
    extra=read(out/"ek_train.json")
    docs={r["code"].rpartition(".")[0] for r in lines(RUN/"birimler.jsonl")}
    blocked={p.rsplit("/",1)[0] for p in goal["excluded"]}
    items=extra["rows"]
    counts=extra["counts"]
    require(not extra["applied"] and totals["extra_counts"]==counts and counts["sentences"]==27512
            and counts["tokens"]==364498 and counts.get("other",0)+len(items)==counts.get("suffix",0)
            and totals["extra_rows"]==len(items)==len({r["position"] for r in items})
            and totals["extra_docs"]==extra["documents"]==len({r["document"] for r in items})
            and all(r["document"] not in docs and r["position"].rsplit("/",1)[0] not in blocked
                    and json.loads(r["source"])[2][-1][0]==r["terminal"] for r in items),"Ayrı TRAIN")
    dist=Counter((r["kind"],r["terminal"],r["spelling"]) for r in items)
    require(sum(r["n"] for r in totals["extra_labels"])==len(items) and all(
            r["n"]==dist[r["kind"],r["terminal"],r["spelling"]] for r in totals["extra_labels"]),"Etiketler")
    for f,n in (("inceleme.tsv",389),("ken.tsv",152),("aday_ciftleri.tsv",len(cmp["pairs"])),
                ("adresler.tsv",293),("kaynak_kontrol.tsv",122),("kaynak_kaybi.tsv",len(losses)),
                ("coklu.tsv",totals["verb"]["addresses"]["multi"]),("ciftler.tsv",24),("ek_train.tsv",len(items))):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P494 makbuzu, 6.887 iz, 152 -ken adresi, 389 soru ve ek TRAIN kayıtları doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
