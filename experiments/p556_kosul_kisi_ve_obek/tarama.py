"""Tek ham TRAIN geçişi. P435 ile karşılaştırma öneriler kapandıktan sonra başlar."""
from experiments.p555_soru_parcacigi_ve_yuklem.tarama import (
    train,panel,cache_for,resolver,around)
from .hazirla import HERE,TRAIN,P549,PREV,RUN,require,digest,save,read,stream
from .bag import analyze,lower,PATTERN
from experiments.p555_soru_parcacigi_ve_yuklem.hazirla import RUN as ANCHOR


def groups(tick):
    from context_p21 import source_view
    jobs=[]
    surfaces=set()
    n=tokens=found=0
    for s in stream(TRAIN):
        n+=1
        raw=[v["raw"] for v in s["tokens"]]
        tokens+=len(raw)
        matches=[(j,m.start(),m.group()) for j,t in enumerate(raw)
                 for m in PATTERN.finditer(lower(t))]
        if matches:
            ctx,bounds,_=source_view([dict(raw=t) for t in raw])
            jobs.append((s["id"],s["document"],ctx,bounds,matches))
            surfaces.update(ctx.text[u.start:u.end] for u in ctx.units if u.group is not None)
            found+=len(matches)
        if n%5000==0:
            tick(f"TRAIN · {n} cümle · {found} yüzey geçişi")
    require(n==read(HERE/"plan.json")["train_sentences"] and found>0,"TRAIN kapsamı")
    tick(f"TRAIN · {n} cümle · {found} yüzey geçişi. P21 önbelleği okunuyor")
    return jobs,surfaces,dict(sentences=n,tokens=tokens,matched_sentences=len(jobs),hits=found)


def entries(sid,doc,ctx,bounds,matches,resolve):
    from context_p21 import MORPH_KINDS
    units={}
    spans={}
    for u in ctx.units:
        if u.group is None or u.index is None:
            continue
        units[u.group,u.index]=u
        for j,(lo,hi,_) in enumerate(bounds):
            if lo<=u.start<u.end<=hi:
                spans.setdefault(j,[]).append(u)
                break
    slots={(u.group,u.index):j for j,ls in spans.items() for u in ls}
    nearby=around(ctx,resolve)
    for j,at,spelling in matches:
        marker=f"{sid}/{j}"
        base=dict(hit=marker+"@"+str(at),marker=marker,document=doc,spelling=spelling,
             structure="hâlinde" if spelling=="halinde" else spelling,address="",raw="",context=ctx.text,
             issue="",observation=None,links={})
        found=[u for u in spans.get(j,[]) if u.kind in MORPH_KINDS and
               lower(ctx.text[u.start:u.end])==spelling and
               len(lower(ctx.text[bounds[j][0]:u.start]))==at]
        if len(found)!=1:
            yield dict(base,issue="İşaret ayrı morfolojik birim değil")
            continue
        mark=found[0]
        u=units.get((mark.group,mark.index-1))
        if u is None or u.kind not in MORPH_KINDS:
            yield dict(base,issue="Önünde bitişik sözcük yok")
            continue
        slot=slots.get((u.group,u.index))
        if slot is None or slot+1!=j or len([t for t in spans[slot] if t.kind in MORPH_KINDS])!=1:
            yield dict(base,issue="Önceki sözcük tek kaynak konumuna bağlanamadı")
            continue
        raw=ctx.text[u.start:u.end]
        address=f"{sid}/{slot}"
        left,right=nearby(u)
        require(right and lower(right[0].raw)==spelling,address+" sağ komşu")
        obs=analyze(resolve(raw),left,right)
        links={}
        for role in ("local","outer"):
            off=(obs["scope"] or {}).get(role,0)
            if not off:
                continue
            location=slots.get((u.group,u.index+off))
            links[role]=dict(raw=right[off-1].raw,address=f"{sid}/{location}" if location is not None else "",
                             keys=obs["scope"][role+"_keys"])
        yield dict(base,address=address,raw=raw,observation=obs,links=links)


def inventory(engine,tick):
    jobs,surfaces,summary=groups(tick)
    resolve=resolver(engine,cache_for(surfaces))
    rows=[w for job in jobs for w in entries(*job,resolve)]
    require(len(rows)==summary["hits"]==len({w["hit"]for w in rows}),"Geçiş kimlikleri")
    addresses=[w["address"]for w in rows if w["address"]]
    require(len(addresses)==len(set(addresses)),"Bir önceki konum iki kere sayıldı")
    return dict(summary=summary,rows=rows)


def verify_trace(out,tag):
    proof=read(out/"oneri_makbuzu.json")
    require(proof["phase"]=="P556" and proof["preparation"]==tag and
            proof["sha256"]==digest(out/"oneriler.json") and proof["inventory"]==digest(out/"tarama.json") and
            proof["components"]==read(HERE/"plan.json")["components"],"P556 öneri makbuzu")


def scan(out,tag,tick,lock):
    if (out/"oneri_makbuzu.json").is_file():
        verify_trace(out,tag)
        tick("Kapatılmış öneriler doğrulandı")
        return
    from typed_candidates_p21 import Analyzer
    engine=Analyzer()
    require(engine.manifest()==lock["native_manifest"],"P21 aday motoru")
    save(out/"tarama.json",inventory(engine,tick))
    tick("P555 kararları aynı girdilerden yeniden kuruluyor")
    data=read(ANCHOR/"oneriler.json")
    tr,added,probes=train(engine,read(P549/"oneriler.json")["train"],data,tick)
    tick("515 panel konumunda iki başlangıç")
    pv=panel(resolver(engine,{}),data["panel"])
    save(out/"oneriler.json",dict(train=tr,added=added,panel=pv,probes=probes))
    save(out/"oneri_makbuzu.json",dict(phase="P556",preparation=tag,
         components=read(HERE/"plan.json")["components"],sha256=digest(out/"oneriler.json"),
         inventory=digest(out/"tarama.json")))
    verify_trace(out,tag)
