"""Tamamlanan P533 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p533_kok_tur_ve_hal.hazirla import (
    A1, HERE, ROOT, RUN, OUTPUTS, index, table, SPLIT, digest, read, require,
)


from experiments.p533_kok_tur_ve_hal.olcum import SCOPES, TABLES, FIELDS, FOUR, load_groups
from experiments.p511_bulunma_iyelik.olcum import cell
from experiments.p533_kok_tur_ve_hal.bag import MODES, AXES
from experiments.p533_kok_tur_ve_hal.kaynak import REASONS


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P533" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected=set(OUTPUTS)
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"],"Sayaçlar")
    def read_tsv(name):
        with (out/name).open(encoding="utf-8-sig",newline="") as fp:
            return list(csv.DictReader(fp,delimiter="\t"))

    inputs=read(out/"girdiler.json")
    require(inputs["phase"]=="P533" and inputs["source_run"]==RUN.name and inputs["baseline_differences"]==0
            and not inputs["applied"] and not result["model_scored"] and not result["labels_changed"]
            and ctrl["baseline_equal"] and ctrl["controls_equal"] and not ctrl["applied"]
            and not ctrl["labels_changed"] and result["protection"]==ctrl["protection"],"Temel koşul")
    require(all(totals[k]==v for k,v in goal["expected"].items()),"Beklenen sayılar")
    modes=goal["modes"]
    for name,key in [("kosullar.tsv","groups"),("dallar.tsv","branches")]:
        require(read_tsv(name)==[{k:cell(v) for k,v in row.items()} for row in result[key]],name)
    groups={(z["scope"],z["mode"]):z for z in result["groups"]+result["branches"]}
    require(modes==list(MODES) and
            set(groups)=={(s,k) for s in (*SCOPES,*FOUR) for k in modes},"Koşullar")
    old,subsets,check,risk,lost=load_groups()
    main=index(read_tsv("ana_11613.tsv"))
    clash=index(read_tsv("celiski_100.tsv"))
    changed={a for a,r in main.items() if r["ek33"]!=r["ek32"]}
    losses=changed&subsets["koruma"]
    require(old.keys()==main.keys() and check.keys()==clash.keys() and len(changed)==totals["changes"]
            and len(losses)==totals["losses"],"Adresler")
    tables={name:subsets[group] for name,group in TABLES.items()}
    tables.update(degisimler=changed,kayiplar=losses)
    for name,addresses in tables.items():
        require(index(read_tsv(name+".tsv"))=={a:main[a] for a in addresses},name)
    require(read_tsv("gerekceler.tsv")==[{k:cell(v) for k,v in r.items()} for r in result["reasons"]],
            "Gerekçe tablosu")
    require(read_tsv("dort_grup.tsv")==[{k:cell(v) for k,v in line.items()} for line in result["breakdown"]]
            and {(z["code"],z["mode"]) for z in result["breakdown"]}=={(q,k) for q in REASONS for k in modes}
            and len(result["breakdown"])==len(REASONS)*len(modes),"Kural tablosu")
    require(result["group_split"]=={g:{code:sum(main[a]["branch"]==code for a in subsets[g])
            for code in ("K02.2","K04.2")} for g in REASONS},"Grup ve dal sayıları")
    for z in result["breakdown"]:
        code,k=z["code"],z["mode"]
        c=groups[code,k]
        require(z["prior_reason"]==REASONS[code] and
                all(z[f]==c[f] for f in ("n","fixed","lost","retained")) and
                z["previous_correct"]==groups[code,"ek32"]["single_hit"] and
                z["previous_loss"]==groups[code,"ek32"]["wrong_single"] and
                z["wrong_again"]==c["wrong_again"] and z["unchanged"]==c["n"]-c["changed"] and
                z["net"]==c["fixed"]-c["lost"],"Kural ve etki")
    require({a for a,r in main.items() if r["plural_control"]=="1"}==subsets["çoğul baş"] and
            {a for a,r in main.items() if r["locative_control"]=="1"}==subsets["bulunma"],"Özel kontroller")
    seen=set()
    counts=Counter()
    with gzip.open(RUN/"izler.jsonl.gz","rt",encoding="utf8") as src, gzip.open(
            out/"izler.jsonl.gz","rt",encoding="utf8") as fp:
        for a0,a1 in zip(map(json.loads,src),map(json.loads,fp),strict=True):
            sid=a0["sid"]
            require(a1["sid"]==sid and a0["used"]==a1["used"],sid)
            counts.update(sentences=1,eligible=len(a1["used"]),records=len(a1["records"]))
            for base,r in zip(a0["records"],a1["records"],strict=True):
                a=f"{sid}/{r['i']}"
                require(all(r[name]==value for name,value in base.items()) and a not in seen,a+" P532")
                seen.add(a)
                active=a in subsets["etkin"]
                counts["prior_examined"]+=int("rule26" in r)
                counts["baseline_active"]+=int("rule25" in r)
                counts["future"]+=int("rule27" in r)
                counts["revised"]+=int("rule28" in r)
                counts["previous_changes"]+=int(r["ek31"]!=r["ek32"])
                counts["prior_scope"]+=int("rule31" in r)
                require(active==("rule33" in r)==("facts33" in r) and
                        (a in main)==bool(r["branch"]) and (a in clash)==(r["ek32"]==["!"]),a+" alan")
                if a in clash:
                    require(all(json.loads(clash[a][k])==r[k]==["!"] for k in modes),a+" çelişki")
                if not active:
                    require(all(r[k]==r["ek32"] for k in modes),a+" sabit")
                else:
                    counts["examined"]+=1
                    rule=r["rule33"]
                    b=main[a]
                    allowed=set(r["allowed"])
                    votes=r["facts33"]["votes"]
                    keys=set(r["candidates"])
                    require(set(rule)==set(modes[1:]) and all(len(r[k])==1 and r[k][0] in keys
                            for k in modes) and all(z["mode"] in AXES and z["level"] in (1,2)
                            and z["reason"] and z["key"] in keys and z["key"]!=r["ek32"][0]
                            and (not allowed or z["key"] in allowed) for z in votes)
                            and len(votes)==len({z["key"] for z in votes}),a+" özgün yollar")
                    for k in modes[1:]:
                        scope=[z for z in votes if k not in AXES or z["mode"]==k]
                        if k=="dar33":
                            scope=[z for z in scope if z["level"]==2]
                        top=max([z["level"] for z in scope]+[0])
                        best=[z for z in scope if z["level"]==top]
                        choice=[best[0]["key"]] if len(best)==1 else r["ek32"]
                        require(choice==r[k] and rule[k]["level"]==top and rule[k]["tied"]==(len(best)>1)
                                and (len(best)!=1 or rule[k]["reason"]==best[0]["reason"]),a+" "+k+" karar")
                    require(b["reason"]==rule["ek33"]["reason"] and b["level"]==str(rule["ek33"]["level"])
                            and int(b["tied"])==rule["ek33"]["tied"] and b["head_link"]==old[a]["head_link"]
                            and b["prior_reason"]==old[a]["reason"],a+" kanıt")
                if a not in main:
                    continue
                b=main[a]
                require(b["branch"]==r["branch"] and b["raw"]==cell(r["raw"]) and
                        b["examined"]==str(int(active)) and b["selector"]==old[a]["selector"] and
                        b["difference"]==next((g for g in REASONS if a in subsets[g]),"") and
                        b["gold"]==old[a]["gold"] and json.loads(b["rule33"])==r.get("rule33",{}) and
                        json.loads(b["facts33"])==r.get("facts33",{}) and
                        all(json.loads(b[k])==r[k] and b[k+"_state"]==old[a][k+"_state"]
                            for k in ("dar26","ek28","ek29","ek30","ek31")) and b["context"]==old[a]["context"] and
                        bool(b["review_topic"])==(a in subsets["kaynak izleme"]),a+" alanlar")
                for k in modes:
                    status=old[a]["ek32_state"] if not active or a in subsets["aday eksiği"] else ("doğru" if r[k]==[b["gold"]] else "yanlış")
                    require(json.loads(b[k])==r[k] and b[k+"_state"]==status,a+" "+k)
    require(main.keys()<=seen and clash.keys()<=seen and counts["previous_changes"]==totals["previous_changes"]
            and all(counts[f]==inputs[f]==totals[f] for f in ("sentences","eligible","records","future","revised",
                    "examined","baseline_active","prior_examined","prior_scope")),"İz bütünlüğü")
    other=subsets["diğer ana"]
    gaps=subsets["aday eksiği"]
    require(other & subsets["etkin"]==gaps and len(gaps)==totals["active_gaps"] and
            all(old[a]["status"]==main[a]["status"] and old[a]["ek32_state"]=="ölçülemedi"
                for a in gaps) and not subsets["gelecek"]&subsets["etkin"],"Puan dışı adresler")
    for k in modes:
        c=groups["ana",k]
        for f in FIELDS:
            require(groups["tümü",k][f]==c[f]+groups["diğer",k][f] and
                    c[f]==sum(groups[code,k][f] for code in FOUR) and
                    c[f]==sum(groups[group,k][f] for group in ("odak","koruma","diğer ana"))
                    and groups["odak",k][f]==sum(groups[group,k][f] for group in REASONS)
                    and groups["etkin",k][f]==groups["odak",k][f]+groups["etkin koruma",k][f]+groups["aday eksiği",k][f]
                    and groups["koruma",k][f]==groups["sabit koruma",k][f]+groups["etkin koruma",k][f],
                    k+" "+f)
        edits={a for a,r in main.items() if r[k]!=r["ek32"]}
        moved=edits & gaps
        require(edits <= subsets["etkin"] and edits & other==moved and
                all(groups[g,k]["changed"]==0 for g in ("diğer","sabit koruma","diğer kazanım",
                    "bulunma","ayrı","önceki kırk","önceki açık","gelecek","eski işaret","önceki karar")),k+" sabit alan değişti")
        require(all(main[a][k+"_state"]=="ölçülemedi" for a in gaps) and
                groups["diğer ana",k]["changed"]==groups["aday eksiği",k]["changed"]==
                groups["aday eksiği",k]["unscored_change"]==c["unscored_change"]==len(moved) and
                all(groups["aday eksiği",k][f]==0 for f in ("single_hit","wrong_single","fixed","lost","wrong_again")),
                k+" puan dışı değişimler")
        require(c["fixed"]==sum(main[a][k+"_state"]=="doğru" for a in subsets["odak"])
                and c["lost"]==sum(main[a][k+"_state"]!="doğru" for a in subsets["koruma"])
                and c["retained"]+c["lost"]==6766 and c["single_hit"]==c["retained"]+c["fixed"]
                and c["changed"]==len(edits)==c["fixed"]+c["lost"]+c["wrong_again"]+len(moved),
                k+" puanlanan değişimler")
        require(c["deferred"]==c["lost_to_silent"]==0 and c["unscored_change"]==groups["aday eksiği",k]["changed"]
                and c["single"]==groups["ana","ek32"]["single"]
                and c["fixed"]==groups["odak",k]["fixed"]
                and groups["koruma",k]["lost"]==groups["etkin koruma",k]["lost"]
                and groups["aday eksiği",k]["gap"]==18 and c["changed"]==groups["etkin",k]["changed"],k+" kapsam")
        require(groups["gelecek",k]["wrong_single"]==groups["önceki açık",k]["wrong_single"]==373 and
                groups["gelecek",k]["single_hit"]==639 and groups["önceki açık",k]["n"]==373
                and groups["gelecek",k]["changed"]==0 and groups["eski işaret",k]["wrong_single"]==52
                and groups["odak",k]["wrong_single"]==481-c["fixed"]
                and c["wrong_single"]==866-c["fixed"]+c["lost"],k+" uyuşmazlıklar")
        for code in FOUR:
            for field in ("changed","fixed","lost","wrong_again","deferred","unscored_change"):
                require(groups[code,k][field]==sum(r[field] for r in result["reasons"]
                        if r["branch"]==code and r["mode"]==k),k+" "+code+" gerekçeler")
        resolved={a for a in risk|lost if main[a][k+"_state"]=="doğru"}
        p=result["protection"][k]
        require(p["risk_fixed"]==len(risk&resolved) and p["multi_recovered"]==len(lost&resolved)
                and p["union_fixed"]==len(resolved),k+" risk")
    require(index(read_tsv("tum_degisimler.tsv"))==
            {a:r for a,r in main.items() if any(r[k]!=r["ek32"] for k in modes)},"Koşul değişimleri")
    unresolved={a:main[a] for a in subsets["etkin"] if main[a]["ek33_state"]=="yanlış"}
    tied={a:r for a,r in main.items() if int(r["tied"])}
    wins={a:main[a] for a in changed if main[a]["ek33_state"]=="doğru"}
    again={a:main[a] for a in changed&subsets["odak"] if main[a]["ek33_state"]=="yanlış"}
    for name,rows in (("acik_kalan",unresolved),("kazanimlar",wins),("farkli_yanlis",again),("cakisan_yollar",tied)):
        require(index(read_tsv(name+".tsv"))==rows,name)
    require(len(unresolved)==481-len(wins)+len(losses) and not changed&tied.keys()
            and result["review"]==dict(active_open=len(unresolved),prior_open=373,tied=len(tied),
                    overlap_8=8,future_flags=52),"Açık kararlar")
    print("P533 · Kayıtlar doğrulandı",flush=True)
