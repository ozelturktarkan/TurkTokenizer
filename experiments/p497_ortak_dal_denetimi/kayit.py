"""Dondurulmuş deney kayıtlarının alanlarını eşle. Model ya da etiket okuma."""
from .hazirla import SOURCES,lines,read,require


def rows(n):
    return lines(SOURCES[n]/"izler.jsonl")


def event(n,anchor,word,branches,*,target=None,split="TRAIN",role="aday",links=()):
    return dict(package=n,anchor=anchor,position=target or anchor,raw=word["raw"],split=split,
                keys=word["keys"],branches=branches,role=role,links=list(links))


def local(n,anchors):
    template=448 if n==449 else n
    file="beklentiler.json" if template<449 else "hedefler.json"
    items=read(SOURCES[template].parents[1]/file)["items"]
    docs={r.get("sid") or r.get("code") or r.get("id"):r for r in rows(n)}
    for name,item in items.items():
        pos=item.get("position") or item.get("address")
        if pos not in anchors:
            continue
        doc=docs[item["sid"] if n==447 else name]
        units=doc["units"]
        if n==445:
            i=item["pos"]
        elif n==447:
            i=item["index"]
        else:
            i=next(j for j,w in enumerate(units) if w["start"]==item["start"])
        matches=[r for r in doc["traces"] if r["index"]==i]
        require(len(matches)==1,(n,pos))
        m=matches[0]["modes"]["joint"]
        if n==449:
            j=next(j for j,w in enumerate(units) if w["start"]==item["second"])
            require(units[i]["raw"]==item["left"] and units[j]["raw"]==item["right"],name)
            for side,index in enumerate((i,j)):
                code=("K11.1","K11.2")[side]
                paths=sorted({pair[side] for pair in m["accepted"]})
                yield event(n,pos,units[index],{code:paths},target=pos if side==0 else pos+"#2",
                            split=item["split"],role="ikileme")
        else:
            paths=m.get("supported",m["compatible"])
            yield event(n,pos,units[i],{code:paths for code in m["branches"]})


def recorded(anchors):
    for n in (445,447,449,450,451):
        yield from local(n,set(anchors[str(n)]))
    words={w["address"]:w for r in rows(453) for w in r["units"]}
    for n in (452,454,455,456,457,458,459,462,463,464,465):
        data={r["position"]:r for r in rows(n)}
        for pos in anchors[str(n)]:
            v=data[pos]
            word=words[pos] if n!=452 else dict(raw=v["raw"],keys=v["kept"])
            target,role,links=pos,"aday",[]
            if n==452:
                b=v["branches"]
                role="alternatif"
            elif n==454:
                b={"K19.1":v["modes"]["basvuru"]}
            elif n in (455,456):
                paths=v["modes"]["ortak"] if n==455 else v["selected"]
                b={code:[k for k in vs if k in paths] for code,vs in v["branches"].items()}
            elif n==457:
                b={code:[k] if k in v["modes"]["ortak"] else [] for code,k in v["paths"].items()}
                role="alternatif"
            elif n==458:
                b={"K03.3":v["modes"]["ortak"] if v["branch"]=="K03.3" else []}
            elif n==459:
                item=v["modes"]["ortak"]
                if item["branch"]=="K01.1":
                    target=v["left"]
                    word=words[target]
                    b={"K01.1":item["left"]}
                else:
                    b={"K03.3":item["head"]} if item["branch"]=="K03.3" else {}
            elif n==462:
                item=v["shared"]
                b={"K18.2":[]}
                links=[item[k] for k in ("left","right","head")] if item and item["branch"]=="K18.2" else []
                role="ilişki"
            elif n==463:
                found=[x["local"] for x in data.values() if x["local"] and
                       x["local"]["conjunction"]==pos and x["local"]["branch"]=="K18.1"]
                require(len(found)<=1,pos)
                if found:
                    target=found[0]["position"]
                    word=words[target]
                    links=[found[0]["head"]]
                b={"K18.1":[]}
                role="ilişki"
            else:
                item=v["action_name" if n==464 else "compound"]["ortak"]
                b={item["role"]:item["supported"]} if item["role"] in ("K08.1","K08.2","K08.3","K08.4") else {}
            yield event(n,pos,word,b,target=target,role=role,links=links)


def links():
    for r in lines(SOURCES[441]/"train.jsonl"):
        if r["gate"] in ("supported","hypothesis"):
            yield dict(positions=r["addresses"],raw=r["raw"],gate=r["gate"],
                       before=r["modes"]["base"],pairs=r["modes"]["cautious"])
