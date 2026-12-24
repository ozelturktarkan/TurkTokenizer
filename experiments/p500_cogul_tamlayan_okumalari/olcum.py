"""Kaydedilmiş çiftleri, kaynak desteğini ve ek belirsizliği ayrı ölç."""
import csv
from collections import Counter
from experiments.p463_yerel_bag.olcum import tsv
from .bag import MODES,KINDS,choices
from .dosya import save
from .hazirla import HERE,PREV,RUN,read,lines,require


def score(choices,source,available):
    return dict(count=len(choices),hit=source in choices if available else None)


def count_mode(rows,m):
    t=Counter()
    for v in rows:
        first=v["modes"]["once"]
        now=v["modes"][m]
        t["pairs"]+=now["count"]
        t["hit"]+=now["hit"] is True
        t["gain"]+=first["hit"] is False and now["hit"] is True
        t["lost"]+=first["hit"] is True and now["hit"] is False
        t["changed"]+=now["count"]!=first["count"]
        t["opened"]+=first["count"]==1 and now["count"]>1
        t["opened_match"]+=first["count"]==1 and first["hit"] is True and now["count"]>1
        t["single_hit"]+=now["count"]==1 and now["hit"] is True
        t["single_miss"]+=now["count"]==1 and now["hit"] is False
    return dict(t)


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    previous=read(RUN/"result.json")
    refs={(r["left"],r["right"]):r for r in previous["rows"]}
    with (PREV/"ayrisma_36.tsv").open(encoding="utf-8-sig",newline="") as f:
        labels={(r["sol"],r["sağ"]):r["ayrım"] for r in csv.DictReader(f,delimiter="\t")}
    require(len(labels)==36 and set(labels)=={p for p,v in refs.items() if v["modes"]["once"]["hit"] is False},
            "Önceki ayrışmalar")
    rows=[]
    additions=[]
    links=list(lines(out/"baglar.jsonl"))
    for v in links:
        if v["extra"] is None:
            continue
        ids=tuple(v["positions"])
        ref=refs[ids]
        source=tuple(ref["source"])
        available=ref["status"]=="mevcut"
        pool,side=choices(v["pairs"],v["extra"])
        scores={m:score(pool[m],source,available) for m in MODES}
        require(scores["once"]==ref["modes"]["once"] and [ref["a"],ref["b"]]==v["raw"],ids)
        support=[]
        for kind in KINDS:
            for a,b,i in v["extra"][kind]:
                match=(a,b)==source if available else None
                if match:
                    support.append(kind)
                additions.append([*ids,*v["raw"],kind,i,*v["pairs"][i],a,b,match])
        rows.append(dict(left=ids[0],right=ids[1],a=ref["a"],b=ref["b"],status=ref["status"],
                    context=ref["context"],group=labels.get(ids,""),modes=scores,side=score(side,source,available),
                    support=support,added=scores["ortak"]["count"]-scores["once"]["count"],
                    narrow_loss="ilgi seçimi" in ref["losses"]))
    require(len(rows)==len(refs)==423,"Odak")
    old=previous["controls"]
    checks_old=list(lines(out/"izler.jsonl"))
    require(len(checks_old)==len(old)==13 and all(v["position"]==r["position"] and len(v["paths"])==r["paths"]
            for v,r in zip(checks_old,old)),"Kontrol kayıtları")
    groups=[]
    for label in sorted(set(labels.values())):
        part=[r for r in rows if r["group"]==label]
        groups.append(dict(group=label,total=len(part),joint=sum(r["modes"]["ortak"]["hit"] for r in part),
                           side=sum(r["side"]["hit"] for r in part),changed=sum(r["added"]>0 for r in part)))
    totals=dict(links=len(links),focus=len(rows),other=len(links)-len(rows),status=dict(Counter(r["status"] for r in rows)),
                modes={m:count_mode(rows,m) for m in MODES},witnesses=len(additions),
                clauses=sum(r["side"]["count"] for r in rows),clause_links=sum(bool(r["side"]["count"])for r in rows),
                clause_match=sum(r["side"]["hit"] is True for r in rows),
                narrow_kept=sum(r["narrow_loss"] and r["modes"]["ortak"]["hit"] is True for r in rows),
                controls=len(old),old_miss=len(labels),unresolved=sum(r["modes"]["ortak"]["hit"] is False
                     and r["side"]["hit"] is False for r in rows))
    comparison=dict(totals=totals,groups=groups,applied=False)
    save(out/"karsilastirma.json",comparison)
    save(out/"kontroller.json",dict(checks=checks,rows=old,excluded=goal["excluded"],applied=False))
    header=["sol","sağ","tamlayan","baş","kaynak","önceki_grup",*MODES,*["kaynak_"+m for m in MODES],
            "ek_çift","ayrı_yan_cümle","yan_kaynak","destek","önceki_daralma_kaybı","bağlam"]
    def cells(r):
        return [r["left"],r["right"],r["a"],r["b"],r["status"],r["group"],
                *(r["modes"][m]["count"]for m in MODES),*(r["modes"][m]["hit"]for m in MODES),
                r["added"],r["side"]["count"],r["side"]["hit"],r["support"],r["narrow_loss"],r["context"]]
    tsv(out/"baglantilar.tsv",header,[cells(r)for r in rows])
    tsv(out/"ayrisma_36.tsv",header,[cells(r)for r in rows if r["group"]])
    tsv(out/"aday_ciftleri.tsv",["sol","sağ","tamlayan","baş","tür","dayanak_indeksi","önce_sol","önce_sağ",
                                "yeni_sol","yeni_sağ","kaynak"],additions)
    fields=list(totals["modes"]["once"])
    tsv(out/"etki.tsv",["koşul",*fields],[[m,*(totals["modes"][m][k]for k in fields)]for m in MODES])
    tsv(out/"koruma.tsv",list(old[0]),[[v[k]for k in old[0]]for v in old])
    return dict(phase="P500",source_run=RUN.name,totals=totals,checks=checks,rows=rows,controls=old,
                comparison=comparison,agent_draft=True,relation_gold=False,independent_evaluation=False,
                applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
