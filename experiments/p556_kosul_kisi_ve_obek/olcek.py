"""Kapanmış önerilerin kaynak yollarına göre kapsamını ve iki başlangıçtaki etkisini say."""
from collections import Counter,defaultdict
import json
from experiments.p545_p185_kabul_denetimi.incele import write_table
from .hazirla import PREV,RUN,LEDGER,NATURAL,table,stream,read,require
from .bag import FORMS,path,family

ARMS=("base","only","combined")
COHORTS=("önceki 22","diğer TRAIN")


def by(rows):
    return {w["address"]:w for w in rows}


def source_index(rows):
    wanted={addr for w in rows for addr in [w["address"],w["marker"],
            *(v["address"] for v in w["links"].values())] if addr}
    refs={}
    for v in stream(LEDGER):
        k=v["address"]
        if k in wanted:
            require(k not in refs,k+" kaynak tekrarı")
            refs[k]=v
    return refs


def link_status(v,refs):
    if not v:
        return "yok"
    ref=refs.get(v["address"])
    if not ref or ref["raw"]!=v["raw"] or not ref["gold_key"]:
        return "ölçülemedi"
    return "uyum" if ref["gold_key"] in v["keys"] else "uyuşmazlık"


def classify(w,ref):
    o=w["observation"]
    if w["issue"]:
        return w["issue"]
    if not o["complete"]:
        return "eksik arama"
    if not ref or not ref["eligible"] or w["raw"]!=ref["raw"] or not ref["gold_key"]:
        return "kaynak veya hiza yok"
    g=ref["gold_key"]
    if g not in o["keys"]:
        return "kaynak adayı yok"
    if any(g in (t["noun"],t["adj"])for t in o["trials"]):
        return "eş çift"
    if family(path(g))=="PART_DIK":
        return "karşı tür yok"
    return "çift dışı kaynak"


def decision(t,arm,start):
    if arm=="base":
        return t["base_n" if start=="NOUN" else "base_a"]
    return t[arm] or start


def score(trials,arm):
    # Altın yol hangi çifti puanlayacağımızı belirler. Öneriler daha önce kapandı.
    keep=fix=defer=0
    for t in trials:
        g=t["gold_type"]
        wrong="ADJ" if g=="NOUN" else "NOUN"
        a,b=decision(t,arm,g),decision(t,arm,wrong)
        keep+=int(a==g)
        fix+=int(b==g)
        defer+=int(a==g and b==wrong)
    n=len(trials)
    return dict(n=n,kept=keep,loss=n-keep,recovered=fix,deferred=defer,net=fix-(n-keep))


def materialize(rows,refs,known):
    entries=[]
    trials=[]
    for w in rows:
        addr=w["address"]
        ref=refs.get(addr)
        o=w["observation"] or {}
        sc=o.get("scope") or {}
        link=w["links"]
        status=classify(w,ref)
        gold=ref["gold_key"] if ref and ref["gold_key"] and w["raw"]==ref["raw"] else ""
        g=path(gold) if gold else None
        gold_family=family(g) if g else ""
        gold_person=g.tags[-1] if gold_family else ""
        mark=refs.get(w["marker"])
        base=dict(hit=w["hit"],address=addr,document=w["document"],spelling=w["spelling"],
            structure=w["structure"],marker=w["marker"],raw=w["raw"],
            cohort=COHORTS[0] if addr in known else COHORTS[1],
            status=status,role=ref["role"] if ref else "",source_status=ref["status"] if ref else "",
            source_family=gold_family,source_person=gold_person,source_type=g.end if g else "",
            marker_ok=bool(o.get("marked")),marker_path=bool(mark and mark["gold_key"] in o.get("marked",[])),
            families=" / ".join(o.get("families",[])),pair_count=len(o.get("trials",[])),
            persons=" / ".join(o.get("people",[])),edge=o.get("edge",""),origin=o.get("origin",""),
            local=link.get("local",{}).get("raw",""),local_ref=link_status(link.get("local"),refs),
            outer=link.get("outer",{}).get("raw",""),outer_ref=link_status(link.get("outer"),refs),
            outer_address=link.get("outer",{}).get("address",""),
            predicate_person=" / ".join(o.get("predicate_person",[])),uncertain=sc.get("uncertain",""),
            question=bool((o.get("question") or {}).get("linked")),context=w["context"],reference=gold)
        entries.append(base)
        for t in o.get("trials",[]):
            exact=status=="eş çift" and gold in (t["noun"],t["adj"])
            trials.append(dict(**base,**t,scored=exact,gold_type=g.end if exact else ""))
    return entries,trials


def breakdown(entries,matched):
    # Kişi, sınır ve yüklem uyumu kesişiminde aynı kişi için iki kaynak türünü de ara.
    groups=defaultdict(list)
    for t in matched:
        groups[t["cohort"],t["spelling"],t["person"],t["edge"],t["agreement"]].append(t)
    distributions=[dict(cohort=c,spelling=f,person=p,edge=b,agreement=a,
        n=len(g),noun=sum(w["gold_type"]=="NOUN" for w in g),adj=sum(w["gold_type"]=="ADJ" for w in g),
        documents=len({w["document"]for w in g}),outer=sum(bool(w["outer"])for w in g),
        compatible=sum(w["outer_ref"]=="uyum" for w in g))for (c,f,p,b,a),g in sorted(groups.items())]
    opposite=[]
    for c in (*COHORTS,"tümü"):
        selected=[t for t in matched if c=="tümü" or t["cohort"]==c]
        for f in ("tümü",*FORMS):
            part=[t for t in selected if f=="tümü" or t["spelling"]==f]
            for person in sorted({t["person"] for t in part}):
                g=[t for t in part if t["person"]==person]
                n=[t["address"] for t in g if t["gold_type"]=="NOUN"]
                a=[t["address"] for t in g if t["gold_type"]=="ADJ"]
                opposite.append(dict(cohort=c,spelling=f,person=person,noun=len(n),adj=len(a),
                    mixed=bool(n and a),noun_addresses=n,adj_addresses=a))
    arms=[]
    for cohort in COHORTS:
        for f in ("tümü",*FORMS):
            g=[t for t in matched if t["cohort"]==cohort and (f=="tümü" or t["spelling"]==f)]
            for arm in ARMS:
                arms.append(dict(cohort=cohort,spelling=f,arm=arm,**score(g,arm)))
    forms={}
    for f in FORMS:
        part=[v for v in entries if v["spelling"]==f]
        new=[v for v in part if v["cohort"]==COHORTS[1]]
        forms[f]=dict(hits=len(part),with_pair=sum(w["pair_count"]>0 for w in part),
            matched=sum(w["status"]=="eş çift"for w in part),new=sum(w["status"]=="eş çift"for w in new),
            other_action=sum(w["source_family"] in ("PART_FUT","VN_MA")for w in part),
            missing=sum(w["status"]=="kaynak adayı yok"for w in part),outer=sum(bool(w["outer"])for w in part),
            compatible=sum(w["outer_ref"]=="uyum"for w in part))
    return forms,distributions,opposite,arms


def preservation(rows,matched,known):
    raw={w["address"]:w for w in rows if w["address"]}
    control=by(table(RUN/"kontrol_146.tsv"))
    history=by(table(RUN/"tur_18.tsv"))
    previous=read(RUN/"oneriler.json")
    original={**previous["train"],**previous["added"],NATURAL:previous["probes"][NATURAL]}
    chosen=by(matched)
    checks=[]
    for k,ref in known.items():
        require(k in raw and k in chosen and chosen[k]["reference"]==ref["reference_key"],k+" doğal koşul hizası")
        t=chosen[k]
        old=original[k]
        o=raw[k]["observation"]
        g=t["gold_type"]
        expect=ref["reference_key"]
        if k==NATURAL:
            first=old["adj"]
            prior=old["selected"]
        else:
            first=old["first"]
            prior=old["selected"]
        require(first in (t["noun"],t["adj"]) and prior==expect,k+" kayıtlı giriş")
        initial=path(first).end
        def pick(arm,start):
            return t["noun"] if decision(t,arm,start)=="NOUN" else t["adj"]
        p=pick("base",initial)
        final=pick("combined",initial)
        historic=history.get(k)
        restored=bool(historic and historic["retry"]==expect)
        after=pick("combined",path(historic["later"]).end) if historic else ""
        checks.append(dict(address=k,phrase=ref["phrase"],reference=expect,first=first,
            previous=prior,baseline=p,combined=final,person_only=pick("only",initial),
            same_link=o["scope"]==old["scope"],same_baseline=p==prior,kept=final==expect,
            restored=restored,historical_after=after,restored_kept=restored and after==expect,
            control=k in control,edge=t["edge"],predicate=t["outer"],reason=t["why"]))
    return checks


def calculate(out):
    inv=read(out/"tarama.json")
    rows=inv["rows"]
    known=by(table(PREV/"kisi_ve_tur_22.tsv"))
    refs=source_index(rows)
    entries,trials=materialize(rows,refs,known)
    matched=[w for w in trials if w["scored"]]
    require(len(by(matched))==len(matched)==sum(w["status"]=="eş çift" for w in entries),"Bir kaynak bir kez")
    forms,distribution,opposite,arms=breakdown(entries,matched)
    checks=preservation(rows,matched,known)
    source_groups=Counter((w["cohort"],w["spelling"],w["source_family"] or "diğer",w["source_person"],
                w["source_type"],w["edge"],w["outer_ref"],w["status"])for w in entries)
    inventory=[dict(cohort=c,spelling=f,family=fam,person=person,source_type=end,edge=edge,
             outer_ref=link,status=status,n=n) for (c,f,fam,person,end,edge,link,status),n in sorted(source_groups.items())]
    for name,values in (("gecisler",entries),("ciftler",trials),("koruma_22",checks),
                        ("dagilim",distribution),("kaynak_dagilimi",inventory),("karsit_tur",opposite),("kollar",arms)):
        require(values,name+" boş")
        write_table(out/(name+".tsv"),values,list(values[0]))
    return dict(**inv["summary"],forms=forms,status=dict(Counter(w["status"]for w in entries)),
        pair_trials=len(trials),matched=len(matched),additional=len(matched)-len(known),
        distinct_documents=len({w["document"]for w in matched}),
        mixed=[v["person"]for v in opposite if v["cohort"]==COHORTS[1] and v["spelling"]=="tümü" and v["mixed"]],
        comparison=[w for w in arms if w["spelling"]=="tümü"],
        preserved=sum(w["kept"]for w in checks),same_links=sum(w["same_link"]for w in checks),
        baseline=sum(w["same_baseline"]for w in checks),retained=sum(w["restored_kept"]for w in checks),
        changed=[w["address"]for w in checks if not w["kept"]],restored_loss=[w["address"]for w in checks
        if w["restored"] and not w["restored_kept"]],control_loss=[w["address"]for w in checks
        if w["control"] and not w["kept"]])
