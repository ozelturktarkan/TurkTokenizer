"""Karar izleri kapandıktan sonra iki uçtaki kaynak yollarını birlikte ölç."""
from collections import Counter
from experiments.p463_yerel_bag.olcum import tsv
from .bag import CODES,MODES
from .hazirla import HERE,RUN,EDGES,NUMBER,PERSON,read,lines,require
from .dosya import save


def evaluate(v,ref):
    d=v["detail"]
    a,b=ref["left"],ref["right"]
    require(v["positions"]==ref["addresses"] and v["raw"]==[a["raw"],b["raw"]],"Uçlar")
    src=[a["gold_key"],b["gold_key"]]
    status={a["status"],b["status"]}
    eligible=status<={"unique","multiple"}
    available="mevcut" if eligible else "eksik" if status & {"empty","root_gap","pos_gap","path_gap"} else "kapsam dışı"
    if eligible:
        require(src[0] in a["keys"] and src[1] in b["keys"],ref["addresses"])
    modes={}
    for m in MODES:
        pairs=[v["pairs"][i] for i in d["modes"][m]]
        modes[m]=dict(count=len(pairs),hit=(src in pairs) if eligible else None)
    def lost(m,n):
        return bool(modes[m]["hit"] and not modes[n]["hit"])
    tags=[]
    if lost("once","ilgi"):
        tags.append("ilgi seçimi")
    if lost("ilgi","zorla"):
        tags.append("çoğul iyelik zoru")
    if lost("ilgi","temkinli"):
        tags.append("rakipte erteleme")
    groups=d["groups"]
    return dict(left=v["positions"][0],right=v["positions"][1],a=v["raw"][0],b=v["raw"][1],
             document=a["document"],signature=ref["signature"],context=ref["context"],status=available,
             left_status=a["status"],right_status=b["status"],source=src,modes=modes,losses=tags,
             has_second=bool(d["second"]),same_stem=bool(d["exact"]),other_genitive=bool(d["other"]),
             second_source=(src[0] in d["second"]) if a["status"] in ("unique","multiple") else None,
             mixed=len(v["pairs"])!=len(d["modes"]["ilgi"]),
             available_triple=any(set(g["available"])==set(CODES) for g in groups),
             linked_triple=any(set(g["linked"])==set(CODES) for g in groups),
             codes=[code for code,indices in d["branches"].items() if indices],
             source_codes=[code for code,indices in d["branches"].items()
                           if eligible and any(v["pairs"][j]==src for j in indices)])


def controls(out):
    f=read(NUMBER.parents[1]/"hedefler.json")
    items=dict(f["items"])
    test=f["genitive_control"]
    items[test["position"]]=test
    people=read(PERSON.parents[1]/"hedefler.json")["items"]
    past={v["position"]:v for v in lines(RUN/"izler.jsonl") if v["package"]==457}
    results=[]
    for r in lines(out/"izler.jsonl"):
        pos=r["position"]
        if r["package"]==457:
            ref=items[pos]
            group="tekil kontrol" if pos==test["position"] else "sayı"
            match=ref["source"] in r["paths"]
            same=sorted(past[pos]["paths"])==r["paths"]
            original=None
        else:
            ref=people[pos]
            group="ikinci kişi"
            match=ref["anchor"]==r["anchor"] and bool(set(ref["preferred"]) & set(r["paths"]))
            same=sorted(ref["preferred"])==r["paths"]
            original=ref.get("prior_source")
        require(r["raw"]==ref["raw"],pos)
        results.append(dict(position=pos,raw=r["raw"],group=group,paths=len(r["paths"]),
                            match=match,same=same,prior_source=original,conditional=r.get("conditional"),
                            alternative=r.get("ambiguous_owner")))
    return results


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    refs={tuple(v["addresses"]):v for v in lines(EDGES)}
    data=list(lines(out/"baglar.jsonl"))
    focus=[v for v in data if v["detail"]]
    rows=[evaluate(v,refs[tuple(v["positions"])]) for v in focus]
    ctl=controls(out)
    counts={}
    for m in MODES:
        values=[v["modes"][m] for v in rows]
        counts[m]=dict(pairs=sum(x["count"] for x in values),active=sum(bool(x["count"])for x in values),
                  hit=sum(x["hit"] is True for x in values),single_hit=sum(x["count"]==1 and x["hit"] is True for x in values),
                  single_miss=sum(x["count"]==1 and x["hit"] is False for x in values),
                  lost=sum(bool(v["modes"]["once"]["hit"]) and not v["modes"][m]["hit"] for v in rows))
    branch_rows=[]
    for code in CODES:
        branch_rows.append(dict(code=code,links=sum(code in v["codes"]for v in rows),
                pairs=sum(len(v["detail"]["branches"][code]) for v in focus),
                source_pairs=sum(code in v["source_codes"]for v in rows)))
    af=[]
    for v in focus:
        for g in v["detail"]["groups"]:
            af.append([*v["positions"],*v["raw"],g["signature"],sorted(g["available"]),sorted(g["linked"]),
                       set(g["available"])==set(CODES),set(g["linked"])==set(CODES)])
    groups={}
    for name in ("sayı","tekil kontrol","ikinci kişi"):
        selected=[r for r in ctl if r["group"]==name]
        groups[name]=dict(total=len(selected),match=sum(v["match"] for v in selected),
                          same=sum(v["same"] for v in selected),multi=sum(v["paths"]>1 for v in selected))
    totals=dict(links=len(data),focus=len(rows),other=len(data)-len(rows),families=len(af),modes=counts,
                documents=len({r["document"] for r in rows}),contents=len({r["signature"] for r in rows}),
                status=dict(Counter(v["status"]for v in rows)),losses=dict(Counter(t for r in rows for t in r["losses"])),
                affected=sum(bool(v["losses"])for v in rows),controls=groups,
                signals={k:sum(v[k] is True for v in rows) for k in ("has_second","same_stem","other_genitive",
                         "second_source","mixed","available_triple","linked_triple")})
    comparison=dict(totals=totals,branches=branch_rows,applied=False)
    save(out/"karsilastirma.json",comparison)
    save(out/"kontroller.json",dict(rows=ctl,checks=checks,excluded=goal["excluded"],applied=False))
    def table(name,records):
        keys=list(records[0])
        tsv(out/name,keys,[[v[k]for k in keys]for v in records])
    table("dallar.tsv",branch_rows)
    table("denetimler.tsv",ctl)
    tsv(out/"aileler.tsv",["sol","sağ","tamlayan","baş","ortak_taban_ve_dış_hâl","aday","bağ","aday_üçlü","bağ_üçlü"],af)
    header=["sol","sağ","tamlayan","baş","kaynak","ikinci_kişi","aynı_taban","başka_ilgi","aday_üçlü",
            "bağ_üçlü","dallar","kaynak_dalları",*MODES,*["kaynak_"+m for m in MODES],"kayıp","bağlam"]
    def cells(r):
        return [r["left"],r["right"],r["a"],r["b"],r["status"],r["has_second"],r["same_stem"],
                r["other_genitive"],r["available_triple"],r["linked_triple"],r["codes"],r["source_codes"],
                *(r["modes"][m]["count"] for m in MODES),*(r["modes"][m]["hit"] for m in MODES),
                r["losses"],r["context"]]
    tsv(out/"baglantilar.tsv",header,[cells(r) for r in rows])
    tsv(out/"kayiplar.tsv",header,[cells(r) for r in rows if r["losses"]])
    return dict(phase="P499",source_run=RUN.name,totals=totals,checks=checks,rows=rows,controls=ctl,
                comparison=comparison,agent_draft=True,relation_gold=False,independent_evaluation=False,
                applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
