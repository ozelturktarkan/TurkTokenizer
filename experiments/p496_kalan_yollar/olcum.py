"""Seçenekler kapandıktan sonra tam yol ve kısmi gövde desteğini ayrı say."""
from collections import Counter
import gzip
import json
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import RAW,RUN,HERE,QUESTIONS,require,read,lines
from .dosya import save
from .bag import MODES,parse


def stem(k):
    if not k:
        return None
    root,pos,path,end=parse(k)
    prefix=[]
    for tag,boundary in path:
        if not tag.startswith("VOICE_") and tag not in {"ZERO_NOUN","ACQUIRE","A_ACQUIRE","MAKE","A_MAKE"}:
            break
        prefix.append((tag,boundary))
    return root,pos,tuple(prefix)


def source_keys(targets):
    from morphology_p21 import source_path
    result={}
    wanted={pos.rsplit("/",1)[0] for pos in targets}
    with gzip.open(RAW,"rb") as f:
        for line in f:
            record=json.loads(line)
            sid=record["id"]
            if sid not in wanted:
                continue
            for i,token in enumerate(record["tokens"]):
                pos=sid+"/"+str(i)
                if pos in targets:
                    require(token["raw"]==targets[pos]["raw"],pos)
                    text=token.get("gold")
                    source=source_path(text) if isinstance(text,str) else None
                    result[pos]=source["key"] if source else None
            wanted.remove(sid)
            if not wanted:
                break
    require(result.keys()==targets.keys(),"12 kaynağın adresleri")
    return result


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    traces=list(lines(out/"izler.jsonl"))
    bank={}
    for r in traces:
        first=bank.setdefault(r["position"],r)
        require(first["modes"]==r["modes"] and first["raw"]==r["raw"],r["position"])
    selected={k:bank[k] for k in goal["targets"]}
    src=source_keys(selected)
    prior=read(QUESTIONS/"result.json")["rows"]
    history={q["position"]:q for q in prior if q["position"] in selected}
    require(len(history)==11,"Önceki sorular")
    rows=[]
    losses=[]
    for pos,r in selected.items():
        old=history.get(pos)
        baseline=old["baseline"] if old else []
        source=old["source"] if old else src[pos]
        scores={}
        for m,v in r["modes"].items():
            scores[m]=dict(source=source in v,stem=any(stem(k)==stem(source) for k in v),
                           prior=bool(set(v)&set(baseline)),exact=bool(baseline) and set(v)==set(baseline))
            dropped=[f for f in ("source","prior","stem") if scores["base"][f] and not scores[m][f]]
            if dropped:
                losses.append(dict(position=pos,raw=r["raw"],mode=m,lost=dropped,before=r["modes"]["base"],after=v))
        rows.append(dict(position=pos,raw=r["raw"],group=r["group"],reason=r["reason"],packages=goal["targets"][pos],
                         source=source,p15=src[pos],baseline=baseline,scores=scores,modes=r["modes"]))
    held=[]
    for v in read(RUN/"result.json")["rows"]:
        r=bank[v["position"]]
        held.append(dict(position=v["position"],raw=v["raw"],kind=v["kind"],paths=v["modes"]["adj"],
                    unchanged=all(r["modes"][m]==v["modes"]["adj"] for m in MODES)))
    tasks=[]
    for q in prior:
        modes=bank[q["position"]]["modes"]
        tasks.append(dict(package=q["package"],position=q["position"],raw=q["raw"],branch=q["branch"],
                          **{m:modes[m]!=modes["base"] for m in MODES}))
    counts={}
    for m in MODES:
        def summary(rs):
            sizes=[len(v["modes"][m]) for v in rs]
            return dict(n=len(rs),one=sizes.count(1),multi=sum(n>1 for n in sizes),proposed=len(rs)-sizes.count(0),
                        changed=sum(v["modes"][m]!=v["modes"]["base"] for v in rs))
        stats=summary(rows)
        for field in ("source","prior","stem","exact"):
            stats[field]=sum(r["scores"][m][field] for r in rows)
            stats[field+"_lost"]=sum(r["scores"]["base"][field] and not r["scores"][m][field] for r in rows)
        counts[m]=dict(addresses=summary(list(bank.values())),traces=summary(traces),main=stats,
                       questions_changed=sum(q[m] for q in tasks))
    counts.update(unchanged=sum(r["unchanged"] for r in held),groups=dict(Counter(r["group"] for r in rows)),
                  p15_differences=sum(r["source"]!=r["p15"] for r in rows))
    def write(name,rs,fields):
        tsv(out/(name+".tsv"),fields,[[v[k] for k in fields] for v in rs])
    fields=["position","raw","group","reason","packages","source","p15","baseline","scores","modes"]
    write("inceleme",rows,fields)
    write("coklu",[r for r in rows if len(r["modes"]["context"])>1],fields)
    write("kayiplar",losses,["position","raw","mode","lost","before","after"])
    write("koruma",held,["position","raw","kind","paths","unchanged"])
    write("sorular",tasks,["package","position","raw","branch",*MODES])
    comparison=dict(totals=counts,losses=losses,applied=False)
    save(out/"karsilastirma.json",comparison)
    save(out/"kontroller.json",dict(rows=held,checks=checks,excluded=goal["excluded"],tasks=tasks,applied=False))
    return dict(phase="P496",source_run=RUN.name,totals=counts,checks=checks,rows=rows,controls=held,
        comparison=comparison,agent_draft=True,relation_gold=False,independent_evaluation=False,
        applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
