"""Yalnız iki kol kapandıktan sonra kontrol kimlikleri ve etiketlerle ölçüm."""
import gzip
import json
import math
from collections import Counter,defaultdict
from time import perf_counter_ns
from .dosya import read,save,table,stream,export,require,digest
from .hazirla import HERE,RUN,ROLES,ARMS,A1,NATIVE,ARCH,P541,BASE
from .ozellik import family,structure,Scorer
from .veri import labels,check_block,examples


def choice(keys,values):
    require(len(keys)==len(values)>0 and all(math.isfinite(t) for t in values),"Puan dizisi")
    return min(range(len(keys)),key=lambda j:(-values[j],keys[j]))


def nll(scores,target):
    peak=max(scores)
    return peak+math.log(sum(math.exp(s-peak) for s in scores))-scores[target]


def change(a,b):
    return "gain" if b and not a else "lost" if a and not b else "both_hit" if a else "both_miss"


def group_stats(scope,rows):
    n=len(rows)
    counts=Counter(z["transition"] for z in rows)
    a=sum(v["hit_A"] for v in rows)
    b=sum(v["hit_B"] for v in rows)
    require(b-a==counts["gain"]-counts["lost"],scope)
    def mean(key):
        return sum(v[key] for v in rows)/n if n else None
    delta=Counter()
    for z in rows:
        delta[z["document"]]+=z["hit_B"]-z["hit_A"]
    return dict(scope=scope,n=n,documents=len(delta),a=a,b=b,net=b-a,
                gain=counts["gain"],lost=counts["lost"],both_hit=counts["both_hit"],
                both_miss=counts["both_miss"],changed=sum(z["A"]!=z["B"] for z in rows),
                doc_gain=sum(v>0 for v in delta.values()),doc_loss=sum(v<0 for v in delta.values()),
                nll_A=mean("nll_A"),nll_B=mean("nll_B"),us_A=mean("us_A"),us_B=mean("us_B"))


def scopes(row):
    role=row["role"]
    yield role
    if row["aligned"]:
        yield role+"/hizalı"
        if row["distinct"]:
            yield role+"/iki işaret"
            yield role+"/"+row["family"]
        if not row["family"]:
            yield role+"/işaretsiz"
        if row["new_surface"]:
            yield role+"/yeni yazım"
        if row["new_root"]:
            yield role+"/yeni kök"
    else:
        yield role+"/tek çekirdek"
    if row["old_change"]:
        yield "panel/çok aday"
        if row["old_change"] in ("lost","gain"):
            yield "panel/100"
            yield "panel/"+row["old_change"]
            yield "panel/işaretli" if row["distinct"] else "panel/işaretsiz"
            yield role+"/kontrol"


def evaluate(out,tag,checks,tick):
    import numpy as np
    from path_ranker_p21 import features
    models={k:Scorer(out/k,tag) for k in ARMS}
    require(models["A"].model_id!=models["B"].model_id,"A3 kimlikleri")
    old={z["address"]:z for z in table(P541/"secici_908.tsv")}
    prior={z["address"]:z for z in table(HERE/"kontrol_100.tsv")+table(HERE/"diger_808.tsv")}
    require(old.keys()==prior.keys() and len(old)==908,"P541 kontrol adresleri")
    reference=np.load(BASE/"inner-weights.npy",allow_pickle=False)
    require(reference.shape==models["A"].w.shape and np.isfinite(reference).all(),"P21 iç model")
    archived={v["address"]:v for v in stream(ARCH/"bicimler.jsonl.gz")}
    lab=labels(NATIVE/"training-labels.npz")
    results=defaultdict(list)
    docs=defaultdict(list)
    matched={}
    differences=0
    n=0
    with gzip.open(out/"kararlar.tsv.gz","wt",encoding="utf-8",newline="",compresslevel=3) as fp:
        import csv
        writer=None
        for idx,offset,addr,role,words,i,keys,v in examples(False):
            check_block(lab,idx,offset,keys,v["gold_key"],1)
            status=archived[addr]
            require(status["document"]==v["document"] and status["role"]==role and
                    not status["overlap"],addr+" değerlendirme rolü")
            gold=v["gold_key"]
            target=keys.index(gold)
            flag=family(words[i])
            varied=bool(flag and len({structure(key) for key in keys})>1)
            aligned=v["label_origin"]=="EXACT_WORD"
            prev=prior.get(addr)
            if prev:
                require(prev["role"]==role and prev["metadata"]=="1" and old[addr]["gold"]==gold
                        and prev["raw"]==words[i] and len(keys)==int(prev["candidates"]) and
                        old[addr]["prior"] in keys,addr+" kontrol hizası")
            row=dict(address=addr,document=v["document"],role=role,raw=words[i],gold=gold,
                     family=flag,distinct=int(varied),aligned=int(aligned),
                     new_surface=int(status["surface"]=="new" and status["comparable"]),
                     new_root=int(status["surface"]=="new" and status["comparable"] and
                                  not status["reference"]["lemma"] and not status["pool"]["lemma"]
                                  and status["lexicon"]=="typed"),
                     old_change=prev["change"] if prev else "")
            for k in (ARMS if n%2==0 else ARMS[::-1]):
                start=perf_counter_ns()
                scores=models[k].score(words,i,keys).total
                row["us_"+k]=(perf_counter_ns()-start)/1000
                pred=choice(keys,scores)
                row[k]=keys[pred]
                row["hit_"+k]=int(pred==target)
                row["nll_"+k]=nll(scores,target)
            row["transition"]=change(row["hit_A"],row["hit_B"])
            before=tuple(float(reference[features(words,i,{"key":key},"split")].sum()) for key in keys)
            row["inner"]=keys[choice(keys,before)]
            differences+=int(row["inner"]!=row["A"])
            if writer is None:
                writer=csv.DictWriter(fp,fieldnames=list(row),delimiter="\t",lineterminator="\n")
                writer.writeheader()
            writer.writerow(row)
            for scope in scopes(row):
                results[scope].append(row)
            docs[role,row["document"]].append(row)
            if prev:
                require(addr not in matched,addr)
                matched[addr]=row
            n+=1
            if n%5000==0 or n==20927:
                tick(f"A3 değerlendirmesi · {n}/20927 örnek")
    panel=[]
    for addr,v in prior.items():
        row=matched.get(addr)
        if row is None:
            # Tek anahtarda sıralama yok. Doğru diye otomatik sayılmaz.
            require(v["metadata"]=="0" and v["candidates"]=="1" and v["change"]=="both_hit"
                    and archived[addr]["role"]==v["role"],addr+" tek aday")
        panel.append(dict(**v,prior=old[addr]["prior"],ek41=old[addr]["ek41"],gold=old[addr]["gold"],
                          A=row["A"] if row else "",B=row["B"] if row else "",
                          transition=row["transition"] if row else "single_unscored"))
    focus=[z for z in panel if z["change"] in ("gain","lost")]
    require(len(matched)==699 and len(focus)==100 and len(results["panel/100"])==100 and
            len(results["assessment/iki işaret"])==105 and n==20927,"Denetim paydaları")
    require(Counter(v["old_change"] for v in results["panel/işaretli"])=={"lost":11,"gain":3} and
            Counter(v["old_change"] for v in results["panel/işaretsiz"])=={"lost":72,"gain":14},
            "100 kontrolün P542 işaret ayrımı")
    for k in ROLES:
        source=read(HERE/"plan.json")["roles"][k]
        require(len(results[k])==source["examples"] and len(results[k+"/hizalı"])==source["aligned"],
                k+" örnek sayısı")
    for name in (*ROLES,"assessment/madan_bicimi","assessment/ca_bicimi","assessment/yeni yazım",
                 "assessment/yeni kök","assessment/işaretsiz","panel/lost","panel/gain"):
        results.setdefault(name,[])
    groups={k:group_stats(k,rows) for k,rows in sorted(results.items())}
    doc_rows=[group_stats(k+"/"+doc,vs) for (k,doc),vs in sorted(docs.items())]
    export(out/"karsilastirma.tsv",list(groups.values()))
    export(out/"belgeler.tsv",doc_rows)
    export(out/"panel_908.tsv",panel)
    export(out/"kontrol_100.tsv",focus)
    gates={arm:dict(scorer_id=m.model_id,a1_contract_id=A1,gate_id=None,
        required="new_bound_gate",trained=False,calibrated=False) for arm,m in models.items()}
    save(out/"a2_plani.json",dict(arms=gates,fit="fit",threshold="threshold",evaluation="assessment",
         reserve_controls=True,exclude_from_fit_and_threshold=[z["address"] for z in focus],
         required_metrics=["correct_accept","wrong_accept","unknown_accept","rejected_correct",
            "missing_candidate","BPE_count","roundtrip","calibration"],applied=False))
    return dict(phase="P543",source_run=RUN.name,checks=checks,groups=groups,
        totals=dict(scored=n,panel=len(panel),single_unscored=len(panel)-len(matched),controls=len(focus),
                    differences_vs_inner=differences,assessment=len(results["assessment"])),
        old_inner_sha256=digest(BASE/"inner-weights.npy"),a1_contract_id=A1,
        arms={k:read(out/k/"manifest.json") for k in ARMS},training_applied=True,
        calibration_applied=False,applied=False,labels_changed=False,gate_changed=False,
        sealed_test_used=False,production_changed=False,independent_evaluation=False,selected=None)
