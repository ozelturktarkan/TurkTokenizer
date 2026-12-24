"""Donmuş izlerden sonra diğer TRAIN etiketlerini ve hedef karşılıklarını aç."""
from collections import Counter
import csv
from .hazirla import HERE,LEDGER,read,write,require,lines
from .bag import DEN,VERB,decide


def convention(active):
    needed={r["address"]:(raw,r["document"],r["signature"]) for t in active.values()
            for raw,v in t["evidence"].items() for r in v["records"]}
    labels={}
    if needed:
        for row in lines(LEDGER):
            pos=row["address"]
            if pos in needed:
                require(needed[pos]==(row["raw"],row["document"],row["signature"])
                        and pos not in active and row["role"]=="ranker_fit" and pos not in labels,pos)
                labels[pos]=row["gold_key"]
    require(labels.keys()==needed.keys(),"Aile tanıkları")
    results={}
    for pos,t in active.items():
        votes=[]
        omitted=0
        for raw,v in t["evidence"].items():
            for r in v["records"]:
                address=r["address"]
                key=labels[address]
                if key not in v["matches"]:
                    omitted+=1
                    continue
                votes.append(dict(raw=raw,address=address,key=key,doc=r["document"],
                                  signature=r["signature"],**v["matches"][key]))
        results[pos]=dict(decision=decide(t["branches"],t["paired"],votes),votes=votes,omitted=omitted)
    return results


def compare(t,source):
    a,b=t["blind"]["branch"],source["branch"]
    if not t["paired"]:
        return "tek_yol" if sum(bool(v) for v in t["branches"].values())==1 else "eslesme_yok"
    if a and b and a!=b:
        return "ters_egilim"
    if a and b:
        return "ayni_egilim"
    if a:
        return "yalniz_aday"
    if b:
        return "yalniz_kaynak"
    return "acik"


def summarize(out,checks):
    traces={t["position"]:t for t in lines(out/"izler.jsonl")}
    active={pos:t for pos,t in traces.items() if t["active"]}
    usages=convention(active)
    ref=read(HERE/"hedefler.json")
    inputs=read(HERE/"girdiler.json")
    require(traces.keys()==inputs.keys() and active.keys()==ref["items"].keys(),"P451 bağlantıları")
    guards={pos:t for pos,t in traces.items() if not t["active"]}
    require(all(t["kept"]==inputs[pos]["kept"] and t["role"]==inputs[pos]["role"] and
                not t["applied"] for pos,t in traces.items()),"P451 koruma")
    require(all(not any(t["branches"].values()) for t in guards.values()),"Kapsam")
    controls=dict(checks=checks,other_roles=dict(Counter(t["role"] for t in guards.values())),
                  commands={pos:guards[pos] for pos in ref["controls"]},outside=len(guards),
                  preserved=len(traces),reserved=read(HERE/"preparation.json")["inventory"]["cache"]["controls"])
    write(out/"kontroller.json",controls)
    rows=[]
    for pos,q in ref["items"].items():
        u,t=inputs[pos],active[pos]
        usage=usages[pos]["decision"]
        require(not q["gap"] or q["source"] not in u["keys"],pos)
        require(q["paths"]==u["supported"] and t["role"]==q["role"],pos)
        options=t["branches"]
        # Karşılaştırma yöntemleri, fiziksel yola uygulanmaz.
        picks={b:v[0] if len(v)==1 and t["paired"] else None for b,v in options.items()}
        picks.update(aday=t["blind"]["key"],kaynak=usage["key"])
        eligible=t["paired"] and not q["gap"]
        scores={name:"disarida" if not eligible else "ertele" if not key else
                "uyum" if key==q["preferred"] else "farkli" for name,key in picks.items()}
        rows.append(dict(position=pos,code=q["code"],raw=q["raw"],role=q["role"],group=q["group"],
                         anchors=[l["anchor"]["raw"] for l in u["links"] if l["role"]==u["role"]],
                         branches=options,other=t["other"],parts=t["parts"],paired=t["paired"],
                         source_present=q["source"] in u["keys"],preferred_kept=q["preferred"] in t["kept"],
                         alternate_kept=q["alternate"] in t["kept"] if q["alternate"] else None,
                         shared=t["shared"],blind=t["blind"],usage=usage,comparison=compare(t,usage),
                         scores=scores,applied=False))
    scores={group:{method:dict(Counter(r["scores"][method] for r in rows if r["group"]==group))
                   for method in (DEN,VERB,"aday","kaynak")} for group in ("taslak","kaynak","eksik")}
    write(out/"karsilastirma.json",dict(source_profiles=usages,groups=scores,applied=False))
    totals=dict(positions=len(rows),traces=len(traces),outside=len(guards),commands=len(controls["commands"]),
                paired=sum(r["paired"] for r in rows),missing=sum(not r["source_present"] for r in rows),
                branches={b:sum(bool(r["branches"][b]) for r in rows) for b in (DEN,VERB)},
                other=sum(bool(r["other"]) for r in rows),comparison=dict(Counter(r["comparison"] for r in rows)),
                candidate_tendency=sum(bool(r["blind"]["branch"]) for r in rows),
                label_tendency=sum(bool(r["usage"]["branch"]) for r in rows))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f,delimiter="\t")
        w.writerow(["konum","kayıt","yazım","bağ","dayanak","grup",DEN,VERB,"diğer","eşleşme",
                    "ortak_yazım","aday_eğilimi","aday_gerekçe","kaynak_eğilimi","kaynak_gerekçe","durum"])
        for r in rows:
            def spell(b):
                return " / ".join("+".join(p["pieces"]) for p in r["parts"] if p["key"] in r["branches"][b])
            w.writerow([r["position"],r["code"],r["raw"],r["role"]," / ".join(r["anchors"]),r["group"],
                        spell(DEN),spell(VERB),len(r["other"]),int(r["paired"]),r["shared"],
                        r["blind"]["branch"],r["blind"]["reason"],r["usage"]["branch"],
                        r["usage"]["reason"],r["comparison"]])
    return dict(phase="P452",checks=checks,totals=totals,rows=rows,scores=scores,controls=controls,
                agent_draft=True,training_applied=False,calibration_applied=False,production_changed=False,
                sealed_test_used=False,applied=False)
