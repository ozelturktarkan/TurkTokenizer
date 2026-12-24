"""Birleştirilen eski izler ile P496 karşılaştırması. Yollar değiştirilmez."""
from collections import Counter,defaultdict
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE,RUN,read,lines,require
from .bag import merge,compare,pair_support
from .dosya import save


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    records=list(lines(out/"izler.jsonl"))
    links=list(lines(out/"baglar.jsonl"))
    current={}
    for r in lines(RUN/"izler.jsonl"):
        first=current.setdefault(r["position"],r)
        require(first["modes"]["context"]==r["modes"]["context"] and first["raw"]==r["raw"],r["position"])
    group=defaultdict(list)
    for r in records:
        group[r["split"],r["position"]].append(r)
    addresses=[]
    previous={}
    for (split,pos),rs in group.items():
        state,paths=merge(rs)
        raw=rs[0]["raw"]
        baseline=current.get(pos) if split=="TRAIN" else None
        same=baseline is not None and baseline["raw"]==raw and state!="yazım ayrışması"
        before=baseline["modes"]["context"] if same else []
        if split=="TRAIN" and paths:
            previous[pos]=(raw,paths)
        overlap=compare(paths,before) if not baseline or same else "yazım ayrışması"
        addresses.append(dict(split=split,position=pos,raw=raw,anchors=[r["anchor"] for r in rs],
                 packages=[r["package"] for r in rs],state=state,active=sum(bool(r["paths"]) for r in rs),
                 paths=paths,p496=before,same=same,overlap=overlap))
    def endpoint(pos,raw):
        entry=previous.get(pos)
        base=current.get(pos)
        prior=entry[1] if entry and entry[0]==raw else []
        new=base["modes"]["context"] if base and base["raw"]==raw else []
        if prior and new:
            return sorted(set(new)&set(prior)),not bool(set(new)&set(prior))
        return prior or new,False
    pairs=[]
    for link in links:
        left,right=link["positions"]
        a,b=link["raw"]
        x,cx=endpoint(left,a)
        y,cy=endpoint(right,b)
        answer=pair_support(link["valid"],x,y)
        if cx or cy:
            status="uçta çelişki"
        elif not link["valid"]:
            status="uygun çift yok"
        elif answer is None:
            status="karşılaştırılamaz"
        else:
            status="ortak" if answer else "ayrık"
        pairs.append(dict(left=left,right=right,a=a,b=b,gate=link["gate"],base=len(link["before"]),
             prior=len(link["pairs"]),valid=len(link["valid"]),plural=len(link["plural"]),
             left_n=len(x),right_n=len(y),status=status))
    branches=[]
    for code in goal["branches"]:
        if code in ("K03.1","K03.2","K05.4"):
            field="plural" if code=="K05.4" else "valid"
            unit="biçim kontrolü" if field=="plural" else "bağlantı ucu"
            i=1 if code=="K03.2" else 0
            counts=[len({p[i] for p in v[field]}) for v in links]
            branches.append(dict(code=code,unit=unit,train=len(links),calib=0,nonempty=sum(n>0 for n in counts),
                                 multi=sum(n>1 for n in counts),relation=0,invalid=0))
            continue
        rows=[(v,e) for v in records for e in v["evidence"] if e["code"]==code]
        train=[(v,e) for v,e in rows if v["split"]=="TRAIN"]
        unit="ilişki" if code.startswith("K18.") else "sözcük"
        branches.append(dict(code=code,unit=unit,train=len(train),calib=len(rows)-len(train),
            nonempty=sum(bool(e["valid"]) for v,e in train),multi=sum(len(e["valid"])>1 for v,e in train),
            relation=sum(v["state"]=="ilişki" for v,e in train),
            invalid=sum(bool(e["mismatch"] or e["missing"]) for v,e in train)))
    reviews=[r for r in records if r["state"] in ("incele","bağ yok")]
    # Önerisiz bir kayıt başka bir paketten gelen öneriyi reddetmez.
    overlaps=[r for r in addresses if r["same"] or r["active"]>1 or r["state"] in
              ("yazım ayrışması","iz uyuşmazlığı") or r["overlap"]=="yazım ayrışması"]
    held=read(RUN/"result.json")["controls"]
    pools={"çoklu":[k for k,v in current.items() if len(v["modes"]["context"])>1],
           "açık ilişki":goal["open"],"varlık":[v["position"] for v in held]}
    controls=[]
    for name,positions in pools.items():
        for pos in positions:
            r=current[pos]
            old=previous.get(pos)
            matches=old[1] if old and old[0]==r["raw"] else []
            controls.append(dict(group=name,position=pos,raw=r["raw"],baseline=r["modes"]["context"],
                                 historical=matches,comparison=compare(r["modes"]["context"],matches)))
    train=[r for r in addresses if r["split"]=="TRAIN"]
    counts=dict(branches=len(branches),observed=sum(bool(v["train"] or v["calib"]) for v in branches),
        anchors=len({r["anchor"] for r in records}),inputs=len(records),targets=len(addresses),
        train=len(train),calib=len(addresses)-len(train),reviews=len(reviews),
        active=sum(bool(r["paths"]) for r in train),single=sum(len(r["paths"])==1 for r in train),
        multiple=sum(len(r["paths"])>1 for r in train),states=dict(Counter(r["state"] for r in train)),
        overlap=dict(Counter(r["overlap"] for r in train)),compared=sum(r["same"] for r in train),
        links=len(links),link_status=dict(Counter(r["status"] for r in pairs)),
        with_pairs=sum(bool(r["valid"]) for r in links),with_plural=sum(bool(r["plural"]) for r in links),
        pair_count=sum(len(r["pairs"]) for r in links),rejected_pairs=sum(r["unmatched"] for r in links),
        controls=dict(Counter(r["group"] for r in controls)),current=len(current),
        offered=sum(bool(v["modes"]["context"])for v in current.values()))
    def write(name,rs,fields):
        tsv(out/(name+".tsv"),fields,[[r[k] for k in fields] for r in rs])
    write("dallar",branches,list(branches[0]))
    write("adresler",addresses,list(addresses[0]))
    write("uyarilar",reviews,["package","split","position","raw","role","state","evidence"])
    write("kesisimler",overlaps,list(addresses[0]))
    write("bag_kontrol",pairs,list(pairs[0]))
    write("koruma",controls,list(controls[0]))
    comparison=dict(totals=counts,branches=branches,pairs=pairs,overlaps=overlaps,applied=False)
    save(out/"karsilastirma.json",comparison)
    save(out/"kontroller.json",dict(rows=controls,checks=checks,excluded=goal["excluded"],applied=False))
    return dict(phase="P497",source_run=RUN.name,totals=counts,checks=checks,rows=addresses,controls=controls,
        comparison=comparison,agent_draft=True,relation_gold=False,independent_evaluation=False,
        applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
