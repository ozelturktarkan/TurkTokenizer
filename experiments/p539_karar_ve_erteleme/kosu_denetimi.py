"""Tamamlanan P539 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p539_karar_ve_erteleme.hazirla import (
    A1, HERE, ROOT, RUN, OUTPUTS, index, table, SPLIT, digest, read, require,
)


from experiments.p539_karar_ve_erteleme.olcum import SCOPES, TABLES, FIELDS, FOUR, load_groups
from experiments.p511_bulunma_iyelik.olcum import cell
from experiments.p539_karar_ve_erteleme.bag import MODES, BASE, NEW, REFERENCES, AXES
from experiments.p539_karar_ve_erteleme.hazirla import PARTS, PREV
from experiments.p539_karar_ve_erteleme.erteleme import evaluate, ADDRESS_COLS
from experiments.p539_karar_ve_erteleme.kaynak import diagnose, counts as stage_counts


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P539" and rc["split"]==prep["split"]==SPLIT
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
    require(inputs["phase"]=="P539" and inputs["source_run"]==RUN.name and inputs["baseline_differences"]==0
            and not inputs["applied"] and not result["model_scored"] and not result["labels_changed"]
            and ctrl["baseline_equal"] and ctrl["controls_equal"] and not ctrl["applied"]
            and not ctrl["labels_changed"] and result["protection"]==ctrl["protection"],"Temel koşul")
    require(all(totals[k]==v for k,v in goal["expected"].items()),"Beklenen sayılar")
    modes=goal["modes"]
    for name,key in [("kosullar.tsv","groups"),("dallar.tsv","branches"),("hedefler.tsv","breakdown"),("gerekceler.tsv","reasons")]:
        require(read_tsv(name)==[{k:cell(v) for k,v in row.items()} for row in result[key]],name)
    groups={(z["scope"],z["mode"]):z for z in result["groups"]+result["branches"]}
    require(modes==list(MODES) and
            set(groups)=={(s,k) for s in (*SCOPES,*FOUR) for k in modes},"Koşullar")
    old,subsets,check,risk,lost=load_groups()
    main=index(read_tsv("ana_11613.tsv"))
    clash=index(read_tsv("celiski_100.tsv"))
    focus=subsets["odak"]
    active=subsets["etkin"]
    keep=subsets["koruma"]
    gaps=subsets["aday eksiği"]
    require(old.keys()==main.keys() and check.keys()==clash.keys() and len(main)==11613,"Ana alan")
    def hits(k):
        return {a for a,b in main.items() if b[k+"_state"]=="doğru"}
    def wrong(k):
        return {a for a,b in main.items() if b[k+"_state"]=="yanlış"}
    def edits(k):
        return {a for a,b in main.items() if b[k]!=b[BASE]}
    changed=edits("ek39")
    wins=hits("ek39")-keep
    losses=keep-hits("ek39")
    require(len(changed)==totals["changes"] and len(losses)==totals["losses"] and
            hits(BASE)==keep and len(hits("genis38"))==6970 and len(hits("ek37"))==6937,"Referans adresleri")
    tables={name:subsets[group] for name,group in TABLES.items()}
    tables.update(degisimler=changed,kayiplar=losses,kazanimlar=wins,
        odak_disi_degisimler=changed-focus,
        farkli_yanlis=changed&wrong(BASE)&wrong("ek39"),acik_kalan=wrong("ek39")&active,
        odak_acik=wrong("ek39")&focus,tek_uyusmazliklar=wrong("ek39"),
        tek_puan_disi={a for a,b in main.items() if b["ek39_state"]=="ölçülemedi"},
        tum_degisimler=set().union(*(edits(k) for k in MODES)))
    for name,addresses in tables.items():
        require(index(read_tsv(name+".tsv"))=={a:main[a] for a in addresses},name)
    notes=index(table(PREV/"inceleme_59.tsv"))
    diagnostics=[]
    seen=set()
    counts=Counter()
    with gzip.open(RUN/"izler.jsonl.gz","rt",encoding="utf8") as src, gzip.open(
            out/"izler.jsonl.gz","rt",encoding="utf8") as fp:
        for original,saved in zip(map(json.loads,src),map(json.loads,fp),strict=True):
            sid=original["sid"]
            require(saved["sid"]==sid and original["used"]==saved["used"],sid)
            counts.update(sentences=1,eligible=len(saved["used"]),records=len(saved["records"]))
            for b,r in zip(original["records"],saved["records"],strict=True):
                a=f"{sid}/{r['i']}"
                require(a not in seen and all(r[k]==v for k,v in b.items()),a+" P538")
                seen.add(a)
                yes=a in active
                counts["examined"]+=int("rule38" in r)
                counts["previous_focus"]+=int("rule34" in r)
                require(yes==("rule39" in r)==("facts39" in r)==("rule38" in r) and
                        (a in main)==bool(r["branch"]) and (a in clash)==(r[BASE]==["!"]),a+" alan")
                markers=[]
                if r["branch"] and len(r["ek39"])==1 and r["ek39"]!=["!"]:
                    if any(r[k]!=r["ek39"] for k in ("dar39","genis39","ihtiyat39")):
                        markers.append("yeni karar ayrılığı")
                    if any(len(b[k])==1 and b[k]!=["!"] and b[k]!=r["ek39"]
                           for k in ("E","dar26","ek28","ek32","ek37","ek38","genis38")):
                        markers.append("önceki tek öneri ayrılığı")
                require(r["signals39"]==markers,a+" erteleme işareti")
                if a in clash:
                    require(all(json.loads(clash[a][k])==r[k]==["!"] for k in modes),a+" çelişki")
                if not yes:
                    require(all(r[k]==b[BASE] for k in modes),a+" sabit")
                else:
                    z=r["facts39"]
                    rule=r["rule39"]
                    options=z["options"]
                    allowed=set(b["allowed"])
                    permitted=set(b["candidates"])
                    if allowed:
                        permitted.intersection_update(allowed)
                    keys={v["key"] for v in options}
                    eligible={v["key"] for v in options if v["level"]>0}
                    require(len(keys)==len(options) and keys<=permitted and not keys.intersection(b[BASE])
                            and set(rule)==set(NEW) and all(len(r[k])==1 and r[k][0] in b["candidates"]
                            and (r[k]==b[BASE] or r[k][0] in permitted) for k in modes),a+" özgün adaylar")
                    require((a in focus)==(b["ek37"]!=b["genis38"]) and len(options)<=1 and
                            (a in focus or (not options and not z["context"])),a+" aday kapsamı")
                    rival=b["ek37"] if b[BASE]==b["genis38"] else b["genis38"]
                    require(keys==((set(rival)&permitted) if a in focus else set()),a+" rakip karar")
                    for v in options:
                        require(v["axis"] in AXES and v["level"] in (0,1,2,3) and v["reason"] and
                                (not v["shadow"] or v["level"]==0 and v["axis"]=="nesne39"),a+" karar kanıtı")
                    for k in NEW:
                        floor=3 if k=="dar39" else 1 if k=="genis39" else 2
                        valid=[v for v in options if (k not in AXES or v["axis"]==k)
                                and (v["level"]>=floor or (k=="ihtiyat39" and v["shadow"]))]
                        expected=[v["key"] for v in valid] or b[BASE]
                        require(r[k]==expected and rule[k]["level"]==(valid[0]["level"] if valid else 0) and
                                not rule[k]["tied"] and rule[k]["reason"],a+" "+k)
                    line=main[a]
                    ref=line["gold"]
                    require(line["offered_hit"]==str(int(ref in keys)) and
                            line["enabled_hit"]==str(int(ref in eligible)) and
                            line["offered_count"]==str(len(keys)) and line["enabled_count"]==str(len(eligible)) and
                            line["axis_hit"]==next((v["axis"] for v in options if v["key"]==ref),""),
                            a+" öneri kaydı")
                    if a in focus:
                        diagnostics.append(diagnose(a,r,ref,line["comparison"],notes))
                if a not in main:
                    continue
                line=main[a]
                require(line["branch"]==r["branch"] and line["raw"]==cell(r["raw"])
                        and all(line[k]==old[a][k] for k in ("status","selector","gold","context","anchor"))
                        and line["comparison"]==next((k for k in PARTS if a in subsets[k]),"")
                        and all(line[k]==old[a][k] for k in ("question","review","agent_note","prior_note"))
                        and line["role38"]==notes.get(a,{}).get("review_role38","")
                        and line["note38"]==notes.get(a,{}).get("review_note38","")
                        and json.loads(line["signals39"])==markers
                        and json.loads(line["rule39"])==r.get("rule39",{})
                        and json.loads(line["facts39"])==r.get("facts39",{}),a+" satır")
                for k in modes:
                    status=old[a][BASE+"_state"] if not yes or a in gaps else (
                           "doğru" if r[k]==[line["gold"]] else "yanlış")
                    require(json.loads(line[k])==r[k] and line[k+"_state"]==status,a+" "+k)
    require(main.keys()<=seen and clash.keys()<=seen and
            all(counts[f]==inputs[f]==totals[f] for f in ("sentences","eligible","records","previous_focus","examined")),
            "İz bütünlüğü")
    stages=stage_counts(diagnostics)
    scenarios=evaluate(list(main.values()))
    require(scenarios==result["review"]["scenarios"] and not result["bpe_applied"] and
            not result["gate_changed"],"Erteleme karşılaştırması")
    held=[{k:b[k] for k in ADDRESS_COLS} for b in main.values() if json.loads(b["signals39"])]
    require(read_tsv("erteleme_adresleri.tsv")==held,"Erteleme izleri")
    for z in scenarios:
        mode=BASE if z["policy"]=="P538" else "ek39"
        if z["scope"] in {"tek aday","çok aday"}:
            kind="unique" if z["scope"]=="tek aday" else "multiple"
            states=Counter(b[mode+"_state"] for b in main.values() if b["status"]==kind)
            require(z["correct"]+z["held_correct"]==states["doğru"] and
                    z["wrong"]+z["held_wrong"]==states["yanlış"] and
                    z["scored"]==z["n"]==(2033 if kind=="unique" else 5599),"Aday sayısı ve uyum")
            continue
        group=groups[z["scope"],mode]
        require(z["correct"]+z["held_correct"]==group["single_hit"] and
                z["wrong"]+z["held_wrong"]==group["wrong_single"] and
                z["held"]+z["kept_scored"]+z["gap"]+z["unknown"]==group["single"] and
                z["n"]==group["n"] and z["multi"]==group["multi"] and z["clash"]==group["conflict"],
                z["scope"]+" erteleme maliyeti")
    for name,items in (("aday_denetimi_59.tsv",diagnostics),("yol_ozeti.tsv",stages),("erteleme.tsv",scenarios)):
        require(read_tsv(name)==[{k:cell(v) for k,v in z.items()} for z in items],name)
    require(stages==result["review"]["stages"],"Aşamalar")
    for z in stages:
        for field,k in (("before",BASE),("previous","ek37"),("wide","genis38"),("tight","dar39"),
                        ("selected","ek39"),("broad","genis39"),("alternative","ihtiyat39")):
            require(z[field]==groups[z["group"],k]["single_hit"],k+" grup eşleşmesi")
        require(all(z[f]==groups[z["group"],"ek39"][f] for f in ("n","fixed","lost","changed")),
                z["group"]+" geçişler")
    summaries={z["mode"]:z for z in result["breakdown"]}
    require(len(summaries)==len(result["breakdown"])==len(modes),"Koşul özeti")
    for k in modes:
        c=groups["ana",k]
        for f in FIELDS:
            require(groups["tümü",k][f]==c[f]+groups["diğer",k][f] and
                    c[f]==sum(groups[code,k][f] for code in FOUR) and
                    groups["odak",k][f]==sum(groups[s,k][f] for s in PARTS) and
                    groups["koruma",k][f]==groups["etkin koruma",k][f]+groups["sabit koruma",k][f],
                    k+" "+f)
        good=hits(k)
        bad=wrong(k)
        moved=edits(k)
        fixed=good-keep
        lost_now=keep-good
        other=moved&bad&wrong(BASE)
        require(moved<=active and c["fixed"]==len(fixed) and c["lost"]==len(lost_now) and
                c["single_hit"]==len(good)==6966+len(fixed)-len(lost_now) and c["wrong_single"]==len(bad)
                and len(good|bad)==7632 and c["wrong_again"]==len(other) and
                c["unscored_change"]==len(moved&gaps) and c["changed"]==len(moved)
                and moved==fixed|lost_now|other|(moved&gaps) and not (good|bad)&gaps,k+" değişim")
        require(all(groups[g,k]["changed"]==0 for g in
                ("diğer","önceki açık","soru çifti","sabit koruma","diğer açık")) and
                groups["önceki açık",k]["wrong_single"]==373 and groups["aday eksiği",k]["gap"]==18 and
                groups["tümü",k]["conflict"]==100 and groups["tümü",k]["silent"]==282710,k+" sabit alan")
        require(moved<=focus and fixed<=subsets[PARTS[1]]|subsets[PARTS[2]] and
                lost_now<=subsets[PARTS[0]]|subsets[PARTS[3]] and not other,k+" değişim konumları")
        expected=dict(mode=k,retained=len(good&keep),lost=len(lost_now),fixed=len(fixed),
                      total=len(good),net=len(good)-6966,wrong_again=len(other),
                      kept31=len(good&subsets[PARTS[0]]),recovered=len(good&subsets[PARTS[1]]),
                      extra=len(good&subsets[PARTS[2]]),kept11=len(good&subsets[PARTS[3]]),
                      focus_hits=len(good&focus),focus_open=len(focus&bad),active_open=len(active&bad),
                      outside_changed=len(moved-focus),controls_changed=len(moved&subsets["bağlam kontrolü"]),
                      questioned=len(good&subsets["yeni kaynak yorumu"]))
        require(expected==summaries[k],k+" hedefler")
        for code in FOUR:
            for field in ("changed","fixed","lost","wrong_again","deferred","unscored_change"):
                require(groups[code,k][field]==sum(r[field] for r in result["reasons"]
                        if r["branch"]==code and r["mode"]==k),k+" "+code+" gerekçeler")
        guard=result["protection"][k]
        require(guard["risk_fixed"]==len(risk&good) and guard["multi_recovered"]==len(lost&good)
                and guard["union_fixed"]==len((risk|lost)&good),k+" risk")
    require(summaries[BASE]["retained"]==6966 and summaries["genis38"]["lost"]==11 and
            summaries["genis38"]["total"]==6970 and summaries["genis38"]["fixed"]==15
            and summaries["ek37"]["lost"]==31 and summaries["ek37"]["fixed"]==2
            and not edits(BASE) and all(edits(k)<=focus for k in NEW),"P538 karşılaştırması")
    print("P539 · Kayıtlar doğrulandı",flush=True)
