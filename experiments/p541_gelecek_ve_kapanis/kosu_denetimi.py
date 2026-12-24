"""Kayıtlar yayımlanmadan önce adresler, destek, geçişler ve kapanış tutarlılığı."""
from collections import Counter
import json
from .bag import BASE, MODES, NEW
from .hazirla import A1, RUN, HERE, TABLES, PARTS, OUTPUTS, HISTORY, cohorts, read, index, table, digest, require


def audit(out):
    rc=read(out/"receipt.json")
    res=read(out/"result.json")
    tag=digest(HERE/"preparation.json")
    mark=read(out/"tarama.json")
    ctrl=read(out/"kontroller.json")
    inv=read(HERE/"preparation.json")["inventory"]
    require(rc["phase"]==res["phase"]=="P541" and rc["source_run"]==res["source_run"]==RUN.name
            and rc["a1_contract_id"]==A1 and rc["preparation"]==mark["preparation"]==tag
            and rc["checkpoint"]==digest(out/"tarama.json") and rc["split_counts"]==res["totals"]
            and rc["outputs"]=={k:digest(out/k) for k in OUTPUTS},"P541 makbuzu")
    require(res["checks"]==mark["checks"]==ctrl["checks"] and
            len(set(res["checks"]))==len(res["checks"])==rc["checks"]==inv["checks"]
            and not any(res[k] for k in ("applied","labels_changed","gate_changed","model_scored","production_changed",
                "sealed_test_used","training_applied","calibration_applied","bpe_applied","independent_evaluation")),
            "P541 kapsamı")
    require(all(res["totals"][k]==n for k,n in inv.items() if k!="checks")
            and read(out/"girdiler.json")["baseline_differences"]==0 and ctrl["baseline_equal"],"Kapsam")
    previous,groups=cohorts()
    def rows(name):
        return index(table(out/(name+".tsv")))
    main=rows("ana_11613")
    require(main.keys()==previous.keys(),"P540 ana alan")
    for name,group in TABLES.items():
        sub=rows(name)
        require(sub.keys()==groups[group] and all(main[a]==b for a,b in sub.items()),name)
    clashes=rows("celiski_100")
    require(clashes.keys()==index(table(RUN/"celiski_100.tsv")).keys() and
            all(json.loads(b[k])==["!"] for b in clashes.values() for k in MODES),"Çelişkiler")
    focus=groups["odak"]
    active=groups["etkin"]
    protected=groups["tüm koruma"]
    full=groups["puanlı gelecek"]
    diag=rows("aday_denetimi_1040")
    chosen=rows("yol_146")
    require(diag.keys()==full and chosen.keys()==focus and all(chosen[a]==diag[a] for a in focus)
            and rows("kaynak_incelemesi").keys()==groups[PARTS[3]],"Yol incelemesi")
    require(res["review"]["source_derivation"]==1 and diag["3.204.7/14"]["same_role_derivation"]=="1"
            and res["review"]["source_roles"]=={"niteleme":1,"yüklem":57,"adlaşma":41,"sözlük":1},
            "Kök ve türetim denetimi")
    for a,r in main.items():
        require(all(r[k]==previous[a][k] for k in ("raw","branch","context","anchor","status","selector",
                "gold","signals39",BASE,BASE+"_state","ek40","ek40_state")),a+" P540")
        require((a in active)==bool(int(r["examined"])) and (a in focus)==bool(r["comparison"]),a+" etkin")
        if a not in active:
            require(all(r[m]==r[BASE] and r[m+"_state"]==r[BASE+"_state"] for m in MODES)
                    and not json.loads(r["facts41"]),a+" dış kayıt")
            continue
        f=json.loads(r["facts41"])
        ctx=f["context"]
        later=[i for i,z in enumerate(ctx["neighbors"],1)
               if i!=1 and i>ctx["head_distance"] and z["clean_verb"]]
        require(ctx["later"]==later,a+" bağımsız yüklem konumları")
        require(f["prior_change"]==(r[BASE]!=r["ek40"]) and f["level"] in range(4),a+" değişiklik")
        for m,cut in zip(NEW,(3,2,1),strict=True):
            require(r[m]==(r["ek40"] if f["level"]>=cut else r[BASE]),a+" seçenek "+m)
        if a in full:
            b=diag[a]
            require(b["reference"]==r["gold"] and b["group"]==(r["comparison"] or "karşılaştırma")
                    and int(b["old_tier"])==json.loads(r["rule40"])[BASE]["tier"],a+" kaynak")
            pool=json.loads(b["paths"])
            for m in MODES:
                proposal=json.loads(r[m])
                require(len(proposal)==1 and proposal[0] in pool and r["gold"] in pool and
                        (proposal==[r["gold"]])==(r[m+"_state"]=="doğru")==bool(int(b[m+"_hit"])),a+" aday "+m)
        else:
            require(all(r[m+"_state"]=="ölçülemedi" for m in MODES),a+" puan dışı")
    changes={m:{a for a,b in main.items() if b[m]!=b[BASE]} for m in MODES}
    ok={m:{a for a,b in main.items() if b[m+"_state"]=="doğru"} for m in MODES}
    bad={m:{a for a,b in main.items() if b[m+"_state"]=="yanlış"} for m in MODES}
    scored=ok[BASE]|bad[BASE]
    require(ok[BASE]==protected and len(scored)==7632 and len(focus&bad[BASE])==106 and
            changes["dar41"]<=changes["ek41"]<=changes["genis41"]<=changes["ek40"]<=focus
            and len(changes["ek40"])==46 and len(ok["ek40"])==6946,"P539 ve P540 paydaları")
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
        require(len(ok[m]&groups["karşılaştırma"])==621 and len(ok[m]-focus)==6941
                and len(ok[m]&groups[PARTS[0]])==q["avoided"] and len(ok[m]&groups[PARTS[1]])==q["kept_gains"],
                m+" kısıt")
    j="ek41"
    require(rows("degisimler").keys()==changes[j] and rows("kayiplar").keys()==protected-ok[j]
            and rows("kazanimlar").keys()==ok[j]-protected and rows("acik_kalan").keys()==bad[j]&focus
            and rows("farkli_yanlis").keys()==changes[j]&bad[j]&bad[BASE]
            and rows("odak_disi_degisimler").keys()==changes[j]-focus
            and rows("tek_uyusmazliklar").keys()==bad[j] and len(rows("tek_puan_disi"))==37
            and rows("tum_degisimler").keys()==set.union(*changes.values()),"Karar tabloları")
    blocks=table(out/"pencereler_144.tsv")
    require(len(blocks)==len({z["context"] for z in blocks})==144 and
            Counter(a for z in blocks for a in json.loads(z["addresses"]))==Counter(focus),"144 pencere")
    for z in blocks:
        ids=json.loads(z["addresses"])
        require(len(ids)==int(z["n"]) and all(main[a]["context"]==z["context"] for a in ids)
                and all(float(z[m])==sum(a in ok[m] for a in ids)/len(ids) for m in MODES),"Pencere etkisi")
    scenarios=res["review"]["signals"]
    require(table(out/"risk_ozeti.tsv")==[{k:str(v) for k,v in row.items()} for row in scenarios]
            and len(scenarios)==60==len({(z["scope"],z["mode"],z["min_tier"]) for z in scenarios}),"Risk adresleri")
    for z in scenarios:
        m=z["mode"]
        u=groups[z["scope"]]
        h={a for a in u if int(diag[a]["old_tier"])>=z["min_tier"]}
        right,wrong=ok[m]&u,bad[m]&u
        expected=dict(n=len(u),correct=len(right-h),wrong=len(wrong-h),held_correct=len(h&right),
            held_wrong=len(h&wrong),kept=len(u-h),protected_kept=len((right&protected)-h),held_new=len((right-protected)&h))
        require(all(z[k]==v for k,v in expected.items()),m+" risk")
        for k,num,den in (("agreement_pct",len(right-h),len(u-h)),("coverage_pct",len(u-h),len(u)),
                          ("fixed_pct",len(right-h),len(u))):
            require(z[k]==(round(100*num/den,4) if den else None),m+" "+k)
    close=read(out/"kapanis.json")
    require(close==res["closure"] and close["run"]==out.name and not close["training_applied"] and
            close["files"]=={k:digest(f) for k,f in HISTORY.items()} and
            len(table(out/"dal_denetimi_62.tsv"))==62 and len(table(out/"isaret_denetimi_98.tsv"))==98,
            "Kapanış özeti")
    early=index(table(HISTORY["early"]))
    trans=table(out/"gecisler.tsv")
    for m in (BASE,"ek40",j):
        expected=Counter((b["branch"],early[a]["E_state"],b[m+"_state"]) for a,b in main.items())
        require({(z["branch"],z["previous"],z["current"]):int(z["n"]) for z in trans if z["mode"]==m}
                ==expected,m+" P521 geçişleri")
    safe=(protected<ok[j] and not (changes[j]&bad[j]) and not mx["tümü",j]["new_harm"]
          and res["protection"][j]==res["protection"][BASE])
    require(close["recommended"]==(j if safe else BASE),"Kapanış karşılaştırması")
