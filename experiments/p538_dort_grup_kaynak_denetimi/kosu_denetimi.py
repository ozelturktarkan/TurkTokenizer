"""Tamamlanan P538 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p538_dort_grup_kaynak_denetimi.hazirla import (
    A1, HERE, ROOT, RUN, OUTPUTS, index, table, SPLIT, digest, read, require,
)


from experiments.p538_dort_grup_kaynak_denetimi.olcum import SCOPES, TABLES, FIELDS, FOUR, load_groups
from experiments.p511_bulunma_iyelik.olcum import cell
from experiments.p538_dort_grup_kaynak_denetimi.bag import MODES, BASE, NEW, REFERENCES, AXES
from experiments.p538_dort_grup_kaynak_denetimi.hazirla import PARTS, source_notes, PREV
from experiments.p538_dort_grup_kaynak_denetimi.kaynak import diagnose, counts as stage_counts


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P538" and rc["split"]==prep["split"]==SPLIT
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
    require(inputs["phase"]=="P538" and inputs["source_run"]==RUN.name and inputs["baseline_differences"]==0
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
    changed=edits("ek38")
    wins=hits("ek38")-keep
    losses=keep-hits("ek38")
    require(len(changed)==totals["changes"] and len(losses)==totals["losses"] and
            hits(BASE)==keep and hits("dar37")<keep and len(hits("dar37"))==6935,"Referans adresleri")
    tables={name:subsets[group] for name,group in TABLES.items()}
    tables.update(degisimler=changed,kayiplar=losses,kazanimlar=wins,
        odak_disi_degisimler=changed-focus,
        farkli_yanlis=changed&wrong(BASE)&wrong("ek38"),acik_kalan=wrong("ek38")&active,
        odak_acik=wrong("ek38")&focus,tum_degisimler=set().union(*(edits(k) for k in MODES)))
    for name,addresses in tables.items():
        require(index(read_tsv(name+".tsv"))=={a:main[a] for a in addresses},name)
    notes=source_notes()
    archive=index(table(PREV/"kaynak_kontrol_6.tsv"))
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
                require(a not in seen and all(r[k]==v for k,v in b.items()),a+" P537")
                seen.add(a)
                yes=a in active
                counts["examined"]+=int("rule37" in r)
                counts["previous_focus"]+=int("rule34" in r)
                require(yes==("rule38" in r)==("facts38" in r)==("rule37" in r) and
                        (a in main)==bool(r["branch"]) and (a in clash)==(r[BASE]==["!"]),a+" alan")
                if a in clash:
                    require(all(json.loads(clash[a][k])==r[k]==["!"] for k in modes),a+" çelişki")
                if not yes:
                    require(all(r[k]==b[BASE] for k in modes),a+" sabit")
                else:
                    z=r["facts38"]
                    rule=r["rule38"]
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
                    old_keys=set(b["ek32"])|{t["key"] for t in b["facts33"]["votes"]}
                    review_keys={t["key"] for t in b["facts35"]["options"] if t["source"]=="yol" and t["level"]==0}
                    strength=max(b["rule35"]["ek35"]["level"],b["rule36"]["dar36"]["level"],b["rule37"][BASE]["level"])
                    require(keys==permitted-set(b[BASE]) and z["prior"]==strength,a+" izinli rakipler")
                    for v in options:
                        group=0 if v["key"] in old_keys else 1 if v["key"] in review_keys else (
                              2 if b["branch"]=="K02.2" else 3)
                        require(v["axis"]==AXES[group] and v["proposed"] in (0,1,2,3) and v["reason"]
                                and v["level"]==(min(1,v["proposed"]) if strength else v["proposed"]),
                                a+" grup ve kanıt")
                    for k in NEW:
                        valid=[v for v in options if (k not in AXES or v["axis"]==k) and
                               v["level"]>=(3 if k=="dar38" else 1 if k=="genis38" else 2)]
                        high=max([v["level"] for v in valid]+[0])
                        rivals={v["key"] for v in valid if v["level"]==high}
                        expected=sorted(rivals) if len(rivals)==1 else b[BASE]
                        require(r[k]==expected and rule[k]["level"]==high and
                                rule[k]["tied"]==(len(rivals)>1) and rule[k]["reason"],a+" "+k)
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
                        and line["question"]==str(int(a in notes))
                        and line["review"]==(notes[a][1] if a in notes else "diğer odak" if a in focus else "")
                        and line["agent_note"]==(notes[a][2] if a in notes else "")
                        and line["prior_note"]==archive.get(a,{}).get("agent_note","")
                        and json.loads(line["rule38"])==r.get("rule38",{})
                        and json.loads(line["facts38"])==r.get("facts38",{}),a+" satır")
                for k in modes:
                    status=old[a][BASE+"_state"] if not yes or a in gaps else (
                           "doğru" if r[k]==[line["gold"]] else "yanlış")
                    require(json.loads(line[k])==r[k] and line[k+"_state"]==status,a+" "+k)
    require(main.keys()<=seen and clash.keys()<=seen and
            all(counts[f]==inputs[f]==totals[f] for f in ("sentences","eligible","records","previous_focus","examined")),
            "İz bütünlüğü")
    stages=stage_counts(diagnostics)
    by_source=stage_counts(diagnostics,"review")
    require(by_source==result["review"]["by_source"] and
            sum(z["selected"] for z in by_source if z["group"]!="diğer odak")==len(wins&set(notes)),
            "Kaynak alt grupları")
    for name,items in (("aday_denetimi_310.tsv",diagnostics),("yol_ozeti.tsv",stages),
                       ("kaynak_incelemesi.tsv",[z for z in diagnostics if z["question"]]),
                       ("kaynak_ozeti.tsv",by_source)):
        require(read_tsv(name)==[{k:cell(v) for k,v in z.items()} for z in items],name)
    require(stages==result["review"]["stages"],"Aşamalar")
    for z in stages:
        for field,k in (("before",BASE),("broad","genis38"),("tight","dar38"),("selected","ek38")):
            require(z[field]==groups[z["group"],k]["single_hit"],k+" grup eşleşmesi")
        require(all(z[f]==groups[z["group"],"ek38"][f] for f in ("n","fixed","lost","changed")),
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
                c["single_hit"]==len(good)==6937+len(fixed)-len(lost_now) and c["wrong_single"]==len(bad)
                and len(good|bad)==7632 and c["wrong_again"]==len(other) and
                c["unscored_change"]==len(moved&gaps) and c["changed"]==len(moved)
                and moved==fixed|lost_now|other|(moved&gaps) and not (good|bad)&gaps,k+" değişim")
        require(all(groups[g,k]["changed"]==0 for g in
                ("diğer","önceki açık","soru çifti","sabit koruma","diğer açık")) and
                groups["önceki açık",k]["wrong_single"]==373 and groups["aday eksiği",k]["gap"]==18 and
                groups["tümü",k]["conflict"]==100 and groups["tümü",k]["silent"]==282710,k+" sabit alan")
        require(fixed<=focus and other<=focus and lost_now<=subsets["etkin koruma"] and
                len(moved-focus)==len(lost_now)+len(moved&gaps),k+" değişim konumları")
        expected=dict(mode=k,retained=len(good&keep),lost=len(lost_now),fixed=len(fixed),
                      total=len(good),net=len(good)-6937,wrong_again=len(other),
                      flagged=len(fixed&set(notes)),other_fixed=len(fixed-set(notes)),
                      previous=len(good&subsets["önceki kazanım"]),extra=len(good&subsets["ek kazanım"]),
                      unscored_change=len(moved&gaps),case_fixed=len(fixed&subsets["belirtme"]),
                      paired_fixed=len(fixed&subsets["iyelik rakibi"]),focus_hits=len(good&focus),
                      focus_open=len(focus&bad),active_open=len(active&bad),outside_changed=len(moved-focus),
                      outside_lost=len(lost_now-focus),outside_fixed=len(fixed-focus),
                      controls_changed=len(moved&subsets["eski kontrol"]))
        require(expected==summaries[k],k+" hedefler")
        for code in FOUR:
            for field in ("changed","fixed","lost","wrong_again","deferred","unscored_change"):
                require(groups[code,k][field]==sum(r[field] for r in result["reasons"]
                        if r["branch"]==code and r["mode"]==k),k+" "+code+" gerekçeler")
        guard=result["protection"][k]
        require(guard["risk_fixed"]==len(risk&good) and guard["multi_recovered"]==len(lost&good)
                and guard["union_fixed"]==len((risk|lost)&good),k+" risk")
    require(summaries[BASE]["retained"]==6937 and summaries["dar37"]["lost"]==2 and
            summaries["dar37"]["total"]==6935 and not edits(BASE) and
            all(edits(k)<=active for k in NEW),"P537 karşılaştırması")
    print("P538 · Kayıtlar doğrulandı",flush=True)
