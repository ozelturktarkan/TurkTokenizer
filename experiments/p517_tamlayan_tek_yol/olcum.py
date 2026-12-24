"""Kapanmış izlerde soldaki tam yol ile sağdaki kişi uyumunu ayrı ölç."""
from collections import Counter
from experiments.p435_train_aday_denetimi.kanit import PRESENT,ABSENT
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p511_bulunma_iyelik.olcum import export
from .bag import signature,SECOND,THIRD
from .hazirla import RUN,BASE,PREV,LEDGER,read,require,table
from .dosya import save

COLS=("address","raw","section","support","owner_address","owner","left","direct","raw_hint","previous",
      "signal","narrow","person","source","reason","decision","other_identity","same_identity",
      "complete_target","identities","paths","rivals","owner_status","owner_key","owner_check","reference",
      "prior_reason","drop","selector","choice","retained_choice","gold","document","context")


def check_owner(entry,keys,alternatives):
    """Karar sonrasında kaynak tamlayanını aynı özgün anahtarlarla karşılaştır."""
    if not entry:
        return "sol komşu yok"
    k=entry["gold_key"]
    if entry["status"] in ABSENT:
        return "kaynak yolu eksik"
    if entry["status"] not in PRESENT or not k:
        return "sınır veya etiket"
    require(k in keys or k in alternatives,entry["address"]+" sol kaynak adayı")
    if k in keys:
        return "tam ilgi yolu"
    if not keys:
        return "ilgi adayı yok"
    if any(signature(v)==signature(k) for v in keys):
        return "aynı kök ve tür, farklı çekim"
    return "başka kök veya tür"


def measure(rows,field):
    chosen=[r for r in rows if r[field]]
    require(all(r["support"]=="eş çift" for r in rows),"Kişi paydası")
    right=sum(r[field]==r["reference"] for r in chosen)
    left=sum(r["owner_check"]=="tam ilgi yolu" for r in chosen)
    return dict(n=len(rows),decided=len(chosen),deferred=len(rows)-len(chosen),
                agreement=right,reverse=len(chosen)-right,
                constant_third=sum(r["reference"]==THIRD for r in chosen),
                second_total=sum(r["reference"]==SECOND for r in rows),
                second_right=sum(r["reference"]==r[field]==SECOND for r in chosen),
                second_lost=sum(r["reference"]==SECOND and r[field]==THIRD for r in chosen),
                third_lost=sum(r["reference"]==THIRD and r[field]==SECOND for r in chosen),
                owner_exact=left,both=sum(r["owner_check"]=="tam ilgi yolu" and r[field]==r["reference"] for r in chosen),
                matched_risk=sum(r["selector"]=="match" and r[field]!=r["reference"] for r in chosen))


def stats(rows):
    return dict(n=len(rows),reasons=Counter(r["reason"] for r in rows),
                decisions=Counter(r["decision"] for r in rows),owner=Counter(r["owner_check"] for r in rows),
                raw=sum(bool(r["raw_hint"]) for r in rows),signal=sum(bool(r["signal"]) for r in rows),
                added=sum(r["source"]=="P517" for r in rows),conflicts=sum(r["conflict"] for r in rows),
                kept=sum(r["person"]==r["previous"] and bool(r["previous"]) for r in rows))


def summarize(out,checks,tick):
    traces={r["address"]:r for r in stream(out/"izler.jsonl.gz")}
    prior={r["address"]:r for r in stream(RUN/"izler.jsonl.gz")}
    require(len(traces)==19252 and prior.keys()==traces.keys(),"İz eşliği")
    wanted={r["owner_address"] for r in traces.values() if r["owner_address"]}
    owners={r["address"]:r for r in stream(LEDGER) if r["address"] in wanted}
    require(owners.keys()==wanted,"Tamlayan adresleri")
    tick("Sol kaynak anahtarları ve sağdaki kişi karşılaştırılıyor")
    records=[]
    for r in table(BASE/"kisiler.tsv"):
        if not r["source"]:
            continue
        a=r["address"]
        t=traces.pop(a)
        old=prior[a]
        prev=t["previous"]
        ref=r["reference"]
        paired=r["support"]=="eş çift"
        require(t["raw"]==old["raw"]==r["raw"] and old["person"]==prev and
                t["raw_hint"]==old["raw_hint"] and t["person"]==(prev or t["signal"])
                and (not t["signal"] or t["signal"]==old["raw_hint"]==THIRD),a+" öneri")
        if prev:
            section=("koruma" if ref==prev else "eski uyuşmazlık") if paired else "önceki dış"
        elif t["raw_hint"]:
            section="ana" if paired else "dış kontrol"
        else:
            section="işaretsiz"
        o=owners.get(t["owner_address"])
        require(o is None or o["raw"]==t["owner"],a+" sol yazım")
        status=check_owner(o,t["paths"],t["rivals"])
        row={k:r[k] for k in ("reference","support","selector","choice","gold","drop","document","context")}
        row.update(t)
        row.update(section=section,retained_choice=r["choice"],prior_reason=old["reason"],
                   owner_status=o["status"] if o else "",owner_check=status,
                   owner_key=(o["gold_key"] or "") if o else "")
        for k in ("identities","paths","rivals"):
            row[k]=key(row[k])
        records.append(row)
    require(not traces,"Artan iz")
    def select(section):
        return [r for r in records if r["section"]==section]
    def addresses(xs):
        return [r["address"] for r in xs]
    main=select("ana")
    outside=select("dış kontrol")
    protected=select("koruma")
    clean=[r for r in main if not r["drop"]]
    paired=[r for r in records if r["support"]=="eş çift"]
    matched=[r for r in records if r["selector"]=="match"]
    new=[r for r in records if r["source"]=="P517"]
    reverse=[r for r in main if r["raw_hint"]!=r["reference"]]
    original=table(PREV/"ertelenen_1228.tsv")
    saved=table(RUN/"koruma_1785.tsv")+table(RUN/"degisimler.tsv")
    require(set(addresses(main+outside))=={r["adres"] for r in original} and
            set(addresses(protected))==set(addresses(saved)),"Ana adresler ve koruma")
    require([len(z) for z in (records,paired,main,clean,outside,protected,reverse,matched)]==
            [19252,16869,1059,995,169,1786,8,1805],"P516 paydaları")
    require(all(r["person"]==r["previous"] for r in records if r["previous"]) and
            all(r["choice"]==r["retained_choice"]==r["gold"] for r in matched) and
            all(r["person"]==r["reference"] for r in protected),"Eski seçim veya kişi")
    tick("Sabit üçüncü tekil ve dar hedef karşılaştırması, koruma ve dış gruplar")
    for name,xs in (("ana_1059",main),("dis_169",outside),("koruma_1786",protected),
                    ("eski_ters_8",reverse),("yeni_oneriler",new)):
        export(out/(name+".tsv"),xs,COLS)
    groups={k:stats(xs) for k,xs in (("main",main),("outside",outside),("protected",protected),
           ("matched",matched),("new",new),("reverse",reverse))}
    metrics={k:{field:measure(xs,field) for field in ("raw_hint","signal","narrow")}
             for k,xs in (("main",main),("clean",clean),("reverse",reverse))}
    metrics["paired"]={field:measure(paired,field) for field in ("previous","person")}
    g=metrics["main"]["signal"]
    totals=dict(traced=len(records),paired=len(paired),main=len(main),clean=len(clean),outside=len(outside),
                protected=len(protected),second=sum(r["reference"]==SECOND for r in protected),
                third=sum(r["reference"]==THIRD for r in protected),old_reverse=len(reverse),
                matched=len(matched),main_matched=sum(r["selector"]=="match" for r in main),
                outside_matched=sum(r["selector"]=="match" for r in outside),
                excluded=read(out/"girdiler.json")["excluded"],kept=groups["protected"]["kept"],
                new=len(new),new_main=g["decided"],new_agreement=g["agreement"],new_reverse=g["reverse"],
                new_outside=groups["outside"]["added"],new_on_matches=groups["matched"]["added"],
                changed_choices=0)
    require(totals["new"]==totals["new_main"]+totals["new_outside"],"Yeni öneri kapsamı")
    save(out/"kontroller.json",dict(checks=checks,main=addresses(main),outside=addresses(outside),
         protected=addresses(protected),new=addresses(new),old_reverse=addresses(reverse),
         second_lost=addresses([r for r in main if r["signal"]==THIRD and r["reference"]==SECOND]),
         conflicts=addresses([r for r in records if r["conflict"]]),applied=False,labels_changed=False))
    return dict(phase="P517",source_run=RUN.name,checks=checks,totals=totals,groups=groups,metrics=metrics,
                agent_draft=True,applied=False,production_changed=False,training_applied=False,
                calibration_applied=False,sealed_test_used=False,independent_evaluation=False,
                model_scored=False,labels_changed=False)
