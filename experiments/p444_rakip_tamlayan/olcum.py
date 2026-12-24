"""İkinci geçiş. İstenen konum, tam yol, rakip baş ve eski ad çiftleri."""
import csv
import json
from .hazirla import HERE, RUN, lines, read, require, write
from .bag import MODES, kind


def expected(q,p):
    i,j,l,h=p
    if j!=q["head"] or i!=q["owner"]:
        return False
    if "prior" in q:
        return [j,l,h] in q["prior"]
    root,start,events,end=json.loads(h)
    want=[q["person"]]+([q["case"]] if q["case"] else [])
    return root==q["lemma"] and start==end=="NOUN" and [k for k,to in events]==want


def compare(r,spec):
    t=r["trace"]
    results=[]
    for q in spec["questions"]:
        i,j=q["owner"],q["head"]
        # Önceden belirtilen tamlayan okuması ve rakip adlar ayrı sayılır.
        owners=[k for k in r["units"][i]["keys"] if kind(k)]
        pron=[k for k in owners if kind(k)=="pron"]
        allowed=set(pron or owners)
        available=None
        if j is not None and t["ready"]:
            available=any(expected(q,[i,j,l,h]) for l in allowed for h in r["units"][j]["keys"])
        scores={}
        for m,all_pairs in t["modes"].items():
            pairs=[p for p in all_pairs if p[0]==i and p[2] in allowed]
            heads=sorted({p[1] for p in pairs})
            paths=[p for p in pairs if expected(q,p)]
            exact=None
            if "prior" in q:
                exact=sorted(p[1:] for p in pairs)==sorted(q["prior"])
            scores[m]=dict(heads=heads,pairs=pairs,paths=paths,extra=[k for k in heads if k!=j],
                           hit=j in heads,single=heads==[j],same=exact,
                           source=[i,j,*spec["source"]] in pairs if spec["source"] else None,
                           alternate_left=sum(p[0]==i and p[2] not in allowed for p in all_pairs))
        results.append(dict(query=q,available=available,ready=t["ready"],modes=scores))
    # Eski sekiz çift için aynı iki anahtarı ve aynı sözcük konumunu izle.
    rivals=[]
    for triplet in spec["open_pairs"]:
        p=[0,*triplet]
        require(p in t["modes"]["person"],("Eski çift eksik",r["id"]))
        reason,=[a for a in t["evidence"] if a["pair"]==p]
        rivals.append(dict(pair=p,reason=reason,active=[m for m in MODES if p in t["modes"][m]]))
    chains={}
    if r["id"]=="D6":
        for m in MODES:
            a,b=[v["modes"][m]["paths"] for v in results]
            chains[m]=dict(consistent=sum(x[3]==y[2] for x in a for y in b),
                           mixed=sum(x[3]!=y[2] for x in a for y in b))
    return dict(id=r["id"],words=r["words"],group=spec["group"],text=spec["text"],
                results=results,rivals=rivals,chains=chains,applied=False)


def figures(rows,m):
    allq=[q for r in rows for q in r["results"]]
    active=[q for q in allq if q["ready"]]
    positive=[q for q in active if q["query"]["head"] is not None]
    neg=[q for q in active if q["query"]["head"] is None]
    prior=[q for q in active if "prior" in q["query"]]
    z=[q["modes"][m] for q in positive]
    return dict(ready=len(active),unavailable=len(allq)-len(active),positive=len(positive),
                missing=sum(q["available"] is False for q in positive),
                target=sum(s["hit"] for s in z),path=sum(bool(s["paths"]) for s in z),
                exclusive=sum(s["single"] and bool(s["paths"]) for s in z),
                extra=sum(bool(q["modes"][m]["extra"]) for q in active),
                spill=sum(len(q["modes"][m]["extra"]) for q in active),
                negative=len(neg),false_head=sum(bool(q["modes"][m]["heads"]) for q in neg),
                same=sum(q["modes"][m]["same"] is True for q in prior),
                rivals=sum(m in x["active"] for r in rows for x in r["rivals"]))


def summarize(out,checks):
    notes=read(HERE/"beklentiler.json")["items"]
    rows=[compare(x,notes[x["id"]]) for x in lines(out/"izler.jsonl")]
    require(len(rows)==len(notes)==26 and {r["id"] for r in rows}==set(notes),"Örnekler")
    require(sum(len(r["rivals"]) for r in rows)==8,"Eski çiftler")
    for r in rows:
        if r["group"]=="prior":
            require(r["results"][0]["modes"]["scope"]["same"],("P443 yeniden üretimi",r["id"]))
    totals=dict(all=len(rows),questions=sum(len(r["results"]) for r in rows),
                modes={m:figures(rows,m) for m in MODES})
    write(out/"karsilastirma.json",dict(phase="P444",rows=rows,agent_draft=True,applied=False))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        t=csv.writer(f,delimiter="\t",lineterminator="\n")
        t.writerow(["Kod","Metin","Tamlayan","Konum","Beklenen baş","Koşul","Önerilen konumlar",
                    "Başlar","Çift","Beklenen yol","Fazladan konum","Diğer tamlayan yolları",
                    "P443 aynı","Kaynak","Veri tam","Aday mevcut","Sekiz çiftten etkin"])
        for r in rows:
            for q in r["results"]:
                i=q["query"]["owner"]
                for m,s in q["modes"].items():
                    t.writerow([r["id"],r["text"],r["words"][i],i,q["query"]["head"],m,
                                ",".join(map(str,s["heads"])),", ".join(r["words"][k] for k in s["heads"]),
                                len(s["pairs"]),len(s["paths"]),len(s["extra"]),s["alternate_left"],s["same"],
                                s["source"],q["ready"],q["available"],sum(m in a["active"] for a in r["rivals"])])
    return dict(phase="P444",source_run=RUN.name,rows=rows,totals=totals,checks=checks,
                agent_draft=True,independent_evaluation=False,applied=False)
