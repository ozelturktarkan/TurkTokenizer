"""P547 ve P543 A başlangıçlarını karıştırmadan aynı kurala ver. Kaynak yollarını okuma."""
from collections import defaultdict
from experiments.p549_kok_ve_yan_cumle.tarama import inputs,cache_for,resolver,context,batches,source_unit
from .hazirla import HERE,INDEX,P549,RUN,P545,P546,TRAIN,require,digest,save,read,stream
from .bag import inspect,choose,pairs,physical,Word,key,WINDOW


def added_inputs(items):
    from context_p21 import source_view
    grouped=defaultdict(list)
    for k in items:
        grouped[k.rsplit("/",1)[0]].append(k)
    result={}
    words=set()
    for sent in stream(TRAIN):
        sid=sent["id"]
        if sid not in grouped:
            continue
        ctx,bounds,by=source_view([dict(raw=t["raw"])for t in sent["tokens"]])
        for k in grouped.pop(sid):
            u=source_unit(ctx,bounds,by,int(k.rsplit("/",1)[1]),k)
            result[k]=ctx,u,sent["document"]
            words.update(ctx.words(u))
    require(not grouped and result.keys()==items.keys(),"Ek konumlar")
    return result,words


def around(ctx,resolve):
    from context_p21 import MORPH_KINDS
    original=context(ctx,resolve)
    kinds={(u.group,u.index):u.kind for u in ctx.units if u.group is not None}
    def get(u):
        left,right=original(u)
        words=ctx.words(u)
        tail=tuple(resolve(words[j]) if kinds[u.group,j] in MORPH_KINDS else Word(words[j])
                   for j in range(u.index+1+len(right),min(len(words),u.index+WINDOW+2)))
        return left,right+tail
    return get


def train(engine,prior,baseline,tick):
    addresses=read(INDEX)
    jobs,raw=inputs(addresses)
    items=read(HERE/"girdiler.json")
    more,extra=added_inputs(items)
    require(not set(addresses["assessment"])&items.keys() and len(more)==18,"Ayrı başlangıçlar")
    tick("146 kontrol ve 18 ek konum hizalandı. P21 adayları okunuyor")
    resolve=resolver(engine,cache_for(raw|extra))
    result={}
    for k in addresses["assessment"]:
        ctx,u,doc=jobs[k]
        w=prior[k]
        words=ctx.words(u)
        require(w["origin"]=="inner" and w["complete"] and w["doc"]==doc and
                w["raw"]==words[u.index] and w["first"]in w["keys"] and w["selected"]in w["keys"],k+" ilk yol")
        left,right=around(ctx,resolve)(u)
        facts=inspect(left,right[:15],w["keys"])
        require([list(p)for p in facts["pool"]]==w["pool"] and facts["root"]==w["root"] and
                facts["evidence"]==w["evidence"],k+" P549 gözlemleri")
        d=choose(w["first"],facts,left,right)
        prev=baseline[k]
        require(d["base"]==prev["selected"] and d["link"]==prev["link"] and
                prev["neighbors"]==[t.raw for t in right[:15]] and d["first"]==prev["first"]
                and d["selected"]in w["keys"],k+" P551 tekrarı")
        result[k]=dict(**d,raw=w["raw"],doc=doc,neighbors=[v.raw for v in right])
    added={}
    for k,item in items.items():
        ctx,u,doc=more[k]
        word=resolve(ctx.words(u)[u.index])
        keys=sorted({key(p)for p in word.paths})
        require(word.complete and doc==item["doc"] and word.raw==item["raw"] and
                {item["first"],item["later"]}<=set(keys),k+" giriş yolları")
        left,right=around(ctx,resolve)(u)
        facts=inspect(left,right[:15],keys)
        a,b=[choose(item[f],facts,left,right)for f in ("first","later")]
        require(a["selected"]in keys and b["selected"]in keys and
                a["link"]==b["link"] and a["scope"]==b["scope"],k+" türden bağımsız bağ")
        added[k]=dict(**a,raw=word.raw,doc=doc,neighbors=[v.raw for v in right],retry=b,keys=keys)
    return result,added


def panel(resolve,prior):
    from context_p21 import prepare_text,MORPH_KINDS
    raw=read(P546/"girdiler.json")
    starts=read(P545/"p185.json")
    require(raw.keys()==starts.keys()==prior.keys() and len(raw)==515,"Panel adresleri")
    records={}
    for text,rows in batches(raw):
        ctx=prepare_text(text)
        units={(u.start,u.end):u for u in ctx.units if u.kind in MORPH_KINDS}
        nearby=around(ctx,resolve)
        for row in rows:
            k=row["address"]
            old=prior[k]
            enc={t["key"]:t["ids"]for t in starts[k]["candidates"]}
            anchor,ids=old["selected"],old["ids"]
            first=old["first"]
            carry=first!=starts[k]["chosen"]
            original=ids if carry else starts[k]["ids"]
            require(anchor==old["cold"] and ids==old["cold_ids"] and ids in enc[anchor] and
                    original in enc[first] and (not carry or first==anchor),k+" iki başlangıç")
            active=not carry and bool(pairs(enc))
            if active:
                u=units[row["start"],row["end"]]
                left,right=nearby(u)
                facts=inspect(left,right[:15],enc)
                kept=choose(anchor,facts,left,right)
                fresh=choose(first,facts,left,right)
                a,b=kept["selected"],fresh["selected"]
            else:
                a,b=anchor,first
            selected,seq,defer=physical(anchor,a,ids,enc)
            cold,cold_ids,cold_defer=physical(first,b,original,enc)
            require(seq in enc[selected] and cold_ids in enc[cold] and k not in records,k+" panel dizisi")
            records[k]=dict(first=first,anchor=anchor,selected=selected,ids=seq,deferred=defer,
                cold=cold,cold_ids=cold_ids,cold_deferred=cold_defer,carry=carry,
                evidence=kept["evidence"] if active else None,cold_evidence=fresh["evidence"] if active else None,
                current=kept if active else None,rebuild=fresh if active else None)
    return records


def verify_trace(out,tag):
    proof=read(out/"oneri_makbuzu.json")
    require(proof["phase"]=="P552" and proof["preparation"]==tag and
            proof["sha256"]==digest(out/"oneriler.json") and
            proof["components"]==read(HERE/"plan.json")["components"],"P552 öneri makbuzu")


def scan(out,tag,tick,lock):
    if (out/"oneri_makbuzu.json").is_file():
        verify_trace(out,tag)
        tick("Kapatılmış öneriler doğrulandı")
        return
    from typed_candidates_p21 import Analyzer
    engine=Analyzer()
    require(engine.manifest()==lock["native_manifest"],"P21 aday motoru")
    data=read(RUN/"oneriler.json")
    tr,added=train(engine,read(P549/"oneriler.json")["train"],data["train"],tick)
    tick("164 ayrı kayıt tamamlandı. 515 panel konumu iki başlangıçla inceleniyor")
    pv=panel(resolver(engine,{}),data["panel"])
    save(out/"oneriler.json",dict(train=tr,added=added,panel=pv))
    save(out/"oneri_makbuzu.json",dict(phase="P552",preparation=tag,
         components=read(HERE/"plan.json")["components"],sha256=digest(out/"oneriler.json")))
    verify_trace(out,tag)
