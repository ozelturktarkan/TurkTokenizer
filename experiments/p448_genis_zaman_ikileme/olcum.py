"""İz dosyası kapandıktan sonra çift, kaynak ve görev karşılaştırması."""
import csv
from .hazirla import HERE,RUN,read,lines,write,require
from .bag import MODES


def evaluate(code,q,x):
    words={v["start"]:v for v in x["units"]}
    pair=[words.get(q["start"]),words.get(q["second"])]
    aligned=all(u and u["raw"]==q[k] and u["kind"]=="WORD" for u,k in zip(pair,("left","right")))
    pools=[v["keys"] if v and aligned and v["complete"] else [] for v in pair]
    t=next((v for v in x["traces"] if v["starts"]==[q["start"],q["second"]]),None)
    paths=t["paths"] if t else []
    want=[q["expected_left"],q["expected_right"]]
    src=[q["source_left"],q["source_right"]]
    time=q["usage"]=="zaman"
    available=[key in pool if time else None for key,pool in zip(want,pools)]
    source_available=[key in pool if key is not None else None for key,pool in zip(src,pools)]
    decision={}
    for m in MODES:
        s=t["modes"][m] if t else dict(role="defer",branches=[],accepted=[],kept=pools,applied=False)
        emitted=s["accepted"]
        kept=s["kept"]
        decision[m]=dict(role=s["role"],branches=s["branches"],accepted=emitted,kept=kept,
            left_match=time and any(k[0]==want[0] for k in emitted),
            right_match=time and any(k[1]==want[1] for k in emitted),
            pair_match=time and want in emitted,unique=time and emitted==[want],
            wrong_time=bool(emitted) and not time,role_match=s["role"]==q["usage"],
            intact=aligned and all(pools) and kept==pools,
            lost=[bool(available[i]) and want[i] not in kept[i] for i in (0,1)],
            source_kept=[key in kept[i] if source_available[i] else None for i,key in enumerate(src)])
    cues={}
    if t:
        for name in ("nominal","predicate"):
            i=t["cue"][name]
            if i is not None:
                cues[name]=dict(raw=x["units"][i]["raw"],start=x["units"][i]["start"])
        cues["conjunction"]=t["cue"]["conjunction"]
    return dict(id=code,question=q,aligned=bool(aligned),available=available,source_available=source_available,
                paths=paths,common=bool(t and t["common"]),possible=time and want in paths,
                cues=cues,modes=decision,applied=False)


def counts(rows,mode):
    scores=[r["modes"][mode] for r in rows]
    time=[r for r in rows if r["question"]["usage"]=="zaman"]
    other=[r for r in rows if r["question"]["usage"]!="zaman"]
    return dict(n=len(rows),temporal=len(time),other=len(other),aligned=sum(r["aligned"] for r in rows),
        forms=sum(bool(r["paths"]) for r in rows),reachable=sum(r["possible"] for r in time),
        matches=sum(s["pair_match"] for s in scores),unique=sum(s["unique"] for s in scores),
        one_side=[sum(s[k] for s in scores) for k in ("left_match","right_match")],
        false_time=sum(s["wrong_time"] for s in scores),
        other_intact=sum(r["modes"][mode]["intact"] for r in other),
        unbound=sum(not r["modes"][mode]["accepted"] for r in time),
        deferred=sum(s["role"]=="defer" for s in scores),
        lost=[sum(s["lost"][i] for s in scores) for i in (0,1)],
        source_known=[sum(r["source_available"][i] is not None for r in rows) for i in (0,1)],
        source_available=[sum(r["source_available"][i] is True for r in rows) for i in (0,1)],
        source_kept=[sum(s["source_kept"][i] is True for s in scores) for i in (0,1)],
        roles={role:dict(n=sum(r["question"]["usage"]==role for r in rows),
                         correct=sum(r["question"]["usage"]==role and r["modes"][mode]["role_match"]
                                     for r in rows)) for role in ("zaman","tarz","sıfat")})


def income(q,x):
    unit=next((u for u in x["units"] if u["start"]==q["start"] and u["raw"]==q["word"]),None)
    keys=unit["keys"] if unit and unit["complete"] else []
    import json
    noun=[k for k in keys if json.loads(k)==["gelir","NOUN",[],"NOUN"]]
    overlapping=[t for t in x["traces"] if q["start"] in t["starts"]]
    modes={m:dict(linked=any(t["modes"][m]["accepted"] for t in overlapping),
                  kept=bool(noun) and all(noun[0] in t["modes"][m]["kept"][t["starts"].index(q["start"])]
                                          for t in overlapping)) for m in MODES}
    return dict(code=x["code"],position=q["position"],available=bool(noun),modes=modes,applied=False)


def summarize(out,checks):
    notes=read(HERE/"beklentiler.json")["items"]
    controls=read(HERE/"ayri_kontrol.json")
    records={r["code"]:r for r in lines(out/"izler.jsonl")}
    require(len(records)==50 and set(records)==set(notes)|set(controls["items"])
            and not controls["include_in_main"],"44 çift ve altı gelir adı")
    rows=[evaluate(c,q,records[c]) for c,q in notes.items()]
    ctl=[income(q,records[c]) for c,q in controls["items"].items()]
    write(out/"kontroller.json",dict(phase="P448",rows=ctl,include_in_main=False,applied=False))
    extras=[dict(code=c,starts=t["starts"],role=t["modes"]["joint"]["role"])
            for c,x in records.items() for t in x["traces"]
            if c not in notes or t["starts"]!=[notes[c]["start"],notes[c]["second"]]]
    texts=read(HERE/"girdiler.json")
    totals=dict(groups={},controls={m:dict(n=len(ctl),available=sum(r["available"] for r in ctl),
                  kept=sum(r["modes"][m]["kept"] for r in ctl),linked=sum(r["modes"][m]["linked"] for r in ctl))
                  for m in MODES},extra=len(extras))
    for split in ("TRAIN","CALIB"):
        batch=[r for r in rows if r["question"]["split"]==split]
        totals["groups"][split]={m:counts(batch,m) for m in MODES}
    write(out/"karsilastirma.json",dict(phase="P448",rows=rows,extras=extras,agent_draft=True,applied=False))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        tab=csv.writer(f,delimiter="\t",lineterminator="\n")
        tab.writerow(["Kod","Küme","Alan","Adres","Çift","Arşiv görevi","Koşul","Görev önerisi","Dallar",
            "Olası çift","Uyumlu çift","Sol uydu","Sağ uydu","Aynı çift","Sol kaynak kaldı","Sağ kaynak kaldı",
            "Sol yol sayısı","Sağ yol sayısı","Yargı adayı","Ad adayı","Bağlaç olasılığı","Cümle"])
        for r in rows:
            q=r["question"]
            for m,s in r["modes"].items():
                timed=q["usage"]=="zaman"
                tab.writerow([r["id"],q["split"],q["domain"],q["position"],q["pair"],q["usage"],m,s["role"],
                    ",".join(s["branches"]),len(r["paths"]),len(s["accepted"]),
                    s["left_match"] if timed else "",s["right_match"] if timed else "",s["pair_match"] if timed else "",
                    *s["source_kept"],len(s["kept"][0]),len(s["kept"][1]),
                    r["cues"].get("predicate",{}).get("raw"),r["cues"].get("nominal",{}).get("raw"),
                    r["cues"].get("conjunction"),texts[r["id"]]])
    return dict(phase="P448",source_run=RUN.name,totals=totals,rows=rows,checks=checks,extras=extras,
                agent_draft=True,independent_evaluation=False,applied=False)
