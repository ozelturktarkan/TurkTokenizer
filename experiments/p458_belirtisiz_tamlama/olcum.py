"""Önce doğal izler kapanır. Ardından P435 kaynak anahtarlarıyla karşılaştırılır."""
import csv
from collections import Counter
from .bag import MODES
from .hazirla import HERE, RUN, PREV, lines, read, write, require


def score(q,t):
    left=t["left"] or {}
    outer=t["outer"]
    same=left.get("position")==q["left"]
    noun=same and q["left_source"] in left.get("noun",[])
    adj=same and q["left_source"] in left.get("adj",[])
    modes={}
    for name in MODES:
        keys=t["modes"][name]
        head=q["source"] in keys
        modes[name]=dict(n=len(keys),head=head,pair=head and noun,
                         single=head and noun and len(keys)==len(left["noun"])==1,
                         left_diff=bool(keys) and not noun,head_diff=bool(keys) and not head)
    outer_ok=(bool(outer and outer["position"]==q["outer"] and q["outer_source"] in outer["keys"])
              if q["outer"] else None)
    return dict(**q,predicted_scope=t["scope"],reason=t["reason"],outer_ok=outer_ok,
                actual_outer=outer,gap=t["gap"],left_noun=noun,left_adj=adj,refs=t["refs"],
                adj_rival=bool(left.get("adj")),branch=t["branch"],scores=modes,
                source_kept=q["source"] in t["kept"],applied=False)


def aggregate(rows):
    result={}
    for m in MODES:
        v=[r["scores"][m] for r in rows]
        result[m]=dict(total=len(v),proposed=sum(bool(a["n"]) for a in v),deferred=sum(not a["n"] for a in v),
                       multiple=sum(a["n"]>1 for a in v),paths=sum(a["n"] for a in v),
                       **{k:sum(a[k] for a in v) for k in ("head","pair","single","left_diff","head_diff")})
    return result


def compare_prior(goal,ts):
    old={v["position"]:v for v in lines(RUN/"izler.jsonl")}
    require(set(ts)==set(old) and all(t["kept"]==old[k]["kept"] and not t["applied"] and not old[k]["applied"]
                                      for k,t in ts.items()),"P457 fiziksel kümesi")
    frozen=read(RUN/"kontroller.json")
    review=read(PREV/"kosu_incelemesi.json")
    require(frozen["previous"]==goal["previous"] and set(review["multiple"])==set(goal["prior_multiple"]),"P457 kayıtları")
    copies={}
    for k in goal["prior_multiple"]:
        former=old[k]["modes"]["ortak"]
        require(len(former)==3,k)
        copies[k]=dict(previous=former,physical=all(y in ts[k]["kept"] for y in former),
                       supported={m:sorted(set(ys)&set(former)) for m,ys in ts[k]["modes"].items()})
    mask=set(goal["separate"])
    require(len(mask)==2 and mask<=set(frozen["separate"]),"Önceki iki kontrol")
    require(all(not ({v["position"],v["left"]}&mask) for t in ts.values() for v in t["refs"]),"Kontrol tanığı")
    separate=set(frozen["separate"])-mask
    guard=goal["genitive_guard"]
    g=ts[guard["position"]]
    return dict(numeric=copies,prior_rerun=False,previous=goal["previous"],retained=len(old),
                left=frozen["left"],remaining=sorted(separate),
                other_proposals=sorted(k for k in separate if ts[k]["modes"]["ortak"]),
                genitive=dict(position=g["position"],raw=g["raw"],scope=g["scope"],
                              left=(g["left"] or {}).get("raw"),proposal=bool(g["modes"]["ortak"]),
                              kept=guard["source"] in g["kept"]),
                witness=goal["witness"],previous_uses=goal["uses"],applied=False)


def table(rows):
    yield ["adres","grup","sol","baş","aile","kapsam","dış_baş","dış_uyum","sol_ad","sol_sıfat",
           "tanık","gerekçe",*MODES,"ortak_baş","ortak_çift","ortak_tek_çift","tekrar_çift","kaynak_korundu"]
    for r in rows:
        s=r["scores"]
        yield [r["position"],r["scope"],r["left_raw"],r["raw"],r["group"],r["predicted_scope"],
               (r["actual_outer"] or {}).get("raw"),r["outer_ok"],int(r["left_noun"]),int(r["left_adj"]),
               len(r["refs"]),r["reason"],*(s[m]["n"] for m in MODES),int(s["ortak"]["head"]),
               int(s["ortak"]["pair"]),int(s["ortak"]["single"]),int(s["tekrar"]["pair"]),int(r["source_kept"])]


def summarize(out,checks):
    data=list(lines(out/"izler.jsonl"))
    ts={v["position"]:v for v in data}
    require(len(ts)==len(data)==1220,"Tarama")
    goal=read(HERE/"hedefler.json")
    rows=[score(q,ts[k]) for k,q in goal["items"].items()]
    separate=[score(q,ts[k]) for k,q in goal["separate"].items()]
    require(len(rows)==15 and len(separate)==2,"Ana grup ve kontroller")
    for t in data:
        m=t["modes"]
        require(set(m["ortak"])<=set(m["tekrar"])<=set(m["sinir"])<=set(m["bicim"])<=set(t["kept"]),t["position"])
    side=compare_prior(goal,ts)
    side.update(separate=separate,checks=checks)
    known=set(goal["items"])|set(goal["separate"])|set(side["remaining"])|{side["genitive"]["position"]}
    extra={k:t["modes"]["ortak"] for k,t in ts.items() if k not in known and t["modes"]["ortak"]}
    groups={g:aggregate([r for r in rows if r["group"]==g]) for g in sorted({q["group"] for q in rows})}
    changes={}
    for a,b in zip(MODES,MODES[1:]):
        x={r["position"] for r in rows if r["scores"][a]["n"]}
        y={r["position"] for r in rows if r["scores"][b]["n"]}
        changes[b]=dict(added=sorted(y-x),dropped=sorted(x-y))
    cmp=dict(stages=aggregate(rows),by_group=groups,changes=changes,unscored=extra,applied=False)
    totals=dict(targets=len(rows),traces=len(ts),separate=len(separate),stages=cmp["stages"],extra=len(extra),
                reasons=dict(Counter(r["reason"] for r in rows)),source_kept=sum(r["source_kept"] for r in rows),
                left_noun=sum(r["left_noun"] for r in rows),left_adj=sum(r["left_adj"] for r in rows),
                adj_rival=sum(r["adj_rival"] for r in rows),
                control_outer=sum(r["outer_ok"] for r in separate),
                control_scope=sum(r["scope"]==r["predicted_scope"] for r in separate),
                previous_three=sum(len(v["supported"]["sinir"])==3 for v in side["numeric"].values()))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as stream:
        csv.writer(stream,delimiter="\t").writerows(table(rows+separate))
    write(out/"kontroller.json",side)
    write(out/"karsilastirma.json",cmp)
    return dict(phase="P458",checks=checks,totals=totals,rows=rows,controls=side,comparison=cmp,
                agent_draft=True,independent_evaluation=False,applied=False,production_changed=False,
                training_applied=False,calibration_applied=False,sealed_test_used=False)
