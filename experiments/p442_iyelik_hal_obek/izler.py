"""P435’in etiketsiz izdüşümü ve P11 + P21 adaylarıyla ilk geçiş."""
import json
from .hazirla import HERE, CACHE, DELTA, lines, read, require
from .cozum import inspect


def load_cache(needed,tick):
    sizes=read(HERE/"preparation.json")["inventory"]["cache"]
    cache={}
    for origin,path in (("parent",CACHE),("delta",DELTA)):
        count=0
        seen=set()
        for row in lines(path):
            count+=1
            raw=row["raw"]
            if raw not in needed or (origin=="delta" and raw not in cache):
                continue
            require(raw not in seen,raw)
            seen.add(raw)
            keys=sorted({x["key"] for x in row["paths"]})
            cache[raw]=(row["search_complete"],keys,origin)
        require(count==sizes[origin],origin)
        tick(f"{origin} · {count} kayıt")
    require(set(cache)==needed,"Önbellekte yazım eksik")
    return cache


def project(row,cache):
    i,j=row["i"],row["j"]
    tokens=row["tokens"]
    def pick(k):
        t=tokens[k]
        if not t["usable"]:
            return []
        complete,keys,_=cache[t["raw"]]
        require(complete is True and len(keys)==t["count"],t["raw"])
        return keys
    def near(at,step):
        values=[]
        for d in (1,2):
            n=at+step*d
            if not 0<=n<len(tokens) or not tokens[n]["usable"]:
                break
            if tokens[n]["slot"]!=tokens[at]["slot"]+step*d:
                break
            values.append(n)
        return values
    require(all(tokens[k]["usable"] and tokens[k]["slot"]==tokens[i]["slot"]+k-i
                for k in range(i,j+1)),"Kesintili öbek")
    before=near(i,-1)[::-1]
    after=near(j,1)
    window=before+list(range(i,j+1))+after
    evidence=[dict(index=k,keys=pick(k),origin=cache[tokens[k]["raw"]][2]) for k in window]
    trace=inspect(pick(i),pick(j),[pick(k) for k in range(i+1,j)],
                  [pick(k) for k in after],[pick(k) for k in before])
    return dict(addresses=row["addresses"],signature=row["signature"],i=i,j=j,
                window=evidence,trace=trace)


def scan(out,tick):
    rows=read(HERE/"girdiler.json")
    needed={t["raw"] for r in rows for t in r["tokens"][max(0,r["i"]-2):r["j"]+3] if t["usable"]}
    cache=load_cache(needed,tick)
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for row in rows:
            f.write(json.dumps(project(row,cache),ensure_ascii=False)+"\n")
    tick(f"{len(rows)} öbek · kaynak etiketi olmadan aday karşılaştırması tamamlandı")
