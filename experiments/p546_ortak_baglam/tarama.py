"""P185’in kayıtlı adayları ve P21’in etiketsiz komşuları. Tüm kararları önce kapat."""
from collections import defaultdict
from functools import lru_cache
from .baglam import Word,path,decide
from .hazirla import RUN,HERE,read,save,digest,require,previous


def physical(decision,record):
    """Yolun tek bir kodlaması yoksa kimlik seçmeyi deneme."""
    index={c["key"]:c["ids"] for c in record["candidates"]}
    base,other=decision["base"],decision["proposal"]
    require(base==record["chosen"] and record["ids"] in index[base] and other in index,"Fiziksel aday")
    accept=base!=other and len(index[other])==1
    return dict(decision,selected=other if accept else base,
        ids=index[other][0] if accept else record["ids"],physical_deferred=base!=other and not accept)


def batches(raw):
    groups=defaultdict(list)
    for key,row in raw.items():
        require(key==row["address"] and set(row)=={"address","panel","document","sentence","start","end","raw","text"},
                "Ham adres şeması")
        groups[row["panel"],row["sentence"]].append(row)
    require(len(groups)==422,"422 cümle")
    for label in sorted(groups):
        rows=sorted(groups[label],key=lambda w:w["start"])
        text=rows[0]["text"]
        require(all(w["text"]==text and w["raw"]==text[w["start"]:w["end"]]for w in rows),"Cümle aralığı")
        yield text,rows


def scan(out,tag,tick,lock):
    store=out/"oneriler.json"
    proof=out/"oneri_makbuzu.json"
    if proof.exists():
        verify_trace(out,tag)
        tick("Kapanmış öneriler doğrulandı")
        return
    from context_p21 import prepare_text,MORPH_KINDS
    from typed_candidates_p21 import Analyzer
    engine=Analyzer()
    require(engine.manifest()==lock["native_manifest"],"P21 aday motoru")
    raw=read(HERE/"girdiler.json")
    previous_choices=read(RUN/"p185.json")
    require(raw.keys()==previous_choices.keys() and len(raw)==515,"Aday arşivi")
    @lru_cache(maxsize=12000)
    def word(surface):
        data=engine.candidates(surface)
        if not data["search_complete"]:
            return Word(surface,(),False)
        keys=sorted({previous.pack(t["key"])for t in data["paths"]})
        return Word(surface,tuple(path(k)for k in keys))

    result={}
    for n,(text,rows) in enumerate(batches(raw),1):
        ctx=prepare_text(text)
        slots={(u.start,u.end):u for u in ctx.units if u.kind in MORPH_KINDS}
        groups={(u.group,u.index):u for u in ctx.units if u.group is not None}
        for row in rows:
            code=row["address"]
            target=slots[row["start"],row["end"]]
            words=ctx.words(target)
            i=target.index
            require(words[i]==row["raw"] and code not in result,code+" sözcük")
            def take(j):
                u=groups[target.group,j]
                return word(words[j]) if u.kind in MORPH_KINDS else Word(words[j])
            left=tuple(take(j)for j in range(i-1,max(-1,i-11),-1))
            right=tuple(take(j)for j in range(i+1,min(len(words),i+16)))
            rec=previous_choices[code]
            keys=tuple(c["key"] for c in rec["candidates"])
            require(rec["search_complete"] and rec["chosen"]==keys[0],code+" seçim")
            d=decide(words[i],left,right,rec["chosen"],keys)
            result[code]=physical(d,rec)
        if n%50==0 or n==422:
            tick(f"Bağlam · {n}/422 cümle · {len(result)}/515 konum")
    require(result.keys()==raw.keys() and sum(v["examined"] for v in result.values())==1813,"Öneri kapsamı")
    save(store,result)
    save(proof,dict(phase="P546",preparation=tag,sha256=digest(store),positions=len(result),
         candidates=1813,neighbors=word.cache_info().misses,baseline=digest(RUN/"p185.json")))
    verify_trace(out,tag)


def verify_trace(out,tag):
    p=read(out/"oneri_makbuzu.json")
    require(p["phase"]=="P546" and p["preparation"]==tag and p["positions"]==515
            and p["candidates"]==1813 and p["baseline"]==digest(RUN/"p185.json")
            and p["sha256"]==digest(out/"oneriler.json"),"Öneri makbuzu")
