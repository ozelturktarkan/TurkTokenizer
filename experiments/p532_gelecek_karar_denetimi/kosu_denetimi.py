"""Tamamlanan P532 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p532_gelecek_karar_denetimi.hazirla import (
    A1, HERE, ROOT, RUN, OUTPUTS, index, table, SPLIT, digest, read, require,
)


from experiments.p532_gelecek_karar_denetimi.olcum import SCOPES, TABLES, FIELDS, FOUR, load_groups
from experiments.p511_bulunma_iyelik.olcum import cell
from experiments.p532_gelecek_karar_denetimi.bag import MODES, REASONS, GROUPS
from experiments.p532_gelecek_karar_denetimi import kaynak


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P532" and rc["split"]==prep["split"]==SPLIT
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
    require(inputs["phase"]=="P532" and inputs["source_run"]==RUN.name and inputs["baseline_differences"]==0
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
    changed={a for a,r in main.items() if r["ek32"]!=r["ek31"]}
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
    for z in result["breakdown"]:
        code,k=z["code"],z["mode"]
        c=groups[code,k]
        require(z["prior_reason"]==REASONS[code] and
                all(z[f]==c[f] for f in ("n","fixed","lost","retained")) and
                z["previous_correct"]==groups[code,"ek31"]["single_hit"] and
                z["previous_loss"]==groups[code,"ek31"]["wrong_single"] and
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
                require(all(r[name]==value for name,value in base.items()) and a not in seen,a+" P531")
                seen.add(a)
                active=a in subsets["etkin"]
                counts["prior_examined"]+=int("rule26" in r)
                counts["baseline_active"]+=int("rule25" in r)
                counts["future"]+=int("rule27" in r)
                counts["revised"]+=int("rule28" in r)
                counts["previous_changes"]+=int(r["ek30"]!=r["ek31"])
                counts["prior_scope"]+=int("rule31" in r)
                require(active==("rule32" in r)==("facts32" in r) and
                        (a in main)==bool(r["branch"]) and (a in clash)==(r["ek31"]==["!"]),a+" alan")
                if a in clash:
                    require(all(json.loads(clash[a][k])==r[k]==["!"] for k in modes),a+" çelişki")
                if not active:
                    require(all(r[k]==r["ek31"] for k in modes),a+" sabit")
                else:
                    counts["examined"]+=1
                    rule=r["rule32"]
                    code=rule["code"]
                    b=main[a]
                    require(code in REASONS and a in subsets[code] and b["code32"]==code and
                            GROUPS[r["rule31"]["reason"]]==code and b["prior_reason"]==r["rule31"]["reason"],
                            a+" gerekçe")
                    allowed=set(r["allowed"])
                    f=r["facts32"]
                    z=f["proof"]
                    linked=code=="aktarım" and {"owner","oblique","finite"}<=z.keys() and "intervening" not in z
                    noun=code=="başlık" and f["echo"] and f["capital"] and "plural" in z
                    local=linked or noun
                    shared=noun and (f["wh"] or f["same"])
                    narrow=linked and "passive" in z
                    joint=local and not shared
                    old_choice,new_choice=r["ek30"],r["ek31"]
                    require(old_choice!=new_choice and r["kapali32"]==old_choice and
                            r["dar32"]==(old_choice if narrow else new_choice) and
                            r["yerel32"]==(old_choice if local else new_choice) and
                            r["ek32"]==(old_choice if joint else new_choice) and
                            rule["selected"]==joint and rule["shared"]==shared and
                            rule["level"]==(2 if narrow else int(local)) and
                            all(len(r[k])==1 and r[k][0] in r["candidates"] and
                                (not allowed or r[k][0] in allowed) for k in modes),a+" özgün yollar")
                    if f["peer"] is not None:
                        peer=next((v for v in a0["records"] if v["i"]==f["peer"]),None)
                        require(peer is not None and peer["i"]-r["i"]==r["facts31"]["echo"]["offset"]
                                and peer["facts31"]["echo"]["offset"]==r["i"]-peer["i"] and
                                f["same"]==(peer["ek31"]==new_choice),a+" karşılıklı başlık")
                    require(b["reason"]==rule["joint_reason"] and b["level"]==str(rule["level"]) and
                            b["head_link"]==old[a]["head_link"] and
                            all(keys==sorted(set(keys)) for keys in z.values()),a+" kanıt")
                if a not in main:
                    continue
                b=main[a]
                require(b["branch"]==r["branch"] and b["raw"]==cell(r["raw"]) and
                        b["examined"]==str(int(active)) and b["selector"]==old[a]["selector"] and
                        b["gold"]==old[a]["gold"] and json.loads(b["rule32"])==r.get("rule32",{}) and
                        json.loads(b["facts32"])==r.get("facts32",{}) and
                        all(json.loads(b[k])==r[k] and b[k+"_state"]==old[a][k+"_state"]
                            for k in ("dar26","ek28","ek29","ek30")) and b["context"]==old[a]["context"] and
                        bool(b["review_topic"])==(a in subsets["kaynak izleme"]),a+" alanlar")
                for k in modes:
                    status=old[a]["ek31_state"] if not active or a in subsets["eksik"] else ("doğru" if r[k]==[b["gold"]] else "yanlış")
                    require(json.loads(b[k])==r[k] and b[k+"_state"]==status,a+" "+k)
    require(main.keys()<=seen and clash.keys()<=seen and counts["previous_changes"]==totals["previous_changes"]
            and all(counts[f]==inputs[f]==totals[f] for f in ("sentences","eligible","records","future","revised",
                    "examined","baseline_active","prior_examined","prior_scope")),"İz bütünlüğü")
    # Etkin küme yalnız P531'de yol değiştiren puanlanabilir 17 konumdan oluşur.
    other=subsets["diğer ana"]
    gaps=subsets["eksik"]
    require(not other & subsets["etkin"] and gaps <= other and len(gaps)==totals["unscored"] and
            all(old[a]["status"]==main[a]["status"]=="root_gap" and
                old[a]["ek31_state"]=="ölçülemedi" for a in gaps),"Puan dışı adresler")
    for k in modes:
        c=groups["ana",k]
        for f in FIELDS:
            require(groups["tümü",k][f]==c[f]+groups["diğer",k][f] and
                    c[f]==sum(groups[code,k][f] for code in FOUR) and
                    c[f]==sum(groups[group,k][f] for group in ("odak","koruma","diğer ana"))
                    and groups["etkin",k][f]==sum(groups[group,k][f] for group in REASONS)
                    and groups["etkin",k][f]==groups["odak",k][f]+groups["etkin koruma",k][f]
                    and groups["koruma",k][f]==groups["sabit koruma",k][f]+groups["etkin koruma",k][f],
                    k+" "+f)
        edits={a for a,r in main.items() if r[k]!=r["ek31"]}
        moved=edits & gaps
        require(edits <= subsets["etkin"] and not edits & other and not moved and
                all(groups[g,k]["changed"]==0 for g in ("diğer","sabit koruma","diğer kazanım",
                    "bulunma","ayrı","önceki kırk")),k+" sabit alan değişti")
        require(all(main[a][k+"_state"]=="ölçülemedi" for a in gaps) and
                groups["diğer ana",k]["changed"]==groups["eksik",k]["changed"]==
                groups["eksik",k]["unscored_change"]==c["unscored_change"]==len(moved) and
                all(groups["eksik",k][f]==0 for f in ("single_hit","wrong_single","fixed","lost","wrong_again")),
                k+" puan dışı değişimler")
        require(c["fixed"]==sum(main[a][k+"_state"]=="doğru" for a in subsets["odak"])
                and c["lost"]==sum(main[a][k+"_state"]!="doğru" for a in subsets["koruma"])
                and c["retained"]+c["lost"]==6764 and c["single_hit"]==c["retained"]+c["fixed"]
                and c["changed"]==len(edits)==c["fixed"]+c["lost"]+c["wrong_again"]+len(moved),
                k+" puanlanan değişimler")
        require(c["deferred"]==c["lost_to_silent"]==0 and c["unscored_change"]==groups["eksik",k]["changed"]
                and c["single"]==groups["ana","ek31"]["single"]
                and c["fixed"]==groups["odak",k]["fixed"]
                and groups["koruma",k]["lost"]==groups["etkin koruma",k]["lost"]
                and groups["eksik",k]["gap"]==2 and c["changed"]==groups["etkin",k]["changed"],k+" kapsam")
        require(groups["gelecek",k]["wrong_single"]==375-c["fixed"]+c["lost"] and
                groups["gelecek",k]["single_hit"]==637+c["fixed"]-c["lost"] and
                groups["gelecek",k]["changed"]==c["changed"] and c["wrong_again"]==0,
                k+" gelecek toplamları")
        for code in FOUR:
            for field in ("changed","fixed","lost","wrong_again","deferred","unscored_change"):
                require(groups[code,k][field]==sum(r[field] for r in result["reasons"]
                        if r["branch"]==code and r["mode"]==k),k+" "+code+" gerekçeler")
        resolved={a for a in risk|lost if main[a][k+"_state"]=="doğru"}
        p=result["protection"][k]
        require(p["risk_fixed"]==len(risk&resolved) and p["multi_recovered"]==len(lost&resolved)
                and p["union_fixed"]==len(resolved),k+" risk")
    # Kaynak işaretleri değerlendirilen konumların alt kümesidir. Ana sayımdan düşülmez.
    require(index(read_tsv("tum_degisimler.tsv"))==
            {a:r for a,r in main.items() if any(r[k]!=r["ek31"] for k in modes)},"Koşul değişimleri")
    daily=[main[a] for a in main if a in subsets["gelecek"]]
    unresolved={r["address"]:r for r in daily if r["ek32_state"]=="yanlış"}
    require(index(read_tsv("acik_kalan.tsv"))==unresolved and
            len(unresolved)==375-groups["ana","ek32"]["fixed"]+len(losses),"Gelecek uyuşmazlıkları")
    issues=kaynak.classify(daily,index(table(RUN/"kaynak_adaylari.tsv")))
    pair=subsets["soru çifti"]
    require(len({main[a]["ek32"] for a in pair})==1 and
            {r["address"] for r in issues if "tekrar" in r["issues"]}>=pair and
            all(main[a]["ek32"]==main[a]["ek31"] for a in pair),"Ortak soru kararı")
    rows=kaynak.counts(issues)
    for name,expected_rows in (("kaynak_adaylari",issues),("kaynak_ozeti",rows)):
        require(read_tsv(name+".tsv")==[{k:cell(v) for k,v in row.items()} for row in expected_rows],name)
    flags={r["address"] for r in issues}
    require(len(flags)==len(issues) and not flags&subsets["eksik"] and result["review"]==dict(
        total=len(flags),prior_open=len(flags&subsets["önceki açık"]),prior_matched=len(flags&subsets["koruma"]),
        still_open=len(flags&unresolved.keys()),counts=rows),"Kaynak inceleme kapsamı")
    print("P532 · Kayıtlar doğrulandı",flush=True)
