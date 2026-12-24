"""Aynı P21 adayları üzerinde sabit ağırlıklarla katkı ayrımı."""
import gzip
import json
import math
from collections import Counter
from experiments.p543_kontrollu_a3.dosya import read, save, digest, require
from experiments.p543_kontrollu_a3.ozellik import Scorer, DIMENSIONS, extra_rows, features, family, structure
from experiments.p543_kontrollu_a3.veri import examples, labels, check_block, NATIVE
from experiments.p543_kontrollu_a3.olcum import choice, nll, change
from .hazirla import PREV,SOURCE,HERE,prior

PARTS=("local","left","right")
MODES=("A","C","B","D")
PAIRS=(("A","B"),("A","C"),("C","B"),("A","D"),("D","B"))


def kind(a,c,b):
    if a==b:
        return "dengelendi" if c!=a else "sabit"
    if c==a:
        return "ek adımda"
    if c==b:
        return "ortak adımda"
    return "iki adımda"


def raw_scores(orig,additional,a,b,d):
    # P543 ile aynı float32 toplama sırası. C ve D hiçbir dosyaya model olarak yazılmaz.
    full=orig+additional
    return (float(a[orig].sum()),float(b[orig].sum()),float(b[full].sum()),float(d[full].sum()))


def score(words,i,keys,a,b,d,lookup):
    extra=extra_rows(words,i,keys,lookup)
    values={k:[] for k in MODES}
    for key,ids in zip(keys,extra,strict=True):
        orig=features(words,i,{"key":key},"split")
        require(orig and max(orig)<DIMENSIONS and all(j>=DIMENSIONS for j in ids),"Sütun sınırı")
        for k,v in zip(MODES,raw_scores(orig,ids,a,b,d),strict=True):
            values[k].append(v)
    wins={k:choice(keys,scores) for k,scores in values.items()}
    return values,wins,extra


def margin(values,wins,extra,parts,b):
    # Her dört puanda da aynı iki adayı karşılaştır. Değişimde B kazananı eksi A kazananı.
    ref=wins["A"]
    rival=wins["B"]
    if rival==ref:
        rival=max((i for i in range(len(extra)) if i!=ref),key=lambda i:values["B"][i])
    delta={k:vals[rival]-vals[ref] for k,vals in values.items()}
    pieces={name:math.fsum(sign*float(b[col]) for pos,sign in ((rival,1),(ref,-1))
                          for col in extra[pos] if parts[col]==name) for name in PARTS}
    shift=delta["C"]-delta["A"]
    direct=delta["B"]-delta["C"]
    residual=direct-math.fsum(pieces.values())
    require(abs(residual)<=0.0001*(1+max(abs(t) for scores in values.values() for t in scores)),
            "Katkı toplamı")
    return dict(ref=ref,rival=rival,margins=delta,shared=shift,extra=direct,
                parts=pieces,rounding=residual)


def scan(out,tick):
    import numpy as np
    tag=digest(PREV/"preparation.json")
    plan=read(HERE/"plan.json")
    left,right=Scorer(SOURCE/"A",tag),Scorer(SOURCE/"B",tag)
    require(dict(A=left.model_id,B=right.model_id)==plan["scorer_ids"],"P543 kimlikleri")
    a,b=left.w,right.w
    require(a.dtype==b.dtype==np.float32 and len(a)==DIMENSIONS==plan["shared_columns"] and
            len(b)==DIMENSIONS+plan["extra_columns"],"P543 ağırlıkları")
    d=np.concatenate((a,b[DIMENSIONS:]))
    for w in (a,b,d):
        w.setflags(write=False)
    parts={ix:json.loads(key)[0] for key,ix in right.lookup.items()}
    require(set(parts)==set(range(DIMENSIONS,len(b))) and set(parts.values())==set(PARTS),"Ek alan")
    lab=labels(NATIVE/"training-labels.npz")
    counts=Counter()
    seen=set()
    tmp=out/"izler.jsonl.gz.part"
    with gzip.open(tmp,"wt",encoding="utf8",compresslevel=3,newline="\n") as fp:
        for entry,old in zip(examples(False),prior(),strict=True):
            idx,offset,addr,role,words,i,keys,v=entry
            require(addr==old["address"] and addr not in seen and role==old["role"] and
                    v["document"]==old["document"] and words[i]==old["raw"],addr+" hizası")
            seen.add(addr)
            values,wins,extra=score(words,i,keys,a,b,d,right.lookup)
            gold=v["gold_key"]
            check_block(lab,idx,offset,keys,gold,1)
            target=keys.index(gold)
            flag=family(words[i])
            focus=bool(flag and len({structure(k) for k in keys})>1)
            require(gold==old["gold"] and flag==old["family"] and int(old["distinct"])==focus,
                    addr+" işareti")
            loss={k:nll(vals,target) for k,vals in values.items()}
            for k in ("A","B"):
                require(keys[wins[k]]==old[k] and int(old["hit_"+k])==(wins[k]==target) and
                        math.isclose(loss[k],float(old["nll_"+k]),rel_tol=1e-10,abs_tol=1e-10),
                        addr+" P543 "+k+" tekrarı")
            if not focus:
                require(not any(extra) and values["A"]==values["D"] and values["C"]==values["B"],
                        addr+" işaretsiz puan")
            detail=margin(values,wins,extra,parts,b)
            changed=wins["A"]!=wins["B"]
            counts.update(n=1,focus=int(focus),changed=int(changed),overlap=int(changed and focus))
            data=dict(address=addr,role=role,document=v["document"],raw=words[i],family=flag,
                      focus=focus,old=old["old_change"],target=target,keys=keys,
                      wins=wins,loss=loss,values=values,extra=extra,detail=detail,
                      step=kind(wins["A"],wins["C"],wins["B"]),
                      transition=change(wins["A"]==target,wins["B"]==target))
            require(data["transition"]==old["transition"],addr+" kaynak geçişi")
            fp.write(json.dumps(data,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n")
            if len(seen)%5000==0 or len(seen)==plan["total"]:
                tick(f"A3 · {len(seen):,} konum · {counts['focus']} işaretli · {counts['changed']} değişim")
    require(counts==dict(n=20927,focus=307,changed=21,overlap=3),"P543 tarama sayıları")
    dest=out/"izler.jsonl.gz"
    tmp.replace(dest)
    save(out/"tarama.json",dict(preparation=digest(HERE/"preparation.json"),sha256=digest(dest),
         counts=dict(counts),scorer_ids=plan["scorer_ids"],training_applied=False))
