"""İzler kapandıktan sonra P453'ün değişmeyen karşılıklarını bağla."""
from collections import Counter
import csv
from .hazirla import HERE,RUN,read,lines,write,require
from .bag import MODES,PRIMARY


def score(q,t,m):
    paths=t["modes"][m]
    span=t["previous"] if m=="p453" else t["span"]
    hit=q["source"] in paths
    status="ertele" if not paths else "yol_farki" if not hit else "sinir_farki" if q["span"]!=span else "uyum"
    return dict(n=len(paths),source=hit,verdict=status,unique=status=="uyum" and len(paths)==1)


def tally(rows):
    out={}
    for mode in MODES:
        vals=[r["scores"][mode] for r in rows]
        out[mode]=dict(total=len(vals),verdicts=dict(Counter(v["verdict"] for v in vals)),
                       source=sum(v["source"] for v in vals),unique=sum(v["unique"] for v in vals),
                       multiple=sum(v["verdict"]=="uyum" and v["n"]>1 for v in vals))
    return out


def summarize(out,checks):
    data=read(HERE/"girdiler.json")
    goal=read(HERE/"hedefler.json")
    old={t["position"]:t for s in lines(RUN/"izler.jsonl") for t in s["traces"]}
    all_traces=list(lines(out/"izler.jsonl"))
    traces={t["position"]:t for t in all_traces}
    require(len(traces)==len(all_traces)==1220 and traces.keys()==old.keys(),"İzler")
    for pos,t in traces.items():
        v=old[pos]
        require(t["kept"]==v["kept"] and not t["applied"] and t["previous"]==v["span"]
                and t["modes"]["p453"]==v["modes"]["baglam"]
                and all(set(keys)<=set(v["modes"]["ad"]) for keys in t["modes"].values()),pos)
    rows=[]
    unique={}
    for pos,q in goal["items"].items():
        t=traces[pos]
        text=data[q["sid"]]
        scores={m:score(q,t,m) for m in MODES}
        row=dict(position=pos,name=q["name"],raw=q["raw"],old_name=text[slice(*t["previous"])],
                 proposed=text[slice(*t["span"])],scores=scores,step=t["step"],proof=t["proof"],
                 first_gain=next((m for m in MODES if scores[m]["verdict"]=="uyum"),None),
                 source_kept=q["source"] in t["kept"],applied=False)
        rows.append(row)
        key=(q["signature"],q["start"])
        unique.setdefault(key,row)
    base=goal["baseline"]
    def good(m):
        return {r["position"] for r in rows if r["scores"][m]["verdict"]=="uyum"}
    def single(m):
        return {r["position"] for r in rows if r["scores"][m]["unique"]}
    original=set(base["keep_matches"])
    singles=set(base["keep_unique"])
    require(len(rows)==37 and len(unique)==36 and good("p453")==original and single("p453")==singles,
            "P453 başlangıç durumu")
    movements={}
    for a,b in zip(MODES,MODES[1:]):
        movements[b]=dict(gained=sorted(good(b)-good(a)),lost=sorted(good(a)-good(b)),
                          lost_unique=sorted(single(a)-single(b)))
    final=good(PRIMARY)
    comparison=dict(modes=tally(rows),deduplicated=tally(list(unique.values())),changes=movements,
                    preserved=sorted(original & final),lost=sorted(original-final),
                    preserved_unique=sorted(singles & single(PRIMARY)),lost_unique=sorted(singles-single(PRIMARY)),
                    unchanged=[p for p in sorted(original) if traces[p]["modes"][PRIMARY]==old[p]["modes"]["baglam"]
                               and traces[p]["span"]==old[p]["span"]],
                    recovered=sorted(set(base["deferred"]) & final),
                    boundary_fixed=sorted(set(base["boundary"]) & final),
                    unresolved=sorted(goal["items"].keys()-final),
                    reference_only=sorted(good("basvuru")-final),applied=False)
    write(out/"karsilastirma.json",comparison)
    controls=[]
    for pos,q in goal["controls"].items():
        t=traces[pos]
        prior=old[pos]
        controls.append(dict(position=pos,raw=q["raw"],status=q["status"],n=len(t["kept"]),
                             unchanged=t["span"]==prior["span"] and all(keys==prior["modes"]["baglam"]
                             for keys in t["modes"].values()) and t["kept"]==prior["kept"],
                             proposed=bool(t["modes"]["basvuru"]),source_present=q["source"] in t["kept"]))
    extra={}
    for pos,q in goal["extra"].items():
        t=traces[pos]
        extra[pos]=dict(raw=q["raw"],source_retained=q["source"] in t["kept"],old=q["context"],
                        source_in_proposal=q["source"] in t["modes"][PRIMARY],
                        unchanged=all(keys==old[pos]["modes"]["baglam"] for keys in t["modes"].values())
                                  and t["span"]==old[pos]["span"],name=q["name"])
    outside={k:v for k,v in traces.items() if k not in goal["items"] and k not in goal["controls"]}
    side=dict(rows=controls,counts=dict(Counter(c["status"] for c in controls)),extra=extra,
              outside_changes=[k for k,t in outside.items() if t["span"]!=t["previous"] or
                               any(keys!=old[k]["modes"]["baglam"] for keys in t["modes"].values())],
              reserved=read(HERE/"preparation.json")["inventory"]["cache"]["controls"],nearby=goal["nearby"],
              checks=checks,included_in_main=False,applied=False)
    write(out/"kontroller.json",side)
    totals=dict(main=len(rows),main_unique=len(unique),controls=len(controls),traces=len(traces),
                stages=comparison["modes"],primary=PRIMARY,kept=sum(r["source_kept"] for r in rows),
                recovered=len(comparison["recovered"]),fixed=len(comparison["boundary_fixed"]),
                preserved=len(comparison["preserved"]),single_kept=len(comparison["preserved_unique"]),
                unchanged=len(comparison["unchanged"]),stable_controls=sum(c["unchanged"] for c in controls),
                stable_extra=sum(c["unchanged"] and c["source_retained"] for c in extra.values()),
                reference_only=len(comparison["reference_only"]))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f,delimiter="\t")
        w.writerow(["grup","adres","yazım","arşiv_adı","eski_ad","öneri",*MODES,"ilk_uyum","ana_yol_sayısı","korundu"])
        for r in rows:
            w.writerow(["ana",r["position"],r["raw"],r["name"],r["old_name"],r["proposed"],
                        *(r["scores"][m]["verdict"] for m in MODES),r["first_gain"],
                        r["scores"][PRIMARY]["n"],int(r["source_kept"])])
        for r in controls:
            w.writerow([r["status"],r["position"],r["raw"]]+[""]*(len(MODES)+5)+[int(r["unchanged"])])
    return dict(phase="P454",totals=totals,rows=rows,comparison=comparison,controls=side,checks=checks,
                independent_evaluation=False,agent_draft=True,applied=False,production_changed=False,
                training_applied=False,calibration_applied=False,sealed_test_used=False)
