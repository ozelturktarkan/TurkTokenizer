"""Kapalı ipuçlarını P435 ile karşılaştır. Kişi kararı fiziksel yol seçimi değildir."""
from collections import Counter
from hashlib import sha256
from itertools import groupby
from experiments.p435_train_aday_denetimi.kanit import ABSENT,PRESENT,classify,proposal
from experiments.p508_train_lik_aktarimi.bag import context,block
from experiments.p510_kok_siniri_cekim.bag import fold,key,unpack
from experiments.p511_bulunma_iyelik.olcum import export
from .bag import SECOND,THIRD,PERSONS,singular,scope,paired
from .dosya import save,atomic
from .hazirla import HERE,BASE,RUN,LEDGER,CACHE,read,require,table
from .izler import stream,fingerprint

VALID=PRESENT|ABSENT
FIELDS=("proximity","previous","signal","person")
COLS=("address","raw","reference","status","support","scope","case","drop","proximity",
      "previous","signal","person","source","conflict","attachment","old_reason","old_proof",
      "reason","proof","selector","choice","gold","pairs","document","context")
EMPTY={k:"" for k in (*FIELDS,"source","conflict","attachment","old_reason","old_proof","reason","proof")}


def batches():
    for sid,rows in groupby(stream(LEDGER),lambda r:r["address"].rsplit("/",1)[0]):
        batch=list(rows)
        yield sid,batch,tuple(fold(r["raw"]) for r in batch)


def exclusions(held):
    ban=dict(address=set(held),sentence=set(),signature=set(),window=set())
    for _,batch,words in batches():
        for i,r in enumerate(batch):
            if r["address"] in held:
                ban["signature"].add(r["signature"])
                ban["sentence"].add(words)
                ban["window"].add(context(words,i))
    return ban


def support(status,gold,targets,all_pairs):
    if status not in VALID:
        return "sınır veya etiket"
    if status in ABSENT:
        return "kaynak yolu eksik"
    if any(gold in p for p in targets):
        return "eş çift"
    if any(gold in p for p in all_pairs):
        return "zincir kapsam dışı"
    return "başka yol" if targets else "çift yok"


def matrix(rows,field):
    result={}
    for who,other in ((SECOND,THIRD),(THIRD,SECOND)):
        c=Counter(r[field] for r in rows if r["reference"]==who)
        n=sum(c.values())
        require(n==c[who]+c[other]+c[""],"Beklenmeyen kişi")
        result[who]=dict(n=n,second=c[SECOND],third=c[THIRD],abstain=c[""],
                         decided=n-c[""],correct=c[who],wrong=c[other])
    return result


def group(rows):
    return {field:matrix(rows,field) for field in FIELDS}


def risk(r):
    return r["reference"]==SECOND and r["person"]==THIRD


def summarize(out,checks,tick):
    expected=read(HERE/"hedefler.json")
    held=expected["samples"]
    inv=expected["expected"]
    old={r["address"]:r for r in table(BASE/"konumlar_807.tsv")}
    inputs=read(out/"girdiler.json")
    targets=inputs["pairs"]
    traces={r["address"]:r for r in stream(out/"izler.jsonl.gz")}
    require(len(traces)==inputs["traced"] and not traces.keys() & held.keys(),"İz ve dışlama")
    cache={r["raw"]:r["keys"] for r in stream(CACHE) if r["complete"]}
    variants={raw:paired(keys) for raw,keys in cache.items()}
    actual={w:[list(p) for p in ps if scope(p[0])] for w,ps in variants.items()}
    require({w:ps for w,ps in actual.items() if ps}==targets,"Özgün kişi çiftleri")
    tick("Ortak cümle ve üçer sözcüklük bağlamların denetimi")
    ban=exclusions(held)
    seen_sig,seen_words=set(),set()
    statuses,selectors,drops=Counter(),Counter(),Counter()
    outside=Counter()
    coverage={p:Counter() for p in PERSONS}
    coverage_by_status={p:Counter() for p in PERSONS}
    rows=[]
    checked={}
    order=sha256()
    choices=correct=comparable=paired_positions=0
    for n,(sid,batch,words) in enumerate(batches(),1):
        original=[r["raw"] for r in batch]
        fingerprint(order,sid,original)
        if n%6000==0:
            tick(f"Kaynakla karşılaştırma · {n}/{inv['sentences']} TRAIN cümlesi")
        for i,r in enumerate(batch):
            a,w,status=r["address"],r["raw"],r["status"]
            require(a==f"{sid}/{i}",a)
            gold,choice,sel=r["gold_key"],r["proposal_key"],r["selector"]
            statuses[status]+=1
            if sel is not None:
                selectors[sel]+=1
            if status in VALID:
                keys=cache[w]
                require(r["complete"] and len(keys)==r["candidates"] and classify(gold,keys,True)==status
                        and (not choice or choice in keys) and (sel is None or proposal(status,choice,gold)==sel),a)
            if a in held:
                prev=old[a]
                require(status in VALID and w==prev["raw"] and gold==prev["gold"]
                        and (choice or "")==prev["choice"] and (sel or "")==prev["selector"],a+" P510")
                checked[a]=w
                continue
            outside[status]+=1
            comparable+=int(status in VALID)
            choices+=int(sel is not None)
            correct+=int(sel=="match")
            reason=block(a,r["group"],r["signature"],words,i,ban)
            if status in VALID and not reason:
                left,right=(r["signature"],r["slot"]),(words,i)
                if left in seen_sig or right in seen_words:
                    reason="tekrar"
                seen_sig.add(left)
                seen_words.add(right)
            if status in VALID:
                drops[reason or "kalan"]+=1
            ps=targets.get(w,[])
            trace=traces.pop(a,None)
            require(bool(trace)==bool(ps) and (not trace or trace["raw"]==w),a+" iz")
            if trace:
                require(trace["signal"] in ("",THIRD) and trace["person"] in ("",*PERSONS)
                        and (not trace["previous"] or trace["person"]==trace["previous"])
                        and (trace["source"]!="ek bağlam" or
                             (not trace["previous"] and trace["signal"]==trace["person"]==THIRD)),a+" yön")
                paired_positions+=int(status in VALID)
            who=singular(gold)
            if not trace and not who:
                continue
            kind=support(status,gold,ps,variants.get(w,()))
            if who:
                coverage[who][kind]+=1
                coverage_by_status[who][status]+=1
            if not trace and who!=SECOND:
                continue
            level=scope(gold)
            case=unpack(gold)[2][-1][0] if level else ""
            window=original[max(0,i-5):i]+["["+w+"]"]+original[i+1:i+13]
            detail=dict(address=a,raw=w,reference=who,status=status,support=kind,scope=level,
                        case=case,drop=reason,selector=sel or "",choice=choice or "",gold=gold or "",
                        pairs=key(ps),document=r["document"],context=" ".join(window))
            detail.update(trace or EMPTY)
            rows.append(detail)
    require(not traces and checked==held and n==inv["sentences"] and order.hexdigest()==inputs["order"],
            "TRAIN ve P435 sırası")
    require(sum(statuses.values())==inv["tokens"] and sum(selectors.values())==inv["proposals"]
            and selectors["match"]==inv["correct"] and choices==inv["proposals"]-89
            and correct==inv["correct"]-inv["correct_old"] and sum(drops.values())==comparable
            ==inv["comparable"]-len(held),"TRAIN paydaları")
    tick("İkinci tekil riskleri ve önceki önerilerin karşılaştırması")
    main=[r for r in rows if r["support"]=="eş çift"]
    clean=[r for r in main if not r["drop"]]
    second=[r for r in rows if r["reference"]==SECOND]
    errors=[r for r in second if risk(r)]
    new=[r for r in rows if r["source"]=="ek bağlam"]
    correct_pairs=[r for r in main if r["selector"]=="match"]
    groups={"all":group(main),"clean":group(clean),"protected":group(correct_pairs)}
    for field in ("scope","case"):
        groups[field]={v:group([r for r in main if r[field]==v]) for v in sorted({r[field] for r in main})}
    groups["extra"]={v:matrix([r for r in main if r["source"]=="ek bağlam" and r["reason"]==v],"person")
                     for v in sorted({r["reason"] for r in new})}
    for name,items in (("kisiler",rows),("ikinci_tekil",second),("ikinci_ucuncu",errors),("ek_ipuclari",new)):
        export(out/(name+".tsv"),items,COLS)
    for src,dest in (("kisi_231.tsv","karsilastirma_231.tsv"),("koruma_69.tsv","koruma_69.tsv")):
        atomic(out/dest,(RUN/src).read_bytes())
    def by_support(items):
        return dict(Counter(r["support"] for r in items))
    counts=dict(status=statuses,outside=outside,selectors=selectors,filter=drops,reference=coverage,
                reference_by_status=coverage_by_status,risks=by_support(errors),extra=by_support(new),
                traces=by_support([r for r in rows if r["source"]]),
                no_pair=comparable-paired_positions,paired=paired_positions)
    save(out/"kapsam.json",counts)
    tested=groups["all"]["person"]
    losses=[r["address"] for r in correct_pairs if r["person"] and r["person"]!=r["reference"]]
    added=[r for r in main if r["source"]=="ek bağlam"]
    totals=dict(tokens=sum(statuses.values()),excluded=len(held),positions=sum(outside.values()),
                comparable=comparable,paired=paired_positions,main=len(main),clean=len(clean),
                traced=inputs["traced"],second=tested[SECOND]["n"],third=tested[THIRD]["n"],
                second_to_third=tested[SECOND]["third"],third_to_second=tested[THIRD]["second"],
                extra=len(added),extra_wrong=sum(map(risk,added)),risk_outside=len(errors)-tested[SECOND]["third"],
                blocked=sum(bool(r["signal"]) and not r["previous"] and not r["person"] for r in main),
                conflicts=sum(bool(r["conflict"]) for r in main),proposals=choices,correct=correct,
                protected_pairs=len(correct_pairs),protected_conflicts=len(losses),changed_choices=0)
    save(out/"kontroller.json",dict(checks=checks,excluded=checked,protected_conflicts=losses,
        pending=[r["address"] for r in table(RUN/"erteleme_12.tsv") if not r["person"]],
        second_to_third=[r["address"] for r in main if risk(r)],
        added_risks=[r["address"] for r in added if risk(r)],applied=False,labels_changed=False))
    return dict(phase="P514",source_run=RUN.name,checks=checks,totals=totals,groups=groups,coverage=counts,
        agent_draft=True,applied=False,production_changed=False,training_applied=False,calibration_applied=False,
        sealed_test_used=False,independent_evaluation=False,model_scored=False,labels_changed=False)
