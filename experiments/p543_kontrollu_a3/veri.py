"""Kilitli matris sırası ve cümle adreslerini eşleştir. Özellikler yalnız gözlemlerden."""
from collections import Counter
from itertools import groupby
from .dosya import read,require,stream
from .hazirla import ROOT,NATIVE,SPLITS,AUX,ROLES
from .ozellik import names
from context_p21 import source_view,signature

TRAIN=ROOT/"results_architecture_p15/repaired-train.jsonl.gz"


def examples(fit):
    """P21 satır sırası korunur. Birikimli matris konumu bütün rollerden geçer."""
    split=read(SPLITS)
    it=groupby(stream(NATIVE/"example-metadata.jsonl.gz"),lambda v:v["id"])
    head=next(it,None)
    row=number=0
    roles=Counter()
    for sent,owner in zip(stream(TRAIN),split["sentences"],strict=True):
        sid=owner["id"]
        require(sid==sent["id"] and owner["document"]==sent["document"],"Cümle sırası")
        if head is None or head[0]!=sid:
            continue
        records=list(head[1])
        head=next(it,None)
        require(len({m["token"] for m in records})==len(records),sid+" yinelenen örnek")
        group=owner["group"]
        role=owner["role"] if group!=-1 else "excluded"
        selected=group==(0 if fit else 1)
        if selected:
            ctx,bounds,_=source_view([{"raw":t["raw"]} for t in sent["tokens"]])
            require(signature(ctx)==owner["signature"],sid+" bağlam")
        for v in records:
            keys=tuple(v["keys"])
            require(v["inner_group"]==group and v["document"]==owner["document"]
                    and v["context_signature"]==owner["signature"] and len(keys)>=2 and
                    list(keys)==sorted(set(keys)) and v["gold_key"] in keys,sid+" P21 dizisi")
            roles[role]+=1
            if selected:
                addr=f"{sid}/{v['token']}"
                unit=ctx.units[v["unit"]]
                words=ctx.words(unit)
                i=unit.index
                lo,hi,exact=bounds[v["token"]]
                require(words[i]==v["raw"] and i==v["context_index"] and lo<=unit.start<unit.end<=hi and
                        ((v["label_origin"]=="EXACT_WORD" and v["unit"]==exact) or
                         (v["label_origin"]=="PROJECTED_WORD" and exact is None)),addr+" hizalama")
                require(role=="ranker_fit" if fit else role in ROLES,addr+" rol")
                yield number,row,addr,role,words,i,keys,v
            row+=len(keys)
            number+=1
    require(head is None and number==210096 and row==944360 and
            roles==dict(ranker_fit=189155,fit=6754,threshold=7120,assessment=7053,excluded=14),"P21 kapsamı")


def labels(path):
    import numpy as np
    with np.load(path,allow_pickle=False) as data:
        starts=data["starts"]
        good=data["good"]
        groups=data["inner_group"] if "inner_group" in data.files else None
    require(starts[0]==0 and good.dtype.kind=="b" and (np.diff(np.r_[starts,len(good)])>=2).all()
            and (np.add.reduceat(good.astype(np.int32),starts)==1).all(),path.name)
    return starts,good,groups


def check_block(labels,number,row,keys,gold,group):
    starts,good,groups=labels
    stop=row+len(keys)
    require(int(starts[number])==row and stop==(int(starts[number+1]) if
            number+1<len(starts) else len(good)) and (groups is None or groups[number]==group) and
            good[row:stop].tolist()==[key==gold for key in keys],"Etiket sırası "+str(number))


def fit_inputs(tick):
    import numpy as np
    from scipy import sparse
    from path_ranker_p21 import DIMENSIONS
    lab=labels(NATIVE/"training-labels.npz")
    starts,good,groups=lab
    lengths=np.diff(np.r_[starts,len(good)])
    chosen=(groups==0)
    keep=np.repeat(chosen,lengths)
    offsets=np.r_[0,np.cumsum(lengths[chosen])[:-1]]
    require(len(offsets)==189155 and keep.sum()==853727,"A3 öğrenme kapsamı")
    core=sparse.load_npz(NATIVE/"matrix-split.npz")[keep]
    require(core.shape==(853727,DIMENSIONS),"P21 öğrenme matrisi")
    natural=core,offsets,good[keep]
    other=labels(AUX/"curriculum-train-labels.npz")
    authored=(sparse.load_npz(AUX/"curriculum-train.npz"),*other[:2])
    require(authored[0].shape==(1494,DIMENSIONS) and len(other[0])==576,"P17 yardımcı matris")
    indexed,auxiliary={},{}
    def collect(store,start,words,i,keys):
        for k,items in enumerate(names(words,i,keys)):
            if items:
                store[start+k]=items
    count=0
    nrows=0
    for idx,row,addr,role,words,i,keys,v in examples(True):
        check_block(lab,idx,row,keys,v["gold_key"],0)
        require(nrows==offsets[count],addr+" matris sırası")
        collect(indexed,nrows,words,i,keys)
        nrows+=len(keys)
        count+=1
        if count%50000==0:
            tick(f"Ortak öğrenme girdisi · {count}/189155 örnek")
    require((count,nrows)==(189155,853727),"A3 iç rolü")
    samples=read(AUX/"curriculum-train-metadata.json")
    require(len(samples)==576,"Yardımcı kayıt sayısı")
    for idx,v in enumerate(samples):
        keys=tuple(v["keys"])
        start=int(other[0][idx])
        check_block(other,idx,start,keys,v["gold_key"],None)
        collect(auxiliary,start,tuple(v["words"]),v["token"],keys)
    vocab=sorted({t for batch in (indexed,auxiliary) for row in batch.values() for t in row})
    require(bool(vocab),"B ek özellikleri")
    return natural,authored,indexed,auxiliary,vocab


def augment(block,entries,vocab):
    import numpy as np
    from scipy import sparse
    x,starts,good=block
    vocab_ix={t:i for i,t in enumerate(vocab)}
    rr=[];cc=[]
    for r,strings in entries.items():
        for key in strings:
            rr.append(r)
            cc.append(vocab_ix[key])
    add=sparse.csr_matrix((np.ones(len(rr),dtype=np.float32),(rr,cc)),shape=(x.shape[0],len(vocab)))
    expanded=sparse.hstack([x,add],format="csr",dtype=np.float32)
    require(expanded.nnz==x.nnz+len(rr) and expanded.shape[0]==len(good),"B ek sütunları")
    return expanded,starts,good
