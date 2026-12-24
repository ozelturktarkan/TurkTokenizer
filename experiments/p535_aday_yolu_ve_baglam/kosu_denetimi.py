"""Tamamlanan P535 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p535_aday_yolu_ve_baglam.hazirla import (
    A1, HERE, ROOT, RUN, OUTPUTS, index, table, SPLIT, digest, read, require,
)


from experiments.p535_aday_yolu_ve_baglam.olcum import SCOPES, TABLES, FIELDS, FOUR, load_groups
from experiments.p511_bulunma_iyelik.olcum import cell
from experiments.p535_aday_yolu_ve_baglam.bag import MODES, BASE, NEW, REFERENCES
from experiments.p535_aday_yolu_ve_baglam.hazirla import PARTS
from experiments.p535_aday_yolu_ve_baglam.kaynak import diagnose, counts as stage_counts


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P535" and rc["split"]==prep["split"]==SPLIT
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
    require(inputs["phase"]=="P535" and inputs["source_run"]==RUN.name and inputs["baseline_differences"]==0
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
    changed=edits("ek35")
    wins=hits("ek35")-keep
    losses=keep-hits("ek35")
    require(len(changed)==totals["changes"] and len(losses)==totals["losses"] and
            hits(BASE)==keep and hits("ekli33")==subsets["eski koruma"] and
            hits("dar34")==subsets["dar koruma"],"Referans adresleri")
    tables={name:subsets[group] for name,group in TABLES.items()}
    tables.update(degisimler=changed,kayiplar=losses,kazanimlar=wins,
        odak_disi_degisimler=changed-focus,
        farkli_yanlis=changed&wrong(BASE)&wrong("ek35"),acik_kalan=wrong("ek35")&active,
        odak_acik=wrong("ek35")&focus,tum_degisimler=set().union(*(edits(k) for k in MODES)))
    for name,addresses in tables.items():
        require(index(read_tsv(name+".tsv"))=={a:main[a] for a in addresses},name)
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
                require(a not in seen and all(r[k]==v for k,v in b.items()),a+" P534")
                seen.add(a)
                yes=a in active
                counts["examined"]+=int("rule33" in r)
                counts["previous_focus"]+=int("rule34" in r)
                require(yes==("rule35" in r)==("facts35" in r)==("rule33" in r) and
                        (a in main)==bool(r["branch"]) and (a in clash)==(r[BASE]==["!"]),a+" alan")
                if a in clash:
                    require(all(json.loads(clash[a][k])==r[k]==["!"] for k in modes),a+" çelişki")
                if not yes:
                    require(all(r[k]==b[BASE] for k in modes),a+" sabit")
                else:
                    z=r["facts35"]
                    rule=r["rule35"]
                    options=z["options"]
                    allowed=set(b["allowed"])
                    permitted=set(b["candidates"])
                    if allowed:
                        permitted.intersection_update(allowed)
                    prior=set(b["ek32"])|{v["key"] for v in b["facts33"]["votes"]}
                    extra={v["key"] for v in options if v["source"]=="yol"}
                    eligible={v["key"] for v in options if v["source"]=="yol" and v["level"]>0}
                    require(z["previous_count"]==len(prior) and z["permitted_count"]==len(permitted) and
                            set(rule)==set(NEW) and all(v["key"] in permitted and v["source"] in ("yol","bağ")
                            and (v["source"]=="bağ")== (v["key"] in prior) and v["level"] in (0,1,2) and
                            v["reason"] for v in options) and all(len(r[k])==1 and r[k][0] in b["candidates"]
                            and r[k][0] in prior|extra and (r[k]==b[BASE] or r[k][0] in permitted)
                            for k in modes),a+" özgün adaylar")
                    for k in NEW:
                        valid=[v for v in options if v["level"]>=(2 if k=="dar35" else 1)
                               and (k!="bag35" or v["source"]=="bağ") and (k!="yol35" or v["source"]=="yol")]
                        high=max([v["level"] for v in valid]+[0])
                        rivals={v["key"] for v in valid if v["level"]==high}
                        expected=sorted(rivals) if len(rivals)==1 else b[BASE]
                        require(r[k]==expected and rule[k]["level"]==high and
                                rule[k]["tied"]==(len(rivals)>1) and rule[k]["reason"],a+" "+k)
                    ref=main[a]["gold"]
                    require(main[a]["prior_hit"]==str(int(ref in prior)) and
                            main[a]["proposed_hit"]==str(int(ref in extra)) and
                            main[a]["enabled_hit"]==str(int(ref in eligible)),a+" öneri kaydı")
                    if a in subsets["önerilmemiş"]:
                        diagnostics.append(diagnose(a,r,dict(gold_key=ref)))
                if a not in main:
                    continue
                line=main[a]
                require(line["branch"]==r["branch"] and line["raw"]==cell(r["raw"])
                        and all(line[k]==old[a][k] for k in ("status","selector","gold","context","anchor"))
                        and line["comparison"]==next((k for k in PARTS if a in subsets[k]),"")
                        and line["target"]==next((k for k in ("eski seçim","eşitlik","önerilmemiş","kazanım") if a in subsets[k]),"")
                        and json.loads(line["rule35"])==r.get("rule35",{})
                        and json.loads(line["facts35"])==r.get("facts35",{}),a+" satır")
                for k in modes:
                    status=old[a][BASE+"_state"] if not yes or a in gaps else (
                           "doğru" if r[k]==[line["gold"]] else "yanlış")
                    require(json.loads(line[k])==r[k] and line[k+"_state"]==status,a+" "+k)
    require(main.keys()<=seen and clash.keys()<=seen and
            all(counts[f]==inputs[f]==totals[f] for f in ("sentences","eligible","records","previous_focus","examined")),
            "İz bütünlüğü")
    stages=stage_counts(diagnostics)
    for name,items in (("aday_denetimi_15.tsv",diagnostics),("yol_ozeti.tsv",stages)):
        require(read_tsv(name)==[{k:cell(v) for k,v in z.items()} for z in items],name)
    require(stages==result["review"]["stages"] and
            sum(z["selected"] for z in stages)==groups["önerilmemiş","ek35"]["fixed"] and
            sum(z["narrow"] for z in stages)==groups["önerilmemiş","dar35"]["fixed"],"Öneri ve seçim")
    summaries={z["mode"]:z for z in result["breakdown"]}
    require(len(summaries)==len(result["breakdown"])==len(modes),"Koşul özeti")
    for k in modes:
        c=groups["ana",k]
        for f in FIELDS:
            require(groups["tümü",k][f]==c[f]+groups["diğer",k][f] and
                    c[f]==sum(groups[code,k][f] for code in FOUR) and
                    groups["odak",k][f]==sum(groups[s,k][f] for s in PARTS)==sum(groups[s,k][f]
                         for s in ("kazanım","eski seçim","eşitlik","önerilmemiş")) and
                    groups["etkin",k][f]==groups["odak",k][f]+groups["odak dışı etkin",k][f] and
                    groups["koruma",k][f]==groups["kazanım",k][f]+groups["odak dışı koruma",k][f],
                    k+" "+f)
        good=hits(k)
        bad=wrong(k)
        moved=edits(k)
        fixed=good-keep
        lost_now=keep-good
        other=moved&bad&wrong(BASE)
        require(moved<=active and c["fixed"]==len(fixed) and c["lost"]==len(lost_now) and
                c["single_hit"]==len(good)==6856+len(fixed)-len(lost_now) and c["wrong_single"]==len(bad)
                and len(good|bad)==7632 and c["wrong_again"]==len(other) and
                c["unscored_change"]==len(moved&gaps) and c["changed"]==len(moved)
                and moved==fixed|lost_now|other|(moved&gaps) and not (good|bad)&gaps,k+" değişim")
        require(all(groups[g,k]["changed"]==0 for g in
                ("diğer","önceki açık","soru çifti","sabit koruma")) and
                groups["önceki açık",k]["wrong_single"]==373 and groups["aday eksiği",k]["gap"]==18 and
                groups["tümü",k]["conflict"]==100 and groups["tümü",k]["silent"]==282710,k+" sabit alan")
        expected=dict(mode=k,recovered=len(fixed&subsets["yeni kayıp"]),previous=len(fixed&subsets["önceki hedef"]),
                    other=len(fixed&subsets["diğer açık"]),retained=len(good&keep),lost=len(lost_now),
                    wrong_again=len(other),unscored_change=len(moved&gaps),total=len(good),net=len(good)-6856,
                    active_open=len(active&bad),focus_open=len(focus&bad),kept_gains=len(good&subsets["kazanım"]),
                    outside_fixed=len(fixed-focus),outside_lost=len(lost_now-focus),outside_changed=len(moved-focus),
                    narrow_retained=len(good&subsets["dar koruma"]),missed=len(fixed&subsets["önerilmemiş"]))
        require(expected==summaries[k],k+" hedefler")
        for code in FOUR:
            for field in ("changed","fixed","lost","wrong_again","deferred","unscored_change"):
                require(groups[code,k][field]==sum(r[field] for r in result["reasons"]
                        if r["branch"]==code and r["mode"]==k),k+" "+code+" gerekçeler")
        guard=result["protection"][k]
        require(guard["risk_fixed"]==len(risk&good) and guard["multi_recovered"]==len(lost&good)
                and guard["union_fixed"]==len((risk|lost)&good),k+" risk")
    require(summaries["dar34"]["recovered"]==15 and summaries["dar34"]["lost"]==20 and
            summaries["ekli33"]["recovered"]==18 and summaries["ekli33"]["lost"]==62 and
            summaries[BASE]["retained"]==6856,"P534 karşılaştırması")
    print("P535 · Kayıtlar doğrulandı",flush=True)
