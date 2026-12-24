"""Kapalı dosyalarda adres, aday, koruma ve erteleme paydalarını bağımsız say."""
import json
from collections import Counter
from .bag import BASE, MODES, POLICIES
from .hazirla import A1, RUN, HERE, TABLES, PARTS, OUTPUTS, cohorts, read, index, table, digest, require


def audit(out):
    rc=read(out/"receipt.json")
    res=read(out/"result.json")
    tag=digest(HERE/"preparation.json")
    mark=read(out/"tarama.json")
    ctrl=read(out/"kontroller.json")
    inv=read(HERE/"preparation.json")["inventory"]
    require(rc["phase"]==res["phase"]=="P540" and rc["source_run"]==res["source_run"]==RUN.name
            and rc["a1_contract_id"]==A1 and rc["preparation"]==mark["preparation"]==tag
            and rc["checkpoint"]==digest(out/"tarama.json") and rc["split_counts"]==res["totals"]
            and rc["outputs"]=={k:digest(out/k) for k in OUTPUTS},"P540 makbuzu")
    require(res["checks"]==mark["checks"]==ctrl["checks"] and
            len(set(res["checks"]))==len(res["checks"])==rc["checks"]==inv["checks"]
            and not any(res[k] for k in ("applied","labels_changed","gate_changed","model_scored","production_changed",
                "sealed_test_used","training_applied","calibration_applied","bpe_applied","independent_evaluation")),
            "P540 kapsamı")
    require(all(res["totals"][k]==n for k,n in inv.items() if k!="checks")
            and read(out/"girdiler.json")["baseline_differences"]==0 and ctrl["baseline_equal"],"Kapsam")
    previous,groups=cohorts()
    def rows(name):
        return index(table(out/(name+".tsv")))
    main=rows("ana_11613")
    require(main.keys()==previous.keys(),"P539 ana alan")
    for name,group in TABLES.items():
        sub=rows(name)
        require(sub.keys()==groups[group] and all(main[a]==b for a,b in sub.items()),name)
    clashes=rows("celiski_100")
    require(clashes.keys()==index(table(RUN/"celiski_100.tsv")).keys() and
            all(json.loads(b[k])==["!"] for b in clashes.values() for k in MODES),"Çelişkiler")
    focus=groups["odak"]
    active=groups["etkin"]
    protected=groups["tüm koruma"]
    diag=rows("aday_denetimi_1040")
    require(diag.keys()==focus and rows("kaynak_incelemesi").keys()==
            {a for a,b in diag.items() if int(b["source_review"])} and
            len(rows("kaynak_incelemesi"))==res["review"]["source_review"],"Yol incelemesi")
    tiers={m:{} for m in MODES}
    for a,r in main.items():
        require(all(r[k]==previous[a][k] for k in ("raw","branch","context","anchor","status","selector",
                "gold","signals39",BASE,BASE+"_state")),a+" P539")
        require((a in active)==bool(int(r["examined"])) and (a in focus)==bool(r["comparison"]),a+" etkin")
        if a not in active:
            require(all(r[m]==r[BASE] and r[m+"_state"]==r[BASE+"_state"] for m in MODES)
                    and not json.loads(r["rule40"]),a+" dış kayıt")
            continue
        facts=json.loads(r["facts40"])
        rules=json.loads(r["rule40"])
        allowed={key for vs in facts["pool"].values() for key in vs}
        for m in MODES:
            decision=json.loads(r[m])
            require(len(decision)==1 and (decision==json.loads(r[BASE]) or decision[0] in allowed)
                    and (r[m]!=r[BASE])==rules[m]["changed"],a+" aday")
            t=rules[m]["tier"]
            require(t in range(4),a+" erteleme")
            if t:
                tiers[m][a]=t
            if a in focus:
                b=diag[a]
                require(b["reference"]==r["gold"] and b["group"]==r["comparison"] and
                        (decision==[r["gold"]])==(r[m+"_state"]=="doğru")==bool(int(b[m+"_hit"])),a+" kaynak")
            else:
                require(r[m+"_state"]=="ölçülemedi",a+" puan dışı")
    tickets=table(out/"erteleme_adresleri.tsv")
    require(Counter((r["address"],r["mode"],int(r["tier"])) for r in tickets)==
            Counter((a,m,t) for m in MODES for a,t in tiers[m].items()),"Erteleme adresleri")
    changes={m:{a for a,b in main.items() if b[m]!=b[BASE]} for m in MODES}
    ok={m:{a for a,b in main.items() if b[m+"_state"]=="doğru"} for m in MODES}
    bad={m:{a for a,b in main.items() if b[m+"_state"]=="yanlış"} for m in MODES}
    scored=ok[BASE]|bad[BASE]
    require(ok[BASE]==protected and len(scored)==7632 and len(focus&bad[BASE])==379,"P539 paydası")
    mx={(z["scope"],z["mode"]):z for z in res["groups"]+res["branches"]}
    for m in MODES:
        all_rows=mx["tümü",m]
        require(all_rows["n"]==295907 and all_rows["silent"]==282710 and all_rows["conflict"]==100
                and all_rows["single_hit"]==len(ok[m])+839 and all_rows["wrong_single"]==len(bad[m])+346
                and all_rows["changed"]==len(changes[m]) and changes[m]<=active
                and mx["diğer",m]["changed"]==0 and ok[m]|bad[m]==scored,m+" tam tarama")
        q=next(z for z in res["breakdown"] if z["mode"]==m)
        require(q["retained"]==len(ok[m]&protected) and q["lost"]==len(protected-ok[m]) and
                q["fixed"]==len(ok[m]-protected) and q["wrong_again"]==len(changes[m]&bad[m]&bad[BASE])
                and q["outside_changed"]==len(changes[m]-focus) and q["total"]==len(ok[m])
                and q["guards_equal"]==(res["protection"][m]==res["protection"][BASE]),m+" koruma")
    j="ek40"
    require(rows("degisimler").keys()==changes[j] and rows("kayiplar").keys()==protected-ok[j]
            and rows("kazanimlar").keys()==ok[j]-protected and rows("acik_kalan").keys()==bad[j]&focus
            and rows("farkli_yanlis").keys()==changes[j]&bad[j]&bad[BASE]
            and rows("odak_disi_degisimler").keys()==changes[j]-focus
            and rows("tek_uyusmazliklar").keys()==bad[j] and len(rows("tek_puan_disi"))==37
            and rows("tum_degisimler").keys()==set.union(*changes.values()),"Karar tabloları")
    areas={"ana":set(main),"odak":focus,"K16.2":active|groups["çoklu kontrol"],
           "tek aday":{a for a in scored if main[a]["status"]=="unique"},
           "çok aday":{a for a in scored if main[a]["status"]=="multiple"},**{k:groups[k] for k in PARTS}}
    scenarios=res["review"]["scenarios"]
    require(table(out/"erteleme.tsv")==[{k:str(v) for k,v in row.items()} for row in scenarios]
            and len(scenarios)==len(areas)*len(MODES)*len(POLICIES)==len({
                (z["scope"],z["mode"],z["policy"]) for z in scenarios}),"Senaryo tablosu")
    for z in scenarios:
        scope,m,p=z["scope"],z["mode"],z["policy"]
        u=areas[scope]
        h={a for a,t in tiers[m].items() if t>3-POLICIES.index(p)}&u
        right,wrong=ok[m]&u,bad[m]&u
        kept=(right|wrong)-h
        expect=dict(n=len(u),correct=len(right-h),wrong=len(wrong-h),scored=len(scored&u),kept_scored=len(kept),
            held=len(h),held_correct=len(h&right),held_wrong=len(h&wrong),held_gap=len(h-scored),
            protected_kept=len((right&protected)-h),protected_held=len(h&protected),
            fixed_kept=len(right-protected-h),new_wrong_kept=len((wrong&protected)-h))
        require(all(z[k]==v for k,v in expect.items()),scope+" "+m+" "+p+" sayıları")
        for k,num,den in (("agreement_pct",len(right-h),len(kept)),("coverage_pct",len(kept),len(scored&u)),
                          ("raw_correct_pct",len(right-h),len(scored&u)),("wrong_capture_pct",len(h&wrong),len(wrong)),
                          ("held_mismatch_pct",len(h&wrong),len(h&scored))):
            require(z[k]==(round(100*num/den,4) if den else None),scope+" "+m+" "+p+" "+k)
