"""Kapanan izlerin adres, anahtar ve daha önceki kök bilgisiyle karşılaştırılması."""
import csv
from collections import Counter,defaultdict
from itertools import groupby
import json
from experiments.p435_train_aday_denetimi.kanit import classify,proposal
from .hazirla import HERE,RUN,CARDS,EARLY,LEDGER,NOVEL,read,table,require
from .izler import lines
from .dosya import save
from .bag import key,stem,fold,VALID,PRESENT,context,block,effects,unseen,opportunity


def batches():
    for sid,rows in groupby(lines(LEDGER),lambda r:r["address"].rsplit("/",1)[0]):
        batch=list(rows)
        yield sid,batch,tuple(fold(r["raw"]) for r in batch)


def masks(queries,samples):
    before=read(RUN/"kontroller.json")
    special={k:set(before[k]) for k in ("typed","excluded","contrast")}
    for label,name in (("spelling","kontrol_yazim"),("gap","kontrol_aday_eksigi")):
        special[label]={r["position"] for r in read(CARDS/(name+".json"))["rows"]}
    reserve=set().union(*special.values())
    cards=set()
    with (CARDS/"kontrol_disi.jsonl").open(encoding="utf-8-sig") as f:
        for card in map(json.loads,f):
            cards.update(card["positions"])
    ban=dict(address=set(samples),sentence=set(),signature=set(),window=set())
    roots={fold(r["root"]) for r in table(RUN/"konumlar_91.tsv")}
    oldforms=read(RUN/"girdiler.json")["forms"]
    bases={stem(k) for v in oldforms.values() for k in v["routes"]}
    verbs={fold(v["stem"]) for v in read(EARLY)["verbs"]}
    review=roots|bases|set(queries)|verbs
    found=set()
    history=reserve|cards|set(samples)
    for _,batch,words in batches():
        for i,r in enumerate(batch):
            a=r["address"]
            if a in history:
                found.add(a)
                if r["gold_key"]:
                    review.add(stem(r["gold_key"]))
                if r["proposal_key"]:
                    review.add(stem(r["proposal_key"]))
            if a in samples:
                require(samples[a]==r["raw"],a)
                ban["signature"].add(r["signature"])
                ban["sentence"].add(words)
                ban["window"].add(context(words,i))
    require(set(samples)<=found and len(ban["address"])==91,"P507 adresleri")
    note=dict(roots_91=sorted(roots),candidate_bases=sorted(bases),review=sorted(review),
              cards=len(cards),matched_cards=len(cards&found),reserve=len(reserve),
              unmatched=sorted(history-found),windows=len(ban["window"]),sentences=len(ban["sentence"]),
              groups={k:sorted(v) for k,v in special.items()})
    return ban,roots,review,special,reserve,note


def safe(x):
    if x is None:
        return ""
    s=str(x).replace("\n"," ").replace("\r"," ").replace("\t"," ")
    return "'"+s if s.lstrip().startswith(("=","+","-","@")) else s


def writer(fp,cols):
    dst=csv.writer(fp,delimiter="\t",lineterminator="\n")
    dst.writerow(cols)
    def emit(values):
        require(len(values)==len(cols),"TSV alan sayısı")
        dst.writerow([safe(v) for v in values])
    return emit


class Group:
    def __init__(self):
        self.counts=Counter()
        self.roots=defaultdict(set)

    def add(self,root,flags):
        self.counts["n"]+=1
        self.roots["n"].add(root)
        for k,v in flags.items():
            if v:
                self.counts[k]+=int(v)
                if k in ("opportunity","soft","supported","aligned","added_hit","rival","missing_shape",
                         "new_pair_supported","new_pair_aligned","new_pair_added_hit","uncovered"):
                    self.roots[k].add(root)

    def summary(self):
        return dict(self.counts,roots={k:len(v) for k,v in self.roots.items()})


GROUPS=("all","present","absent","correct","different","outside91","fresh","fresh_correct",
        "inner_unseen","joint","opportunity","fresh_opportunity","reserved")
ROOT_FLAGS=("n","opportunity","soft","supported","aligned","added_hit","chosen_hit","correct",
            "rival","from_choice","uncovered","missing_shape","new_pair_aligned","new_pair_added_hit")
DETAIL=("address","raw","document","scope","role","root","status","selector","gold","choice",
        "outside91","fresh","inner_unseen","opportunity","soft","supported","aligned","native_hit",
        "prior_hit","added_hit","chosen_hit","other_only","existing_only","rival","rival_count",
        "from_choice","rewrite_risk","mixed","uncovered","unqueried","blocked","missing_shape","new_pair_aligned",
        "tdk_supported","p21_supported","tdk_aligned","p21_aligned","views","missing_lemmas")
RIVALS=("address","raw","root","correct","source","selected_origin","original","new_view","gold","tier")
DROPPED=("address","raw","status","selector","reason","first")


def detail(emit,rival,r,info,flags,scope,root):
    gold,choice=r["gold_key"],r["proposal_key"]
    first=[r["address"],r["raw"],r["document"],scope,r["role"],root,r["status"],r["selector"],gold,choice]
    edges=set()
    native=set(info["keys"])|{v for _,v in info["prior"]}
    missing=set()
    for t in info["traces"]:
        if t["view"]:
            edge=(t["source"],t["original"],t["view"])
            if (edge not in edges and flags["correct"] and t["view"] not in native
                    and t["view"]!=gold and scope=="ana"):
                rival([r["address"],r["raw"],root,True,t["source"],choice==t["original"],
                       t["original"],t["view"],gold,t["tier"]])
            edges.add(edge)
        elif t["lemma"] and not t["ids"]:
            missing.add(t["lemma"])
    emit(first+[flags[k] for k in DETAIL[len(first):-2]]+[key(sorted(edges)),key(sorted(missing))])


def summarize(out,checks,tick):
    inv=read(HERE/"preparation.json")["inventory"]
    samples=read(HERE/"hedefler.json")["samples"]
    meta=read(out/"girdiler.json")
    ban,known,review,special,reserve,note=masks(meta["queries"],samples)
    data={r["raw"]:r for r in lines(out/"izler.jsonl.gz")}
    require(len(data)==meta["parent"]==inv["parent"],"Kapanan izler")
    inner=iter(lines(NOVEL))
    groups={k:Group() for k in GROUPS}
    roots=defaultdict(Counter)
    base_counts,stats,sel,drops,drop_correct,controls=(Counter() for _ in range(6))
    owners,folded={},{}
    held={}
    with ((out/"konumlar.tsv").open("w",encoding="utf-8-sig",newline="") as df,
          (out/"rakipler.tsv").open("w",encoding="utf-8-sig",newline="") as rf,
          (out/"disarida.tsv").open("w",encoding="utf-8-sig",newline="") as ef):
        emit,rival,skip=writer(df,DETAIL),writer(rf,RIVALS),writer(ef,DROPPED)
        for n,(sid,batch,words) in enumerate(batches(),1):
            base_counts["sentences"]+=1
            if n%6000==0:
                tick(f"Ölçüm · {n}/{inv['sentences']} TRAIN cümlesi")
            for i,r in enumerate(batch):
                a,raw,status=r["address"],r["raw"],r["status"]
                gold,choice=r["gold_key"],r["proposal_key"]
                require(a==f"{sid}/{i}",a)
                stats[status]+=1
                old=None
                if r["selector"] is not None:
                    old=next(inner,None)
                    require(old and all(old[k]==r[k] for k in ("address","document","signature","raw","status",
                            "proposal_key","gold_key","selector")),a+" P436")
                    sel[r["selector"]]+=1
                reason=block(a,r["group"],r["signature"],words,i,ban)
                if a in samples:
                    held[a]=raw
                if status not in VALID:
                    if a in samples:
                        skip([a,raw,status,r["selector"],reason,""])
                    continue
                info=data[raw]
                keys=info["keys"]
                require(info["complete"] and r["complete"] and len(keys)==r["candidates"]
                        and classify(gold,keys,True)==status and (not choice or choice in keys)
                        and (old is None or proposal(status,choice,gold)==r["selector"]),a+" P435")
                base_counts["comparable"]+=1
                first=""
                if not reason:
                    one=(r["signature"],r["slot"])
                    two=(words,i)
                    first=owners.get(one) or folded.get(two,"")
                    owners.setdefault(one,a)
                    folded.setdefault(two,a)
                    if first:
                        reason="tekrar"
                if reason:
                    drops[reason]+=1
                    if r["selector"]=="match":
                        drop_correct[reason]+=1
                    skip([a,raw,status,r["selector"],reason,first])
                    continue
                root=stem(gold)
                fresh=root not in review
                novel=unseen(old)
                opp=opportunity(raw,gold)
                flags=effects(info,gold,choice,review)
                flags.update(outside91=root not in known,fresh=fresh,inner_unseen=novel,opportunity=opp)
                require(flags["retained"]==(status in PRESENT) and
                        flags["correct"]==(r["selector"]=="match"),a+" koruma")
                if a in reserve:
                    scope="kontrol"
                    groups["reserved"].add(root,flags)
                    for k,v in special.items():
                        if a in v:
                            controls[k]+=1
                else:
                    scope="ana"
                    for name,active in (("all",True),("present",flags["retained"]),("absent",not flags["retained"]),
                        ("correct",flags["correct"]),("different",r["selector"]=="different"),
                        ("outside91",root not in known),("fresh",fresh),("fresh_correct",fresh and flags["correct"]),
                        ("inner_unseen",novel),("joint",novel and fresh),("opportunity",opp),
                        ("fresh_opportunity",fresh and opp)):
                        if active:
                            groups[name].add(root,flags)
                    if flags["soft"] or opp:
                        bucket=roots[root]
                        bucket["n"]+=1
                        for k in ROOT_FLAGS[1:]:
                            bucket[k]+=int(flags[k])
                if flags["physical"] or opp or a in reserve:
                    detail(emit,rival,r,info,flags,scope,root)
                    base_counts["detail"]+=1
    expected=read(LEDGER.with_name("result.json"))["stats"]
    require(held==samples and stats==expected["all"] and sel==expected["proposals"] and next(inner,None) is None
            and base_counts["sentences"]==inv["sentences"] and base_counts["comparable"]==inv["comparable"],
            "TRAIN, P507 veya P436 kapsamı")
    with (out/"kokler.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        emit=writer(f,["root","outside91","fresh",*ROOT_FLAGS])
        for w,b in sorted(roots.items()):
            emit([w,w not in known,w not in review,*[b[k] for k in ROOT_FLAGS]])
    summaries={k:v.summary() for k,v in groups.items()}
    count=lambda k:groups[k].counts
    main,correct,control=count("all"),count("correct"),count("reserved")
    require(main["n"]+control["n"]+sum(drops.values())==inv["comparable"] and
            correct["n"]+control["correct"]+sum(drop_correct.values())==inv["correct"]
            and correct["retained"]==correct["n"] and main["retained"]==count("present")["n"]
            and main["aligned"]==main["added_hit"]+main["native_hit"]+main["prior_hit"],"Paydalar")
    totals=dict(tokens=sum(stats.values()),comparable=inv["comparable"],main=main["n"],reserve=control["n"],
                excluded=sum(drops.values()),addresses=len(held),correct=correct["n"],retained=correct["retained"],
                competitors=correct["rival"],direct=correct["from_choice"],details=base_counts["detail"],
                roots=len(roots),new_pairs=main["new_pair_aligned"],new_added=main["new_pair_added_hit"])
    save(out/"kontroller.json",dict(checks=checks,applied=False,held=held,history=note,by_group=controls,
         ledger=stats,choices=sel,drops=drops,drop_correct=drop_correct))
    return dict(phase="P508",source_run=RUN.name,checks=checks,totals=totals,groups=summaries,
                drops=drops,drop_correct=drop_correct,history_size=len(review),history_unmatched=len(note["unmatched"]),
                reference=dict(queries=len(meta["queries"]),typed=meta["typed"],p21=meta["p21_nouns"]),
                applied=False,agent_draft=True,independent_evaluation=False,production_changed=False,
                training_applied=False,calibration_applied=False,sealed_test_used=False)
