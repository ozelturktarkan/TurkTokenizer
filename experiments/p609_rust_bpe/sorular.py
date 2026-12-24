"""P129 ile aynı OOD ağırlıkları. Birlikte örnekleme birimi bağlamdır."""
from collections import Counter, defaultdict
from statistics import mean
import math

from ortak import ARMS, P129, QA, SPLITS, digest, read, require, rows


def check_train(out,seed):
    path=f"results/train-graph-{seed}.json"
    r=read(out/path)
    require(r["status"]=="COMPLETE" and r["arm"]=="graph" and r["seed"]==seed and
            r["protocol_sha256"]==digest(out/"protocol.json") and
            r["data_manifest_sha256"]==digest(out/"data/manifest.json") and
            r["checkpoint_sha256"]==digest(out/f"models/graph-{seed}.pt") and
            r["steps"]==len(r["history"])==1350 and r["examples"]==21600 and
            not r["evaluation_seen"], "P609 eğitim kaydı")
    for arm in ARMS:
        old=read(P129/f"results/train-{arm}-{seed}.json")
        require(old["status"]=="COMPLETE" and old["seed"]==seed and old["arm"]==arm and
                all(r[k]==old[k] for k in ("initial_sha256","order_sha256","steps","examples","parameters")),
                f"{seed} {arm} eğitim eşitliği")
    return r


def predictions(folder,arm,seed,targets):
    doc=read(folder/f"results/eval-{arm}-{seed}.json")
    require(doc["status"]=="COMPLETE" and doc["seed"]==seed and doc["arm"]==arm and
            doc["protocol_sha256"]==digest(folder/"protocol.json") and
            doc["data_manifest_sha256"]==digest(folder/"data/manifest.json"), "Tahmin kaydı")
    data=doc["predictions"]
    items={x["id"]:x for x in data}
    require(len(data)==len(items)==4800 and items.keys()==targets.keys(),"Karar kimlikleri")
    ok={}
    for k,x in items.items():
        ref=targets[k]
        prob=x["probabilities"]
        choice=x["prediction"]
        require(all(x[t]==ref[t] for t in ("role","group","target","split")) and
                x["has_edges"]==bool(ref["edges"]) and len(prob)==4 and
                all(0<=v<=1 for v in prob) and math.isclose(sum(prob),1,abs_tol=2e-6) and
                choice==max(range(4),key=prob.__getitem__) and x["correct"]==(choice==ref["target"]),
                "Soru tahmini · "+k)
        ok[k]=int(x["correct"])
    return ok


def summarize(out):
    import numpy as np
    wanted={x["id"]:x for x in rows(P129/"data/eval.jsonl")}
    by_group=defaultdict(list)
    groups={k:set() for k in SPLITS}
    for k,r in wanted.items():
        groups[r["split"]].add(r["group"])
        by_group[r["group"]].append(k)
    require(len(by_group)==1600 and all(len(g)==400 for g in groups.values()) and
            all(len(ids)==3 and {wanted[i]["role"] for i in ids}=={"subject","object","owner"}
                for ids in by_group.values()),"Bağlam grupları")
    runs={}
    for seed in QA:
        check_train(out,seed)
        for arm in ARMS:
            runs[arm,seed]=predictions(P129,arm,seed,wanted)
        runs["rc2",seed]=predictions(out,"graph",seed,wanted)
    ood=[k for k,x in wanted.items() if x["split"]!="iid"]
    require(len(ood)==3600,"OOD")
    panels={s:[k for k,r in wanted.items() if r["split"]==s] for s in SPLITS}
    panels["ood"]=ood
    for role in ("subject","object","owner"):
        panels[role]=[k for k in ood if wanted[k]["role"]==role]
    results={}
    for arm in (*ARMS,"rc2"):
        scores={s:mean(runs[arm,seed][i] for seed in QA for i in ids) for s,ids in panels.items()}
        scores["errors"]=sum(1-runs[arm,seed][i] for seed in QA for i in ood)
        if arm!="rc2":
            prior=read(P129/"summary.json")["accuracy"][arm]
            require(all(math.isclose(scores[s],prior[s],abs_tol=1e-12) for s in (*SPLITS,"ood")),
                    "P129 geçmiş ölçümü · "+arm)
        results[arm]=scores
    cfg=read(P129/"protocol.json")
    rng=np.random.default_rng(cfg["bootstrap_seed"])
    comparisons={}
    # P129 ile aynı üç eski kontrol, ek olarak eski graph için tanısal karşılaştırma.
    for arm in ("plain","morph","shuffled","graph"):
        def change(seed,k):
            return runs["rc2",seed][k]-runs[arm,seed][k]
        per_seed=[]
        for s in QA:
            counts=Counter(change(s,i) for i in ood)
            per_seed.append(dict(seed=s,gains=counts[1],losses=counts[-1],
                                 delta=(counts[1]-counts[-1])/len(ood),
                                 rc2=sum(runs["rc2",s][i] for i in ood),
                                 reference=sum(runs[arm,s][i] for i in ood)))
        values=[np.array([mean(change(s,i) for s in QA for i in by_group[g])
                         for g in sorted(groups[split])]) for split in SPLITS[1:]]
        point=mean(t["delta"] for t in per_seed)
        require(math.isclose(point, results["rc2"]["ood"]-results[arm]["ood"], abs_tol=1e-12),
                "OOD farkı")
        samples=[]
        for _ in range(cfg["bootstrap_samples"]//100):
            samples.extend(np.mean([v[rng.integers(0,len(v),size=(100,len(v)))].mean(1)
                                    for v in values],axis=0).tolist())
        alpha=.05/3
        lo,hi=map(float,np.quantile(samples,[alpha/2,1-alpha/2]))
        wins=sum(x["delta"]>0 for x in per_seed)
        losses=sum(x["delta"]<0 for x in per_seed)
        direction="rc2" if wins==3 and lo>0 else arm if losses==3 and hi<0 else None
        comparisons[arm]=dict(delta=point,ci=[lo,hi],confidence=1-alpha,rows=per_seed,
                              gains=sum(r["gains"] for r in per_seed),losses=sum(r["losses"] for r in per_seed),
                              direction=direction,positive_seeds=wins,
                              original_threshold_pass=point>=(.10 if arm=="plain" else .05)
                              and direction=="rc2" if arm!="graph" else None)
    coverage=mean(int(bool(r["edges"])) for r in wanted.values())
    iid_delta=results["rc2"]["iid"]-results["plain"]["iid"]
    return dict(scores=results,comparisons=comparisons,coverage=coverage,iid_delta=iid_delta,
                ceiling_over_plain=1-results["plain"]["ood"],
                original_thresholds_met=coverage>=.4 and iid_delta>=-.02 and
                all(comparisons[a]["original_threshold_pass"] for a in ("plain","morph","shuffled")),
                inputs=read(out/"data/manifest.json")["counts"])
