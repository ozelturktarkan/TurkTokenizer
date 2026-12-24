"""P556'nın 109 ham bağlamında önceki kararı yeniden kur ve yeni bağ izini ayrı kapa."""
from experiments.p556_kosul_kisi_ve_obek.tarama import (
    train,panel,entries,cache_for,resolver,ANCHOR)
from experiments.p549_kok_ve_yan_cumle.tarama import source_unit
from .hazirla import HERE,P549,require,digest,save,read
from .bag import analyze,Word,WINDOW,finite,key


def context_job(row):
    from context_p21 import source_view
    sid,slot=row["marker"].split("/")
    j=int(slot)
    ctx,bounds,by=source_view([dict(raw=t) for t in row["context"].split(" ")])
    require(ctx.text==row["context"] and j>0,row["hit"]+" ham bağlam")
    u=source_unit(ctx,bounds,by,j-1,row["hit"])
    matches=[(j,int(row["hit"].rsplit("@",1)[1]),row["spelling"])]
    return (sid,row["document"],ctx,bounds,matches),u


def surrounding(job,target,resolve):
    from context_p21 import MORPH_KINDS
    sid,_,ctx,bounds,_=job
    words=ctx.words(target)
    units={v.index:v for v in ctx.units if v.group==target.group and v.index is not None}
    def word(i):
        return resolve(words[i]) if units[i].kind in MORPH_KINDS else Word(words[i])
    i=target.index
    left=tuple(word(j)for j in range(i-1,max(-1,i-17),-1))
    right=tuple(word(j)for j in range(i+1,min(i+WINDOW+2,len(words))))
    offsets=[]
    for off,w in enumerate(right,1):
        v=units[i+off]
        slots=[j for j,(lo,hi,_) in enumerate(bounds) if lo<=v.start<v.end<=hi]
        addr=f"{sid}/{slots[0]}" if len(slots)==1 else ""
        offsets.append(dict(offset=off,address=addr,raw=w.raw,complete=w.complete,
                 keys=sorted({key(p)for p in w.paths}),finite=finite(w)))
    return left,word(i),right,offsets


def inventory(engine,tick):
    raw=read(HERE/"girdiler.json")
    jobs=[context_job(w) for w in raw["rows"]]
    surfaces={s for job,u in jobs for s in job[2].words(u)}
    resolve=resolver(engine,cache_for(surfaces))
    rows=[]
    traces={}
    for src,(job,u) in zip(raw["rows"],jobs,strict=True):
        w,=entries(*job,resolve)
        k=w["address"]
        require(k and k not in traces and w["hit"]==src["hit"] and w["observation"],src["hit"]+" P556 hizası")
        left,target,right,offsets=surrounding(job,u,resolve)
        require(target.raw==w["raw"] and right and offsets[0]["address"]==w["marker"],k+" hedef")
        result=analyze(left,target,right,w["observation"]["scope"])
        traces[k]=dict(result,raw=target.raw,offsets=offsets)
        rows.append(w)
        if len(rows)%40==0:
            tick(f"Eylem adı ve bağ · {len(rows)}/{len(jobs)} kayıt")
    require(len(rows)==len(traces)==109,"109 geçiş")
    return dict(summary=raw["summary"],rows=rows),traces


def verify_trace(out,tag):
    proof=read(out/"oneri_makbuzu.json")
    require(proof["phase"]=="P557" and proof["preparation"]==tag and
            proof["sha256"]==digest(out/"oneriler.json") and proof["inventory"]==digest(out/"tarama.json") and
            proof["links"]==digest(out/"bag_izleri.json") and
            proof["components"]==read(HERE/"plan.json")["components"],"P557 öneri makbuzu")


def scan(out,tag,tick,lock):
    if (out/"oneri_makbuzu.json").is_file():
        verify_trace(out,tag)
        tick("Kapatılmış öneriler doğrulandı")
        return
    from typed_candidates_p21 import Analyzer
    engine=Analyzer()
    require(engine.manifest()==lock["native_manifest"],"P21 aday motoru")
    previous,links=inventory(engine,tick)
    save(out/"tarama.json",previous)
    save(out/"bag_izleri.json",links)
    tick("P555 kararları aynı girdilerden yeniden kuruluyor")
    data=read(ANCHOR/"oneriler.json")
    tr,added,probes=train(engine,read(P549/"oneriler.json")["train"],data,tick)
    tick("515 panel konumunda iki başlangıç")
    pv=panel(resolver(engine,{}),data["panel"])
    save(out/"oneriler.json",dict(train=tr,added=added,panel=pv,probes=probes))
    save(out/"oneri_makbuzu.json",dict(phase="P557",preparation=tag,
         components=read(HERE/"plan.json")["components"],sha256=digest(out/"oneriler.json"),
         links=digest(out/"bag_izleri.json"),inventory=digest(out/"tarama.json")))
    verify_trace(out,tag)
