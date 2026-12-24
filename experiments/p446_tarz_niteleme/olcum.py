"""Kayıtlı izlerle arşiv önerilerini karşılaştır. İlk geçişe hedef verilmez."""
import csv
from .hazirla import HERE,RUN,read,lines,require,write
from .bag import MODES

TASKS=("local","previous","noun","predicative","equative")
EXPECTED={"local":"action","previous":"action","noun":"noun"}


def compare(code,q,x):
    i=q["index"]
    u=x["units"][i]
    t=next((z for z in x["traces"] if z["index"]==i),None)
    require(u["address"]==q["position"] and u["raw"]==q["word"],code)
    keys=u["keys"]
    expected=EXPECTED.get(q["task"])
    scores={}
    for mode in MODES:
        m=t["modes"][mode] if t else dict(kind=None,head=None,linked=None,reason="no_signal",
            branches=[],compatible=[],kept=keys,ambiguous=False)
        link=m["linked"]
        role=bool(link and m["kind"]==expected)
        hit=role and link==q["anchor"] and q["expected"] in m["compatible"]
        scores[mode]=dict(kind=m["kind"],proposal=m["head"],linked=link,reason=m["reason"],
            branches=m["branches"],ambiguous=m["ambiguous"],kept=m["kept"],compatible=m["compatible"],
            role_match=role,correct=hit,wrong=bool(expected and link and not hit),
            retained=q["expected"] in m["kept"],source_kept=q["source"] in m["kept"],
            unique=m["kept"]==[q["expected"]],anchor_match=bool(link and link==q["anchor"]))
    return dict(id=code,question=q,detected=t is not None,available=q["expected"] in keys,
                source_available=q["source"] in keys,event=t["event"] if t else None,
                event_type=t["event_type"] if t else None,direction=t["direction"] if t else None,
                modes=scores,applied=False)


def counts(rows,mode):
    pairs=[(r["question"]["task"],r["modes"][mode]) for r in rows]
    scores=[s for k,s in pairs]
    positive=[s for k,s in pairs if k in EXPECTED]
    return dict(n=len(rows),positive=len(positive),detected=sum(r["detected"] for r in rows),
        missing=sum(not r["available"] for r in rows),correct=sum(s["correct"] for s in positive),
        wrong=sum(s["wrong"] for s in positive),no_link=sum(s["linked"] is None for s in positive),
        lost=sum(r["available"] and not s["retained"] for r,s in zip(rows,scores)),
        retained=sum(s["retained"] for s in scores),source_kept=sum(s["source_kept"] for s in scores),
        unique=sum(s["unique"] for s in scores),ambiguous=sum(s["ambiguous"] for s in scores),
        linked=sum(s["linked"] is not None for s in scores),
        branches={k:sum(k in s["branches"] for s in scores) for k in ("K15.2","K15.3")})


def summarize(out,checks):
    notes=read(HERE/"beklentiler.json")["items"]
    traces={x["sid"]:x for x in lines(out/"izler.jsonl")}
    rows=[compare(code,q,traces[q["sid"]]) for code,q in notes.items()]
    require(len(rows)==36 and len(traces)==33,"Ana konumlar")
    ctl=read(out/"kontroller.json")["rows"]
    require(len(ctl)==6 and not set(traces)&{c["code"] for c in ctl},"Ayrı grup")
    targets={q["position"] for q in notes.values()}
    extras=[dict(address=x["units"][t["index"]]["address"],word=x["units"][t["index"]]["raw"],
                 linked=t["modes"]["context"]["linked"])
            for x in traces.values() for t in x["traces"] if x["units"][t["index"]]["address"] not in targets]
    groups={task:{m:counts([r for r in rows if r["question"]["task"]==task],m) for m in MODES}
            for task in TASKS}
    totals=dict(all=len(rows),groups=groups,modes={m:counts(rows,m) for m in MODES},
                controls=dict(n=len(ctl),kept=sum(c["kept"] for c in ctl)),extras=len(extras))
    previous={r["question"]["address"]:r for r in read(RUN/"result.json")["rows"] if r["question"]["address"]}
    replay=[]
    for r in rows:
        q=r["question"]
        if q["position"] not in previous:
            continue
        old=previous[q["position"]]["modes"]["joint"]
        new=r["modes"]["noun"]
        addr=f"{q['sid']}/{old['linked']}" if old["linked"] is not None else None
        replay.append(dict(code=r["id"],same_head=addr==new["linked"],same_keys=set(old["kept"])==set(new["kept"])))
    require(len(replay)==4,"P445 ortak konumları")
    write(out/"karsilastirma.json",dict(phase="P446",rows=rows,extras=extras,replay=replay,
                                        agent_draft=True,applied=False))
    units=read(HERE/"girdiler.json")["sentences"]
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        t=csv.writer(f,delimiter="\t",lineterminator="\n")
        t.writerow(["Kod","Adres","Sözcük","Ölçüm","Önerilen tür","Arşiv bağı","Arşiv başı","Koşul","Dal",
                    "Önerilen bağ","Bağlanan baş","Gerekçe","Baş ve yol","Öneri kaldı","Kaynak kaldı",
                    "Kalan yol","Eylem türü","Cümle"])
        for r in rows:
            q=r["question"]
            sentence=" ".join(u["raw"] for u in traces[q["sid"]]["units"])
            for m,s in r["modes"].items():
                link=s["linked"]
                name=""
                if link:
                    sid,j=link.split("/")
                    name=units[sid][int(j)]["raw"]
                t.writerow([r["id"],q["position"],q["word"],q["task"],q["role"],q["anchor"],q["anchor_word"],
                    m,",".join(s["branches"]),link,name,s["reason"],int(s["correct"]) if q["task"] in EXPECTED else "",
                    int(s["retained"]),int(s["source_kept"]),len(s["kept"]),r["event_type"],sentence])
    return dict(phase="P446",source_run=RUN.name,rows=rows,totals=totals,checks=checks,extras=extras,replay=replay,
                agent_draft=True,independent_evaluation=False,applied=False)
