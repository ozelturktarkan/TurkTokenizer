"""İzler kapandıktan sonra P446 ölçütü ve ayrı güvenlik denetimleri."""
import csv
from .hazirla import HERE,PREV,RUN,read,lines,write,require
from .bag import MODES

GROUPS=("keep","miss","special","extra","mood")


def compare(code,q,records,wanted):
    x=records[q["sid"]]
    u=x["units"][q["index"]]
    require(u["address"]==q["position"] and u["raw"]==q["word"],code)
    trace=next((t for t in x["traces"] if t["index"]==q["index"]),None)
    group=q["group"]
    if trace is None:
        require(group=="mood",code)
        empty=dict(kind=None,linked=None,reason="not_detected",branches=[],kept=u["keys"],compatible=[])
        trace=dict(modes={m:empty for m in MODES},later=[],event=None,competing=False,witness=[])
    initial=trace["modes"]["first"]
    head_key=wanted.get(code) if group!="mood" else q["head_source"]
    def unit(addr):
        sid,i=addr.split("/")
        return records[sid]["units"][int(i)]
    if head_key is not None:
        require(head_key in unit(q["anchor"])["keys"],code)
    scores={}
    for m,b in trace["modes"].items():
        link=b["linked"]
        kept=b["kept"]
        role="noun" if q["task"]=="noun" else "action"
        correct=(group in ("miss","keep") and link==q["anchor"] and role==b["kind"]
                 and q["expected"] in b["compatible"])
        retained=q["expected"] in kept if q["expected"] else None
        source=q["source"] in kept if q["source"] in u["keys"] else None
        if group=="mood":
            ok=link==q["anchor"] and b["kind"]=="action" and "K15.2" in b["branches"]
        elif group=="extra":
            ok=link is None and source is True
        elif group=="special":
            ok=retained and (link is None if q["task"]=="predicative" else
                             link==q["anchor"] and b["kind"]=="noun")
        else:
            ok=correct
        evidence=[k for h in trace["later"] if h["head"]==link for k in h["keys"]]
        scores[m]=dict(linked=link,word=unit(link)["raw"] if link else None,
            kind=b["kind"],reason=b["reason"],branches=b["branches"],kept=kept,
            compatible=b["compatible"],correct=correct,ok=ok,retained=retained,source_kept=source,
            head_evidence=head_key in evidence if group=="miss" else None,
            same_keys=set(kept)==set(initial["kept"]),same_link=link==initial["linked"],
            unique=bool(q["expected"]) and kept==[q["expected"]])
    return dict(id=code,question=q,event=trace["event"],competing=trace["competing"],
                later=trace["later"],witness=trace["witness"],head_key=head_key,
                modes=scores,applied=False)


def totals(rows,m):
    result={}
    for g in GROUPS:
        scores=[r["modes"][m] for r in rows if r["question"]["group"]==g]
        result[g]=dict(n=len(scores),ok=sum(s["ok"] for s in scores),
           retained=sum(s["retained"] is True for s in scores),
           source_kept=sum(s["source_kept"] is True for s in scores),
           source_missing=sum(s["source_kept"] is None for s in scores),
           unchanged=sum(s["same_link"] and s["same_keys"] for s in scores))
    primary=[r for r in rows if r["question"]["group"] in ("keep","miss","special")]
    direct=[r for r in primary if r["question"]["group"]!="special"]
    distinct={}
    for r in direct:
        q=r["question"]
        distinct.setdefault((q["signature"],q["index"]),[]).append(r["modes"][m]["correct"])
    scores=[r["modes"][m] for r in primary]
    return dict(groups=result,n=len(primary),direct=len(direct),correct=sum(s["correct"] for s in scores),
        distinct=len(distinct),distinct_correct=sum(all(h) for h in distinct.values()),
        head_evidence=sum(s["head_evidence"] is True for s in scores),
        retained=sum(s["retained"] for s in scores),source_kept=sum(s["source_kept"] for s in scores),
        unique=sum(s["unique"] for s in scores),
        no_link=sum(r["modes"][m]["linked"] is None for r in direct),
        recovered=[r["id"] for r in direct if r["question"]["group"]=="miss" and r["modes"][m]["correct"]],
        regressed=[r["id"] for r in direct if r["question"]["group"]=="keep" and not r["modes"][m]["correct"]])


def summarize(out,checks):
    notes=read(HERE/"beklentiler.json")["items"]
    records={x["sid"]:x for x in lines(out/"izler.jsonl")}
    wanted={v["code"]:v["expected_source"] for v in read(PREV/"kosu_incelemesi.json")["unmatched"]}
    rows=[compare(code,q,records,wanted) for code,q in notes.items()]
    ctl=read(out/"kontroller.json")["rows"]
    require(len(records)==39 and len(rows)==45 and len(ctl)==6,"Kapsam")
    summary=dict(modes={m:totals(rows,m) for m in MODES},controls=dict(n=6,kept=sum(c["kept"] for c in ctl)))
    base=summary["modes"]["first"]
    require(base["correct"]==29 and not base["regressed"] and not base["recovered"] and
            base["retained"]==33 and base["source_kept"]==20 and base["distinct"]==33,
            "P446 başlangıç karşılaştırması")
    write(out/"karsilastirma.json",dict(phase="P447",rows=rows,agent_draft=True,applied=False))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        tab=csv.writer(f,delimiter="\t",lineterminator="\n")
        tab.writerow(["Kod","Grup","Adres","Sözcük","Görev","Kayıtlı baş","İlk eylem","Sonraki eylemler",
                      "Koşul","Bağ","Baş","Dal","Gerekçe","Grup ölçütü","Öneri kaldı","Kaynak kaldı",
                      "Baş kanıtı","Kalan yollar","Cümle"])
        for r in rows:
            q=r["question"]
            text=" ".join(u["raw"] for u in records[q["sid"]]["units"])
            for m,b in r["modes"].items():
                tab.writerow([r["id"],q["group"],q["position"],q["word"],q["task"],q["anchor"],r["event"],
                    ",".join(h["head"] for h in r["later"]),m,b["linked"],b["word"],",".join(b["branches"]),
                    b["reason"],int(b["ok"]),b["retained"],b["source_kept"],b["head_evidence"],len(b["kept"]),text])
    return dict(phase="P447",source_run=RUN.name,totals=summary,rows=rows,checks=checks,
                agent_draft=True,independent_evaluation=False,applied=False)
