"""İkinci geçiş. Ölçüm ve eski koşuların anahtar denetimi."""
from collections import Counter
import csv
import json
from experiments.p417_baglam_isaretleri_archive.gozlem import _parse
from experiments.p439_iyelik_kisi.olcum import profile, pilot_records, clean
from .ayrim import MODES
from .hazirla import HERE, RUN, PREV, OLD_RUN, OLDER, LEDGER, read, lines, require


def training(out):
    rows=list(lines(out/"train.jsonl"))
    targets={tuple(r["addresses"]):r for r in read(PREV/"kosu_incelemesi.json")["owner_review"]["rows"]}
    prior={tuple(x["addresses"]):x["source"] for x in
           read(OLD_RUN/"karsilastirma.json")["changes"]+read(RUN/"result.json")["changes"]}
    pilot=pilot_records()
    needed={k for r in rows if r["gate"] in ("supported","hypothesis") for k in r["addresses"]}
    refs={r["address"]:r for r in lines(LEDGER) if r["address"] in needed}
    require(set(refs)==needed and len(targets)==23 and len(prior)==11,"Kaynak adresleri")
    count={m:Counter() for m in MODES}
    totals=Counter()
    focus,other=[],[]
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        t=csv.writer(f,delimiter="\t",lineterminator="\n")
        t.writerow(["Sol","Sağ","Tamlayan","Baş","Odak","Gerekçe","Kaynak","Ad rakibi","Zamir çifti",
                    *MODES,*["kaynak_"+m for m in MODES]])
        for r in rows:
            totals["all"]+=1
            if r["gate"] not in ("supported","hypothesis"):
                continue
            totals["live"]+=1
            ids=tuple(r["addresses"])
            a,b=[refs[k] for k in ids]
            require([a["raw"],b["raw"]]==r["raw"] and a["signature"]==r["signature"]==b["signature"],ids)
            gold=[a["gold_key"],b["gold_key"]]
            status={a["status"],b["status"]}
            comparable=status<={"unique","multiple"}
            source="present" if comparable else "gap" if status & {"empty","root_gap","pos_gap","path_gap"} else "outside"
            totals[source]+=1
            old=r["modes"]["base"]
            inside=ids in targets
            if inside:
                fixed=targets[ids]
                require(fixed["source"]==gold and sorted(fixed["pairs"])==old,ids)
                totals["focus"]+=1
            totals["person_owners"]+=bool(r["pronouns"])
            totals["competition"]+=bool(r["rivals"])
            scores={}
            for m,opts in r["modes"].items():
                c=count[m]
                scores[m]=(gold in opts) if comparable else None
                c["kept"]+=bool(scores[m])
                c["loss"]+=comparable and gold in old and gold not in opts
                c["held"]+=len(old)-len(opts)
                c["changed"]+=old!=opts
                c["deferred"]+=bool(old) and not opts
                c["changed_outside"]+=not inside and old!=opts
                c["unscored_changes"]+=not comparable and old!=opts
                c["multiple"]+=len(opts)>1
                c["single"]+=len(opts)==1
                c["single_source"]+=len(opts)==1 and bool(scores[m])
                c["single_other"]+=len(opts)==1 and comparable and not scores[m]
                c["eleven"]+=ids in prior and prior[ids] in opts
                c["pilot"]+=ids in pilot and any(h==pilot[ids] for g,h in opts)
                if inside:
                    c["focus_kept"]+=bool(scores[m])
                    c["focus_held"]+=len(old)-len(opts)
                    c["focus_deferred"]+=bool(old) and not opts
                    c["focus_rivals"]+=sum(v in opts for v in fixed["noun_pairs"])
                    c["focus_single_other"]+=comparable and len(opts)==1 and gold not in opts
                    c["focus_single_source"]+=len(opts)==1 and bool(scores[m])
                    c["focus_owner"]+=bool(opts) and all(json.loads(g)[1]=="PRON" for g,h in opts)
            if inside or old!=r["modes"]["cautious"]:
                rec=dict(**r,source=gold,source_status=source,retained=scores)
                if inside:
                    rec.update(context=fixed["context"],prior_comparison=fixed["comparison"])
                    focus.append(rec)
                else:
                    other.append(rec)
            t.writerow(map(clean,[*ids,*r["raw"],int(inside),r["reason"],source,len(r["rivals"]),
                    len(r["personal_pairs"]),*[len(r["modes"][m]) for m in MODES],
                    *[int(scores[m]) if comparable else "" for m in MODES]]))
    require(len(focus)==23 and count["base"]["focus_kept"]==5 and count["base"]["focus_rivals"]==56,
            "P440 odak tekrarı")
    return totals,count,focus,other


def match(spec,pair):
    g,h=pair
    if "id" in spec:
        return (_parse(g)==(spec["pronoun"],"PRON",("CASE_GEN",),"PRON") and
                _parse(h)==(spec["lemma"],"PROPN",tuple(spec["events"]),"PROPN"))
    return profile(g,spec,True) and profile(h,spec,False)


def designs(out):
    records={r["case"]:r for r in lines(out/"tasarim.jsonl")}
    old=read(HERE.parent/"p421_yanlis_askiya_alma/beklentiler.json")+read(OLDER/"beklentiler.json")
    new=read(PREV/"beklentiler.json")
    expected=read(PREV/"kosu_incelemesi.json")
    risks={**expected["earlier_risks"],**expected["unchanged_risks"]}
    count={m:Counter() for m in MODES}
    results=[]
    for spec in old+new:
        code=spec.get("id") or spec["case"]
        slot=[spec.get("owner",0),spec.get("head",1)]
        row=records[code]
        e=next((x for x in row["edges"] if x["slot"]==slot),None)
        modes=e["modes"] if e else {m:[] for m in MODES}
        positive=spec["positive"]
        base=modes["base"]
        if code in risks:
            require(not positive and sorted(risks[code])==base,code)
        scores={}
        for m,opts in modes.items():
            c=count[m]
            if positive:
                scores[m]=any(match(spec,pair) for pair in opts)
                c["positive"]+=scores[m]
                c["positive_deferred"]+=bool(base) and not opts
                c["positive_single"]+=scores[m] and len(opts)==1
            else:
                scores[m]=bool(opts)
                c["risk"]+=bool(opts)
                c["risk_pairs"]+=len(opts)
                c["deferred"]+=bool(base) and not opts
            c["changes_outside"]+=code not in risks and base!=opts
        results.append(dict(case=code,text=row["text"],slot=slot,positive=positive,focus=code in risks,
                            scores=scores,sizes={m:len(v) for m,v in modes.items()},
                            reason=e["reason"] if e else "no_link"))
    require(len(results)==110 and sum(r["focus"] for r in results)==9 and
            count["base"]["positive"]==43 and count["base"]["risk"]==9,"Önceki tasarım sonuçları")
    return count,results


def summarize(out,checks):
    totals,train,focus,other=training(out)
    counts,results=designs(out)
    (out/"odak.json").write_text(json.dumps(dict(train=focus,other_changes=other,design=results),
                                          ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    return dict(phase="P441",totals=totals,train=train,design=counts,checks=checks,
                addresses=[dict(addresses=r["addresses"],raw=r["raw"],reason=r["reason"],
                          sizes={m:len(r["modes"][m]) for m in MODES},retained=r["retained"])
                          for r in focus],
                risks=[r for r in results if r["focus"]],prior_group_count=23,
                training_applied=False,calibration_applied=False,applied=False,
                sealed_test_used=False,production_changed=False,independent_evaluation=False,agent_draft=True)
