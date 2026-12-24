"""Yalnız ham metin ve konumlar. Kaynak etiketlerini puanlayıcılara taşıma."""
from collections import defaultdict
import gc
import math
from experiments.p543_kontrollu_a3.dosya import digest,read,save,require
from .hazirla import HERE,A1,pack


def number(x):
    if x is None:
        return None
    v=float(x)
    require(math.isfinite(v),"Sonlu puan")
    return v


def snapshot(span):
    d=span["proposal"]
    admission=span["admission"] or {}
    accepted=span["accepted_path"]
    require((span["route"]=="MORPH")==bool(accepted)==bool(admission.get("accepted")),
            "Kabul ve çıktı yolu")
    if accepted:
        require(d and d["path"]["key"]==accepted["key"],"A2 fiziksel yolu değiştirdi")
    return dict(route=span["route"],ids=[int(i) for i in span["input_ids"]],reason=span["reason"],
                chosen=pack(d["path"]["key"]) if d else None,
                score=number(d["score"]) if d else None,margin=number(d["margin"]) if d else None,
                risk=number(admission.get("risk_score")),threshold=number(admission.get("threshold")))


def paths(rt,ctx,j,span):
    from candidates_p21 import encodable,encode_path
    from experiments.p181_path_support.combined import FIELD
    unit=ctx.units[j]
    raw=span["raw"]
    native=rt.analyzer.candidates(raw)
    bykey=defaultdict(set)
    for p in native["paths"]:
        pool=bykey[p["key"]]
        if encodable(p,rt.codec):
            pool.add(tuple(int(t) for t in encode_path(p,rt.codec,raw)))
    keys=tuple(sorted(bykey))
    require(keys and len({pack(k) for k in keys})==len(keys),raw+" tekil anahtarlar")
    words=tuple(ctx.words(unit))
    require(words[unit.index]==raw,raw+" bağlam dizisi")
    scores=rt.scorer.score(words,unit.index,keys)
    scores.validate(len(keys))
    order=sorted(range(len(keys)),key=lambda i:(-scores.total[i],keys[i]))
    d=span["proposal"]
    require(d and d["candidate_paths"]==len(keys) and d["path"]["key"]==keys[order[0]]
            and math.isclose(d["score"],scores.total[order[0]],abs_tol=1e-8),raw+" A3 sırası")
    old,_,witness,_=d[FIELD]
    ranked=[dict(key=pack(keys[n]),score=number(scores.total[n]),local=number(scores.local[n]),
                 context=number(scores.context[n]),ids=[list(v) for v in sorted(bykey[keys[n]])])
            for n in order]
    if len(keys)>1:
        require(math.isclose(d["margin"],ranked[0]["score"]-ranked[1]["score"],abs_tol=1e-8),
                raw+" ikinci sıra")
    require(native["search_complete"] and span["boundary"]["allowed"] and
            list(span["input_ids"]) in ranked[0]["ids"],raw+" P185 kabul koşulları")
    return dict(search_complete=bool(native["search_complete"]),physical=len(native["paths"]),
                old_choice=pack(old["path"]["key"]),witness_choice=pack(witness["path"]["key"]),
                candidates=ranked)


def documents(raw):
    batches=defaultdict(list)
    for row in raw.values():
        batches[row["panel"],row["sentence"]].append(row)
    for key in sorted(batches):
        items=sorted(batches[key],key=lambda q:q["start"])
        require(len({r["text"] for r in items})==1 and
                len({r["start"] for r in items})==len(items),str(key)+" aralıklar")
        yield items[0]["text"],items


def infer(arm,rt,raw,tick):
    from context_p21 import prepare_text
    records={}
    batches=list(documents(raw))
    require(len(batches)==422,"Cümle sayısı")
    for n,(text,items) in enumerate(batches,1):
        result=rt.analyze_sentence(text)
        require(result["raw"]==text==rt.decode(result["input_ids"]),"Metin geri dönüşü")
        spans=result["spans"]
        index={}
        pos=0
        for j,span in enumerate(spans):
            a,b=span["start"],span["end"]
            require(a==pos and a<b and span["raw"]==text[a:b],"Metin sınırı")
            pos=b
            index[a,b]=j
        require(pos==len(text),"Cümle sonu")
        if arm=="p185":
            ctx=prepare_text(text)
            require(len(ctx.units)==len(spans),"Ham metin birimleri")
        else:
            require(result["a1_contract_id"]==A1,"P21 sözleşmesi")
        for item in items:
            code=item["address"]
            bounds=(item["start"],item["end"])
            require(bounds in index and code not in records,code+" birebir sözcük aralığı")
            j=index[bounds]
            span=spans[j]
            require(span["raw"]==item["raw"],code+" yazım")
            record=snapshot(span)
            if arm=="p185":
                require(record["route"]=="MORPH",code+" P185 kabulü yeniden üretilemedi")
                record.update(paths(rt,ctx,j,span))
            records[code]=record
        if n%40==0 or n==len(batches):
            tick(f"{arm.upper()} · {n}/{len(batches)} cümle · {len(records)}/515 konum")
    require(records.keys()==raw.keys(),"Tarama kapsamı")
    return records


def scan(arm,out,raw,tick,tag):
    result_path=out/(arm+".json")
    proof_path=out/(arm+"_makbuz.json")
    if proof_path.is_file():
        proof=read(proof_path)
        require(proof["preparation"]==tag and proof["arm"]==arm and proof["count"]==len(raw)
                and proof["sha256"]==digest(result_path),"Tarama makbuzu "+arm)
        tick(arm.upper()+" tamamlanmış taraması doğrulandı")
        return
    if arm=="p21":
        from turktokenizer import load_selected
        rt=load_selected()
    else:
        from experiments.p185_plural_owner.model import tokenizer
        rt=tokenizer()
        require(dict(a1=rt.a1_contract_id,a3=rt.scorer.model_id,a2=rt.gate.model_id)==
                read(HERE/"plan.json")["models"] and rt.gate.scorer_id==rt.scorer.model_id,"P185 kimliği")
    records=infer(arm,rt,raw,tick)
    save(result_path,records)
    save(proof_path,dict(arm=arm,preparation=tag,count=len(records),sha256=digest(result_path)))
    del rt,records
    gc.collect()
