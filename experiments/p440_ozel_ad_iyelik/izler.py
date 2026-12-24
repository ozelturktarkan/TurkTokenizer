"""Girdi yazımları ve aday çiftleri. Kaynak etiketi ve tasarım beklentisi almaz."""
import json
from context_p21 import source_view
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p418_tamlayan_tamlanan.bag import connect, stream_from_plan
from experiments.p419_bas_ve_fiilimsi.kapsam import assess
from experiments.p420_tamlayan_turu_kisi.uyum import review
from experiments.p424_train_kapsam.tarama import load_cache
from experiments.p439_iyelik_kisi.kisi import compare as previous
from .hazirla import HERE, RUN, lines, read, require
from .ozel import compare


def write(f, record):
    f.write(json.dumps(record,ensure_ascii=False,separators=(",",":"))+"\n")


def saved(out, controls):
    with (out/"train.jsonl").open("w",encoding="utf8",newline="\n") as dest:
        for r in lines(RUN/"train.jsonl"):
            a,b=r["addresses"]
            require(a not in controls and b not in controls, ("Kontrol",a,b))
            t=r["trial"]
            write(dest,dict(addresses=[a,b],signature=r["signature"],slot=r["slot"],raw=r["raw"],
                            **compare(t,t["state"])))
    with (out/"onceki.jsonl").open("w",encoding="utf8",newline="\n") as dest:
        for r in lines(RUN/"tasarim.jsonl"):
            edges=[dict(i=e["i"],j=e["j"],**compare(e["trial"],e["gate"])) for e in r["edges"]]
            write(dest,dict(case=r["case"],edges=edges))


def cache_for(plans, lock, tick):
    necessary={p.text[p.units[j].start:p.units[j].end] for p,_,mapping in plans.values() for j in mapping}
    cache,_=load_cache(read(HERE/"preparation.json")["inventory"]["cache"],tick)
    lookup={w:cache[w] for w in necessary if w in cache}
    del cache
    missing=sorted(necessary-lookup.keys())
    if missing:
        from typed_candidates_p21 import Analyzer
        tick(f"Yalnız yeni tasarımlar için {len(missing)} eksik yazım · donmuş P21")
        engine=Analyzer()
        require(engine.manifest()==lock["native_manifest"],"Aday sağlayıcısı")
        for raw in missing:
            x=engine.candidates(raw)
            require(x["raw"]==raw and type(x["search_complete"]) is bool,raw)
            lookup[raw]=dict(source="P440_NATIVE",search_complete=x["search_complete"],
                             candidate_keys=sorted({p["key"] for p in x["paths"]}))
    return lookup


def design(code, words, plan_info, cache, rules):
    plan,bounds,mapping=plan_info
    # Kesme içeren sözcükler tek bir P21 birimiyle bire bir hizalanmalı.
    # Birim bölünmüşse elle birleştirme veya karakter dönüştürme yok.
    aligned=(set(mapping.values())=={0,1} and len(mapping)==2)
    record=dict(id=code,raw=words,aligned=aligned,bounds=bounds,units=[],edge=None)
    if not aligned:
        return record
    stream=list(stream_from_plan(plan,mapping,"P440-"+code,cache))
    seq=[w for w in stream if w is not None]
    if [w.raw for w in seq]!=words:
        record["aligned"]=False
        return record
    record["units"]=[dict(raw=w.raw,complete=w.complete,keys=w.keys,origin=cache[w.raw]["source"])
                     for w in seq]
    edges,gaps=connect(stream,rules.controls)
    record["gaps"]=gaps
    if not edges:
        return record
    edge,=edges
    a,b=seq
    require((edge["owner"],edge["head"])==(a.position,b.position),code)
    pos={w.position:w for w in seq}
    mid=assess(edge,edges,pos,rules.controls)
    rf=mid["modes"]["RF"]["state"]
    gate=rf
    if rf=="hypothesis":
        mid["phrase"]=plan.text
        view=review(mid,edge,{(a.position,b.position):edge},dict(enumerate(seq)),
                    {a.position:0,b.position:1})
        gate=view["modes"]["TK"]["state"]
    pairs=mid["joint_nonfinite_free"] or edge["support_pairs"]
    t=previous(a,b,pairs,rf,rules)
    record["edge"]=dict(rf=rf,trial=t,**compare(t,gate))
    return record


def scan(out, lock, tick):
    rules=Rules()
    require(len(rules.controls)==55,"Ayrı kontrol grupları")
    saved(out,rules.controls)
    tick("TRAIN ve önceki tasarım izleri kaydedildi")
    texts=read(HERE/"metinler.json")
    plans={k:source_view([{"raw":raw} for raw in words]) for k,words in texts.items()}
    lookup=cache_for(plans,lock,tick)
    with (out/"tasarim.jsonl").open("w",encoding="utf8",newline="\n") as dest:
        for code, words in texts.items():
            write(dest,design(code,words,plans[code],lookup,rules))
