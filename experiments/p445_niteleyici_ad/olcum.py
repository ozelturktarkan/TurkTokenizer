"""İkinci geçiş. Hedef konum ve beklenen yollar yalnız iz dosyası kapandıktan sonra okunur."""
import csv
from .hazirla import HERE, RUN, read, lines, require, write
from .nitele import MODES


def compare(x,q):
    i=q["pos"]
    unit=x["units"][i]
    words=[v["raw"] for v in x["units"]]
    keys=unit["keys"]
    trace=next((v for v in x["traces"] if v["index"]==i),None)
    target=q["head"]
    available=q["expected"] in keys
    ready=available and (target is None or bool(x["units"][target]["keys"]))
    scores={}
    for mode in MODES:
        m=trace["modes"][mode] if trace else dict(head=None,linked=None,branches=[],compatible=[],kept=keys)
        head=m["linked"]
        expected=target is not None
        correct=head==target and expected and q["expected"] in m["compatible"]
        scores[mode]=dict(head=m["head"],linked=head,branches=m["branches"],
            compatible=m["compatible"],kept=m["kept"],expected_link=correct,
            position=expected and head==target,wrong_head=head is not None and head!=target,
            lost=available and q["expected"] not in m["kept"],
            unique=m["kept"]==[q["expected"]],
            source_kept=q["source"] in m["kept"] if q["source"] else None)
    return dict(id=x["id"],words=words,question=q,available=available,ready=ready,
                location=trace["location"] if trace else None,detected=bool(trace),
                other_indices=[v["index"] for v in x["traces"] if v["index"]!=i],
                modes=scores,applied=False)


def counts(rows,mode):
    scores=[v["modes"][mode] for v in rows]
    pos=[v for v in rows if v["question"]["head"] is not None]
    neg=[v for v in rows if v["question"]["head"] is None]
    return dict(n=len(rows),positive=len(pos),negative=len(neg),
                target_missing=sum(not r["ready"] for r in rows),
                detected=sum(r["detected"] for r in rows),
                position=sum(s["position"] for s in scores),
                correct=sum(s["expected_link"] for s in scores),
                extra=sum(s["wrong_head"] for s in scores),
                no_link=sum(v["modes"][mode]["linked"] is None for v in pos),
                false_link=sum(v["modes"][mode]["linked"] is not None for v in neg),
                negative_preserved=sum(v["ready"] and v["detected"] and not v["modes"][mode]["lost"]
                    and v["modes"][mode]["linked"] is None for v in neg),
                limited_negative=sum(bool(v["location"]) and "neighbor_missing" in v["location"]["guards"] for v in neg),
                lost=sum(s["lost"] for s in scores),unique=sum(s["unique"] for s in scores),
                source_count=sum(s["source_kept"] is not None for s in scores),
                source_kept=sum(s["source_kept"] is True for s in scores),
                branches={b:sum(b in s["branches"] for s in scores) for b in ("K15.3","K16.2")})


def summarize(out,checks):
    notes=read(HERE/"beklentiler.json")["items"]
    rows=[compare(x,notes[x["id"]]) for x in lines(out/"izler.jsonl")]
    require(len(rows)==len(notes)==16 and {r["id"] for r in rows}==set(notes),"Ana kapsam")
    ctl=read(out/"kontroller.json")["rows"]
    require(len(ctl)==6 and not set(notes)&{r["code"] for r in ctl},"Ayrı küme")
    totals=dict(all=len(rows),groups={},controls=dict(n=len(ctl),kept=sum(v["kept"] for v in ctl)))
    for group in ("train","design"):
        part=[r for r in rows if r["question"]["group"]==group]
        totals["groups"][group]={m:counts(part,m) for m in MODES}
    write(out/"karsilastirma.json",dict(phase="P445",rows=rows,agent_draft=True,applied=False))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        t=csv.writer(f,delimiter="\t",lineterminator="\n")
        t.writerow(["Kod","Grup","Adres","Hedef","Konum","Beklenen tür","Beklenen baş","Koşul","Olası baş",
                    "Bağlanan baş","Dal","Beklenen bağ","Beklenen yol elendi","Kaynak yolu kaldı","Yol sayısı",
                    "Öbek","Sınırlar","Cümle"])
        for r in rows:
            q=r["question"]
            def label(i):
                return f"{r['words'][i]} ({i})" if i is not None else ""
            loc=r["location"] or dict(cue="",guards=[])
            for m,s in r["modes"].items():
                t.writerow([r["id"],q["group"],q["address"],r["words"][q["pos"]],q["pos"],q["role"],
                            label(q["head"]),m,label(s["head"]),label(s["linked"]),",".join(s["branches"]),
                            int(s["expected_link"]),int(s["lost"]),s["source_kept"],len(s["kept"]),
                            loc["cue"],",".join(loc["guards"])," ".join(r["words"])])
    return dict(phase="P445",source_run=RUN.name,rows=rows,totals=totals,checks=checks,
                agent_draft=True,independent_evaluation=False,applied=False)
