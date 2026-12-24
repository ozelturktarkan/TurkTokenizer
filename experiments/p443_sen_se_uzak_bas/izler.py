"""Etiketsiz ilk geçiş. P21 anahtarları ve kesintisiz sözcük sırası."""
import json
from context_p21 import source_view
from .bas import analyze
from .hazirla import HERE, CACHE, DELTA, read, lines, require


def load(words,tick):
    sizes=read(HERE/"preparation.json")["inventory"]["cache"]
    cache={}
    for origin,filename in (("parent",CACHE),("delta",DELTA)):
        n=0
        for row in lines(filename):
            n+=1
            raw=row["raw"]
            if raw not in words or (origin=="delta" and raw not in cache):
                continue
            cache[raw]=dict(origin=origin,complete=row["search_complete"],
                            keys=sorted({p["key"] for p in row["paths"]}))
        require(n==sizes[origin],origin)
        tick(f"{origin} · {n} kayıt")
    return cache


def aligned(words):
    plan,_,mapping=source_view([{"raw":w} for w in words])
    positions=[i for i,u in enumerate(plan.units) if u.kind!="LAYOUT"]
    return (len(positions)==len(words) and all(mapping.get(i)==k for k,i in enumerate(positions))
            and None not in {plan.units[i].group for i in positions}
            and len({plan.units[i].group for i in positions})==1
            and [plan.text[plan.units[i].start:plan.units[i].end] for i in positions]==words)


def scan(out,tick):
    rows=read(HERE/"girdiler.json")
    cache=load({w for r in rows if r["saved"] is None for w in r["words"]},tick)
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for r in rows:
            words=r["words"]
            if r["saved"] is not None:
                units=[dict(origin="archive",keys=k,complete=True) for k in r["saved"]]
            else:
                units=[cache.get(w,dict(origin="missing",keys=[],complete=False)) for w in words]
            if r["sizes"] is not None:
                require(len(units)==len(words) and all(n is None or n==len(u["keys"])
                        for n,u in zip(r["sizes"],units,strict=True)),r["id"])
            # Arşivdeki pencereler zaten fiziksel olarak hizalı. Yeni tasarımları P21 ile denetle.
            ok=r["sizes"] is not None or aligned(words)
            seq=[u["keys"] if u["complete"] is True else [] for u in units]
            trace=analyze(seq if ok else [])
            record=dict(id=r["id"],words=words,units=units,aligned=ok,trace=trace)
            f.write(json.dumps(record,ensure_ascii=False)+"\n")
    tick(f"{len(rows)} öbek için aday izleri yazıldı")
