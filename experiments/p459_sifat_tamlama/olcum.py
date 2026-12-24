"""Kaynak anahtarları yalnız doğal izler kapandıktan sonra karşılaştırılır."""
from collections import Counter
import csv
from .hazirla import HERE,RUN,read,write,lines,require
from .bag import ADJ,NOUN,MODES,unpack


def score(q,t):
    expected={"ADJ":ADJ,"NOUN":NOUN}[unpack(q["left_source"])[3]]
    scores={}
    for m in MODES:
        v=t["modes"][m]
        left=q["left_source"] in v["left"]
        head=q["source"] in v["head"]
        scores[m]=dict(branch=v["branch"],reason=v["reason"],typed=v["branch"]==expected,
                       left=left,head=head,pair=left and head,
                       single=left and head and len(v["head"])==len(v["left"])==1,
                       left_count=len(v["left"]),head_count=len(v["head"]),
                       earlier=q["prior_349"] in v["head"] if q["prior_349"] else None)
    return dict(**q,expected=expected,evidence=t["evidence"],sensitivity=t["sensitivity"],
                scores=scores,head_available=q["source"] in t["branches"][NOUN]["head"],
                left_available=q["left_source"] in t["branches"][expected]["left"],applied=False)


def aggregate(rows):
    result={}
    for mode in MODES:
        s=[r["scores"][mode] for r in rows]
        chosen=[v for v in s if v["branch"]]
        result[mode]=dict(total=len(rows),proposals=len(chosen),deferred=len(rows)-len(chosen),
                          wrong_type=sum(not v["typed"] for v in chosen),
                          by_branch={code:sum(v["branch"]==code for v in s) for code in (ADJ,NOUN)},
                          **{k:sum(v[k] for v in s) for k in ("typed","left","head","pair","single")})
    return result


def preserve(goal,ts,prior):
    frozen=read(RUN/"kontroller.json")
    require(all(t["kept"]==prior[k]["kept"] and not t["applied"] and not prior[k]["applied"]
                and t["outer"]==prior[k]["outer"] and t["scope"]==prior[k]["scope"]
                and t["previous"]==prior[k]["modes"]["ortak"] for k,t in ts.items()),"P458 adayları ve kapsam")
    before={k for k,t in prior.items() if t["modes"]["ortak"]}
    active={k for k,t in ts.items() if t["active"]}
    require(before.isdisjoint(active) and active==set(goal["items"]),"Doğal iz ve hedef kümesi")
    require(all(ts[k]["common"]==t["modes"]["ortak"] for k,t in prior.items() if k not in active),
            "Hedef dışında değişim")
    keep=goal["keep_matches"]
    require(set(keep)|set(goal["prior_extras"])<=before and
            set(goal["separate"])=={r["position"] for r in frozen["separate"]},"Koruma grubu")
    separate=[]
    for r in frozen["separate"]:
        k=r["position"]
        tr=ts[k]
        outer=tr["outer"]
        ok=bool(outer and outer["position"]==r["outer"] and r["outer_source"] in outer["keys"])
        separate.append(dict(position=k,outer_ok=ok,scope_ok=r["scope"]==tr["scope"],
                             common=tr["common"],active=tr["active"]))
    numeric={}
    for k in goal["prior_multiple"]:
        prev=frozen["numeric"][k]["previous"]
        require(len(prev)==3 and set(prev)<=set(ts[k]["kept"]),k)
        numeric[k]=dict(physical=True,previous=prev,proposed=ts[k]["common"])
    guard=ts[goal["genitive_control"]]
    return dict(retained=len(ts),keep_matches=keep,extras=goal["prior_extras"],numeric=numeric,
                separate=separate,genitive=dict(scope=guard["scope"],proposal=bool(guard["common"])),
                other_controls=frozen["remaining"],non_adj=goal["non_adj_rivals"],
                boundary=goal["boundary_review"],prior_rerun=False,applied=False)


def table(rows):
    yield ["adres","sol_adres","sol","baş","grup","kaynak_türü","baş_adayı_var",*MODES,
           "ortak_gerekçe","sol_yol","baş_yolu","sol_uyum","baş_uyum","çift_uyum","tek_çift",
           "dayanak_çıkarılınca_değişim","P349_uyum"]
    for r in rows:
        s=r["scores"]
        v=s["ortak"]
        yield [r["position"],r["left"],r["left_raw"],r["raw"],r["group"],r["expected"],int(r["head_available"]),
               *(s[m]["branch"] or "ertele" for m in MODES),v["reason"],v["left_count"],v["head_count"],
               *(int(v[k]) for k in ("left","head","pair","single")),
               ",".join(r["sensitivity"]["ortak"]),v["earlier"]]


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    prior={v["position"]:v for v in lines(RUN/"izler.jsonl")}
    data=list(lines(out/"izler.jsonl"))
    ts={t["position"]:t for t in data}
    require(len(ts)==len(data)==1220 and ts.keys()==prior.keys(),"Kapsam")
    side=preserve(goal,ts,prior)
    side["checks"]=checks
    rows=[score(q,ts[k]) for k,q in goal["items"].items()]
    require(len(rows)==19 and all(t["left_available"] for t in rows),"Sol seçenekler")
    stages=aggregate(rows)
    groups={g:aggregate([r for r in rows if r["group"]==g]) for g in ("erteleme","ek")}
    by_type={b:aggregate([r for r in rows if r["expected"]==b]) for b in (ADJ,NOUN)}
    changes={}
    for a,b in (("yerel","ortak"),("ortak","genis")):
        def hits(m,field):
            return {r["position"] for r in rows if r["scores"][m][field]}
        changes[b]={name:dict(gained=sorted(hits(b,name)-hits(a,name)),lost=sorted(hits(a,name)-hits(b,name)))
                    for name in ("pair","typed")}
    sensitive={m:{r["position"]:r["sensitivity"][m] for r in rows if r["sensitivity"][m]}
               for m in ("ortak","genis")}
    compare=dict(stages=stages,by_group=groups,by_type=by_type,sensitivity=sensitive,
                 changes=changes,prior_repetition=goal["repetition"],applied=False)
    totals=dict(targets=len(rows),traces=len(ts),stages=stages,
                head_differences=[r["position"] for r in rows if not r["head_available"]],
                reasons=dict(Counter(r["scores"]["ortak"]["reason"] for r in rows)),
                sensitive=len(sensitive["ortak"]),prior_349=sum(r["scores"]["ortak"]["earlier"] is True for r in rows),
                kept=len(side["keep_matches"]),outer=sum(r["outer_ok"] for r in side["separate"]))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        csv.writer(f,delimiter="\t").writerows(table(rows))
    write(out/"kontroller.json",side)
    write(out/"karsilastirma.json",compare)
    return dict(phase="P459",checks=checks,totals=totals,rows=rows,controls=side,comparison=compare,
                agent_draft=True,independent_evaluation=False,applied=False,production_changed=False,
                training_applied=False,calibration_applied=False,sealed_test_used=False)
