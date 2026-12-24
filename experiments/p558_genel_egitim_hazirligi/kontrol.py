"""A1, geçmiş A3 ve kapı kimliklerinin denetimi. Etiketler yalnız hizalama için okunur."""
import csv
import gzip
from itertools import combinations
from collections import Counter,defaultdict
from experiments.p543_kontrollu_a3.dosya import read,table,require,export,digest
from .hazirla import A1,ROOT,RUN,P543,P185,ROLES,arch,prev


def contracts(plan,lock):
    protocol=read(ROOT/"a23/protocol.json")
    policy=read(P543/"a2_plani.json")
    ref=read(P185)
    a=read(P543/"A/manifest.json")
    require(lock["vocabulary_size"]==345127 and lock["A1_optimization_closed"] and
            protocol["A1_optimization"]=="CLOSED_BY_USER_DIRECTION" and
            lock["a1_contract_id"]==protocol["a1_contract_id"]==a["a1_contract_id"]==A1,
            "P21 ve A1 sözleşmesi")
    comp=plan["components"]
    require(ref["components"]==comp["panel_reference"] and ref["components"]["a1"]==A1
            and ref["components"]["a2"] and ref["components"]["a3"]!=a["model_id"]
            and not ref["copied_gate_to_other_scorer"],"P185 seçici ve kapı")
    require(policy["arms"]["A"]["scorer_id"]==a["model_id"]==comp["inner_A"] and
            digest(P543/"A/weights.npy")==a["weights"] and not a["gate_calibrated"] and
            not policy["applied"] and policy["reserve_controls"] and
            tuple(policy[k] for k in ("fit","threshold","evaluation"))==ROLES[1:4],"P543 ve A2 planı")
    for k in ("A","B"):
        arm=policy["arms"][k]
        require(arm["gate_id"] is None and not arm["trained"] and not arm["calibrated"]
                and arm["a1_contract_id"]==A1 and arm["scorer_id"]==read(P543/k/"manifest.json")["model_id"],
                "Kapı eski seçiciden devralınamaz")
    require(plan["policy"]==read(arch.HERE/"plan.json")["target_policy"]=="P21_UNCHANGED","Etiket politikası")
    audit=read(arch.RUN/"matris.json")
    require(audit["natural"]["row_differences"]==audit["natural"]["order_differences"]==
            audit["auxiliary"]["label_differences"]==0 and not audit["authored_hits"],"P542 matris denetimi")
    return set(policy["exclude_from_fit_and_threshold"])


def role_of(s):
    return "excluded" if s["group"]==-1 else s["role"]


def split(out):
    split=read(arch.SPLITS)
    rows=split["sentences"]
    by_id={s["id"]:s for s in rows}
    require(len(rows)==len(by_id)==27512 and not split["authored_hits"],"P436 cümle ve yardımcı kayıtlar")
    for s in rows:
        require(s["role"] in ROLES[:4] and s["group"] in (-1,int(s["role"]!="ranker_fit")),s["id"])
    data=[]
    for x,y in combinations(sorted(ROLES[:4]),2):
        fields=split["shared"][x+"+"+y]
        row=dict(left=x,right=y)
        for k in ("document","signature","old","folded"):
            overlap={s[k] for s in rows if role_of(s)==x} & {s[k] for s in rows if role_of(s)==y}
            require(not overlap and not fields[k],(x,y,k))
            row[k]=len(overlap)
        data.append(row)
    export(out/"ayrim.tsv",data)
    return by_id


def protect(sentences,required):
    groups=defaultdict(set)
    def mark(rows,name,n):
        ids={r["address"] for r in rows}
        require(len(rows)==len(ids)==n,name)
        for addr in ids:
            require(addr.split("/")[0] in sentences,addr)
            groups[addr].add(name)
        return ids
    focus=table(arch.HERE/"kontrol_100.tsv")
    reserved=mark(focus,"P543_100",100)
    require(required==reserved and Counter(r["change"] for r in focus)=={"lost":83,"gain":17},"P543 kontrol")
    more=mark(table(arch.HERE/"diger_808.tsv"),"P543_808",808)
    require(reserved.isdisjoint(more),"P543 ayrımı")
    for a in reserved|more:
        require(role_of(sentences[a.split("/")[0]]) in arch.ROLES,a+" P543 rolü")
    mark([v for v in table(prev.BASE) if v["result"]=="loss"],"P547_403",403)
    mark(table(RUN/"bag_42.tsv"),"P557_42",42)
    cases=table(RUN/"koruma_22.tsv")
    kept=mark(cases,"P557_22",22)
    restored=mark(table(RUN/"koruma_17.tsv"),"P557_17",17)
    require(restored<=kept and all(r["reference"]==r["combined"] for r in cases)
            and restored=={r["address"] for r in cases if r["restored_kept"]=="True" and
                           r["historical_after"]==r["reference"]},"22 ve 17")
    controls=table(RUN/"kontrol_146.tsv")
    mark(controls,"P557_146",146)
    require(sum(r["selected"]==r["gold"] for r in controls)==142,"142 kontrol eşleşmesi")
    panel=table(RUN/"panel_515.tsv")
    require(len({r["address"] for r in panel})==len(panel)==515 and
            Counter(r["panel"] for r in panel if r["proposal"]==r["reference"])=={"DEV":390,"P225":99}
            and all(r["proposal"]==r["cold"] and r["ids_after"]==r["cold_ids"] for r in panel),
            "515 panel yolu ve fiziksel kimlikler")
    seeds={a.split("/")[0] for a in groups}
    blocked=set(seeds)
    for key in ("signature","old","folded"):
        values={sentences[s][key] for s in seeds}
        blocked.update(i for i,s in sentences.items() if s[key] in values)
    return groups,blocked


def prior_scores():
    with gzip.open(P543/"kararlar.tsv.gz","rt",encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f,delimiter="\t"))
    lookup={r["address"]:r for r in rows}
    require(len(rows)==len(lookup)==20927,"P543 iç kararlar")
    return lookup


def labels(base,stem,n,rows):
    import numpy as np
    with np.load(base/(stem+".npz"),allow_pickle=False) as f:
        require(f["shape"].tolist()==[rows,1048576] and f["indptr"].shape==(rows+1,),stem)
    name="training-labels.npz" if base==arch.NATIVE else "curriculum-train-labels.npz"
    with np.load(base/name,allow_pickle=False) as f:
        starts,good=f["starts"],f["good"]
        codes=f["inner_group"] if base==arch.NATIVE else None
    require(len(starts)==n and len(good)==rows and starts[0]==0 and good.dtype.kind=="b"
            and (codes is None or len(codes)==n) and (np.diff(np.r_[starts,rows])>=2).all(),name)
    return starts,good,codes


def check_block(data,i,meta):
    starts,good,codes=data
    keys=meta["keys"]
    lo=int(starts[i])
    hi=int(starts[i+1]) if i+1<len(starts) else len(good)
    require(len(keys)==hi-lo and meta["gold_key"] in keys and
            good[lo:hi].tolist()==[k==meta["gold_key"] for k in keys],f"Örnek {i} hedef yolu")
    if codes is not None:
        require(codes[i]==meta["inner_group"] and keys==sorted(set(keys)),f"Örnek {i} grup ve sıra")
    return lo,hi


def auxiliary(out,sentences,blocked):
    import hashlib
    import json
    from context_p21 import prepare_text
    from r5.lexicon import lower
    # P542 ile aynı Türkçe harf dönüşümü ve içerik özeti.
    reserved={s["folded"] for sid,s in sentences.items() if sid in blocked or s["group"]==-1}
    validation={s["folded"] for s in sentences.values() if s["group"]==1}
    rows=[]
    data=labels(arch.AUX,"curriculum-train",576,1494)
    authored=read(arch.AUX/"curriculum-train-metadata.json")
    require(len(authored)==576,"P17 yardımcı kayıtları")
    for i,item in enumerate(authored):
        lo,hi=check_block(data,i,item)
        ctx=prepare_text(item["text"])
        pieces=[lower(ctx.text[u.start:u.end]) for u in ctx.units if u.kind!="LAYOUT"]
        key=hashlib.sha256(json.dumps(pieces,ensure_ascii=False).encode()).hexdigest()
        require(key not in validation and item["words"][item["token"]]==item["raw"],f"P17 iç ayrım {i}")
        rows.append(dict(example=i,row_start=lo,row_stop=hi,folded=key,draft_fit=int(key not in reserved)))
    export(out/"yardimci_576.tsv",rows)
    return sum(r["draft_fit"] for r in rows)
