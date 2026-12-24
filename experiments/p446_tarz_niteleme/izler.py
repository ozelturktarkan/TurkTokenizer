"""Beklentiler yüklenmeden bütün ana cümleler taranır."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p443_sen_se_uzak_bas.izler import load
from .hazirla import HERE, read, write, require
from .bag import local, with_context


def separate(out,rules):
    ctl=read(HERE/"ayri_kontrol.json")
    require(not ctl["include_in_main"],"Ayrı grup")
    result=[]
    for r in ctl["items"]:
        units=[dict(raw=raw,state="word",keys=v["keys"],address=f"{r['id']}/{j}")
               for j,(raw,v) in enumerate(zip(r["words"],r["units"],strict=True))]
        marks=with_context(rules,units,local(rules,units),[])
        kept={t["index"]:t["modes"]["context"]["kept"] for t in marks}
        for p in r["pairs"]:
            i,j,k,v=p
            ok=k in kept.get(i,units[i]["keys"]) and v in kept.get(j,units[j]["keys"])
            result.append(dict(code=r["id"],pair=p,kept=ok,observed=sorted(kept),applied=False))
    require(len(result)==6,"Altı çift")
    write(out/"kontroller.json",dict(rows=result,source_run=ctl["source_run"],include_in_main=False,applied=False))


def scan(out,tick):
    data=read(HERE/"girdiler.json")
    rules=Rules()
    needed={u["raw"] for seq in data["sentences"].values() for u in seq if u["state"]=="word"}
    tick(f"{len(needed)} yazım için TRAIN önbelleği")
    cache=load(needed,tick)
    sentences={}
    marks={}
    for sid,seq in data["sentences"].items():
        units=[]
        for i,u in enumerate(seq):
            keys=[]
            if u["state"]=="word":
                hit=cache.get(u["raw"])
                require(hit and hit["complete"] is True and len(hit["keys"])==u["count"],sid)
                keys=hit["keys"]
            units.append(dict(raw=u["raw"],state=u["state"],keys=keys,address=f"{sid}/{i}"))
        sentences[sid]=units
        marks[sid]=local(rules,units)
    tick(f"{len(sentences)} cümle bağlamla birlikte okundu. Ana cümlelerde önceki eylem denetimi")
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for sid,prior in data["previous"].items():
            units=sentences[sid]
            records=with_context(rules,units,marks[sid],[marks[p] for p in prior])
            previous=[dict(sid=p,links=[dict(index=t["index"],event_type=t["event_type"],
                         local=t["modes"]["joint"]) for t in marks[p]]) for p in prior]
            f.write(json.dumps(dict(sid=sid,units=units,traces=records,previous=previous),ensure_ascii=False)+"\n")
    tick("Ana izler kapandı. G07, T08 ve T33 ayrı denetleniyor")
    separate(out,rules)
