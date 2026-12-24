"""Önce etiketsiz kararları kaydet. Yalnız 180 TRAIN adresi ve seçilmiş panel."""
from collections import defaultdict
from experiments.p547_uc_desen_train.tarama import resolver
from experiments.p547_uc_desen_train.bag import context
from experiments.p546_ortak_baglam.tarama import batches
from .hazirla import (HERE,RUN,TRAIN,PARENT,DELTA,P545,P546,read,stream,save,digest,require)
from .bag import inspect,select,pairs,physical


def source_unit(ctx,bounds,by_unit,i,address):
    from context_p21 import MORPH_KINDS
    lo,hi,j=bounds[i]
    if j in by_unit:
        # by_unit birim sırasını kaynak sözcük sırasına eşler. Birimin kendisi ctx.units içindedir.
        require(by_unit[j]==i,address+" kaynak sırası")
        unit=ctx.units[j]
        require((unit.start,unit.end)==(lo,hi),address+" kaynak sınırı")
    else:
        options=[u for u in ctx.units if u.kind in MORPH_KINDS and lo<=u.start<u.end<=hi]
        require(len(options)==1,address+" tek çekirdek")
        unit=options[0]
    require(unit.kind in MORPH_KINDS and unit.group is not None and unit.index is not None
            and ctx.words(unit)[unit.index]==ctx.text[unit.start:unit.end],address+" bağlam ve yüzey")
    return unit


def inputs(lists):
    from context_p21 import source_view
    index=defaultdict(list)
    for addresses in lists.values():
        for k in addresses:
            sid,i=k.rsplit("/",1)
            index[sid].append(int(i))
    jobs={}
    surfaces=set()
    for sent in stream(TRAIN):
        sid=sent["id"]
        if sid not in index:
            continue
        tokens=[dict(raw=t["raw"]) for t in sent["tokens"]]
        ctx,bounds,by_unit=source_view(tokens)
        for i in index.pop(sid):
            k=f"{sid}/{i}"
            u=source_unit(ctx,bounds,by_unit,i,k)
            jobs[k]=(ctx,u,sent["document"])
            surfaces.update(ctx.words(u))
    require(not index and len(jobs)==180,"180 farklı TRAIN adresi")
    return jobs,surfaces


def cache_for(surfaces):
    # Eski önbelleğe yalnız orada bulunan anahtarların P21 farkı uygulanır.
    cache={}
    for f in (PARENT,DELTA):
        for rec in stream(f):
            raw=rec["raw"]
            if raw not in surfaces or (f==DELTA and raw not in cache):
                continue
            cache[raw]=(rec["search_complete"],tuple(sorted({p["key"]for p in rec["paths"]})))
    return cache


def train_data(engine,history,tick):
    lists=read(HERE/"adresler.json")
    jobs,surfaces=inputs(lists)
    tick(f"{len(jobs)} TRAIN adresi bağlama hizalandı. P21 önbelleği okunuyor")
    cache=cache_for(surfaces)
    resolve=resolver(engine,cache)
    records={}
    for k,(ctx,u,doc) in sorted(jobs.items()):
        words=ctx.words(u)
        raw=words[u.index]
        cached=cache.get(raw)
        if cached is None:
            data=engine.candidates(raw)
            cached=data["search_complete"],tuple(sorted({p["key"]for p in data["paths"]}))
        complete,keys=cached
        left,right=context(ctx,resolve)(u)
        facts=inspect(left,right,keys if complete else ())
        txt=" ".join("["+w+"]"if j==u.index else w for j,w in enumerate(words))
        rec=dict(doc=doc,raw=raw,context=txt,keys=keys,complete=complete,**facts)
        if k not in lists["context"]:
            name="prior" if k in lists["p185"] else "inner"
            v=history[name][k]
            require(v["doc"]==doc and v["raw"]==raw and complete and v["first"] in keys
                    and v["selected"] in keys,k+" önceki yol")
            if name=="inner":
                require(v["role"]=="assessment" and v["pool"],k+" ayrılmış çift")
            for x,y in v["pool"]:
                require((x,y)in facts["pool"],k+" eski çift")
            rec.update(origin=name,previous=v["selected"],**select(v["first"],facts))
        records[k]=rec
    tick("27 hedef, karşıt bağlamlar ve ayrılmış kontroller hazır. 515 panel konumu")
    return records


def panel_data(resolve,history):
    from context_p21 import prepare_text,MORPH_KINDS
    raw=read(P546/"girdiler.json")
    starts=read(P545/"p185.json")
    saved=history["panel"]
    require(raw.keys()==starts.keys()==saved.keys() and len(raw)==515,"Panel adresleri")
    records={}
    for text,rows in batches(raw):
        ctx=prepare_text(text)
        units={(u.start,u.end):u for u in ctx.units if u.kind in MORPH_KINDS}
        around=context(ctx,resolve)
        for row in rows:
            k=row["address"]
            old=saved[k]
            enc={t["key"]:t["ids"]for t in starts[k]["candidates"]}
            anchor=old["selected"]
            first=old["first"]
            ids=old["ids"]
            start_ids=ids if old["carry"] else starts[k]["ids"]
            require(old["anchor"]==anchor and ids in enc[anchor] and start_ids in enc[first] and
                    first==(anchor if old["carry"] else starts[k]["chosen"]),k+" iki başlangıç")
            facts=None
            if pairs(enc) and not old["carry"]:
                u=units[row["start"],row["end"]]
                left,right=around(u)
                facts=inspect(left,right,enc)
            def decide(key,seq):
                proposal=select(key,facts)["selected"] if facts else key
                return physical(key,proposal,seq,enc)
            selected,seq,defer=decide(anchor,ids)
            cold,cold_ids,cold_defer=decide(first,start_ids)
            require(seq in enc[selected] and cold_ids in enc[cold] and k not in records,k)
            records[k]=dict(first=first,anchor=anchor,selected=selected,ids=seq,deferred=defer,
                cold=cold,cold_ids=cold_ids,cold_deferred=cold_defer,previous_cold=old["cold"],
                previous_cold_ids=old["cold_ids"],evidence=dict(facts["evidence"],group=facts["evidence"]["role"])
                if facts else None,root=facts["root"] if facts else None)
    return records


def verify_trace(out,tag):
    proof=read(out/"oneri_makbuzu.json")
    require(proof["phase"]=="P549" and proof["preparation"]==tag and
            proof["sha256"]==digest(out/"oneriler.json") and
            proof["components"]==read(HERE/"plan.json")["components"],"P549 öneri makbuzu")


def scan(out,tag,tick,lock):
    if (out/"oneri_makbuzu.json").is_file():
        verify_trace(out,tag)
        tick("Kapanmış öneriler tekrar hesaplanmadan doğrulandı")
        return
    from typed_candidates_p21 import Analyzer
    engine=Analyzer()
    require(engine.manifest()==lock["native_manifest"],"P21 aday motoru")
    history=read(RUN/"oneriler.json")
    train=train_data(engine,history,tick)
    panel=panel_data(resolver(engine,{}),history)
    save(out/"oneriler.json",dict(train=train,panel=panel))
    save(out/"oneri_makbuzu.json",dict(phase="P549",preparation=tag,
         components=read(HERE/"plan.json")["components"],sha256=digest(out/"oneriler.json")))
