"""P493 önerileriyle iki yönlü fiil ve ayrı durum etiketi karşılaştırması."""
from collections import Counter,defaultdict
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE,RUN,read,lines,require
from .dosya import save
from .bag import MODES,CONV,COP
from .ek import norm,survey


def key(v):
    return v["package"],v["position"]


def profile(rows,mode):
    return dict(n=len(rows),proposed=sum(bool(r["modes"][mode]) for r in rows),
                one=sum(len(r["modes"][mode])==1 for r in rows),
                multi=sum(len(r["modes"][mode])>1 for r in rows),
                narrowed=sum(len(r["modes"][mode])<len(r["modes"]["base"]) for r in rows))


def question(r,t):
    scores={}
    for m,keys in t["modes"].items():
        s=set(keys)
        scores[m]=dict(source=r["source"] in s,preferred=bool(s.intersection(r["preferred"])),
                       support=bool(s.intersection(r["full"]["paths"])),exact=bool(s) and s==set(r["full"]["paths"]))
    return dict(package=r["package"],position=r["position"],raw=r["raw"],cohort=r["cohort"],branch=r["branch"],
                source=r["source"],baseline=r["full"]["paths"],modes=t["modes"],scores=scores)


def summarize(out,checks):
    prior=read(RUN/"result.json")
    goal=read(HERE/"hedefler.json")
    traces=list(lines(out/"izler.jsonl"))
    bank={key(r):r for r in traces}
    addresses={}
    for r in traces:
        first=addresses.setdefault(r["position"],r)
        require(first["modes"]==r["modes"] and first["raw"]==r["raw"],r["position"])
    unique=list(addresses.values())
    ken=[r for r in unique if r["pairs"]]
    require(len(bank)==6887 and len(unique)==5966 and len(ken)==152,"-ken kayıtları")
    rows=[question(v,bank[key(v)]) for v in prior["rows"]]
    focus=[r for r in rows if r["cohort"] in ("ana","diğer fark")]
    controls=[r for r in rows if r["cohort"]=="kaynakla uyum"]
    state=[r for r in rows if r["branch"]=="K12.2" and r["modes"]["base"] and bank[key(r)]["pairs"]]
    main=[r for r in focus if r["modes"]["base"] and any(p["kind"]=="fiil" for p in bank[key(r)]["pairs"])]
    require((len(main),len(state),len(focus),len(controls))==(156,5,218,122),"Soru kapsamı")
    def measure(qs,m):
        stats=profile(qs,m)
        for field in ("source","preferred","support","exact"):
            stats[field]=sum(v["scores"][m][field] for v in qs)
            stats[field+"_lost"]=sum(v["scores"]["base"][field] and not v["scores"][m][field] for v in qs)
        return stats
    counts={m:{name:measure(rs,m) for name,rs in (("all",rows),("focus",focus),("verbs",main),
            ("state",state),("controls",controls))} for m in MODES}
    totals={m:{"addresses":profile(unique,m),"ken":profile(ken,m),"traces":profile(traces,m),
               **counts[m]} for m in MODES}
    losses=[]
    for r in rows:
        for m in MODES[1:]:
            lost=[s for s in ("source","preferred","support") if r["scores"]["base"][s] and not r["scores"][m][s]]
            if lost:
                losses.append(dict(package=r["package"],position=r["position"],raw=r["raw"],mode=m,
                                   losses=lost,source=r["source"],before=r["modes"]["base"],after=r["modes"][m]))
    cache=read(out/"fizik.json")
    pair_rows=[]
    for r in ken:
        for p in r["pairs"]:
            info=cache.get(r["raw"],{}).get("paths",{})
            def terminal(tag):
                group=info.get(p["keys"].get(tag),[])
                return sorted({v["parts"][-1]["record_id"] for v in group if v.get("parts") and
                               v["parts"][-1].get("record_id")})
            conv,cop=terminal(CONV),terminal(COP)
            pair_rows.append(dict(position=r["position"],raw=r["raw"],root=p["root"],pos=p["pos"],kind=p["kind"],
                        prefix=p["prefix"],complete=p["complete"],verified=p["verified"],reason=p["reason"],
                        conv=conv,cop=cop,common=bool(set(conv)&set(cop))))
    extra=survey(set(goal["excluded"]),{norm(r["raw"]) for r in ken})
    save(out/"ek_train.json",extra)
    dist=Counter((r["kind"],r["terminal"],r["spelling"]) for r in extra["rows"])
    labels=[dict(kind=k,terminal=t,spelling=s,n=dist[k,t,s]) for k in ("fiil","durum")
            for t in (CONV,COP) for s in ("ortak","diğer")]
    pairs=prior["comparison"]["paired"]
    joined=defaultdict(list)
    for r in rows:
        joined[r["position"]].append(r)
    duplicates=[]
    for v in pairs:
        a,b=joined[v["position"]]
        duplicates.append(dict(position=v["position"],raw=v["raw"],**{
            m:set(a["modes"][m])==set(b["modes"][m]) for m in MODES}))
    var={r["position"] for r in prior["comparison"]["targets"]}
    others=[r for r in unique if len(r["modes"]["base"])>1 and not r["pairs"]]
    require(len(var)==60 and len(others)==59,"Diğer adresler")
    totals.update(pairs=len(pair_rows),complete=sum(p["complete"] for p in pair_rows),
                  verified=sum(p["verified"] for p in pair_rows),
                  same_record=sum(p["verified"] and p["common"] for p in pair_rows),
                  var_unchanged=sum(all(addresses[pos]["modes"][m]==addresses[pos]["modes"]["base"]
                                     for m in MODES) for pos in var),
                  extra_labels=labels,extra_docs=extra["documents"],extra_rows=len(extra["rows"]),
                  raw_forms=len({r["raw"] for r in ken}),extra_counts=extra["counts"])
    def table(name,rs,fields):
        tsv(out/(name+".tsv"),fields,[[r[f] for f in fields] for r in rs])
    for name,rs in (("inceleme",rows),("kaynak_kontrol",controls)):
        fields=["package","position","raw","branch","cohort","source","baseline"]
        tsv(out/(name+".tsv"),fields+list(MODES),[[r[f] for f in fields]+[r["modes"][m] for m in MODES] for r in rs])
    for name,rs in (("ken",ken),("adresler",[r for r in unique if r["modes"]["base"]]),
                    ("coklu",[r for r in unique if len(r["modes"]["verb"])>1])):
        tsv(out/(name+".tsv"),["adres","yazım",*MODES],[[r["position"],r["raw"]]+[r["modes"][m] for m in MODES] for r in rs])
    table("aday_ciftleri",pair_rows,list(pair_rows[0]))
    table("kaynak_kaybi",losses,["package","position","raw","mode","losses","source","before","after"])
    table("ciftler",duplicates,["position","raw",*MODES])
    table("ek_train",extra["rows"],["position","document","raw","spelling","kind","terminal","source"])
    comparison=dict(totals=totals,pairs=pair_rows,losses=losses,paired=duplicates,applied=False)
    save(out/"karsilastirma.json",comparison)
    save(out/"kontroller.json",dict(rows=controls,checks=checks,excluded=goal["excluded"],applied=False))
    return dict(phase="P494",source_run=RUN.name,totals=totals,checks=checks,rows=rows,controls=controls,
        comparison=comparison,agent_draft=True,relation_gold=False,independent_evaluation=False,
        applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
