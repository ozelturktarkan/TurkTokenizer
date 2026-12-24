"""Etiket, seçici, sabit korumalar, A2 ve BPE ayrı sayılır."""
import math
from collections import Counter
import numpy as np
from experiments.p543_kontrollu_a3.dosya import require
from .hazirla import ARMS
from .veri import GAPS,PRESENT

def metrics(rows):
    c=Counter()
    for r in rows:
        ok=r["accepted"]
        known=r["correct"] is not None
        eligible=r["eligible"]
        hit=r["correct"] is True
        # Belirsiz etiket hiçbir hata sınıfına kanıt oluşturmaz.
        gap=known and r["status"] in GAPS
        mismatch=r["correct"] is False and r["status"] in PRESENT
        require((r["route"]=="MORPH")==ok and (eligible or not ok),"Geçersiz kabul")
        c.update(n=1,known=int(known),eligible=int(eligible),blocked=int(not eligible),
                 unknown=int(not known),correct_accept=int(ok and hit),wrong_accept=int(ok and known and not hit),
                 unknown_accept=int(ok and not known),accepted=int(ok),
                 correct_rejected=int(not ok and hit),
                 unnecessary=int(not ok and hit and eligible),blocked_correct=int(hit and not eligible),
                 gap=int(gap),gap_accept=int(ok and gap),a3_mismatch=int(mismatch),
                 wrong_rejected=int(not ok and known and not hit),unknown_rejected=int(not ok and not known),
                 bpe=int(r["route"]=="BPE"),split=int(r["split"]),ids=r["ids"],
                 multi_bpe=int(not ok and r["ids"]>1))
    require(c["known"]==c["correct_accept"]+c["correct_rejected"]+c["gap"]+c["a3_mismatch"]
            and c["unknown"]==c["unknown_accept"]+c["unknown_rejected"],"Etiket ve hata sınıfları")
    require(c["n"]==c["accepted"]+c["bpe"]+c["split"] and
            c["accepted"]==c["correct_accept"]+c["wrong_accept"]+c["unknown_accept"] and
            c["correct_rejected"]==c["unnecessary"]+c["blocked_correct"] and
            c["bpe"]==c["correct_rejected"]+c["wrong_rejected"]+c["unknown_rejected"],"Kabul paydaları")
    def ratio(k,n):
        return c[k]/n if n else None
    return dict(c,documents=len({r["document"] for r in rows}),
                agreement=ratio("correct_accept",c["correct_accept"]+c["wrong_accept"]),
                coverage=ratio("accepted",c["n"]),correct_share=ratio("correct_accept",c["known"]))

def calibration(rows,arm,mode):
    data=[r for r in rows if r["eligible"] and r["correct"] is not None]
    require(data,arm+" güven ölçümü")
    y=np.array([r["correct"] for r in data],dtype=float)
    p=np.array([r["p" if mode=="calibrated" else "p0"] for r in data])
    z=np.array([r["calibrated_logit" if mode=="calibrated" else "logit"] for r in data])
    require(np.isfinite(z).all() and np.isfinite(p).all() and np.all((0<=p)&(p<=1)),"Güven puanları")
    buckets=np.minimum(9,(p*10).astype(int))
    bins=[]
    for i in range(10):
        mask=buckets==i
        n=int(mask.sum())
        bins.append(dict(arm=arm,mode=mode,lo=i/10,hi=(i+1)/10,n=n,
                         mean_probability=float(p[mask].mean()) if n else None,
                         agreement=float(y[mask].mean()) if n else None))
    ece=sum(b["n"]*abs(b["mean_probability"]-b["agreement"]) for b in bins if b["n"])/len(y)
    return dict(n=len(y),brier=float(np.mean((p-y)**2)),log_loss=float(np.mean(np.logaddexp(0.,z)-y*z)),ece=ece),bins

def groups(rows):
    yield "tümü",rows
    for name,cond in (
        ("yeni yazım",lambda r:r["new_surface"]),
        ("yeni kök ve yazım",lambda r:r["new_root"]),
        ("P561 ile ortak",lambda r:r["p561"]),
        ("P561 ortak uyuşmazlık",lambda r:r["p561"]=="aynı uyuşmazlık"),
        ("P561 ortak doğru",lambda r:r["p561"]=="ortak doğru"),
        ("aday eksiği",lambda r:r["correct"] is not None and r["status"] in GAPS),
        ("belirsiz etiket",lambda r:r["correct"] is None)):
        yield name,[r for r in rows if cond(r)]

KEYS=("correct_accept","wrong_accept","unknown_accept","correct_rejected","unnecessary","bpe","ids")

def paired(documents,plan):
    docs=sorted(documents["A"])
    require(len(docs)==17 and documents["A"].keys()==documents["B"].keys(),"Belge sayısı")
    rng=np.random.default_rng(plan["seed"])
    draws=rng.integers(0,len(docs),size=(plan["replicates"],len(docs)))
    sizes=np.array([documents["A"][d]["n"] for d in docs])
    n=sizes[draws].sum(axis=1)
    result={}
    for k in KEYS:
        delta=np.array([documents["B"][d][k]-documents["A"][d][k] for d in docs])
        values=delta[draws].sum(axis=1)
        q=plan["interval_percentiles"]
        result[k]=dict(net=int(delta.sum()),count_interval=np.percentile(values,q).tolist(),
                       per_100_interval=np.percentile(100*values/n,q).tolist(),
                       positive=int((delta>0).sum()),negative=int((delta<0).sum()),equal=int((delta==0).sum()))
    return result

def evaluate(rows,pairs,plan):
    reports={}
    docs={}
    bins=[]
    confidence={}
    reasons={}
    for arm in ARMS:
        values=rows[arm]
        reports[arm]={g:metrics(part) for g,part in groups(values)}
        docs[arm]={d:metrics([r for r in values if r["document"]==d])
                   for d in sorted({r["document"] for r in values})}
        confidence[arm]={}
        for mode in ("raw","calibrated"):
            m,parts=calibration(values,arm,mode)
            confidence[arm][mode]=m
            bins.extend(parts)
        reasons[arm]=dict(Counter(r["reason"] for r in values))
    for d in docs["A"]:
        require(docs["A"][d]["n"]==docs["B"][d]["n"],d)
    transitions=Counter((r["A_label"],r["B_label"]) for r in pairs)
    return dict(metrics=reports,documents=docs,confidence=confidence,reasons=reasons,
                changes=sum(r["changed"] for r in pairs),
                transitions=[dict(A=a,B=b,n=n) for (a,b),n in sorted(transitions.items())],
                paired=paired(docs,plan["paired_bootstrap"])),bins
