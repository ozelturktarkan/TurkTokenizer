"""Seçimler kapandıktan sonra bağları kaynak konumu, yüzey ve aday yolu ile değerlendir."""
import json
from experiments.p543_kontrollu_a3.dosya import export
from experiments.p545_p185_kabul_denetimi.incele import write_table
from experiments.p549_kok_ve_yan_cumle.tarama import source_unit
from .hazirla import HERE,TRAIN,LEDGER,BASE,read,stream,table,require
from .bag import WINDOW


def locations(sentence,address,d):
    from context_p21 import source_view
    sid=sentence["id"]
    ctx,bounds,by=source_view([dict(raw=w["raw"])for w in sentence["tokens"]])
    u=source_unit(ctx,bounds,by,int(address.rsplit("/",1)[1]),address)
    words=ctx.words(u)
    require(words[u.index]==d["raw"] and list(words[u.index+1:u.index+WINDOW+2])==d["neighbors"],
            address+" komşu dizisi")
    positions={}
    for t in ctx.units:
        if t.group!=u.group or t.index is None or not 0<t.index-u.index<=WINDOW+1:
            continue
        inside=[j for j,(lo,hi,_) in enumerate(bounds) if lo<=t.start<t.end<=hi]
        if len(inside)==1:
            positions[t.index-u.index]=f"{sid}/{inside[0]}"
    return positions


def score(offset,keys,expected,word,source,positions,neighbors):
    if not offset:
        return "", "",False,False
    actual=positions.get(offset,"")
    raw=neighbors[offset-1]
    hit=bool(expected and expected==actual and word==raw)
    return actual,raw,hit,hit and source in keys


def counts(rows):
    def n(col,subset):
        return sum(str(w[col])=="True" for w in subset)
    explicit=[w for w in rows if w["outer_ref"]]
    missing=[w for w in rows if not w["outer_ref"]]
    return dict(n=len(rows),explicit=len(explicit),missing=len(missing),deferred=n("abstained",missing),
        old_hits=n("prior_ok",explicit),old_paths=n("prior_path",explicit),outer_hits=n("outer_ok",explicit),
        outer_paths=n("outer_path",explicit),local_hits=n("local_ok",rows),local_paths=n("local_path",rows),
        lost=sum(str(w["prior_ok"])=="True" and str(w["outer_ok"])!="True" for w in explicit),
        gained=sum(str(w["prior_ok"])!="True" and str(w["outer_ok"])=="True" for w in explicit),
        type_hits=n("type_hit",rows),key_hits=n("key_hit",rows),joint=n("joint",rows))


def type_counts(rows):
    def hits(col):
        return sum(w[col]==w["gold"] for w in rows)
    def types(col):
        return sum(json.loads(w[col])[-1]==json.loads(w["gold"])[-1] for w in rows)
    return dict(n=len(rows),initial=hits("first"),historical=hits("later"),base_first=hits("base"),
        base_retry=hits("base_retry"),first_kept=hits("selected"),retry_recovered=hits("retry"),
        first_type=types("selected"),retry_type=types("retry"),
        same=sum(w["selected"]==w["retry"] for w in rows),
        changed_ids=sum(w["ids_before"]!=w["ids_after"] for w in rows))


def evaluate(out,data,ctrl):
    refs=read(HERE/"referans.json")["targets"]
    base={w["address"]:w for w in table(BASE)}
    ids={w["address"].split("/")[0]for w in refs}
    sent={w["id"]:w for w in stream(TRAIN)if w["id"]in ids}
    wanted={w[k]for w in refs for k in ("address","local","outer")if w[k]}
    ledger={w["address"]:w for w in stream(LEDGER) if w["address"]in wanted}
    require(ledger.keys()==wanted and sent.keys()==ids,"Kaynak konumları")
    rows=[]
    types=[]
    steps=[]
    for ref in refs:
        k=ref["address"]
        sid,i=k.rsplit("/",1)
        extra=k in data["added"]
        d=data["added" if extra else "train"][k]
        s=sent[sid]
        f=d["first"]
        g=ledger[k]["gold_key"]
        chosen=d["selected"]
        require(s["document"]==d["doc"] and ledger[k]["raw"]==s["tokens"][int(i)]["raw"]==d["raw"],
                k+" kaynak hizası")
        if extra:
            x=base[k]
            b=d["retry"]
            require(x["before"]==f==x["reference"]==g and x["after"]==b["first"]!=g and
                x["role"]==ledger[k]["role"] and x["ids_before"]==x["ids_after"] and
                {chosen,b["selected"],f,b["first"]}<=set(d["keys"]) and
                {chosen,b["selected"]}<={f,b["first"]},k+" iki başlangıç")
            types.append(dict(address=k,role=x["role"],raw=d["raw"],first=f,later=b["first"],gold=g,
                base=d["base"],base_retry=b["base"],selected=chosen,retry=b["selected"],allowed=d["allowed"],
                ids_before=x["ids_before"],ids_after=x["ids_after"],first_hit=chosen==g,retry_hit=b["selected"]==g))
        else:
            require(ctrl[k]["gold"]==g and ctrl[k]["selected"]==chosen and ctrl[k]["group"]=="koşul",k)
        pos=locations(s,k,d)
        scope=d["scope"] or {}
        old=d["link"] or {}
        for event in scope.get("events",[]):
            offset=event["offset"]
            require(d["neighbors"][offset-1]==event["raw"],k+" adım")
            steps.append(dict(target=k,address=pos.get(offset,""),offset=offset,raw=event["raw"],
                  action=event["action"],edge=event["edge"],finite=len(event["finite"]),inner=len(event["inner"])))
        row=dict(address=k,document=d["doc"],origin="ek" if extra else "kontrol",phrase=d["raw"]+" takdirde",
            group=ref["group"],scope_review=ref["scope_review"],note=ref["note"],
            context=" ".join("["+v["raw"]+"]" if j==int(i) else v["raw"] for j,v in enumerate(s["tokens"])),
            first=f,selected=chosen,gold=g,allowed=d["allowed"],type_hit=json.loads(chosen)[-1]==json.loads(g)[-1],
            key_hit=chosen==g,boundary=scope.get("boundary",""),reason=scope.get("reason","Koşul yolu bulunamadı"),
            uncertain=scope.get("uncertain",True),bridges=scope.get("bridges",0))
        for label in ("local","outer","prior"):
            role="outer" if label=="prior" else label
            target=ref[role]
            word=ref[role+"_word"]
            source=ledger[target]["gold_key"] if target else ""
            if target:
                require(target.split("/")[0]==sid and ledger[target]["raw"]==word and source,k+" "+role)
            if label=="prior":
                off,keys=old.get("offset",0),old.get("finite_keys",[])
            else:
                off,keys=scope.get(label,0),scope.get(label+"_keys",[])
            addr,raw,hit,compatible=score(off,keys,target,word,source,pos,d["neighbors"])
            row.update({label+"_ref":target,label+"_word":word,label+"_address":addr,label+"_raw":raw,
                        label+"_ok":hit,label+"_path":compatible,label+"_count":len(keys)})
        row["abstained"]=bool(scope and not scope["outer"])
        row["joint"]=row["key_hit"] and row["local_path"] and (row["outer_path"] if ref["outer"]else row["abstained"])
        rows.append(row)
    export(out/"takdirde_21.tsv",rows)
    export(out/"tur_18.tsv",types)
    write_table(out/"aday_izleri.tsv",steps,"target address offset raw action edge finite inner".split())
    return dict(all=counts(rows),extra=counts([w for w in rows if w["origin"]=="ek"]),
        overlap=counts([w for w in rows if w["origin"]=="kontrol"]),types=type_counts(types),
        clear=counts([w for w in rows if not w["scope_review"]]),
        groups={g:counts([w for w in rows if w["group"]==g])for g in sorted({v["group"]for v in rows})})
