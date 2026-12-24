"""Kapanmış önerileri P518 yerel sonucu ve özgün kaynak yollarıyla karşılaştır."""
from collections import Counter
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p511_bulunma_iyelik.olcum import export
from .bag import MODES,SECOND,THIRD
from .hazirla import RUN,BASE,PREV,read,require,table
from .dosya import save

LISTS=("cases","direct","rivals","genitive","predicate_keys","skipped")
COLS=("address","raw","group","context","previous","local","edge","joint","effect","person",
      "boundary","link","head","verb","offset","old_verb","old_offset","skipped","predicate_keys",
      "subject","agreed","nominal","direct","lead","commas","stop","closed","inner","names","quantity",
      "object_hint","dative","embedded","reason","guarded","cases","rivals","genitive","pronoun","event",
      "adv","kind","reference","gold","selector","choice","retained_choice","document","drop")
KEEP=("address","raw","panel","previous","person","reference","effect","joint","gold",
      "selector","choice","retained_choice","document","drop","context")


def classify(r):
    path=r["joint"]
    if r["group"]=="kişi":
        return "kişi korundu" if r["previous"]==r["person"] else "kişi kaybı"
    if not path:
        if r["local"]:
            return "öneri geri çekildi"
        return "çelişki sürüyor" if r["group"]=="çelişki" else "ertelendi"
    if path!=r["gold"]:
        return "kaynakla farklı"
    return "zarf uyumu" if path==r["adv"] else "tam ad yolu"


def measure(xs,field):
    active=[r for r in xs if r[field]]
    same=[r for r in active if r[field]==r["gold"]]
    bad=[r for r in active if r[field]!=r["gold"]]
    lost=sum(r["group"]=="kişi" and r[field]==r["adv"] for r in active)
    held=sum(r["group"]=="zarf" for r in same)
    return dict(n=len(xs),proposed=len(active),right=len(same),wrong=len(bad),silent=len(xs)-len(active),
        fixed=sum(r["group"]=="çelişki" for r in same),
        nominal_right=sum(r[field]!=r["adv"] for r in same),
        exception_exact=sum(r["group"]=="eşitlik" for r in same),
        exception_held=sum(r["group"]=="eşitlik" and not r[field] for r in xs),
        adverbs_kept=held,adverbs_lost=sum(r["group"]=="zarf" for r in xs)-held,
        wins_kept=sum(r["group"]=="kişi" for r in xs)-lost,wins_lost=lost,
        new_right=sum(r["group"]=="kalan" for r in same),new_wrong=sum(r["group"]=="kalan" for r in bad),
        prior_risk=sum(r["selector"]=="match" for r in bad),
        second_risk=sum(r["reference"]==SECOND for r in bad))


def summarize(out,checks,tick):
    traces={t["address"]:t for t in stream(out/"izler.jsonl.gz")}
    old={r["address"]:r for r in table(RUN/"ana_2339.tsv")}
    src={r["address"]:r for r in table(BASE/"kisiler.tsv") if r["source"]}
    require(src.keys()==traces.keys() and old.keys()=={a for a,t in traces.items() if t["panel"]},"P518 paneli")
    focus_ids={r["adres"] for r in table(PREV/"acik_13.tsv")}
    adv_ids=set(read(PREV/"kosu_incelemesi.json")["local_agreements"])
    require(not focus_ids & adv_ids and focus_ids|adv_ids<=old.keys(),"Odak ve koruma adresleri")
    tick("Kaynak anahtarları, yerel karşılaştırma ve eski seçimler")
    main=[]
    kept=[]
    for a,t in traces.items():
        b=src[a]
        require(t["raw"]==b["raw"],a+" yazım")
        r={k:b[k] for k in ("reference","document","drop","gold","selector","choice","context")}
        r.update(t)
        r["retained_choice"]=b["choice"]
        if t["panel"]:
            h=old[a]
            require(h["previous"]==t["previous"] and h["gold"]==b["gold"] and h["adv"]==t["adv"] and
                    t["local"]==(h["adv"] if h["local"]=="True" else ""),a+" yerel temel")
            if a in focus_ids:
                group="çelişki" if h["group"]=="çelişki" else "eşitlik"
            elif a in adv_ids:
                group="zarf"
            else:
                group="kişi" if h["group"]=="uyum" else "kalan"
            r.update(group=group,kind=h["kind"],old_verb=h["verb"],old_offset=h["offset"])
            r["effect"]=classify(r)
            for k in LISTS:
                r[k]=key(r[k])
            main.append(r)
        else:
            require(t["person"]==t["previous"],a+" panel dışı")
            r.update(joint="",effect="kapsam dışı, korundu")
        if t["previous"] and b["support"]=="eş çift" and t["previous"]==b["reference"]:
            kept.append(r)
    def group(*tags):
        return [r for r in main if r["group"] in tags]
    def addresses(rows):
        return [r["address"] for r in rows]
    focus=group("çelişki","eşitlik")
    advs=group("zarf")
    wins=group("kişi")
    rest=group("kalan")
    clean=[r for r in main if not r["drop"]]
    matched={a for a,b in src.items() if b["selector"]=="match"}
    eligible={a for a,b in src.items() if b["support"]=="eş çift"}
    require(set(addresses(kept))=={r["address"] for r in table(RUN/"koruma_1834.tsv")} and
            set(addresses(kept))&old.keys()==set(addresses(wins)) and
            all(src[a]["choice"]==src[a]["gold"] for a in matched),"Eski korumalar")
    totals=dict(traced=len(traces),paired=len(eligible),main=len(main),clean=len(clean),focus=len(focus),
        conflicts=len(group("çelişki")),exception=len(group("eşitlik")),focus_docs=len({r["document"] for r in focus}),
        adverbs=len(advs),wins=len(wins),remainder=len(rest),protected=len(kept),matched=len(matched),
        main_matched=len(matched&old.keys()),excluded=read(out/"girdiler.json")["excluded"])
    require(totals==read(out.parents[1]/"hedefler.json")["expected"],"Grup sayıları")
    tick("Öbek ve yüklem katkısı, 2.173 karşılaştırma ve koruma kayıpları")
    groups={name:{m:measure(xs,m) for m in MODES} for name,xs in (("main",main),("focus",focus),
            ("clean",clean),("adverbs",advs),("wins",wins),("remainder",rest))}
    changes=[r for r in main if r["local"]!=r["joint"]]
    lost=[r for r in kept if r["previous"]!=r["person"]]
    joint=groups["main"]["joint"]
    require(len(lost)==joint["wins_lost"] and all(r["joint"]==r["adv"] for r in lost),"Kişi değişimi")
    totals.update(fixed=joint["fixed"],exception_exact=joint["exception_exact"],exception_held=joint["exception_held"],
        protected_kept=len(kept)-len(lost),protected_lost=len(lost),adverbs_kept=joint["adverbs_kept"],
        changes=len(changes),new_right=joint["new_right"],new_wrong=joint["new_wrong"],
        match_risk=joint["prior_risk"],changed_choices=0)
    for name,xs in (("odak_13",focus),("zarf_41",advs),("uyum_112",wins),("kalan_2173",rest),
                    ("ana_2339",main),("degisimler",changes)):
        export(out/(name+".tsv"),xs,COLS)
    export(out/"koruma_1834.tsv",kept,KEEP)
    save(out/"kontroller.json",dict(checks=checks,focus=addresses(focus),adverbs=addresses(advs),
        wins=addresses(wins),protected=addresses(kept),lost=addresses(lost),changes=addresses(changes),
        wrong=addresses([r for r in main if r["joint"] and r["joint"]!=r["gold"]]),
        adverb_losses=addresses([r for r in advs if r["joint"]!=r["gold"]]),applied=False,labels_changed=False))
    return dict(phase="P519",source_run=RUN.name,checks=checks,totals=totals,groups=groups,
        reasons=Counter(r["reason"] for r in main),heads=Counter(r["head"] for r in main),
        agent_draft=True,applied=False,production_changed=False,training_applied=False,calibration_applied=False,
        sealed_test_used=False,independent_evaluation=False,model_scored=False,labels_changed=False)
