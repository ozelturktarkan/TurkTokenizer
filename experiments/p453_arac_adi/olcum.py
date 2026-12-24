"""Kapanmış izlere arşiv adreslerini bağla. İki kontrol grubunu paydadan ayır."""
from collections import Counter
import csv
from .hazirla import HERE,lines,read,write,require
from .bag import MODES,unpack


def compare(q,t,text):
    pos=q["position"]
    gold=q["source"]
    main=q["status"]=="multiple"
    require(t["raw"]==q["raw"] and t["start"]==q["start"] and t["position"]==pos and
            len(t["kept"])==q["candidates"] and (gold in t["kept"])==main and not t["applied"],pos)
    observed=text[slice(*t["span"])] if t["span"] else None
    span_ok=t["span"]==q["span"]
    scores={}
    for mode in MODES:
        choice=t["modes"][mode]
        hit=gold in choice
        boundary=mode=="bicim" or span_ok
        verdict=("ertele" if not choice else "yol_farki" if not hit else
                 "sinir_farki" if not boundary else "uyum")
        scores[mode]=dict(n=len(choice),source=hit,verdict=verdict,unique=hit and boundary and len(choice)==1,
                          others=len(set(choice)-{gold}))
    pieces=[p for p in t["parts"] if p["key"]==gold]
    same=[v for v in t["parts"] if v["key"]!=gold and any(
          v["tail"]==a["tail"] and v["head"]==a["head"] for a in pieces)]
    ready=[v["key"] for v in t["parts"] if v["family"]=="hazir" and
           unpack(v["key"])[2]==unpack(gold)[2][1:]]
    return dict(position=pos,phase=q["phase"],status=q["status"],signature=q["signature"],
                raw=q["raw"],name=q["name"],observed=observed,span_ok=span_ok,reason=t["reason"],
                candidates=len(t["kept"]),source_present=gold in t["kept"],ready_tail=sorted(set(ready)),
                segments_match=any(v["pieces"]==q["segments"] for v in pieces),
                rivals={v["key"]:v["family"] for v in same},scores=scores if main else {},
                cues=sorted({v["raw"] for v in t["cues"]}),applied=False)


def aggregate(rows):
    scores={}
    for mode in MODES:
        vals=[r["scores"][mode] for r in rows]
        scores[mode]=dict(total=len(vals),verdicts=dict(Counter(v["verdict"] for v in vals)),
                          source=sum(v["source"] for v in vals),unique=sum(v["unique"] for v in vals),
                          other_paths=sum(v["others"] for v in vals),
                          multiple=sum(v["n"]>1 for v in vals))
    return scores


def summarize(out,checks):
    data=read(HERE/"girdiler.json")
    goal=read(HERE/"hedefler.json")
    records=list(lines(out/"izler.jsonl"))
    traces={t["position"]:t for rec in records for t in rec["traces"]}
    units={u["address"]:u for rec in records for u in rec["units"]}
    require(len(records)==len(data)==84 and len(units)==1356 and len(traces)==1220
            and {r["sid"] for r in records}==set(data),"TRAIN iz kapsamı")
    for pos,t in traces.items():
        m=t["modes"]
        require(units[pos]["keys"]==t["kept"] and not t["applied"] and
                set(m["baglam"])<=set(m["ad"])<=set(m["bicim"])<=set(t["kept"]),pos)
    def batch(group):
        return [compare(q,traces[pos],data[q["sid"]]) for pos,q in goal[group].items()]
    rows=batch("items")
    separate=batch("controls")
    require(len(rows)==37 and len(separate)==49 and
            not set(goal["items"]).intersection(goal["controls"]),"Ana grup")
    reserved=goal["nearby"]
    require(traces[reserved]["reason"]=="ayri_kontrol" and not any(traces[reserved]["modes"].values()),reserved)
    extras={p:dict(raw=t["raw"],modes=t["modes"],reason=t["reason"]) for p,t in traces.items()
            if p not in goal["items"] and p not in goal["controls"] and t["modes"]["bicim"]}
    unique={}
    for r in rows:
        q=goal["items"][r["position"]]
        tag=(r["signature"],q["start"])
        if tag in unique:
            other=unique[tag]
            require(all(r[k]==other[k] for k in ("scores","raw","observed","span_ok","reason")),r["position"])
        else:
            unique[tag]=r
    controls=dict(rows=separate,counts=dict(Counter(r["status"] for r in separate)),
                  ready_tail=sum(bool(r["ready_tail"]) for r in separate),
                  proposals=[p for p in goal["controls"] if traces[p]["modes"]["baglam"]],
                  nearby=reserved,reserved=read(HERE/"preparation.json")["inventory"]["cache"]["controls"],
                  included_in_main=False,checks=checks,applied=False)
    write(out/"kontroller.json",controls)
    groups={name:aggregate([r for r in rows if r["raw"]==name]) for name in sorted({r["raw"] for r in rows})}
    modes=aggregate(rows)
    comparison=dict(modes=modes,by_form=groups,deduplicated=aggregate(list(unique.values())),
                    extras=extras,applied=False)
    write(out/"karsilastirma.json",comparison)
    totals=dict(main=len(rows),main_unique=len(unique),controls=len(separate),separate=controls["counts"],
                traces=len(traces),records=len(records),preserved=sum(r["source_present"] for r in rows),
                segments=sum(r["segments_match"] for r in rows),span=sum(r["span_ok"] for r in rows),
                rivals=dict(Counter(f for r in rows for f in set(r["rivals"].values()))),
                reasons=dict(Counter(r["reason"] for r in rows)),extra_form=len(extras),
                extra_context=sum(bool(t["modes"]["baglam"]) for t in extras.values()),
                modes=modes)
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f,delimiter="\t")
        w.writerow(["grup","adres","yazım","arşiv_adı","önerilen_ad","aday","biçim","ad","bağlam",
                    "gerekçe","bağlam_sözcükleri","rakip_yol","hazır_kök_dış_ek_uyumu"])
        for r in rows+separate:
            w.writerow(["ana" if r["scores"] else r["status"],r["position"],r["raw"],r["name"],
                        r["observed"],r["candidates"],*(r["scores"][m]["verdict"] if r["scores"] else "" for m in MODES),
                        r["reason"]," / ".join(r["cues"]),len(r["rivals"]),int(bool(r["ready_tail"]))])
    return dict(phase="P453",checks=checks,totals=totals,rows=rows,comparison=comparison,controls=controls,
                agent_draft=True,independent_evaluation=False,training_applied=False,calibration_applied=False,
                production_changed=False,sealed_test_used=False,applied=False)
