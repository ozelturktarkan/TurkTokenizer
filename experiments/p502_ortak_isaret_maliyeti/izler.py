"""Gözlem ve bağlam geçişi. Yalnız ham TRAIN, P501 işaretleri ve sabit P21 adayları."""
import gzip
import json
from time import perf_counter,process_time
from context_p21 import source_view,signature
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p424_train_kapsam.tarama import load_cache
from experiments.p501_isaret_erisimi.bag import FLAGS,adjacent
from .hazirla import HERE,RUN,A1,P417,TRAIN,require,read,lines
from .bag import Forms,anchors,compare
from .dosya import save


def units(sid,raw,observed,cache):
    plan,bounds,mapping=source_view([{"raw":w} for w in raw])
    require(signature(plan)==observed["signature"],sid)
    seq=[]
    for i,(w,mark) in enumerate(zip(raw,observed["positions"],strict=True)):
        j=bounds[i][2]
        ok=isinstance(mark,list)
        group=plan.units[j].group if j is not None else None
        if ok:
            require(mapping[j]==i and cache[w]["search_complete"] and cache[w]["candidate_keys"] and
                    mark[0]==mark[1]==mark[2] and mark[3]==(mark[0]&7),sid)
        # Yalnız noktalama, kendi grubunda açıkça izin verilen eski pencere kurallarına girebilir.
        if not ok and (mark=="kontrol" or j is None or plan.units[j].kind!="PUNCTUATION"):
            group=None
        joined=bool(i and ok and seq[-1]["word"] and adjacent(plan,bounds[i-1][2],j))
        seq.append(dict(joined=joined,address=f"{sid}/{i}",raw=w if group is not None else "",complete=ok,word=ok,
                 group=group,keys=cache[w]["candidate_keys"] if ok else ()))
    return seq


def scan(out,lock,tick):
    start=perf_counter()
    cpu=process_time()
    require(lock["a1_contract_id"]==A1,"P21")
    goal=read(HERE/"hedefler.json")
    expected=goal["train"]
    forms=Forms(read(P417/"dallar.json")["branches"])
    rules=Rules()
    require(set(forms.specs)==set(goal["branches"]) and list(FLAGS)==goal["flags"]
            and set(rules.controls)==set(goal["excluded"]),"P416 ve P501")
    cache,sizes=load_cache(expected,tick)
    cache_time=perf_counter()-start
    shape=links=merge=0.0
    used=total=stored=0
    with gzip.open(TRAIN,"rb") as source,gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8",compresslevel=3) as dest:
        for n,(line,v) in enumerate(zip(source,lines(RUN/"izler.jsonl"),strict=True),1):
            s=json.loads(line)
            sid=s["id"]
            require(sid==v["sid"] and s["document"]==v["document"],sid)
            seq=units(sid,[x["raw"] for x in s["tokens"]],v,cache)
            records=[]
            total+=len(seq)
            for i,u in enumerate(seq):
                if not u["word"]:
                    continue
                used+=1
                now=perf_counter()
                full,possible=forms.collect(seq,i,v["positions"][i][0])
                middle=perf_counter()
                shape+=middle-now
                if not full and not possible:
                    continue
                ctx=anchors(seq,i,possible,rules)
                end=perf_counter()
                links+=end-middle
                modes=compare(full,ctx)
                merge+=perf_counter()-end
                records.append(dict(i=i,raw=u["raw"],keys=u["keys"],full=full,possible=possible,
                                    context=ctx,modes=modes))
            stored+=len(records)
            dest.write(json.dumps(dict(sid=sid,records=records),ensure_ascii=False,separators=(",",":"))+"\n")
            if n%2500==0 or n==expected["sentences"]:
                dest.flush()
                tick(f"TRAIN · {n}/{expected['sentences']} cümle · {used} uygun konum")
    require((n,total,used)==(expected["sentences"],expected["tokens"],295907),"TRAIN sayıları")
    elapsed=dict(cache=cache_time,forms=shape,links=links,merge=merge,wall=perf_counter()-start,cpu=process_time()-cpu)
    save(out/"girdiler.json",dict(sentences=n,tokens=total,compared=used,stored=stored,cache=sizes,
            seconds=elapsed,memo=forms.memo.cache_info()._asdict(),model_scored=False,applied=False))
