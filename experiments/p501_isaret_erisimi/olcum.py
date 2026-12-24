"""Tek TRAIN geçişinin izlerinden kapsam ve erişim karşılaştırması."""
import ast
from collections import Counter,defaultdict
from pathlib import Path
import re
from experiments.p463_yerel_bag.olcum import tsv
from .bag import FLAGS,BITS,DIRECT,ALL
from .hazirla import ROOT,HERE,RUN,P417,read,lines,require
from .dosya import save


def references(names):
    # Yalnız makbuzlu uygulama dosyalarında birebir yazılan işaret adlarını göster.
    # Bu dizin bir işaretin otomatik üretilebildiği anlamına gelmez.
    found=defaultdict(list)
    for name in sorted(read(HERE/"preparation.json")["sources"]):
        m=re.fullmatch(r"experiments/p([0-9]{3})_[^/]+/([^/]+)\.py",name)
        if not m or not 418<=int(m[1])<=500 or m[2] in {
                "__init__","run","hazirla","kontrol","olcum","rapor","dosya","kosu_denetimi"}:
            continue
        tree=ast.parse((ROOT/name).read_text(encoding="utf-8-sig"))
        for n in ast.walk(tree):
            if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value in names:
                found[n.value].append(f"{name}#{n.lineno}")
    return found


def reduce_traces(out,prior):
    locations={v[k] for v in prior for k in ("left","right")}
    captured={}
    docs=set()
    signatures=set()
    seen=set()
    reasons=Counter()
    combinations=Counter()
    failures=[]
    samples=defaultdict(set)
    for row in lines(out/"izler.jsonl"):
        sid=row["sid"]
        require(sid not in seen,sid)
        seen.add(sid)
        docs.add(row["document"])
        signatures.add(row["signature"])
        for i,trace in enumerate(row["positions"]):
            pos=f"{sid}/{i}"
            if pos in locations:
                captured[pos]=trace
            if isinstance(trace,str):
                reasons[trace]+=1
                continue
            reasons["uygun"]+=1
            train,pre,post,direct=trace
            require(all(type(n) is int and 0<=n<=ALL for n in trace) and not direct & ~DIRECT,pos)
            combinations[tuple(trace)]+=1
            if train!=pre or pre!=post or direct!=(train & DIRECT):
                failures.append([pos,*trace])
            if train:
                samples[train].add(row["document"])
    require(set(captured)==locations,"P500 konum eşlemesi")
    counts={}
    for key,bit in BITS.items():
        totals=[sum(n for codes,n in combinations.items() if codes[i]&bit)for i in range(4)]
        differences=sum(n for (a,b,c,d),n in combinations.items()
                        if ((a^b)|(a^c)|((a^d)&DIRECT))&bit)
        counts[key]=dict(train=totals[0],pre=totals[1],post=totals[2],a3=totals[3] if bit&DIRECT else None,
                        diff=differences,documents=len({v for z,ds in samples.items() if z&bit for v in ds}))
    def readout(addr):
        v=captured[addr]
        return v if isinstance(v,str) else [k for k,b in BITS.items() if b & v[0]]
    panel=[]
    for row in prior:
        v=captured[row["left"]]
        flag=None if isinstance(v,str) else bool(v[0]&BITS["ad_cogul_kanitli"])
        panel.append(dict(left=row["left"],right=row["right"],a=row["a"],b=row["b"],
                          plural_consensus=flag,left_flags=readout(row["left"]),right_flags=readout(row["right"])))
    meta=dict(sentences=len(seen),contents=len(signatures),documents=len(docs),tokens=sum(reasons.values()),
         counts=dict(reasons),compared=reasons["uygun"],mismatches=len(failures),
         any_signal=sum(n for (a,b,c,d),n in combinations.items() if a),
         beyond_a3=sum(n for (a,b,c,d),n in combinations.items() if a & ~DIRECT),
         direct_positive=sum(n for (a,b,c,d),n in combinations.items() if d),
         left_available=sum(r["plural_consensus"] is not None for r in panel),
         left_plural=sum(r["plural_consensus"] is True for r in panel))
    return counts,meta,panel,failures


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    meta=read(out/"girdiler.json")
    prior=read(RUN/"result.json")["rows"]
    counts,t,panel,failures=reduce_traces(out,prior)
    require(t["counts"]==meta["counts"] and t["tokens"]==goal["train"]["tokens"] and
            t["sentences"]==goal["train"]["sentences"] and meta["flags"]==list(FLAGS),"TRAIN sayıları")
    features=read(P417/"isaretler.json")["features"]
    rules=read(P417/"dallar.json")["branches"]
    levels={v["feature"]:v["level"]for v in features}
    require(set(FLAGS)=={f for f,l in levels.items() if l in "BAC"},"Gözlemler")
    found=references(set(levels))
    rows=[]
    routes={"B":"A3 yüzeyi","A":"tam hedef adayları","C":"tam komşular ve aralık",
            "Y":"bağ ve görev gerekli","S":"anlam veya gönderge gerekli"}
    for v in features:
        key=v["feature"]
        x=counts.get(key,{})
        rows.append(dict(feature=key,label=v["label"],level=v["level"],route=routes[v["level"]],
             branches=v["branches"],train=x.get("train"),pre=x.get("pre"),post=x.get("post"),
             a3=x.get("a3"),diff=x.get("diff"),documents=x.get("documents"),
             guard=v["guard"],references=sorted(set(found[key]))))
    branches=[]
    for v in rules:
        need=v["requires"]
        available=[k for k in need if k in counts]
        missing=[k for k in need if k not in counts]
        branches.append(dict(branch=v["id"],reading=v["interpretation"],requires=need,
             direct=[k for k in need if levels[k]=="B"],observable=available,
             unseen=[k for k in available if not counts[k]["train"]],missing=missing,
             syntax=v["groups"]["Y"],semantics=v["groups"]["S"]))
    t.update(features=len(rows),branches=len(branches),uses=sum(len(v["requires"]) for v in branches),
             levels=dict(Counter(levels.values())),measured=len(counts),
             observed=sum(v["train"]>0 for v in counts.values()),
             with_observable=sum(bool(v["observable"]) for v in branches),
             all_observable=sum(not v["missing"] for v in branches),
             unresolved_features=sum(v["level"] in "YS" for v in rows),
             referenced=sum(bool(v["references"]) for v in rows if v["level"] in "YS"))
    def table(name,records):
        fields=list(records[0])
        tsv(out/name,fields,[[v[k] for k in fields] for v in records])
    table("isaretler_98.tsv",rows)
    table("dallar_62.tsv",branches)
    table("p500_423.tsv",panel)
    tsv(out/"uyusmazlik.tsv",["adres",*meta["fields"]],failures)
    control=dict(checks=checks,excluded=goal["excluded"],held=meta["held"],applied=False)
    comparison=dict(totals=t,branches=branches,counts=counts,applied=False)
    save(out/"kontroller.json",control)
    save(out/"karsilastirma.json",comparison)
    return dict(phase="P501",source_run=RUN.name,totals=t,checks=checks,rows=rows,comparison=comparison,
            agent_draft=True,independent_evaluation=False,applied=False,training_applied=False,model_scored=False,
            calibration_applied=False,production_changed=False,sealed_test_used=False)
