"""Kapanmış yüklem izlerini ham kaynak konumlarına geri eşle. Bağ referansları ajan taslağıdır."""
from experiments.p545_p185_kabul_denetimi.incele import write_table
from experiments.p549_kok_ve_yan_cumle.tarama import source_unit
from .hazirla import HERE,TRAIN,LEDGER,read,stream,require


def locations(sentence,address,decision):
    from context_p21 import source_view
    tokens=sentence["tokens"]
    sid=sentence["id"]
    ctx,bounds,by=source_view([dict(raw=w["raw"]) for w in tokens])
    pivot=source_unit(ctx,bounds,by,int(address.rsplit("/",1)[1]),address)
    words=ctx.words(pivot)
    require(words[pivot.index]==decision["raw"] and
            list(words[pivot.index+1:pivot.index+16])==decision["neighbors"],address+" ham komşular")
    found={}
    for u in ctx.units:
        if u.group!=pivot.group or u.index is None or not 0<u.index-pivot.index<=15:
            continue
        owners=[i for i,(lo,hi,_) in enumerate(bounds) if lo<=u.start<u.end<=hi]
        if len(owners)==1:
            found[u.index-pivot.index]=f"{sid}/{owners[0]}"
    return found


def evaluate(out,data,by):
    refs=read(HERE/"referans.json")["targets"]
    ids={w["address"].rsplit("/",1)[0] for w in refs}
    src={s["id"]:s for s in stream(TRAIN) if s["id"] in ids}
    expected={w["predicate"] for w in refs}
    ledger={w["address"]:w for w in stream(LEDGER) if w["address"] in expected}
    require(src.keys()==ids and ledger.keys()==expected,"Üç cümle ve yüklem referansları")
    details=[]
    main=[]
    for ref in refs:
        k=ref["address"]
        sid=k.rsplit("/",1)[0]
        d=data[k]
        link=d["link"]
        require(link is not None and d["doc"]==src[sid]["document"],k+" koşul")
        loc=locations(src[sid],k,d)
        tokens=src[sid]["tokens"]
        def token(a):
            sentence,i=a.rsplit("/",1)
            require(sentence==sid,k+" aynı cümle")
            return tokens[int(i)]
        goal=ref["predicate"]
        refkey=ledger[goal]["gold_key"]
        require(ledger[goal]["raw"]==token(goal)["raw"]==ref["word"] and
                ledger[goal]["document"]==d["doc"] and refkey,k+" kaynak yüklemi")
        old=d["prior_via"]
        prior=[loc.get(i,"") for i,w in enumerate(d["neighbors"],1) if old==[w]]
        previous=prior[0] if len(prior)==1 else ""
        steps=link["steps"]
        for s in steps:
            i=s["offset"]
            a=loc.get(i,"")
            require(d["neighbors"][i-1]==s["raw"],k+" adım sırası")
            details.append(dict(target=k,address=a,offset=i,raw=s["raw"],action=s["action"],
                numeric=s["numeric"],nominal=s["nominal"],finite=len(s["finite_keys"]),
                source_tag=token(a)["gold"] if a else "",expected=a==goal))
        actual=loc.get(link["offset"],"")
        anchor=actual==goal and link["predicate"]==ref["word"]
        compatible=anchor and refkey in link["finite_keys"]
        require([(s["offset"],s["raw"],s["finite_keys"]) for s in steps if s["action"]=="yüklem"]==
                ([(link["offset"],link["predicate"],link["finite_keys"])] if link["offset"] else []),
                k+" yüklem izi")
        numbers=[loc.get(s["offset"],"") for s in steps if s["action"]=="sayı"]
        units=[loc.get(s["offset"],"") for s in steps if s["action"]=="miktar adı"]
        span_ok=(numbers==ref["number"] and units==([ref["unit"]] if ref["unit"] else [])
                 and len(link["spans"])==int(bool(ref["number"])))
        number_text=" / ".join(" ".join(s["words"]) for s in link["spans"])
        unit_text=" / ".join(s["unit"] for s in link["spans"] if s["unit"])
        boundary_ok=link["boundary"]==ref["boundary"]
        main.append(dict(**by[k],boundary=link["boundary"],boundary_ok=boundary_ok,
            expected=ref["word"],expected_address=goal,old_predicate=" ".join(old),old_address=previous,
            old_ok=previous==goal,predicate=link["predicate"],actual_address=actual,anchor_ok=anchor,
            finite_count=len(link["finite_keys"]),source_path=refkey,path_ok=compatible,
            number=number_text,unit=unit_text,span_ok=span_ok,link_ok=compatible and span_ok and boundary_ok,
            target_ok=by[k]["selected"]==by[k]["gold"]))
    write_table(out/"sayi_ve_yuklem.tsv",details,
        "target address offset raw action numeric nominal finite source_tag expected".split())
    write_table(out/"takdirde_3.tsv",main,list(main[0]))
    return main


def counts(rows):
    def yes(w,f):
        return str(w[f])=="True"
    fields=("old_ok","anchor_ok","path_ok","span_ok","boundary_ok","link_ok","target_ok")
    return dict(n=len(rows),**{f:sum(yes(w,f) for w in rows) for f in fields},
        gained=sum(not yes(w,"old_ok") and yes(w,"anchor_ok") for w in rows),
        lost=sum(yes(w,"old_ok") and not yes(w,"anchor_ok") for w in rows),
        both=sum(yes(w,"target_ok") and yes(w,"link_ok") for w in rows),
        missing=[w["address"] for w in rows if not yes(w,"link_ok")])
