"""Önce izler yazılır, sonra P435 kaynakları ve beklenen yollar açılır."""
import csv
from collections import Counter
from experiments.p417_baglam_isaretleri_archive.gozlem import _parse
from experiments.p439_iyelik_kisi.olcum import pilot_records, clean
from .hazirla import HERE, RUN, LEDGER, FOCUS, require, read, lines

PRESENT={"multiple","unique"}
GAPS={"empty","root_gap","pos_gap","path_gap"}


def train(out):
    old=read(RUN/"result.json")
    records=list(lines(out/"train.jsonl"))
    needed={a for r in records if r["live"] for a in r["addresses"]}
    refs={}
    snippets={k[0].split("/")[0]:[] for k in FOCUS}
    for item in lines(LEDGER):
        addr=item["address"]
        if addr in needed:
            refs[addr]=item
        sid=addr.split("/")[0]
        if sid in snippets:
            snippets[sid].append(item["raw"])
    require(set(refs)==needed,"P435 adresleri")
    t,states,found=Counter(),Counter(),{}
    changes=[]
    unique=set()
    pilot=pilot_records()
    past={tuple(x["addresses"]):x["source"] for x in read(RUN/"karsilastirma.json")["changes"]}
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.writer(f,delimiter="\t",lineterminator="\n")
        writer.writerow("Sol Sağ Tamlayan Baş K04.2 Kaynak Önce Sonra Eklendi Kaynak_önce Kaynak_sonra".split())
        for r in records:
            t["all"]+=1
            states[r["gate"]]+=1
            if not r["live"]:
                continue
            ids=tuple(r["addresses"])
            a,b=(refs[k] for k in ids)
            require(r["raw"]==[a["raw"],b["raw"]] and r["signature"]==a["signature"]==b["signature"],ids)
            gold=[a["gold_key"],b["gold_key"]]
            status=[a["status"],b["status"]]
            ok=set(status)<=PRESENT
            group="present" if ok else "gap" if set(status)&GAPS else "outside"
            t["live"]+=1
            t[group]+=1
            t["active"]+=r["active"]
            t["multiple"]+=len(r["after"])>1
            t["empty"]+=not r["after"]
            if ids in past:
                require(past[ids]==gold and gold in r["base"],ids)
                t["prior_ten"]+=gold in r["after"]
            if ids in pilot:
                t["prior_heads"]+=any(h==pilot[ids] for _,h in r["after"])
            pre,post=(gold in r[arm] if ok else None for arm in ("base","after"))
            if ok:
                t["base"]+=pre
                t["after"]+=post
                t["lost"]+=pre and not post
                t["recovered"]+=post and not pre
                t["extra_nonref"]+=sum(x!=gold for x in r["added"])
                t["risk_links"]+=any(x!=gold for x in r["added"])
            if r["added"]:
                t["changed"]+=1
                t["added"]+=len(r["added"])
                t["unscored_changes"]+=not ok
                t["changed_multiple"]+=len(r["after"])>1
                unique.add((r["signature"],*r["slot"]))
                changes.append(dict(addresses=list(ids),source=gold,added=r["added"],comparable=ok))
            if ids in FOCUS:
                sid,i=ids[0].split("/")
                j=int(ids[1].split("/")[1])
                context=" ".join(snippets[sid][max(0,int(i)-2):j+3])
                found[ids]=dict(**r,source=gold,status=status,context=context,pre=pre,post=post)
            writer.writerow(map(clean,[*ids,*r["raw"],int(r["active"]),group,len(r["base"]),
                              len(r["after"]),len(r["added"]),int(pre) if ok else "",int(post) if ok else ""]))
    t["unique_changed"]=len(unique)
    require(set(found)==set(FOCUS) and t["base"]==old["totals"]["new_kept"],"P439 karşılaştırması")
    return t,states,[found[k] for k in FOCUS],changes


def design_case(r,s):
    positive=s["positive"]
    edge=r["edge"]
    base=edge["base"] if edge else []
    after=edge["after"] if edge else []
    extra=edge["added"] if edge else []
    aa,bb=set(),set()
    ready=False
    if r["aligned"]:
        a,b=r["units"]
        ready=a["complete"] and b["complete"]
        aa={k for k in a["keys"] if _parse(k)==(s["pronoun"],"PRON",("CASE_GEN",),"PRON")}
        bb={k for k in b["keys"] if _parse(k)==(s["lemma"],"PROPN",tuple(s["events"]),"PROPN")}
    def hit(pair):
        return pair[0] in aa and pair[1] in bb
    # Olumsuz örnekte aynı iki konumdaki başka bir ad okumasını da risk olarak say.
    def kept(opts):
        return any(map(hit,opts)) if positive else bool(opts)
    if not r["aligned"]:
        stage="alignment"
    elif not ready:
        stage="incomplete"
    elif not aa or not bb:
        stage="missing"
    elif not edge:
        stage="no_link"
    elif not edge["live"]:
        stage="blocked"
    elif not positive:
        stage="negative_risk" if kept(after) else "negative_empty"
    elif not kept(after):
        stage="filtered"
    else:
        stage="single" if len(after)==1 else "multiple"
    return dict(id=s["id"],group=s["kind"],positive=positive,person=s["events"][0],
                text=" ".join(r["raw"]),stage=stage,active=bool(edge and edge["active"]),
                comparable=bool(ready and aa and bb),base=kept(base),after=kept(after),added=len(extra),
                extra_risk=sum(not positive or not hit(pair) for pair in extra),
                exact_added=sum(positive and hit(pair) for pair in extra),
                base_count=len(base),after_count=len(after))


def stats(rows):
    result=Counter()
    for r in rows:
        sign="positive" if r["positive"] else "negative"
        result[sign]+=1
        result[sign+"_available"]+=r["comparable"]
        result[sign+"_before"]+=r["base"]
        result[sign+"_after"]+=r["after"]
        result["active"]+=r["active"]
        result["changed"]+=bool(r["added"])
        result["risk_pairs"]+=r["extra_risk"]
        result["gained"]+=r["positive"] and not r["base"] and r["after"]
        result["lost"]+=r["positive"] and r["base"] and not r["after"]
        result["new_risk"]+=not r["positive"] and not r["base"] and r["after"]
        result["stage_"+r["stage"]]+=1
    return result


def previous_design(out):
    # Yeni izin hiçbir eski tasarım kenarını etkilememelidir. Beklenti sayısı kenar sayısı değildir.
    retained=list(lines(out/"onceki.jsonl"))
    original=read(RUN/"result.json")["design"]
    require(len(retained)==44 and len(original)==45,"Eski tasarım")
    require(not any(e["added"] for r in retained for e in r["edges"]), "P439 kontrolü değişti")
    return dict(sentences=len(retained),expectations=len(original),
                positives=sum(r["positive"] and r["new"] for r in original),
                prior_risks=[r["case"] for r in original if not r["positive"] and r["new"]],
                changed_edges=0)


def summarize(out,checks):
    import json
    t,states,focus,changes=train(out)
    (out/"bes_bag.json").write_text(json.dumps(focus,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    specs={s["id"]:s for s in read(HERE/"beklentiler.json")}
    cases=[design_case(r,specs[r["id"]]) for r in lines(out/"tasarim.jsonl")]
    require([r["id"] for r in cases]==list(specs),"Tasarım sırası")
    groups={k:stats([r for r in cases if r["group"]==k]) for k in ("matrix","curly","outer","transfer")}
    return dict(phase="P440",totals=t,states=states,checks=checks,changes=changes,focus=focus,
                prior=previous_design(out),design=cases,groups=groups,overall=stats(cases),
                training_applied=False,calibration_applied=False,agent_draft=True,production_changed=False,
                sealed_test_used=False,independent_evaluation=False,applied=False)
