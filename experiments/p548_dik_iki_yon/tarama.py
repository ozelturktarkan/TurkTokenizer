"""Yalnız arşiv puanları ve yüzeyler. Karşılaştırma başlamadan gözlemleri kapat."""
from collections import Counter,defaultdict
from itertools import chain
import math
from experiments.p547_uc_desen_train.tarama import resolver
from experiments.p547_uc_desen_train.bag import context
from experiments.p546_ortak_baglam.tarama import batches
from .hazirla import (HERE,old,RUN,TRAIN,P544,P545,P546,ROLES,read,stream,save,digest,require)
from .bag import path,pairs,signal,consider,physical


def rank(keys,scores):
    require(len(keys)==len(scores)>=2 and sorted(set(keys))==list(keys) and
            all(math.isfinite(q)for q in scores),"Kanonik aday ve puan dizisi")
    return min(range(len(keys)),key=lambda j:(-scores[j],keys[j]))


def inner_data():
    inner={}
    counts=Counter()
    for row in stream(P544/"izler.jsonl.gz"):
        k=row["address"]
        keys=row["keys"]
        scores=row["values"]["A"]
        ix=rank(keys,scores)
        require(ix==row["wins"]["A"] and k not in inner,k+" P543 A sırası")
        pool=pairs(keys)
        types={path(x).end for x in keys if ("PART_DIK",path(x).end) in path(x).chain}
        both={"ADJ","NOUN"}<=types
        counts[row["role"]]+=1
        inner[k]=dict(first=keys[ix],pool=pool,both=both,raw=row["raw"],doc=row["document"],
                      role=row["role"],selected=keys[ix],evidence=None)
    require(counts==ROLES,"P543 A rolleri")
    return inner


def loss_inputs():
    # Etiket içermeyen P547 öneri kayıtları. O deneyde değişen sağ baş kararlarını bul.
    targets={}
    for sid,doc,records in chain.from_iterable(stream(RUN/f)for f in old.PARTS):
        for i,first,d in records:
            if d and d["kind"]=="head" and first!=d["selected"]:
                pool=pairs([first,d["selected"]])
                require(pool==[(first,d["selected"])],sid+" P547 ikilisi")
                targets[f"{sid}/{i}"]=dict(first=first,doc=doc,pool=pool,previous=d["selected"],
                                original_ids=d["before_ids"],previous_ids=d["ids"])
    require(len(targets)==403,"P547 değişen ad yolları")
    return targets


def attach_train(inner,losses,resolve,tick):
    from context_p21 import source_view,MORPH_KINDS
    index=defaultdict(set)
    for k in set(losses)|{k for k,d in inner.items() if d["pool"]}:
        sid,i=k.rsplit("/",1)
        index[sid].add(int(i))
    for sent in stream(TRAIN):
        sid=sent["id"]
        if sid not in index:
            continue
        raw=[t["raw"]for t in sent["tokens"]]
        ctx,bounds,by=source_view([dict(raw=w)for w in raw])
        around=context(ctx,resolve)
        for i in sorted(index.pop(sid)):
            k=f"{sid}/{i}"
            targets=[group[k] for group in (inner,losses) if k in group and group[k]["pool"]]
            lo,hi,j=bounds[i]
            if j not in by:
                options=[u for u in ctx.units if u.kind in MORPH_KINDS and lo<=u.start<u.end<=hi]
                require(len(options)==1,k+" tek çekirdek")
                unit=options[0]
            else:
                unit=ctx.units[j]
            surface=ctx.text[unit.start:unit.end]
            require(all(v["doc"]==sent["document"] and v.get("raw",surface)==surface for v in targets),k+" yüzey")
            _,right=around(unit)
            ev=signal(right)
            words=ctx.words(unit)
            pos=unit.index
            snippet=" ".join("["+w+"]" if n==pos else w for n,w in enumerate(words)if pos-6<=n<=pos+9)
            for item in targets:
                item.update(raw=surface,evidence=ev,context=snippet,selected=consider(item["first"],item["pool"],ev))
    require(not index,"TRAIN hedefleri eksik")
    tick("P543 A ikilileri ve P547 kayıtlarında sağ bağlam hazır")


def panel_data(resolve):
    from context_p21 import prepare_text,MORPH_KINDS
    raw=read(P546/"girdiler.json")
    starts=read(P545/"p185.json")
    saved=read(RUN/"panel.json")
    require(raw.keys()==starts.keys()==saved.keys() and len(raw)==515,"Panel adresleri")
    records={}
    for text,rows in batches(raw):
        ctx=prepare_text(text)
        units={(u.start,u.end):u for u in ctx.units if u.kind in MORPH_KINDS}
        around=context(ctx,resolve)
        for w in rows:
            k=w["address"]
            rec=starts[k]
            enc={t["key"]:t["ids"]for t in rec["candidates"]}
            previous=saved[k]["decision"]
            first=rec["chosen"]
            ids=rec["ids"]
            require(first==previous["base"] and ids in enc[first],k+" P185")
            # Diğer iki P547 deseni donduruldu. Sağ ad başı kararı P185'ten yeniden başlar.
            carry=previous["kind"] in ("voice","quality")
            if carry:
                first,ids=previous["selected"],previous["ids"]
            pool=pairs(enc.keys())
            ev=None
            proposal=first
            if pool and not carry:
                u=units[w["start"],w["end"]]
                _,right=around(u)
                ev=signal(right)
                proposal=consider(first,pool,ev)
            cold,cold_ids,cold_defer=physical(first,proposal,ids,enc)
            # Ayrı koruma kolu. P547'nin tüm kararları aynı işlemden geçer.
            anchor=previous["selected"]
            test=consider(anchor,pool,ev) if ev else anchor
            selected,seq,defer=physical(anchor,test,previous["ids"],enc)
            require(seq in enc[selected] and cold_ids in enc[cold] and k not in records,k+" fiziksel")
            records[k]=dict(first=first,carry=carry,evidence=ev,pool=pool,proposal=test,selected=selected,
                            ids=seq,deferred=defer,anchor=anchor,cold=cold,cold_ids=cold_ids,cold_deferred=cold_defer)
    require(records.keys()==raw.keys(),"515 kayıt")
    return records


def verify_trace(out,tag):
    proof=read(out/"oneri_makbuzu.json")
    require(proof["phase"]=="P548" and proof["preparation"]==tag and
            proof["sha256"]==digest(out/"oneriler.json") and proof["roles"]==ROLES and
            proof["components"]==read(HERE/"plan.json")["components"],"P548 öneri makbuzu")


def scan(out,tag,tick,lock):
    if (out/"oneri_makbuzu.json").is_file():
        verify_trace(out,tag)
        tick("Öneri makbuzu doğrulandı")
        return
    from typed_candidates_p21 import Analyzer
    engine=Analyzer()
    require(engine.manifest()==lock["native_manifest"],"P21 aday motoru")
    resolve=resolver(engine,{})
    inner=inner_data()
    losses=loss_inputs()
    tick("Seçimden bağımsız çiftler ayrıldı. Ham TRAIN bağlamları okunuyor")
    attach_train(inner,losses,resolve,tick)
    panel=panel_data(resolve)
    save(out/"oneriler.json",dict(inner=inner,prior=losses,panel=panel))
    save(out/"oneri_makbuzu.json",dict(phase="P548",preparation=tag,roles=ROLES,
        components=read(HERE/"plan.json")["components"],sha256=digest(out/"oneriler.json")))
    verify_trace(out,tag)
